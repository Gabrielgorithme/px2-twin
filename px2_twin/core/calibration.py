"""Calibration chain (CORE-03): one measurement updates everything.

The third state layer, ``CalibrationData``, holds values that replace an assumption:
a measured limb modulus, a measured friction coefficient, a weighed cam. Each value
carries its own provenance and source (``CalibrationItem``); nothing here gives a value
a label it did not state.

Two kinds of item, one entry point:

* **Design items** (``DESIGN_ITEMS``): a field of the DesignSpec that a simulation reads
  from the design, e.g. ``limbs_strings.E_GPa``. ``apply_calibration`` writes the value
  (and, where the design has one, its provenance field) into a copy of the design before
  the engine runs, so the engine's content-hash cache reruns exactly the simulations whose
  inputs changed and everything downstream of them. Simulations need no code for these.
* **Simulation items** (``<sim>.<item>``, e.g. ``shot_energy.cam_mass``): an input a
  simulation package keeps in its own data file. The simulation reads them with
  ``calibration_items(calibration, "<sim>")``, which returns
  ``{item: {"value", "provenance", "source"[, "unit"]}}``, the shape
  ``px2_twin.sims.shot_energy.masses.load_mass_model(..., overrides=...)`` takes. The
  consumer checks item names and units; core checks that the value is finite and that
  provenance and source are stated. An engine sim takes them by declaring
  ``calibration_namespace = "<sim>"``. An engine sim defined in package ``<sim>`` that does not
  declare it reads the package's data without the items, so a run that holds such items and
  that sim is refused before anything runs (``refuse_ignoring_sims``): the item takes effect
  in every model of the run that reads it, or the run raises.

Provenance of checks. ``validation_level`` is each simulation's own label and is not
rewritten here; a simulation that ties a label to a design provenance field (draw_force:
``E_provenance``) flips by itself. Separately, ``check_inputs`` gives every check the
provenance in force of each calibration item upstream of it (the item's simulation and
everything downstream in the DAG): ``assumed`` until a calibration says otherwise. That is
what flips when one measurement is entered, on exactly the affected checks.

With no calibration (``None`` or an empty ``CalibrationData``) nothing in this module is
called by the engine, and results are bit-identical to an engine without it.
"""

from __future__ import annotations

import math
import numbers
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import numpy as np

from px2_twin.core.paths import PACKAGE_DIR, TEST_DATA_DIR
from px2_twin.core.schema import CalibrationData, CalibrationItem, DesignSpec, Provenance

PROVENANCE_ORDER = {"assumed": 0, "simulated": 1, "measured": 2}


@dataclass(frozen=True)
class DesignItem:
    path: str                       # dotted DesignSpec path
    unit: str
    read_by: tuple[str, ...]        # engine sims that read the field directly
    legacy_field: str | None = None  # short-form CalibrationData field
    provenance_path: str | None = None  # DesignSpec field carrying the value's provenance
    check: Callable[[float], bool] = field(default=lambda v: True)
    check_text: str = ""
    note: str = ""


DESIGN_ITEMS: dict[str, DesignItem] = {
    "limbs_strings.E_GPa": DesignItem(
        path="limbs_strings.E_GPa",
        unit="GPa",
        read_by=("draw_force",),
        legacy_field="measured_E_GPa",
        provenance_path="limbs_strings.E_provenance",
        check=lambda v: 0.0 < v < 1000.0,
        check_text="0 < E < 1000 GPa",
        note="Flexural modulus of the limb strip (hang test, fix list #33).",
    ),
    "plates_sliders.mu": DesignItem(
        path="plates_sliders.mu",
        unit="-",
        read_by=("carriage_statics",),
        legacy_field="measured_slot_mu",
        check=lambda v: 0.0 <= v < 1.0,
        check_text="0 <= mu < 1",
        note="Slider-in-slot friction (carriage statics, slider beam; also the cycle contract's carriage forces).",
    ),
    "latch.mu": DesignItem(
        path="latch.mu",
        unit="-",
        read_by=("latch_contact",),
        legacy_field="measured_latch_mu",
        check=lambda v: 0.0 <= v < 1.0,
        check_text="0 <= mu < 1",
        note="Nut-sear-trigger contact friction.",
    ),
}
LEGACY_FIELDS = {d.legacy_field: k for k, d in DESIGN_ITEMS.items() if d.legacy_field}
SIMS_DIR = PACKAGE_DIR / "sims"
# Simulation packages whose items are read outside the engine's DAG. Each has a validator and a
# runner (``_PACKAGE_VALIDATORS``, ``_OUTSIDE_RUNNERS`` below). The validator runs in every calibrated
# run that holds items for the package; the runner only when no sim of the run declares the namespace.
OUTSIDE_ENGINE_CONSUMERS = ("shot_energy",)


