"""TWIN-1: run a named build (data/twin/builds/<name>.json) through every registered sim in one call.

A build is what a preset cannot hold: the cam (STR-14's cam D enters only as ``cam_polylines``), the string path
(length kink), the nock and nut kinks, the latched string x, the final trigger's latch spec, the bolts and EA.
``run_build`` runs the SAME sim modules as ``TwinEngine`` in its DAG order (``execution_order``), passing each sim its
inputs from the definition, then the engine's ``target_checks`` and summary, and returns a ``TwinResult``. It
computes nothing itself (TWIN-PLAN 3.2 rule 1): every number comes from a sim in ``px2_twin/sims``. TwinEngine is
not edited.

What each sim gets beyond ``run(design, cad, upstream)``:
- draw_force: ``_solve(..., probe_string_xs=[latched x], length_kink_y, cam_polylines)``, the call STR-03's
  ``cam_variants.solve`` makes (its probe is the latched nut force);
- shot_dynamics: ``run(..., nock_kink_y, length_kink_y, ea_n, nut_kink, cam_polylines)``, BAL-04's inputs, with the
  definition's latched x handed to it as latch_contact's first trigger_pull frame (the sim reads the shot start
  there; the latch sim's own latched x is reported beside it as a seam);
- every other sim: ``run(design, cad, upstream)`` with draw_force's cam-D output upstream (none re-solves
  draw_force on its own; checked for TWIN-1).
STR-SEAT: a definition with a ``string_seat`` entry puts draw_force on px2_twin.core.string_seat's two seats: `points`
and the latched probe on the frozen nut, hook_points and overtravel_points on the carriage sliders (the served cord of
STR-SIZE, not the CAD's Ø3 cylinder). Everything downstream (carriage_statics, slider_beam, latch_contact, the cycle)
reads those lists. ``string_seat.shot_nut`` "seat" puts shot_dynamics' nut-held energy on the nut seat too; "nut_kink_y"
keeps the definition's nut_kink_y (BAL-04's 3.5236). The summary keys STR-03 named (stored_energy_J,
peak_full_nut_kink_N, latched, hooks, rear_stop_N) stay STR-03's reproduction, solved on STR-03's own holders (length
kink, hook_kink_y, Ø3 cord radius) in a second draw_force call; the seat's numbers are in ``summary['build']['seat']``.
Besides the DAG, the hook-held cocking (STR-03's hand force, string on the hook plates) is solved with
``string_opt.cam_variants.hand_on_hooks`` and reported in ``summary['build']['hooks']``.

Disk cache: ``<CACHE_DIR>/<name>_<key[:24]>.json`` (CACHE_DIR: the run's shared cache, else scratch/twin_cache), key =
sha256 of the definition, the latch spec, the preset, the snapshot, the sim versions and the code of core/twin/sims/
effort. Optional stage caches for the hand-over table and the draw_force solves: px2_twin/twin/stage_cache.py.

    python -m px2_twin.twin.build p2_sized           # warms the cache, prints a summary (default: p2_sized)
    python -m px2_twin.twin.build p2_pick --no-cache
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

from px2_twin.core import bolt_estimate
from px2_twin.core import node_cache
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, _build_summary, load_preset
from px2_twin.core.paths import PRESETS_DIR
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec, TwinResult
from px2_twin.core.targets import one_floor_check, target_checks
from px2_twin.sims.draw_force.stretch import stored_J

REPO = Path(__file__).resolve().parents[2]
BUILDS_DIR = REPO / "data" / "twin" / "builds"
# PX2_TWIN_CACHE_DIR names the build cache folder. Without it (audit P-D, 12-21) every checkout uses the run's ONE
# shared cache, <PX2work>/run2_state/twin_build_cache, when that folder exists above the checkout (main: 1 level,
# wt2/<name>: 2), as server.py and headless_dump.server_env already did for the app servers: 411 of 677 warm-ups
# (12-05 to 12-21) recomputed a key another cache already held. Safe: cache_key hashes every .py of
# core/twin/sims/effort and the build's inputs, so a hit is for the same code; writes go through a temp file and a
# rename and a claim file makes one process compute a key while the others wait. PX2_TWIN_ISOLATED_CACHE=1 keeps the
# checkout's own scratch/twin_cache (a test of the caching itself, or a study that must not share).
CACHE_ENV = "PX2_TWIN_CACHE_DIR"
from px2_twin.twin.defaults import DEFAULT_BUILD  # noqa: E402  TWIN-FIX3: p2_sized
SHARED_CACHE_UP = 3  # how far above the checkout run2_state is looked for (as headless_dump.SHARED_CACHE_UP)


def shared_build_cache(repo: Path = REPO) -> Path | None:
    """The run's shared build cache folder above the checkout ``repo``, if there is one."""
    for parent in list(Path(repo).resolve().parents)[:SHARED_CACHE_UP]:
        d = parent / "run2_state" / "twin_build_cache"
        if d.is_dir():
            return d
    return None


