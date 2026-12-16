"""DAG execution engine with content-addressed LRU caching and parameter sweeps."""

from __future__ import annotations

import copy
import hashlib
import json
import time
from collections import OrderedDict
from typing import Any

from pydantic import BaseModel

from px2_twin.core import node_cache
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.paths import PRESETS_DIR
from px2_twin.core.registry import SimModule, discover_sims, resolve_dag
from px2_twin.core.schema import CadSnapshot, CalibrationData, CheckResult, DesignSpec, TwinResult
from px2_twin.core.targets import target_checks


def _sha256_obj(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def apply_overrides(design: DesignSpec, overrides: dict[str, Any] | None) -> DesignSpec:
    """Apply nested dict or dotted-path overrides onto a DesignSpec."""
    if not overrides:
        return design
    data = design.model_dump()

    def _set_nested(target: dict[str, Any], key: str, val: Any) -> None:
        parts = key.split(".")
        cur = target
        for p in parts[:-1]:
            if p not in cur or not isinstance(cur[p], dict):
                raise KeyError(f"Unknown design field path: {key}")
            cur = cur[p]
        if parts[-1] not in cur:
            raise KeyError(f"Unknown design field path: {key}")
        cur[parts[-1]] = val

    def _merge(target: dict[str, Any], src: dict[str, Any]) -> None:
        for k, v in src.items():
            if "." in k:
                _set_nested(target, k, v)
            elif isinstance(v, dict) and isinstance(target.get(k), dict):
                _merge(target[k], v)
            else:
                if k not in target:
                    raise KeyError(f"Unknown design field: {k}")
                target[k] = v

    _merge(data, copy.deepcopy(overrides))
    return DesignSpec.model_validate(data)


def load_preset(name: str = "frozen_2026_11_29") -> DesignSpec:
    path = PRESETS_DIR / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Preset not found: {path}")
    return DesignSpec.model_validate_json(path.read_text(encoding="utf-8"))


def list_presets() -> list[str]:
    if not PRESETS_DIR.exists():
        return []
    return sorted(p.stem for p in PRESETS_DIR.glob("*.json"))


class TwinEngine:
    """Orchestrates registered simulation plugins with per-node content-hash caching."""

    def __init__(self, max_cache_entries: int = 128) -> None:
        self.sims: dict[str, SimModule] = discover_sims()
        self.max_cache_entries = max_cache_entries
        self._cache: OrderedDict[str, tuple[BaseModel, list[CheckResult], str]] = OrderedDict()

    def clear_cache(self) -> None:
        self._cache.clear()

    def execution_order(self, targets: list[str] | None = None) -> list[str]:
        return resolve_dag(self.sims, targets)

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot | None = None,
        targets: list[str] | None = None,
        preset_name: str | None = None,
        calibration: CalibrationData | None = None,
    ) -> TwinResult:
        """Run the DAG. ``calibration`` (CORE-03, px2_twin.core.calibration): its design items are
        written into a copy of ``design`` before the run, its ``<sim>.<item>`` items go to the sim
        that declares that ``calibration_namespace`` or, for a package outside the DAG (the moving
        masses), to that package's models: validated before the run, rerun after it. An item that
        nothing consumes raises. ``summary["calibration"]`` records what was applied and the input
        provenance of every check. None or empty: unchanged behaviour."""
        if cad is None:
            cad = load_snapshot()

        cal_on = False
        if calibration is not None:
            from px2_twin.core import calibration as calib

            cal_on = not calib.is_empty(calibration)
        if cal_on:
            unread = calib.unread_items(self.sims, calibration)
            if unread:
                raise ValueError(f"calibration items nothing reads (refused, not ignored): {unread}")
            design_in = design
            design = calib.apply_calibration(design, calibration)
            # package items (moving masses): refused now if their package's loader refuses them, or if a
            # sim of this run reads that package without them
            calib.validate_package_items(design, cad, calibration)
            calib.refuse_ignoring_sims({n: self.sims[n] for n in self.execution_order(targets)}, calibration)

        cad_hash = _sha256_obj(cad.model_dump())
        design_dict = design.model_dump()
        order = self.execution_order(targets)

        outputs: dict[str, BaseModel] = {}
        node_hashes: dict[str, str] = {}
        all_checks: list[CheckResult] = []
        timings_ms: dict[str, float] = {}
        cache_hits: dict[str, bool] = {}

        for name in order:
            sim = self.sims[name]
            dep_hashes = {d: node_hashes[d] for d in sim.requires}
            relevant_design = sim.design_cache_slice(design_dict)
            key_obj = {
                "sim": sim.name,
                "version": sim.version,
                "design": relevant_design,
                "cad": cad_hash,
                "deps": dep_hashes,
            }
            sim_cal: dict[str, Any] = {}
            if cal_on and sim.calibration_namespace:
                sim_cal = calib.calibration_items(calibration, sim.calibration_namespace)
                if sim_cal:
                    key_obj["calibration"] = sim_cal
            key = _sha256_obj(key_obj)
            t0 = time.perf_counter()
            if key in self._cache:
                out_model, checks, out_hash = self._cache[key]
                self._cache.move_to_end(key)
                cache_hits[name] = True
            else:
                # Test-suite runs only (PX2_TWIN_NODE_CACHE, see node_cache.py): the same node computed by another
                # process of the same suite run is read instead of recomputed. Off otherwise: `shared` stays None.
                share = node_cache.folder() is not None and node_cache.shareable(sim)
                shared = node_cache.load(key) if share else None
                if shared is not None:
                    out_model, checks, out_hash = shared
                else:
                    upstream = {d: outputs[d] for d in sim.requires}
                    try:
                        if sim_cal:
                            out_model, checks = sim.run(design, cad, upstream, calibration=sim_cal)
                        else:
                            out_model, checks = sim.run(design, cad, upstream)
                    except BaseException:
                        if share:
                            node_cache.release(key)
                        raise
                    out_hash = _sha256_obj(out_model.model_dump())
                    if share:
                        node_cache.store(key, (out_model, checks, out_hash))
                self._cache[key] = (out_model, checks, out_hash)
                if len(self._cache) > self.max_cache_entries:
                    self._cache.popitem(last=False)
                cache_hits[name] = False
            timings_ms[name] = round((time.perf_counter() - t0) * 1000.0, 2)
            outputs[name] = out_model
            node_hashes[name] = out_hash
            all_checks.extend(checks)

        # Core rows beside the sims' own checks: design targets and the lever at the rear stop (CORE-02).
        tc = target_checks(design, outputs)
        if any(c.id == "bolt_energy_floor_target" for c in tc):
            # TWIN-REVIEW-FIX: one energy-floor check. shot_energy_bolt_floor (BAL-02, the North Star's assumed 65 %)
            # is computed as before but not listed: bolt_energy_floor_target states that basis in its note beside the
            # audited best estimate it now judges on (SHOT-FLEX).
            all_checks = [c for c in all_checks if c.id != "shot_energy_bolt_floor"]
        all_checks.extend(tc)

        sims_dump = {name: outputs[name].model_dump() for name in order}
        summary = _build_summary(sims_dump, all_checks)
        if cal_on:
            res = TwinResult(
                preset_name=preset_name or design.name,
                design=design,
                cad_version=cad.version,
                sims=sims_dump,
                checks=all_checks,
                summary=summary,
                timings_ms=timings_ms,
                cache_hits=cache_hits,
            )
            ran = {n: self.sims[n] for n in order}
            outside = calib.run_outside_engine(design, cad, outputs, ran, calibration)
            res.summary["calibration"] = calib.calibration_summary(res, ran, calibration, design_in, outside)
            return res
        return TwinResult(
            preset_name=preset_name or design.name,
            design=design,
            cad_version=cad.version,
            sims=sims_dump,
            checks=all_checks,
            summary=summary,
            timings_ms=timings_ms,
            cache_hits=cache_hits,
        )

    def sweep(
        self,
        design: DesignSpec,
        param_path: str,
        values: list[Any],
        cad: CadSnapshot | None = None,
        calibration: CalibrationData | None = None,
    ) -> list[dict[str, Any]]:
        if cad is None:
            cad = load_snapshot()
        if calibration is not None:
            from px2_twin.core.calibration import calibration_items

            if param_path in calibration_items(calibration, "design"):
                raise ValueError(f"{param_path} is set by the calibration; sweeping it would be overwritten")
        rows: list[dict[str, Any]] = []
        for val in values:
            d_mod = apply_overrides(design, {param_path: val})
            res = self.run(d_mod, cad=cad, calibration=calibration)
            rows.append(
                {
                    "param": param_path,
                    "value": val,
                    "summary": res.summary,
                    "fail_count": sum(1 for c in res.checks if c.status == "FAIL"),
                    "warn_count": sum(1 for c in res.checks if c.status == "WARN"),
                }
            )
        return rows

    def validation(self, cad: CadSnapshot | None = None, targets: list[str] | None = None):
        """Audit status of every sim in the run and the aggregation gate (CORE-05, data/validation.json).

        Returns px2_twin.core.validation.ValidationReport. ``cad`` is the CadSnapshot of the run (None:
        the snapshot file of each audit is checked, not a run). Reads files only; runs no sim.
        """
        from px2_twin.core.validation import evaluate

        order = self.execution_order(targets)
        return evaluate({n: list(self.sims[n].requires) for n in order}, cad=cad)