# ------------------------------------------------------------------ loading and validation

def _finite(v: Any) -> bool:
    if isinstance(v, bool):
        return False
    if isinstance(v, numbers.Real):
        return math.isfinite(float(v))
    if isinstance(v, (list, tuple)):
        return len(v) > 0 and all(_finite(x) for x in v)
    return False


def resolved_items(cal: CalibrationData | None) -> dict[str, CalibrationItem]:
    """Every item of ``cal``, the short ``measured_*`` fields included, validated.

    Raises ValueError on: a short-form field without its source in ``sources``; the same
    item given twice (short field and ``items``) with a different value, provenance or source;
    an unknown design item; a ``<sim>.`` prefix that is not a simulation package; a blank
    source; a non-finite or out-of-range value.
    """
    if cal is None:
        return {}
    out: dict[str, CalibrationItem] = {}
    for fld, key in LEGACY_FIELDS.items():
        val = getattr(cal, fld)
        if val is None:
            continue
        src = (cal.sources.get(fld) or "").strip()
        if not src:
            raise ValueError(
                f"{fld}={val}: a measured value needs its source (sources.{fld}: who measured it, how, when)"
            )
        out[key] = CalibrationItem(value=val, provenance="measured", source=src, unit=DESIGN_ITEMS[key].unit)
    for fld in cal.sources:
        if fld not in LEGACY_FIELDS:
            raise ValueError(f"sources.{fld}: sources is only for the short fields {sorted(LEGACY_FIELDS)}")
    for key, it in cal.items.items():
        if key in out:
            short, fld = out[key], DESIGN_ITEMS[key].legacy_field
            pairs = (("value", short.value, it.value), ("provenance", short.provenance, it.provenance),
                     ("source", short.source.strip(), it.source.strip()))
            diff = [f"{a} {x!r} against {y!r}" for a, x, y in pairs if x != y]
            if diff:
                raise ValueError(
                    f"{key} given twice ({fld} and items[{key!r}]) and the two disagree: {'; '.join(diff)}. "
                    f"The short field {fld} always means 'measured'. Keep one of the two"
                )
        out[key] = it
    for key, it in out.items():
        _validate(key, it)
    return out


def _validate(key: str, it: CalibrationItem) -> None:
    if not it.source.strip():
        raise ValueError(f"{key}: source is blank")
    if not _finite(it.value):
        raise ValueError(f"{key}: value {it.value!r} is not a finite number (or list of numbers)")
    if key in DESIGN_ITEMS:
        d = DESIGN_ITEMS[key]
        if isinstance(it.value, (list, tuple)):
            raise ValueError(f"{key}: expects one number")
        if it.unit is not None and it.unit != d.unit:
            raise ValueError(f"{key}: unit {it.unit!r} given, the item is in {d.unit!r} (no conversion here)")
        if not d.check(float(it.value)):
            raise ValueError(f"{key}={it.value}: outside {d.check_text}")
        return
    ns, _, name = key.partition(".")
    if not name:
        raise ValueError(
            f"unknown calibration item {key!r}: use a design item {sorted(DESIGN_ITEMS)} or '<sim>.<item>'"
        )
    if ns in DesignSpec.model_fields:
        raise ValueError(f"{key}: {ns!r} is a DesignSpec section; only {sorted(DESIGN_ITEMS)} are calibration items")
    if not (SIMS_DIR / ns / "__init__.py").exists():
        raise ValueError(f"{key}: no simulation package px2_twin/sims/{ns}/")


def is_empty(cal: CalibrationData | None) -> bool:
    return cal is None or not resolved_items(cal)