def _default_cache_dir() -> Path:
    if os.environ.get(CACHE_ENV):
        return Path(os.environ[CACHE_ENV])
    if os.environ.get("PX2_TWIN_ISOLATED_CACHE") != "1":
        d = shared_build_cache(REPO)
        if d is not None:
            return d
    return REPO / "scratch" / "twin_cache"


CACHE_DIR = _default_cache_dir()
# Stage caches (px2_twin/twin/stage_cache.py): the hand-over table and the draw_force solves cached on their own keys,
# so a sim edit outside their import closure does not recompute them. ON since tools/twin_stage_compare.py showed a
# staged p2_sized build bit-identical to a monolithic one, cold and from the cache (12-21, main 87954c1d: every field,
# 0 differences, 0 inexact floats; cold 369 s monolithic, 75 s with the stages cached). Off: set the next line to False
# (or PX2_TWIN_STAGED_CACHE=0). Re-run the comparison after a change to stage_cache.py or the stage call sites.
STAGED_CACHE_DEFAULT = True
STAGED_CACHE = os.environ.get("PX2_TWIN_STAGED_CACHE", "1" if STAGED_CACHE_DEFAULT else "0") == "1"
BUILD_VERSION = "1.8.0"  # STRETCH-ON 1.8.0: string_stretch (strings that stretch in the draw, the hand-over and the shot). LIMB-TWIN 1.7.1: shot masses in draw_force's limb frame (limb_frame_cad). 1.7.0 LIMB-TWIN: limb_root (draw_force on the crown + TPU root and the CAD tip grip); 1.6.0 STR-HAND: latch_contact frames carry the hand-over model (string_handover); 1.5.0 STR-MODEL: string_model (sized cords: cam centreline offsets, nock seat, carriage seat, string mass); 1.4.0 STR-SEAT: string_seat (sims on the sliders / nut seats), summary['build']['seat']; 1.3.0 TWIN-CHK: core target row bolt_energy_floor_target, Run 2 strain limits (cache refresh); TWIN-1; 1.1.0 TWIN-1B: rear pin, nut-sear contact limit, lever profile, latch steps; 1.2.0 TWIN-1C: cam mass record
DATA_SUFFIXES = ("_latch_spec", "_lever_profile", "_sear_stop")  # data files next to the definitions, not builds (TWIN-SEAR-1219: p2_sized_sear_stop.json is the sear inputs file)