def _build_summary(sims: dict[str, dict[str, Any]], checks: list[CheckResult]) -> dict[str, Any]:
    s: dict[str, Any] = {
        "pass_count": sum(1 for c in checks if c.status == "PASS"),
        "warn_count": sum(1 for c in checks if c.status == "WARN"),
        "fail_count": sum(1 for c in checks if c.status == "FAIL"),
    }
    if "draw_force" in sims:
        df = sims["draw_force"]
        s["peak_hook_N"] = df.get("peak_hook_N")
        s["stored_energy_J"] = df.get("stored_energy_J")
        s["limb_strain_pct"] = df.get("peak_strain_pct")
        s["brace_x_B"] = df.get("brace", {}).get("x_B")
        s["stroke_mm"] = df.get("stroke_mm")
    if "carriage_statics" in sims:
        cs = sims["carriage_statics"]
        s["carriage_max_flank_MPa"] = cs.get("worst_flank_MPa")
        s["carriage_max_bend_MPa"] = cs.get("worst_bend_MPa")
        s["max_hand_force_N"] = cs.get("worst_hand_N")
        s["full_draw_lever_deg"] = cs.get("full_draw_lever_deg")
    if "slider_beam" in sims:
        sb = sims["slider_beam"]
        s["beam_worst_flank_MPa"] = sb.get("worst_flank_peak_MPa")
        s["beam_worst_bend_MPa"] = sb.get("worst_bend_MPa")
    if "stow_kinematics" in sims:
        sk = sims["stow_kinematics"]
        s["stowed_tilt_deg"] = sk.get("stowed_tilt_deg")
        s["stowed_top_z_B"] = sk.get("stowed_top_z_B")
        s["min_return_clr_mm"] = sk.get("min_return_clearance_mm")
        s["crank_reach_margin_mm"] = sk.get("crank_reach_margin_mm")
    if "latch_contact" in sims:
        lc = sims["latch_contact"]
        s["latch_captured"] = lc.get("captured")
        s["latch_released"] = lc.get("released")
        s["latch_max_interf_mm"] = lc.get("max_interf_mm")
        s["latch_min_push_deg"] = lc.get("min_push_deg")
        s["latch_N_ns_N"] = lc.get("latched_N_ns_N")
        s["latch_N_st_N"] = lc.get("latched_N_st_N")
        s["latch_hertz_MPa"] = lc.get("nut_sear_hertz_MPa")
        s["latch_trigger_pull_N"] = lc.get("peak_trigger_pull_N")
        s["latch_sear_break_deg"] = lc.get("sear_break_deg")
    return s