def load_calibration(name_or_path: str | Path) -> CalibrationData:
    """A calibration JSON file: a path, or a name under data/test_data/ (``.json`` optional)."""
    p = Path(name_or_path)
    if not p.exists():
        q = TEST_DATA_DIR / (p.name if p.suffix == ".json" else f"{p.name}.json")
        if not q.exists():
            raise FileNotFoundError(f"Calibration file not found: {name_or_path} (nor {q})")
        p = q
    cal = CalibrationData.model_validate_json(p.read_text(encoding="utf-8"))
    resolved_items(cal)  # validate now, not at first use
    return cal


# ------------------------------------------------------------------ the entry point

def calibration_items(cal: CalibrationData | None, consumer: str) -> dict[str, dict[str, Any]]:
    """THE entry point for a simulation: its calibration items, ready to apply.

    consumer: a simulation package name (``"shot_energy"``) -> its ``<sim>.<item>`` items, key
    without the prefix; ``"design"`` -> the design items, key = DesignSpec path.
    Each value is ``{"value", "provenance", "source"}`` plus ``"unit"`` when the file states
    one. Empty dict when there is nothing for that consumer.
    """
    out: dict[str, dict[str, Any]] = {}
    for key, it in resolved_items(cal).items():
        if consumer == "design":
            if key not in DESIGN_ITEMS:
                continue
            name = key
        else:
            ns, _, name = key.partition(".")
            if ns != consumer or key in DESIGN_ITEMS:
                continue
        d: dict[str, Any] = {"value": it.value, "provenance": it.provenance, "source": it.source}
        if it.unit is not None:
            d["unit"] = it.unit
        out[name] = d
    return out


def _get(data: dict[str, Any], path: str) -> Any:
    cur: Any = data
    for p in path.split("."):
        cur = cur[p]
    return cur


def apply_calibration(design: DesignSpec, cal: CalibrationData | None) -> DesignSpec:
    """Copy of ``design`` with every design item of ``cal`` written in (provenance too)."""
    items = calibration_items(cal, "design")
    if not items:
        return design
    data = design.model_dump()
    for key, it in items.items():
        d = DESIGN_ITEMS[key]
        sec, fld = d.path.split(".")
        data[sec][fld] = float(it["value"])
        if d.provenance_path:
            psec, pfld = d.provenance_path.split(".")
            data[psec][pfld] = it["provenance"]
    return DesignSpec.model_validate(data)


# ------------------------------------------------------------------ what each item reaches

def outside_engine_items(sims: dict[str, Any], cal: CalibrationData | None) -> dict[str, dict[str, dict[str, Any]]]:
    """package -> its items, for the packages of OUTSIDE_ENGINE_CONSUMERS that have items in
    ``cal`` and that no engine sim of ``sims`` reads (an engine sim declaring the namespace wins)."""
    inside = {getattr(s, "calibration_namespace", None) for s in sims.values()}
    out: dict[str, dict[str, dict[str, Any]]] = {}
    for ns in OUTSIDE_ENGINE_CONSUMERS:
        got = {} if ns in inside else calibration_items(cal, ns)
        if got:
            out[ns] = got
    return out


def validate_package_items(design: DesignSpec, cad: Any, cal: CalibrationData | None) -> None:
    """Refuse, before anything runs, an item its package's loader would refuse (unknown name, wrong
    unit, sign or shape, a derived pair that disagrees), whether an engine sim or a model outside the
    engine consumes it. Raises ValueError."""
    for ns, validator in _PACKAGE_VALIDATORS.items():
        if calibration_items(cal, ns):
            validator(design, cad, cal)


def sim_package(sim: Any) -> str | None:
    """The ``px2_twin/sims/<package>`` a sim's class is defined in, or None."""
    parts = type(sim).__module__.split(".")
    return parts[2] if len(parts) > 2 and parts[:2] == ["px2_twin", "sims"] else None


def ignoring_sims(sims: dict[str, Any], cal: CalibrationData | None) -> dict[str, list[str]]:
    """package -> sims of ``sims`` defined in that package that do not declare its
    ``calibration_namespace``, for every package ``cal`` holds ``<package>.<item>`` items for. Such a
    sim reads the package's data without the items: its results would keep the assumed values."""
    packages = sorted({k.partition(".")[0] for k in resolved_items(cal) if k not in DESIGN_ITEMS})
    out: dict[str, list[str]] = {}
    for ns in packages:
        bad = [n for n, s in sims.items()
               if sim_package(s) == ns and getattr(s, "calibration_namespace", None) != ns]
        if bad:
            out[ns] = bad
    return out