def _sha(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


def list_builds() -> list[str]:
    return sorted(p.stem for p in BUILDS_DIR.glob("*.json") if not p.stem.endswith(DATA_SUFFIXES))


def load_definition(name: str) -> dict[str, Any]:
    p = BUILDS_DIR / f"{name}.json"
    if not p.exists():
        raise FileNotFoundError(f"Build definition not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _v(defn: dict[str, Any], key: str) -> Any:
    return defn[key]["value"]


def _spec_path(defn: dict[str, Any]) -> Path | None:
    f = (defn.get("latch") or {}).get("profile_spec_file")
    if not f:
        return None
    p = Path(f)
    return p if p.is_absolute() else REPO / p


def build_design(defn: dict[str, Any]) -> DesignSpec:
    """The preset with the definition's latch (the final trigger) written into a copy. Bow side untouched."""
    d = load_preset(_v(defn, "preset")).model_copy(deep=True)
    lt = defn.get("latch") or {}
    if lt:
        base = load_preset(lt["base"]) if lt.get("base") else None
        for k in lt.get("copy_fields", []):
            setattr(d.latch, k, getattr(base.latch, k))
        for k in lt.get("copy_solver_fields", []):
            setattr(d.solver, k, getattr(base.solver, k))
        for k, v in ((lt.get("solver_steps") or {}).get("value") or {}).items():
            setattr(d.solver, k, float(v))  # TWIN-1B: the latch solver steps the build runs at
        sp = _spec_path(defn)
        if sp is not None:
            d.latch.profile_spec_file = str(sp)
        if lt.get("nut_pivot_B") is not None:
            d.latch.nut_pivot_B = tuple(float(v) for v in lt["nut_pivot_B"])
        for k in ("mu_st", "nut_material_E_MPa", "nut_material_name", "sear_material_name", "nut_yield_MPa"):
            if k in lt:
                setattr(d.latch, k, lt[k])
        ss = lt.get("sear_spring")
        if ss is not None:  # TWIN-SEAR-1219: the stock 1.4 mm sear spring's closing torque at the latch (was the base preset's)
            d.latch.sear_spring_torque_Nmm = float(ss["value"])
    ac = (defn.get("stow") or {}).get("arc_centre_x_B")
    if ac is not None:  # TWIN-COCK: the stow curve where the plates have it cut, not at the brace-derived rule
        d.stow.arc_centre_x_B = float(_v(defn["stow"], "arc_centre_x_B"))
    cp = defn.get("cable_post_B")
    if cp is not None:  # TWIN-FIX4 item 3: the cable post (CableKnob centre) read from the current CAD, not the preset's
        d.limbs_strings.secondary_post_B = tuple(float(v) for v in _v(defn, "cable_post_B"))
    sm = string_model(defn)
    if sm is not None and "carriage" in sm["parts"]:  # STR-MODEL: the sized primary sits (1.5 - 1.336) cos 10.18 deg further forward in the notch
        d.carriage.hx = float(d.carriage.hx) + sm["carriage_hx_shift_mm"]
    out = DesignSpec.model_validate(d.model_dump())
    if sm is not None and "cam" in sm["parts"] and "lengths" in sm["parts"]:
        lc = string_lengths(defn, out)
        out.limbs_strings.delta_Lp_mm = float(out.limbs_strings.delta_Lp_mm) + lc["delta_Lp_correction_mm"]
        out.limbs_strings.delta_Ls_mm = float(out.limbs_strings.delta_Ls_mm) + lc["delta_Ls_correction_mm"]
    cl = (defn.get("cable_post_B") or {}).get("cable_length_change_mm")
    if cl is not None:  # TWIN-FIX4 item 3 (c): the cable re-sized for the CAD knob post (draw_force measures Ls from the snapshot post)
        out.limbs_strings.delta_Ls_mm = float(out.limbs_strings.delta_Ls_mm) + float(cl["value"])
    lr = defn.get("limb_root")
    if lr is not None:  # LIMB-TWIN: every draw_force call of the build (hand-over, shot, hooks too) on this limb root
        out.limbs_strings.root_model = lr["value"]
    st = defn.get("string_stretch")
    if st is not None:  # STRETCH-ON: every draw_force call of the build (hand-over, shot, hooks too) on strings that stretch
        out.limbs_strings.string_ea_draw_N = float(st["value"]) * 1e3
    return out


def string_lengths(defn: dict[str, Any], design: DesignSpec) -> dict[str, float]:
    """STR-MODEL: the sized strings at STR-SIZE's build lengths (matched at the reference build's brace), as delta
    corrections; px2_twin.core.string_model.length_corrections. ``design`` is the definition's design before them."""
    from px2_twin.core.string_model import cam_d_polylines, length_corrections
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    step = design.solver.cam_polyline_step_mm
    return length_corrections(design, load_snapshot(_v(defn, "cad_snapshot")), cam_polylines_d(step),
                              cam_d_polylines(step), float(_v(defn, "length_kink_y")))


def string_model(defn: dict[str, Any]) -> dict[str, Any] | None:
    """STR-MODEL: px2_twin.core.string_model's inputs when the definition has a ``string_model`` entry, else None."""
    sm = defn.get("string_model")
    if not sm:
        return None
    from px2_twin.core.string_model import model

    parts = tuple(sm.get("parts", STRING_MODEL_PARTS))
    bad = set(parts) - set(STRING_MODEL_PARTS)
    if bad:
        raise ValueError(f"string_model.parts {sorted(bad)}: one of {STRING_MODEL_PARTS}")
    return {**model(), "parts": list(parts)}


STRING_MODEL_PARTS = ("cam", "lengths", "nock", "carriage", "mass")  # default all; fewer only for the one-at-a-time study


def nock_kink(defn: dict[str, Any]) -> tuple[float, float | None]:
    """(nock kink y, kink arc radius or None = the snapshot's): STR-MODEL's sized cord round the nock's R1.25 rear
    round when the definition has a string_model, else the definition's nock_kink_y on the snapshot radius."""
    sm = string_model(defn)
    if sm is not None and "nock" in sm["parts"]:
        return float(sm["nock_kink"][0]), float(sm["nock_kink"][1])
    return float(_v(defn, "nock_kink_y")), None


def string_seats(defn: dict[str, Any]) -> dict[str, Any] | None:
    """STR-SEAT: the two seats of px2_twin.core.string_seat when the definition asks for them, else None."""
    ss = defn.get("string_seat")
    if not ss:
        return None
    from px2_twin.core.string_seat import seat

    shot_nut = ss.get("shot_nut", "seat")
    if shot_nut not in ("seat", "nut_kink_y"):
        raise ValueError(f"string_seat.shot_nut {shot_nut!r}: 'seat' or 'nut_kink_y'")
    # CAR-W: a redesigned carriage's seat width drops in here (sliders_edge_y_B, sliders_edge_r_mm; None = the CAD's)
    sl = seat("sliders", ss.get("sliders_edge_y_B"), ss.get("sliders_edge_r_mm"))
    return {"nut": seat("nut"), "sliders": sl, "shot_nut": shot_nut}


def _repo_path(f: str) -> Path:
    p = Path(f)
    return p if p.is_absolute() else REPO / p


def lever_profile(defn: dict[str, Any]) -> dict[str, Any] | None:
    """The stowed lever as drawn (stow_kinematics' lever_top_profile), from the file the definition names."""
    f = (defn.get("lever") or {}).get("top_profile_file")
    if not f:
        return None
    d = json.loads(_repo_path(f).read_text(encoding="utf-8"))
    return {"points_B": d["points_B"], "source": f"{f} ({d.get('source', '')})"}


def nut_sear_contact_limit(defn: dict[str, Any]) -> dict[str, Any] | None:
    """latch_contact's nut-sear contact limit: the option the definition selects, with its basis."""
    c = (defn.get("latch") or {}).get("nut_sear_contact_limit")
    if not c:
        return None
    opt = c["options"][c["selected"]]
    return {"value": float(opt["value"]), "basis": f"{c['selected']}: {opt['source']}"}


def rear_pin(defn: dict[str, Any]) -> dict[str, float] | None:
    """slider_beam's rear-pin geometry (plates_sliders overrides for the rear-pin model only)."""
    rp = defn.get("rear_pin")
    return None if not rp else {k: float(v) for k, v in rp["value"].items()}


def cam_mass_overrides(defn: dict[str, Any], design: DesignSpec, cad: CadSnapshot) -> dict[str, dict] | None:
    """TWIN-1C: the moving-mass overrides (``load_mass_model(overrides=...)`` items) that put the cam the definition
    names (``cam_mass_properties``: a CAD mass record, part frame) in place of the CAD-01 export's cam.

    ``cam_mass``, ``cam_I_axle`` (about the part z axis = the axle bore) and ``cam_com_local`` (part frame xy = the
    model's cam frame, origin on the axle) come from the record; ``tip_assembly_total`` is the export's total with
    the export's cam replaced by this one, so ``tip_rest_mass`` (the rest of A. Cam) stays the export's. None when
    the definition names no record (the frozen cam of the CAD-01 export, as STR-03 / BAL-04 used it).
    E37-SWITCH: a definition with ``tip_assembly_mass`` (the whole A. Cam per side, e.g. BOW-CAD's CAD read with the
    HK0608) sets ``tip_assembly_total`` to it; the cam keeps the record's mass, inertia and CoM."""
    sm_ov = None
    if "mass" in (string_model(defn) or {}).get("parts", ()):  # STR-MODEL: the sized cords' mass per length
        from px2_twin.core.string_model import mass_overrides

        sm_ov = mass_overrides()
    c = defn.get("cam_mass_properties")
    if not c:
        return sm_ov
    tip = defn.get("tip_assembly_mass")  # E37-SWITCH: the A. Cam total as drawn (BOW-CAD), in place of export rest + cam
    from px2_twin.sims.shot_energy.masses import load_mass_model

    rec = json.loads(_repo_path(c["file"]).read_text(encoding="utf-8"))
    part = rec["components"][c["component"]]["part_frame"]
    m = float(rec["components"][c["component"]]["mass_g"])
    base = load_mass_model(design, cad)  # the export the shot sims read (cad_export "auto"), no override
    rest = float(base.v("tip_rest_mass"))
    src = f"{c['file']} {c['component']} ({rec['components'][c['component']]['material']}): {c['source']}"
    prov = c.get("provenance", "assumed")
    out = {
        **(sm_ov or {}),
        "cam_mass": {"value": m, "provenance": prov, "source": src},
        "cam_I_axle": {"value": float(part["I_axle_gmm2"]), "provenance": prov,
                       "source": src + "; inertia about the part z axis through the origin (the axle bore)"},
        "cam_com_local": {"value": [float(part["com_mm"][0]), float(part["com_mm"][1])], "provenance": prov,
                          "source": src + "; part-frame CoM xy (cam frame, origin on the axle)"},
        "tip_assembly_total": {"value": rest + m, "provenance": prov,
                               "source": f"tip_rest_mass {rest:.6f} g of {base.cad_export} (A. Cam without its cam, "
                                         f"unchanged) + this cam {m:.6f} g"},
    }
    if tip:  # the rest of A. Cam becomes tip - cam, its CoM and radius of gyration stay the export's (assumed)
        out["tip_assembly_total"] = {"value": float(tip["value"]), "provenance": tip.get("provenance", "assumed"),
                                     "source": f"{tip['source']} (rest of A. Cam {float(tip['value']) - m:.6f} g at the "
                                               f"export's tip-rest CoM and radius of gyration, assumed)"}
    return out


def cam_polylines(defn: dict[str, Any], design: DesignSpec):
    cam = defn.get("cam") or {}
    if cam.get("value") is None:
        return None
    if cam.get("value") != "D":
        raise ValueError(f"cam {cam.get('value')!r}: only STR-14's cam D has a builder")
    if "cam" in (string_model(defn) or {}).get("parts", ()):  # STR-MODEL: the same tracks on the sized cords' centrelines
        from px2_twin.core.string_model import cam_d_polylines

        return cam_d_polylines(design.solver.cam_polyline_step_mm)
    from px2_twin.sims.string_opt.build_pick import cam_polylines_d

    return cam_polylines_d(design.solver.cam_polyline_step_mm)


_CODE_FINGERPRINT: str | None = None


def _code_fingerprint() -> str:
    """SHA-256 over all .py files in core/twin/sims/effort so persistent build caches invalidate on code edits."""
    global _CODE_FINGERPRINT
    if _CODE_FINGERPRINT is None:
        h = hashlib.sha256()
        for sub in ("core", "twin", "sims", "effort"):
            base = REPO / "px2_twin" / sub
            if not base.exists():
                continue
            for p in sorted(base.rglob("*.py")):
                if "__pycache__" in p.parts:
                    continue
                h.update(p.relative_to(REPO).as_posix().encode("utf-8"))
                h.update(b"\0")
                h.update(p.read_bytes())
                h.update(b"\0")
        _CODE_FINGERPRINT = h.hexdigest()
    return _CODE_FINGERPRINT


def cache_key(name: str, defn: dict[str, Any], engine: TwinEngine) -> str:
    sp = _spec_path(defn)
    preset = PRESETS_DIR / f"{_v(defn, 'preset')}.json"
    snap = load_snapshot(_v(defn, "cad_snapshot"))
    return _sha({
        "build": name, "build_version": BUILD_VERSION, "definition": defn,
        "code": _code_fingerprint(),
        "latch_spec": hashlib.sha256(sp.read_bytes()).hexdigest() if sp else None,
        "cam_mass_record": (hashlib.sha256(_repo_path(defn["cam_mass_properties"]["file"]).read_bytes()).hexdigest()
                            if (defn.get("cam_mass_properties") or {}).get("file") else None),
        "lever_profile": (hashlib.sha256(_repo_path(defn["lever"]["top_profile_file"]).read_bytes()).hexdigest()
                          if (defn.get("lever") or {}).get("top_profile_file") else None),
        "base_preset": (hashlib.sha256((PRESETS_DIR / f"{defn['latch']['base']}.json").read_bytes()).hexdigest()
                        if (defn.get("latch") or {}).get("base") else None),
        "preset": hashlib.sha256(preset.read_bytes()).hexdigest(),
        "cad": _sha(snap.model_dump()),
        "sims": {n: s.version for n, s in sorted(engine.sims.items())},
        "string_spec": (hashlib.sha256((REPO / "data" / "string_spec.json").read_bytes()).hexdigest()
                        if defn.get("string_model") else None),
        "latch_margin": hashlib.sha256((REPO / "docs/latch_margin/margin.json").read_bytes()).hexdigest(),  # read by margin_checks
        "bolt_best_estimate": bolt_estimate.data_sha(),  # TWIN-HONEST: read by the floor check and the shot answer
        **({"sear_stop_inputs": hashlib.sha256(_repo_path(ss["inputs_file"]).read_bytes()).hexdigest()}
           if (ss := (defn.get("latch") or {}).get("sear_spring") or {}).get("inputs_file") else {}),
    })


def _latched_shim(x: float, lc_out: Any) -> dict[str, Any]:
    """latch_contact as shot_dynamics reads it (first trigger_pull frame), with the definition's latched x and the
    latch sim's own string z when it has one."""
    z = None
    if lc_out is not None:
        lc = lc_out.model_dump() if hasattr(lc_out, "model_dump") else lc_out
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr and fr[0].get("string_B"):
            z = float(fr[0]["string_B"][1])
    return {"frames": [{"phase": "trigger_pull", "string_B": [float(x), z if z is not None else float("nan")]}]}


def _latch_x_of(lc_out: Any) -> float | None:
    if lc_out is None:
        return None
    lc = lc_out.model_dump() if hasattr(lc_out, "model_dump") else lc_out
    fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
    return float(fr[0]["string_B"][0]) if fr and fr[0].get("string_B") else None


def _staged_ok() -> bool:
    """The stage caches run only when switched on (STAGED_CACHE), when the test harness has not turned shared caches
    off for a test that patches internals (node_cache), and while draw_force's module is as imported (a study's
    track swap, string_opt.mesh_track, changes the solve without changing its inputs)."""
    if not STAGED_CACHE:
        return False
    from px2_twin.core import node_cache
    from px2_twin.sims.draw_force import sim as df_mod

    return node_cache._enabled and df_mod._module_pristine()


def _draw_force_solve(sim: Any, design: DesignSpec, cad: CadSnapshot, **kw: Any) -> tuple[Any, Any, Any]:
    """(output, checks, probes) of draw_force's ``_solve(design, cad, **kw)`` (its fourth value, the root/tip extras
    keyed by object id, is not used by the build). From the "draw_force" stage cache when it is on and ``sim`` is
    the registered sim."""
    def go() -> tuple[Any, Any, Any]:
        out, checks, probes, _ = sim._solve(design, cad, **kw)
        return out, checks, probes

    from px2_twin.sims.draw_force import sim as df_mod

    if not _staged_ok() or sim is not df_mod.SIM:
        return go()
    from px2_twin.twin import stage_cache

    return stage_cache.cached(CACHE_DIR, "draw_force", {"design": design, "cad": cad, **kw}, go)[0]


def _handover_table(design: DesignSpec, cad: CadSnapshot, polys: Any, lky: float, x_lat: float,
                    over: float) -> dict[str, Any]:
    """STR-HAND's hand-over table (px2_twin.core.string_handover) on the CAR-W teeth and the frozen nut. From the
    "handover" stage cache when it is on."""
    from px2_twin.core.string_handover import HandoverModel

    def go() -> dict[str, Any]:
        return HandoverModel(design, cad, polys, lky, carriage="teeth", latched_x_B=x_lat, nut_over_deg=over).table()

    if not _staged_ok():
        return go()
    from px2_twin.twin import stage_cache

    args = {"design": design, "cad": cad, "cam_polylines": polys, "length_kink_y": lky, "carriage": "teeth",
            "latched_x_B": x_lat, "nut_over_deg": over}
    return stage_cache.cached(CACHE_DIR, "handover", args, go)[0]


def _run_uncached(name: str, defn: dict[str, Any], engine: TwinEngine, cad: CadSnapshot) -> TwinResult:
    design = build_design(defn)
    polys = cam_polylines(defn, design)
    lky = float(_v(defn, "length_kink_y"))
    x_lat = float(_v(defn, "latched_x_B"))
    order = engine.execution_order()
    outputs: dict[str, Any] = {}
    all_checks: list[CheckResult] = []
    timings_ms: dict[str, float] = {}
    extra: dict[str, Any] = {}
    # TWIN-1B: the drawn design's inputs a preset cannot hold, each passed only when the definition names it
    extra_kw: dict[str, dict[str, Any]] = {}
    if rear_pin(defn):
        extra_kw["slider_beam"] = {"rear_pin": rear_pin(defn)}
    if nut_sear_contact_limit(defn):
        extra_kw["latch_contact"] = {"nut_sear_contact_limit": nut_sear_contact_limit(defn)}
    if lever_profile(defn):
        extra_kw["stow_kinematics"] = {"lever_top_profile": lever_profile(defn)}
    # TWIN-1C: the drawn cam's mass record, as shot_dynamics' moving-mass overrides (its calibration argument)
    cam_ov = cam_mass_overrides(defn, design, cad)
    seats = string_seats(defn)
    seat_kw: dict[str, Any] = {}
    if seats:
        seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink}
    for sim_name in order:
        sim = engine.sims[sim_name]
        upstream = {d: outputs[d] for d in sim.requires}
        t0 = time.perf_counter()
        if sim_name == "draw_force":
            out, checks, probes = _draw_force_solve(sim, design, cad, probe_string_xs=[x_lat], length_kink_y=lky,
                                                    cam_polylines=polys, **seat_kw)
            p = probes[0] if probes else None
            extra["latched_probe"] = _probe_dict(x_lat, p, out)
            if seats:  # STR-03's holders, for the summary keys STR-03 named (its reproduction)
                ref, _, rprobes = _draw_force_solve(sim, design, cad, probe_string_xs=[x_lat], length_kink_y=lky,
                                                    cam_polylines=polys)
                extra["str03_ref"] = (ref, _probe_dict(x_lat, rprobes[0] if rprobes else None, ref))
        elif sim_name == "shot_dynamics":
            up = dict(upstream)
            up["latch_contact"] = _latched_shim(x_lat, upstream.get("latch_contact"))
            nut_kw: dict[str, Any] = {"nut_kink": float(_v(defn, "nut_kink_y"))}
            if seats and seats["shot_nut"] == "seat":
                nut_kw = {"nut_kink": seats["nut"].kink_y_B, "nut_kink_r": seats["nut"].kink_r_mm}
            nky, nkr = nock_kink(defn)
            if nkr is not None:
                nut_kw["nock_kink_r"] = nkr
            out, checks = sim.run(design, cad, up, nock_kink_y=nky, length_kink_y=lky,
                                  bolts_gr=tuple(float(g) for g in _v(defn, "bolts_gr")),
                                  ea_n=float(_v(defn, "ea_kN")) * 1e3, cam_polylines=polys, calibration=cam_ov,
                                  **nut_kw)
        elif sim_name == "latch_contact" and seats and extra.get("latched_probe"):
            # STR-SEAT: the nut holds the string at the latched x on the nut seat, not at full draw (the carriage
            # holds it there); latch_contact gets that force
            kw = dict(extra_kw.get(sim_name, {}))
            out, checks = sim.run(design, cad, upstream, f_string_N=extra["latched_probe"]["hook_N"], **kw)
            # STR-HAND: the hand-over as one continuous contact phase (px2_twin.core.string_handover) on the CAR-W
            # teeth as built and the frozen nut, put on latch_contact's frames
            from px2_twin.sims.latch_contact.sim import attach_handover, nut_over_deg

            attach_handover(out, _handover_table(design, cad, polys, lky, x_lat, nut_over_deg(out)),
                            float(design.carriage.hx))
        elif sim_name in extra_kw:
            out, checks = sim.run(design, cad, upstream, **extra_kw[sim_name])
        else:
            out, checks = sim.run(design, cad, upstream)
        timings_ms[sim_name] = round((time.perf_counter() - t0) * 1000.0, 2)
        outputs[sim_name] = out
        all_checks.extend(checks)
    if "latch_contact" in outputs and design.latch.profile_spec_file:  # TWIN-TRUTH-FIX: the latch always catches at the stop; by how much
        from px2_twin.sims.latch_contact.latch_margin import margin_checks

        all_checks.extend(margin_checks(design, cad))
    tc = target_checks(design, outputs)
    all_checks = one_floor_check(all_checks, tc)  # TWIN-REVIEW-FIX: one energy-floor check
    all_checks.extend(tc)

    t0 = time.perf_counter()
    from px2_twin.sims.string_opt.cam_variants import hand_on_hooks

    hooks = hand_on_hooks(design, cad, polys, float(_v(defn, "hook_kink_y")), length_kink_y=lky)
    timings_ms["hooks (string_opt.cam_variants.hand_on_hooks)"] = round((time.perf_counter() - t0) * 1000.0, 2)

    sims_dump = {n: outputs[n].model_dump(mode="json") for n in order}
    summary = _build_summary(sims_dump, all_checks)
    df_seat = outputs["draw_force"]
    df, latched = extra["str03_ref"] if seats else (df_seat, extra.get("latched_probe"))
    lc_x = _latch_x_of(outputs.get("latch_contact"))
    summary["build"] = {
        "name": name, "build_version": BUILD_VERSION, "label": defn.get("label"),
        "definition": f"data/twin/builds/{name}.json",
        "sim_versions": {n: engine.sims[n].version for n in order},
        "inputs": {k: defn[k] for k in ("preset", "cad_snapshot", "cam", "length_kink_y", "nock_kink_y", "nut_kink_y",
                                         "latched_x_B", "hook_kink_y", "bolts_gr", "ea_kN", "rear_pin", "lever",
                                         "cam_mass_properties", "string_seat", "string_model", "limb_root", "string_stretch")
                   if k in defn},
        "latch": {k: v for k, v in (defn.get("latch") or {}).items()},
        "stored_energy_J": float(df.stored_energy_J),
        "peak_full_nut_kink_N": float(df.peak_hook_N),
        "rear_stop_N": max((float(p.hook_N) for p in df.overtravel_points), default=None),
        "latched": latched,
        "seat": _seat_summary(seats, df_seat, extra.get("latched_probe"), outputs, design) if seats else None,
        "shot_mass_overrides": cam_ov,
        "string_model": (None if string_model(defn) is None else
                         {**string_model(defn), "lengths": (string_lengths(defn, build_design({**defn, "string_model": None}))
                                                            if "lengths" in string_model(defn)["parts"] else None)}),
        "hooks": hooks,
        "latched_x_definition_B": x_lat,
        "latched_x_latch_sim_B": lc_x,
        "notes": list(defn.get("notes", [])),
        "provenance": "simulated by the sims named in sim_versions on assumed inputs (definition sources); "
                      "nothing measured or validated",
    }
    return TwinResult(preset_name=f"build:{name}", design=design, cad_version=cad.version, sims=sims_dump,
                      checks=all_checks, summary=summary, timings_ms=timings_ms,
                      cache_hits={n: False for n in order})


def _probe_dict(x: float, p: Any, out: Any) -> dict[str, Any] | None:
    return None if p is None else {
        "string_x_B": x, "hook_N": float(p.hook_N), "Tp_N": float(p.Tp_N), "Ts_N": float(p.Ts_N),
        "dU_J": stored_J(out, p) - stored_J(out, out.brace), "strain_total_pct": p.strain_total_pct}


def _seat_summary(seats: dict[str, Any], df: Any, latched: dict[str, Any] | None, outputs: dict[str, Any],
                  design: DesignSpec) -> dict:
    """STR-SEAT: the build's numbers on px2_twin.core.string_seat's seats (all simulated on assumed inputs)."""
    hp = sorted(df.hook_points, key=lambda p: p.draw_mm)
    ov = sorted(df.overtravel_points, key=lambda p: -p.string_x_B)
    rs = ov[-1] if ov else None
    cs = outputs.get("carriage_statics")
    cs = cs.model_dump() if hasattr(cs, "model_dump") else (cs or {})
    sliders = hp + ov
    return {
        "seats": {k: seats[k].as_dict() for k in ("sliders", "nut")},
        "shot_nut": seats["shot_nut"],
        "nut": {"stored_energy_J": float(df.stored_energy_J), "full_draw_N": float(df.peak_hook_N),
                "latched": latched, "kink": list(seats["nut"].kink)},
        "sliders": {
            "kink": list(seats["sliders"].kink),
            "full_draw_N": float(hp[-1].hook_N) if hp else None,
            "rear_stop_N": float(rs.hook_N) if rs else None,
            "rear_stop_string_x_B": float(rs.string_x_B) if rs else None,
            "rear_stop_Tp_N": float(rs.Tp_N) if rs else None,
            "rear_stop_Ts_N": float(rs.Ts_N) if rs else None,
            "rear_stop_strain_pct": float(rs.strain_pct) if rs else None,
            "rear_stop_strain_total_pct": float(rs.strain_total_pct) if rs else None,
            "peak_N": max((float(p.hook_N) for p in sliders), default=None),
            "peak_Tp_N": max((float(p.Tp_N) for p in sliders), default=None),
            "peak_Ts_N": max((float(p.Ts_N) for p in sliders), default=None),
            "hand_peak_N": cs.get("hand_peak_whole_travel_N"),
        },
        "provenance": ("simulated (draw_force on the seats of px2_twin.core.string_seat; "
                       f"{design.limbs_strings.limb_E_label()}; served offset assumed)"),
    }


def cache_path(name: str, key: str) -> Path:
    """The build's cache file for ``key`` (cache_key). Toy packs, ring tables and the shot family sit beside it under
    the same ``<name>_<key[:24]>`` prefix, which prune_build_cache (run2.py) keeps or drops as one group."""
    return CACHE_DIR / f"{name}_{key[:24]}.json"


def is_warm(name: str = DEFAULT_BUILD) -> bool:
    """True when the build's cache file for the current code and inputs is on disk (a pre-warm can skip it)."""
    defn = load_definition(name)
    return cache_path(name, cache_key(name, defn, TwinEngine())).exists()


def run_build(name: str = DEFAULT_BUILD, use_cache: bool = True, engine: TwinEngine | None = None) -> TwinResult:
    """TwinResult of the named build (data/twin/builds/<name>.json); disk-cached in CACHE_DIR (the run's shared cache
    when there is one). One process computes a key while the others wait for it (claim file)."""
    defn = load_definition(name)
    engine = engine or TwinEngine()
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    key = cache_key(name, defn, engine)
    path = cache_path(name, key)
    claim = path.with_name(path.name + ".claim")
    claiming = False
    if use_cache:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        claiming = not node_cache.claim_or_wait(path)  # another process may be computing this build right now
    if use_cache and path.exists():
        res = TwinResult.model_validate_json(path.read_text(encoding="utf-8"))
        res.cache_hits = {n: True for n in res.cache_hits}
        # The cache is shared by main and the worktrees, and the stored design names the latch spec by the absolute path of
        # the checkout that computed it. A rerun of the latch from this result (the toy packs) must read this checkout's
        # file, the one the key was hashed on: the other checkout may be on another shape by now (CAD-RESYNC-NEXT 12-22).
        sp = _spec_path(defn)
        if sp is not None:
            res.design.latch.profile_spec_file = str(sp)
        try:
            os.utime(path)  # last use: prune_build_cache keeps the most recently used keys
        except OSError:
            pass
        return res
    try:
        res = _run_uncached(name, defn, engine, cad)
        if use_cache:
            from px2_twin.twin.stage_cache import atomic_write

            atomic_write(path, res.model_dump_json().encode("utf-8"))  # a loser of a race keeps the winner's file
    finally:
        if claiming:
            try:
                claim.unlink()
            except OSError:
                pass
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?", default=DEFAULT_BUILD)
    ap.add_argument("--no-cache", action="store_true")
    a = ap.parse_args()
    t = time.time()
    r = run_build(a.name, use_cache=not a.no_cache)
    b, s = r.summary["build"], r.summary
    sd = r.sims.get("shot_dynamics", {})
    print(f"build {a.name}: {time.time() - t:.1f} s, cached {all(r.cache_hits.values())}")
    st = b.get("seat")
    if st:
        n, sl = st["nut"], st["sliders"]
        print(f"  seats (STR-SEAT): nut {n['kink']} stored {n['stored_energy_J']:.3f} J, full draw {n['full_draw_N']:.1f} N, "
              f"latched {(n['latched'] or {}).get('hook_N', float('nan')):.1f} N; sliders {sl['kink']} full draw "
              f"{sl['full_draw_N']:.1f} N, rear stop {sl['rear_stop_N']:.1f} N (Tp {sl['rear_stop_Tp_N']:.1f}, Ts "
              f"{sl['rear_stop_Ts_N']:.1f}), hand {sl['hand_peak_N']} N (E 35, simulated)")
        print("  STR-03 reproduction (its own holders):")
    print(f"  stored {b['stored_energy_J']:.3f} J, full draw {b['peak_full_nut_kink_N']:.1f} N, latched "
          f"{(b['latched'] or {}).get('hook_N', float('nan')):.1f} N, hooks {b['hooks'].get('F_full_N', float('nan')):.1f} N, "
          f"rear stop {b['rear_stop_N']:.1f} N, hand {b['hooks'].get('hand_peak_N', float('nan')):.1f} N (E 35, simulated)")
    if sd:
        print(f"  E_shot {sd['E_shot_J']:.3f} J; " + "; ".join(
            f"{row['bolt_gr']:g} gr {row['v_bolt_mps']:.2f} m/s" for row in sd["rows"])
              + f"; dry fire nock {sd['dry_fire']['v_bolt_mps']:.2f} m/s")
    print(f"  latch captured {s.get('latch_captured')} released {s.get('latch_released')}; latched x sim "
          f"{b['latched_x_latch_sim_B']} vs definition {b['latched_x_definition_B']}")
    print(f"  checks: {s['pass_count']} PASS, {s['warn_count']} WARN, {s['fail_count']} FAIL")
    for c in r.checks:
        if c.status != "PASS":
            print(f"    {c.status} {c.id}: {c.value} {c.unit} (limit {c.limit})")


if __name__ == "__main__":
    main()