def refuse_ignoring_sims(sims: dict[str, Any], cal: CalibrationData | None) -> None:
    """Raise, before anything runs, if a sim of the run would ignore its own package's items."""
    bad = ignoring_sims(sims, cal)
    if bad:
        txt = "; ".join(f"{ns}.* items and engine sim(s) {names} of px2_twin/sims/{ns}/, which read that "
                        f"package's data and declare no calibration_namespace {ns!r}" for ns, names in bad.items())
        raise ValueError(
            f"calibration refused, not ignored: {txt}. Those sims would keep the assumed values while the "
            "calibration says otherwise. The sim must take the items (SimModule.calibration_namespace, "
            "docs/core/calibration.md section 'A sim that reads a package's items'); a run that leaves it "
            "out (targets) applies them to the models outside the engine"
        )


def run_outside_engine(design: DesignSpec, cad: Any, outputs: dict[str, Any], sims: dict[str, Any],
                       cal: CalibrationData | None) -> dict[str, Any]:
    """Rerun the outside-engine models whose items ``cal`` holds, on this run's sim outputs.

    Returns {package: result}; each result names the items it applied (``overrides``). Raises
    ValueError when a package cannot run (a sim it needs is not in ``outputs``): an item takes
    effect or the run raises, it is never listed and left unused.
    """
    out: dict[str, Any] = {}
    for ns, items in outside_engine_items(sims, cal).items():
        out[ns] = _OUTSIDE_RUNNERS[ns](design, cad, outputs, cal)
        missing = sorted(set(items) - set(out[ns]["overrides"]))
        if missing:  # a runner that drops an item must not let it be reported as applied
            raise ValueError(f"{ns}: calibration items not consumed: {missing}")
    return out


def unread_items(sims: dict[str, Any], cal: CalibrationData | None) -> list[str]:
    """``<sim>.<item>`` keys that nothing reads: neither an engine sim declaring that
    ``calibration_namespace`` nor a package in OUTSIDE_ENGINE_CONSUMERS. The engine refuses them
    rather than ignore a measurement."""
    readers = {getattr(s, "calibration_namespace", None) for s in sims.values()} | set(OUTSIDE_ENGINE_CONSUMERS)
    return [k for k in resolved_items(cal) if k not in DESIGN_ITEMS and k.partition(".")[0] not in readers]


def descendants(sims: dict[str, Any], roots: tuple[str, ...] | list[str]) -> set[str]:
    """``roots`` that exist in ``sims`` and every sim that requires one of them, transitively."""
    out = {r for r in roots if r in sims}
    changed = True
    while changed:
        changed = False
        for name, s in sims.items():
            if name not in out and any(r in out for r in s.requires):
                out.add(name)
                changed = True
    return out


def item_reach(sims: dict[str, Any]) -> dict[str, set[str]]:
    """Calibration-relevant item -> engine sims whose results depend on it.

    Design items: ``read_by`` plus descendants. Items ``<ns>.*``: every sim that declares
    ``calibration_namespace`` ns and its descendants (several sims may declare one namespace:
    BAL's launch models share ``shot_energy``). A namespace no engine sim declares reaches no
    engine sim; its outside-engine runner (``launch_models``) handles it.
    """
    reach = {k: descendants(sims, d.read_by) for k, d in DESIGN_ITEMS.items()}
    for name, s in sims.items():
        ns = getattr(s, "calibration_namespace", None)
        if ns:
            reach.setdefault(f"{ns}.*", set()).update(descendants(sims, (name,)))
    return reach


def input_provenance(design: DesignSpec, cal: CalibrationData | None) -> dict[str, dict[str, Any]]:
    """Provenance in force of each design item for this run.

    Calibrated: the item's own label and source. Not calibrated: the design's provenance
    field if it has one (E_provenance), otherwise ``assumed`` (preset values come from the
    handoff or estimates; the DesignSpec carries no label for them).
    """
    items = calibration_items(cal, "design")
    data = design.model_dump()
    out: dict[str, dict[str, Any]] = {}
    for key, d in DESIGN_ITEMS.items():
        if key in items:
            out[key] = {"value": items[key]["value"], "provenance": items[key]["provenance"],
                        "source": items[key]["source"], "calibrated": True}
        else:
            prov = _get(data, d.provenance_path) if d.provenance_path else "assumed"
            out[key] = {"value": _get(data, d.path), "provenance": prov,
                        "source": f"preset {design.name}", "calibrated": False}
    return out


def check_inputs(result: Any, sims: dict[str, Any], cal: CalibrationData | None,
                 design: DesignSpec | None = None) -> dict[str, dict[str, Provenance]]:
    """check id -> {item: provenance in force} for the calibration items upstream of the check.

    Every design item upstream of the check, and every calibrated ``<sim>.<item>`` item that an
    engine sim upstream of the check consumes (an uncalibrated package item keeps the package's own
    label, which core does not know, so it is not listed). ``design``: the design as given (before
    calibration); default ``result.design``.
    """
    reach = item_reach(sims)
    prov = input_provenance(design if design is not None else result.design, cal)
    pkg = {k: it.provenance for k, it in resolved_items(cal).items() if k not in DESIGN_ITEMS}
    out: dict[str, dict[str, Provenance]] = {}
    for c in result.checks:
        src = check_sources(c, sims)
        row = {k: prov[k]["provenance"] for k in DESIGN_ITEMS if reach[k] & src}
        for k, p in pkg.items():
            if reach.get(f"{k.partition('.')[0]}.*", set()) & src:
                row[k] = p
        out[c.id] = row
    return out


def check_sources(check: Any, sims: dict[str, Any]) -> set[str]:
    """Engine sims a check's value is computed from: its own sim, or for a core row added after the
    sims (``core.targets``) the sims that row declares in ``targets.READS``. A row of unknown origin
    raises: its input provenance would otherwise be silently empty."""
    if check.sim in sims:
        return {check.sim}
    from px2_twin.core import targets
    if check.sim == targets.SIM_NAME and check.id in targets.READS:
        return set(targets.READS[check.id])
    raise ValueError(f"check {check.id!r} of {check.sim!r}: no engine sim and no declared inputs "
                     "(core.targets.READS); its input provenance cannot be stated")


def weakest(labels: list[Provenance] | tuple[Provenance, ...]) -> Provenance | None:
    return min(labels, key=lambda p: PROVENANCE_ORDER[p]) if labels else None


def calibration_summary(result: Any, sims: dict[str, Any], cal: CalibrationData,
                        design_in: DesignSpec, outside: dict[str, Any] | None = None) -> dict[str, Any]:
    """The ``summary["calibration"]`` block the engine adds to a calibrated run.

    ``outside``: what ``run_outside_engine`` returned for this run. A ``<sim>.<item>`` item is
    listed only if an engine sim of the run or one of these results consumed it; otherwise this
    raises (the engine refuses such items before running; this is the last guard).
    """
    outside = outside or {}
    items = resolved_items(cal)
    reach = item_reach(sims)
    data_in = design_in.model_dump()
    applied: dict[str, Any] = {}
    rerun: set[str] = set()
    for key, it in items.items():
        row: dict[str, Any] = {"value": it.value, "provenance": it.provenance, "source": it.source}
        if key in DESIGN_ITEMS:
            d = DESIGN_ITEMS[key]
            row["replaces"] = {"value": _get(data_in, d.path),
                               "provenance": _get(data_in, d.provenance_path) if d.provenance_path else "assumed"}
            row["reaches"] = sorted(reach[key], key=list(sims).index)
            rerun |= reach[key]
        else:
            ns, _, name = key.partition(".")
            hit = reach.get(f"{ns}.*")
            row["reaches"] = sorted(hit, key=list(sims).index) if hit else []
            if hit:
                row["consumer"] = f"engine sim with calibration_namespace {ns!r}"
            elif name in outside.get(ns, {}).get("overrides", {}):
                row["consumer"] = (f"px2_twin/sims/{ns}/ outside the engine DAG: applied in this run, results in "
                                   f"summary['calibration']['outside_engine'][{ns!r}]")
                was = outside[ns].get("replaces", {}).get(name)
                if was is not None:
                    row["replaces"] = was
            else:
                raise ValueError(f"calibration item {key} was consumed by nothing in this run (refused, not ignored)")
            rerun |= hit or set()
        applied[key] = row
    ci = check_inputs(result, sims, cal, design_in)
    return {
        "items": applied,
        "sims_reached": [s for s in sims if s in rerun],
        "check_inputs": ci,
        "outside_engine": outside,
        "notes": cal.notes,
        "latch_physical_tested": cal.latch_physical_tested,
    }


# ------------------------------------------------------------------ launch models outside the engine

def launch_models(design: DesignSpec, cad: Any, draw_out: Any, cal: CalibrationData | None) -> dict[str, Any] | None:
    """Rerun the launch models that exist outside the engine with the calibration's items.

    BAL-01's moving-mass model (``load_mass_model``) and the virtual mass at the nock
    (``virtual_mass``) on the given draw_force output; the engine sims of the package (BAL-02's
    ``shot_energy`` energy balance) are not these. Returns None when the shot_energy
    package is absent. Raises whatever the loader raises for a bad item (unknown name, wrong
    unit, missing provenance or source, two members of a derived pair that disagree).
    """
    try:
        from px2_twin.sims.shot_energy import masses
    except ModuleNotFoundError:
        return None
    ov = calibration_items(cal, "shot_energy")
    mm = masses.load_mass_model(design, cad, overrides=ov or None)
    stroke = float(draw_out["stroke_mm"] if isinstance(draw_out, dict) else draw_out.stroke_mm)
    vm = masses.virtual_mass(draw_out, mm, design.limbs_strings.secondary_post_B,
                             cad.limb.free_length_mm, cad.hook_pin_y_B)
    return {
        "overrides": ov,
        "items": {k: {"value": q.value, "unit": q.unit, "provenance": q.provenance, "source": q.source}
                  for k, q in mm.items.items()},
        "bow_virtual_mass_full_draw_g": float(np.interp(stroke, vm.draw_mm, vm.bow_total_g)),
        "full_draw_mm": stroke,
        "bolt_g": float(vm.bolt_g),
        "cad_export": mm.cad_export,
    }


def _validate_shot_energy(design: DesignSpec, cad: Any, cal: CalibrationData | None) -> None:
    from px2_twin.sims.shot_energy import masses

    masses.load_mass_model(design, cad, overrides=calibration_items(cal, "shot_energy") or None)


def _run_shot_energy(design: DesignSpec, cad: Any, outputs: dict[str, Any], cal: CalibrationData | None) -> dict[str, Any]:
    from px2_twin.sims.shot_energy import masses

    if "draw_force" not in outputs:
        raise ValueError("shot_energy.* calibration items need draw_force in the run (the launch models read "
                         "its output): run the full DAG or drop the items")
    got = launch_models(design, cad, outputs["draw_force"], cal)
    base = masses.load_mass_model(design, cad).items
    got["replaces"] = {k: ({"value": base[k].value, "provenance": base[k].provenance} if k in base else None)
                       for k in got["overrides"]}
    return got


_PACKAGE_VALIDATORS: dict[str, Callable[..., None]] = {"shot_energy": _validate_shot_energy}
_OUTSIDE_RUNNERS: dict[str, Callable[..., dict[str, Any]]] = {"shot_energy": _run_shot_energy}


# ------------------------------------------------------------------ before / after

def compare_runs(before: Any, after: Any, sims: dict[str, Any], cal: CalibrationData,
                 design_in: DesignSpec) -> dict[str, Any]:
    """What one calibration changed: sims rerun, and per check value, status, label and
    input provenance before -> after. ``before`` is the uncalibrated run of ``design_in``,
    ``after`` the calibrated run in the same engine (so its cache hits name the reruns)."""
    in_before = check_inputs(before, sims, None, design_in)
    in_after = after.summary["calibration"]["check_inputs"]
    b = {c.id: c for c in before.checks}
    rows = []
    for c in after.checks:
        o = b.get(c.id)
        row: dict[str, Any] = {
            "id": c.id,
            "sim": c.sim,
            "value": [o.value if o else None, c.value],
            "status": [o.status if o else None, c.status],
            "validation_level": [o.validation_level if o else None, c.validation_level],
            "inputs": [in_before.get(c.id, {}), in_after.get(c.id, {})],
        }
        row["changed"] = any(row[k][0] != row[k][1] for k in ("value", "status", "validation_level", "inputs"))
        rows.append(row)
    return {
        "rerun": [n for n, hit in after.cache_hits.items() if not hit],
        "reused": [n for n, hit in after.cache_hits.items() if hit],
        "checks": rows,
    }
