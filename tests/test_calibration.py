"""CORE-03: calibration chain. One measurement updates everything; no calibration changes nothing."""

from __future__ import annotations

import json
import math
from typing import ClassVar

import pytest
from pydantic import BaseModel, ValidationError

from px2_twin.core import calibration as calib
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CalibrationData, CheckResult

PRESET = "frozen_2026_11_29"
E_KEY, SLOT_KEY, LATCH_KEY = "limbs_strings.E_GPa", "plates_sliders.mu", "latch.mu"


def _cal(**items) -> CalibrationData:
    return CalibrationData(items={k.replace("__", "."): v for k, v in items.items()})


def _meas(v, src="CORE-03 test value, not a measurement"):
    return {"value": v, "provenance": "measured", "source": src}


def _strip(res) -> dict:
    d = res.model_dump(mode="json")
    d.pop("timings_ms")
    d.pop("cache_hits")
    return d


@pytest.fixture(scope="module")
def chain():
    """One engine: the base run, then E, slot friction and latch friction calibrations (short form)."""
    eng = TwinEngine()
    cad = load_snapshot()
    design = load_preset(PRESET)
    base = eng.run(design, cad=cad)
    runs = {}
    for fld, val in (("measured_E_GPa", 33.0), ("measured_slot_mu", 0.12), ("measured_latch_mu", 0.10)):
        cal = CalibrationData(**{fld: val}, sources={fld: "CORE-03 test value, not a measurement"})
        runs[fld] = (cal, eng.run(design, cad=cad, calibration=cal))
    return eng, cad, design, base, runs


# ---------------------------------------------------------------- no calibration = unchanged

def test_no_calibration_is_bit_identical():
    cad = load_snapshot()
    design = load_preset(PRESET)
    targets = ["carriage_statics", "stow_kinematics", "slider_beam"]
    plain = TwinEngine().run(design, cad=cad, targets=targets)
    for cal in (None, CalibrationData(), CalibrationData(notes="nothing measured yet")):
        other = TwinEngine().run(design, cad=cad, targets=targets, calibration=cal)
        assert _strip(other) == _strip(plain)
        assert "calibration" not in other.summary
        assert all(hit is False for hit in other.cache_hits.values())


# ---------------------------------------------------------------- E

def test_measured_E_reruns_draw_force_and_everything_downstream(chain):
    eng, _, design, base, runs = chain
    cal, res = runs["measured_E_GPa"]
    assert res.cache_hits == {n: False for n in eng.execution_order()}
    assert res.design.limbs_strings.E_GPa == 33.0
    assert res.design.limbs_strings.E_provenance == "measured"
    assert design.limbs_strings.E_provenance == "assumed"  # the caller's design is not mutated
    assert res.summary["peak_hook_N"] < base.summary["peak_hook_N"] * 0.97  # ~ E ratio 33/35
    assert res.summary["carriage_max_flank_MPa"] != base.summary["carriage_max_flank_MPa"]
    assert res.summary["latch_trigger_pull_N"] != base.summary["latch_trigger_pull_N"]
    blk = res.summary["calibration"]
    assert blk["items"][E_KEY]["replaces"] == {"value": 35.0, "provenance": "assumed"}
    assert blk["sims_reached"] == eng.execution_order()


def test_measured_E_flips_provenance_on_affected_checks(chain):
    """Acceptance 1 as read by SUP 2026-12-01 07:15: the flip is in the INPUT provenance of the checks
    that read E (summary['calibration']['check_inputs']); the values rerun; no computed result is
    labelled 'measured'. The validation_level of draw_force's own checks is STR's (STR-06) and is not
    pinned here, so this holds in either merge order."""
    eng, _, design, base, runs = chain
    cal, res = runs["measured_E_GPa"]
    before = calib.check_inputs(base, eng.sims, None)
    after = res.summary["calibration"]["check_inputs"]
    assert set(after) == set(before) == {c.id for c in res.checks}
    # exactly the checks that read E: every sim row (E reaches all 5 sims) and the core rows computed
    # from a sim; the lever rear-stop row is linkage geometry only and reads no calibration item
    reads_e = {cid for cid in after if E_KEY in after[cid]}
    assert reads_e == {c.id for c in res.checks} - {"lever_rear_stop_angle"}
    assert {"hand_force_target", "limb_strain_target", "draw_brace_tension"} <= reads_e
    assert after["lever_rear_stop_angle"] == before["lever_rear_stop_angle"] == {}
    for cid in reads_e:
        assert (before[cid][E_KEY], after[cid][E_KEY]) == ("assumed", "measured"), cid
        assert after[cid].get(SLOT_KEY, "assumed") == "assumed"
        assert after[cid].get(LATCH_KEY, "assumed") == "assumed"
    # the values rerun: peak hook 517.0 -> 487.5 N at E 35 -> 33 (frozen preset, simulated)
    assert round(base.summary["peak_hook_N"], 1) == 517.0
    assert round(res.summary["peak_hook_N"], 1) == 487.5
    v0 = {c.id: c.value for c in base.checks}
    assert {c.id for c in res.checks if c.value != v0[c.id]} <= reads_e
    # a measured input never makes a computed result 'measured' (NORTH_STAR section 8)
    assert not [c.id for c in res.checks if c.validation_level == "measured"]


def test_core_rows_take_the_inputs_of_the_sims_they_read(chain):
    eng, _, design, base, runs = chain
    _, res = runs["measured_slot_mu"]
    ci = res.summary["calibration"]["check_inputs"]
    assert ci["hand_force_target"] == ci["carriage_hand_force"]
    assert ci["hand_force_target"][SLOT_KEY] == "measured"
    assert ci["limb_strain_target"] == ci["draw_strain"] and SLOT_KEY not in ci["limb_strain_target"]
    bad = CheckResult(id="row_of_nowhere", sim="core_nowhere", name="x", value=0.0, status="PASS",
                      validation_level="simulated")
    with pytest.raises(ValueError, match="row_of_nowhere"):
        calib.check_sources(bad, eng.sims)


# ---------------------------------------------------------------- friction

def _downstream(eng, *roots) -> set[str]:
    """The roots and every sim with a requires-path to one of them: one pass in topological order
    (independent of calibration.descendants)."""
    out: set[str] = set()
    for n in eng.execution_order():
        if n in roots or set(eng.sims[n].requires) & out:
            out.add(n)
    return out


@pytest.mark.parametrize(
    "fld,key,reader,changes",
    [
        ("measured_slot_mu", SLOT_KEY, "carriage_statics", {"carriage_statics", "slider_beam"}),
        ("measured_latch_mu", LATCH_KEY, "latch_contact", {"latch_contact"}),
    ],
)
def test_measured_friction_reruns_exactly_its_sims_and_flips_their_inputs(chain, fld, key, reader, changes):
    """The reader and every sim downstream of it rerun; nothing else does, and nothing else moves. A sim
    downstream may rerun to the same output (shot_energy, BAL-02, reads latch_contact's latched x, which
    latch mu does not move): rerun is not change."""
    eng, _, design, base, runs = chain
    cal, res = runs[fld]
    order = eng.execution_order()
    reached = _downstream(eng, reader)
    assert {n for n, hit in res.cache_hits.items() if not hit} == reached
    moved = {n for n in order if res.sims[n] != base.sims[n]}
    assert changes <= moved <= reached  # outside the reach every output is bit-identical
    assert res.summary["calibration"]["sims_reached"] == [n for n in order if n in reached]
    before = calib.check_inputs(base, eng.sims, None)
    after = res.summary["calibration"]["check_inputs"]
    for c in res.checks:
        if calib.check_sources(c, eng.sims) & reached:
            assert (before[c.id][key], after[c.id][key]) == ("assumed", "measured"), c.id
            assert after[c.id][E_KEY] == "assumed"
        else:
            assert key not in after[c.id] and after[c.id] == before[c.id], c.id
    changed = {c.id for c, c0 in zip(res.checks, base.checks) if c.value != c0.value}
    assert changed and all(calib.check_sources(c, eng.sims) & reached for c in res.checks if c.id in changed)


def test_reach_map_matches_the_dag():
    """An item reaches its reader and every sim downstream of it, whatever sims a later lane adds
    (BAL-02 put shot_energy downstream of latch_contact on main, 2026-12-01); never a sim upstream of
    the reader or beside it."""
    eng = TwinEngine()
    reach = calib.item_reach(eng.sims)
    assert reach[E_KEY] == _downstream(eng, "draw_force") == set(eng.sims)
    assert reach[SLOT_KEY] == _downstream(eng, "carriage_statics")
    assert reach[LATCH_KEY] == _downstream(eng, "latch_contact")
    assert {"carriage_statics", "slider_beam"} <= reach[SLOT_KEY]
    assert "latch_contact" in reach[LATCH_KEY]
    assert not reach[SLOT_KEY] & {"draw_force", "stow_kinematics", "latch_contact"}
    assert not reach[LATCH_KEY] & {"draw_force", "carriage_statics", "stow_kinematics", "slider_beam"}
    if "shot_energy" in eng.sims:  # BAL-02: requires draw_force and latch_contact
        assert "shot_energy" in reach[LATCH_KEY] and "shot_energy" not in reach[SLOT_KEY]


# ---------------------------------------------------------------- refusals

def test_value_without_provenance_or_source_is_refused():
    with pytest.raises(ValidationError):
        _cal(limbs_strings__E_GPa={"value": 33.0, "source": "x"})
    with pytest.raises(ValidationError):
        _cal(shot_energy__cam_mass={"value": 22.0, "provenance": "measured"})
    with pytest.raises(ValidationError):
        _cal(shot_energy__cam_mass={"value": 22.0, "provenance": "measured", "source": ""})
    with pytest.raises(ValidationError):
        _cal(shot_energy__cam_mass={"value": 22.0, "provenance": "weighed", "source": "x"})
    with pytest.raises(ValueError, match="needs its source"):
        calib.resolved_items(CalibrationData(measured_E_GPa=33.0))
    with pytest.raises(ValueError, match="needs its source"):
        TwinEngine().run(load_preset(PRESET), calibration=CalibrationData(measured_latch_mu=0.1))


@pytest.mark.parametrize(
    "items,match",
    [
        ({"limbs_strings.limb_width_mm": _meas(20.0)}, "DesignSpec section"),
        ({"no_such_sim.x": _meas(1.0)}, "no simulation package"),
        ({"E_GPa": _meas(33.0)}, "unknown calibration item"),
        ({E_KEY: _meas(float("nan"))}, "finite"),
        ({E_KEY: _meas(-1.0)}, "outside"),
        ({SLOT_KEY: _meas(1.2)}, "outside"),
        ({E_KEY: {**_meas(33.0), "unit": "MPa"}}, "unit"),
        ({LATCH_KEY: _meas([0.1, 0.2])}, "one number"),
        ({"shot_energy.cam_mass": _meas(True)}, "finite"),
    ],
)
def test_bad_items_are_refused(items, match):
    with pytest.raises(ValueError, match=match):
        calib.resolved_items(CalibrationData(items=items))


def test_conflicting_short_and_long_form_refused():
    cal = CalibrationData(measured_E_GPa=33.0, sources={"measured_E_GPa": "a"}, items={E_KEY: _meas(34.0)})
    with pytest.raises(ValueError, match="twice"):
        calib.resolved_items(cal)


def test_item_nothing_reads_is_refused_not_ignored():
    cal = CalibrationData(items={"draw_force.some_input": _meas(1.0)})
    with pytest.raises(ValueError, match="nothing reads"):
        TwinEngine().run(load_preset(PRESET), calibration=cal, targets=["draw_force"])


def test_sweep_of_a_calibrated_field_is_refused():
    cal = CalibrationData(items={E_KEY: _meas(33.0)})
    with pytest.raises(ValueError, match="set by the calibration"):
        TwinEngine().sweep(load_preset(PRESET), E_KEY, [30.0, 40.0], calibration=cal)


def test_assumed_item_stays_assumed():
    cal = CalibrationData(items={E_KEY: {"value": 30.0, "provenance": "assumed", "source": "what-if"}})
    d = calib.apply_calibration(load_preset(PRESET), cal)
    assert d.limbs_strings.E_GPa == 30.0 and d.limbs_strings.E_provenance == "assumed"


def test_load_calibration_file(tmp_path):
    p = tmp_path / "hang_test.json"
    p.write_text(json.dumps({"items": {E_KEY: _meas(33.1)}, "notes": "x"}), encoding="utf-8")
    cal = calib.load_calibration(p)
    assert calib.calibration_items(cal, "design") == {E_KEY: _meas(33.1)}
    p.write_text(json.dumps({"measured_E_GPa": 33.1, "typo_field": 1}), encoding="utf-8")
    with pytest.raises(ValidationError):
        calib.load_calibration(p)
    with pytest.raises(FileNotFoundError):
        calib.load_calibration(tmp_path / "missing.json")


# ---------------------------------------------------------------- the one entry point, for any sim

def test_entry_point_shape_is_the_mass_loader_override_shape():
    cal = CalibrationData(items={
        "shot_energy.cam_mass": {**_meas(22.0), "unit": "g"},
        "shot_energy.bolt_mass": _meas(25.9),
        E_KEY: _meas(33.0),
    })
    se = calib.calibration_items(cal, "shot_energy")
    assert se == {"cam_mass": {**_meas(22.0), "unit": "g"}, "bolt_mass": _meas(25.9)}
    assert calib.calibration_items(cal, "design") == {E_KEY: _meas(33.0)}
    assert calib.calibration_items(cal, "latch_contact") == {}
    assert calib.calibration_items(None, "shot_energy") == {}


class _ProbeOut(BaseModel):
    seen: dict


class _ProbeSim(SimModule):
    name = "calib_probe"
    label = "probe"
    plane = "0D"
    requires: ClassVar[list[str]] = []
    design_sections = ("limits",)
    calibration_namespace = "shot_energy"  # borrows an existing package name; read inside the engine here
    OutputModel = _ProbeOut

    def run(self, design, cad, upstream, calibration=None):
        seen = calibration or {}
        return _ProbeOut(seen=seen), [CheckResult(id="probe", sim=self.name, name="probe", value=len(seen),
                                                  status="PASS")]


def test_engine_hands_namespace_items_to_the_sim_that_declares_it():
    eng = TwinEngine()
    eng.sims = {"calib_probe": _ProbeSim()}
    cad = load_snapshot()
    d = load_preset(PRESET)
    r0 = eng.run(d, cad=cad)
    assert r0.sims["calib_probe"]["seen"] == {}
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)})
    r1 = eng.run(d, cad=cad, calibration=cal)
    assert r1.cache_hits["calib_probe"] is False  # new items -> new cache key -> rerun
    assert r1.sims["calib_probe"]["seen"] == {"cam_mass": _meas(22.0)}
    assert r1.summary["calibration"]["items"]["shot_energy.cam_mass"]["reaches"] == ["calib_probe"]
    # the check of the sim that consumed the item lists it, with the label the file states
    assert r1.summary["calibration"]["check_inputs"]["probe"] == {"shot_energy.cam_mass": "measured"}
    assert r1.summary["calibration"]["outside_engine"] == {}  # consumed inside: the outside runner did not run
    r2 = eng.run(d, cad=cad, calibration=cal)
    assert r2.cache_hits["calib_probe"] is True


# ---------------------------------------------------------------- rework 5: package sims inside the engine

class _PkgProbe(_ProbeSim):
    """A sim defined in package shot_energy that declares no namespace: it would read the package's data
    without the items (BAL-02's shot_energy sim on main, 2026-12-01)."""
    name = "pkg_probe"
    calibration_namespace = None

    def run(self, design, cad, upstream):
        return _ProbeOut(seen={}), [CheckResult(id="pkg_probe", sim=self.name, name="p", value=0.0, status="PASS")]


_PkgProbe.__module__ = "px2_twin.sims.shot_energy.test_probe"


class _PkgProbeTaking(_ProbeSim):
    name = "pkg_probe_taking"
    requires: ClassVar[list[str]] = ["calib_probe"]


_PkgProbeTaking.__module__ = "px2_twin.sims.shot_energy.test_probe"


def test_a_sim_that_would_ignore_its_package_items_refuses_the_run():
    eng = TwinEngine()
    eng.sims = {"pkg_probe": _PkgProbe()}
    assert calib.sim_package(eng.sims["pkg_probe"]) == "shot_energy"
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)})
    with pytest.raises(ValueError, match=r"\['pkg_probe'\].*calibration_namespace 'shot_energy'.*\(refused, not ignored\)"):
        eng.run(load_preset(PRESET), calibration=cal)
    assert not eng._cache  # refused before any simulation ran
    # an item of another kind does not involve the package's sims
    eng.run(load_preset(PRESET), calibration=CalibrationData(items={LATCH_KEY: _meas(0.1)}))
    # a typo is still the loader's refusal, reported first
    with pytest.raises(ValueError, match="unknown item"):
        eng.run(load_preset(PRESET), calibration=CalibrationData(items={"shot_energy.cam_masss": _meas(22.0)}))


def test_package_items_are_validated_before_the_run_when_an_engine_sim_consumes_them():
    """The loader's refusal comes before anything runs even when the consumer is inside the engine (the
    runner outside the engine stands down then, and with it the validation it used to carry)."""
    eng = TwinEngine()
    eng.sims = {"calib_probe": _ProbeSim()}
    assert calib.outside_engine_items(eng.sims, CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)})) == {}
    with pytest.raises(ValueError, match="unknown item"):
        eng.run(load_preset(PRESET), calibration=CalibrationData(items={"shot_energy.cam_masss": _meas(22.0)}))
    assert not eng._cache


def test_two_sims_declaring_one_namespace_reach_the_union():
    """BAL-03's shot_dynamics declares 'shot_energy' and requires shot_energy: the reach is the union of
    both sims and their descendants, whatever the order the sims are listed in."""
    a, b = _ProbeSim(), _PkgProbeTaking()
    for sims in ({"calib_probe": a, "pkg_probe_taking": b}, {"pkg_probe_taking": b, "calib_probe": a}):
        assert calib.item_reach(sims)["shot_energy.*"] == {"calib_probe", "pkg_probe_taking"}
    eng = TwinEngine()
    eng.sims = {"calib_probe": a, "pkg_probe_taking": b}
    res = eng.run(load_preset(PRESET), calibration=CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)}))
    assert res.sims["pkg_probe_taking"]["seen"] == {"cam_mass": _meas(22.0)}
    assert res.summary["calibration"]["items"]["shot_energy.cam_mass"]["reaches"] == ["calib_probe", "pkg_probe_taking"]


def test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises(chain):
    """BAL-02's shot_energy is an engine sim (main 2026-12-01) and reads the moving masses. A weighed cam
    takes effect in it, or the full run is refused before anything runs; it is never applied to the mass
    model outside the engine while the energy balance keeps the assumed cam. Holds before and after BAL's
    sim declares calibration_namespace 'shot_energy' (request from CORE-03 rework 5)."""
    eng, cad, design, base, _ = chain
    assert "shot_energy" in eng.sims
    se = eng.sims["shot_energy"]
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)})
    if se.calibration_namespace != "shot_energy":
        fresh = TwinEngine()
        with pytest.raises(ValueError, match=r"\['shot_energy'\].*\(refused, not ignored\)"):
            fresh.run(design, cad=cad, calibration=cal)
        assert not fresh._cache
        # without the energy balance in the run, the item goes to BAL-01's models outside the engine
        res = eng.run(design, cad=cad, calibration=cal, targets=["latch_contact"])
        assert res.summary["calibration"]["outside_engine"]["shot_energy"]["items"]["cam_mass"]["value"] == 22.0
    else:
        res = eng.run(design, cad=cad, calibration=cal)
        assert res.cache_hits["shot_energy"] is False
        assert res.sims["shot_energy"] != base.sims["shot_energy"]
        assert "shot_energy" in res.summary["calibration"]["items"]["shot_energy.cam_mass"]["reaches"]
        assert "shot_energy" not in res.summary["calibration"]["outside_engine"]
        ci = res.summary["calibration"]["check_inputs"]
        assert all(ci[c.id]["shot_energy.cam_mass"] == "measured" for c in res.checks if c.sim == "shot_energy")
        assert not [c.id for c in res.checks if c.validation_level == "measured"]


# ---------------------------------------------------------------- moving masses (BAL-01 loader)

@pytest.fixture(scope="module")
def draw():
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    cad = load_snapshot()
    d = load_preset(PRESET)
    out, _ = DRAW.run(d, cad, {})
    return d, cad, out


def test_weighed_cam_reruns_mass_model_and_flips_to_measured(draw):
    d, cad, out = draw
    base = calib.launch_models(d, cad, out, None)
    assert base is not None
    assert all(q["provenance"] != "measured" for q in base["items"].values())
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0), "shot_energy.tip_assembly_total": _meas(66.0)})
    got = calib.launch_models(d, cad, out, cal)
    assert got["items"]["cam_mass"] == {"value": 22.0, "unit": "g", "provenance": "measured",
                                        "source": "CORE-03 test value, not a measurement"}
    assert got["items"]["tip_assembly_total"]["provenance"] == "measured"
    # tip_rest = total - cam: both inputs measured -> measured
    assert got["items"]["tip_rest_mass"]["provenance"] == "measured"
    assert math.isclose(got["items"]["tip_rest_mass"]["value"], 44.0, rel_tol=1e-9)
    # cam inertia = mass x k^2 with k still assumed -> stays assumed
    assert got["items"]["cam_I_axle"]["provenance"] == "assumed"
    assert got["bow_virtual_mass_full_draw_g"] != base["bow_virtual_mass_full_draw_g"]


def test_measured_derived_item_takes_effect(draw):
    d, cad, out = draw
    base = calib.launch_models(d, cad, out, None)
    cal = CalibrationData(items={"shot_energy.cam_I_axle": _meas(9000.0)})
    got = calib.launch_models(d, cad, out, cal)
    assert got["items"]["cam_I_axle"]["value"] == 9000.0
    assert got["items"]["cam_I_axle"]["provenance"] == "measured"
    assert got["bow_virtual_mass_full_draw_g"] > base["bow_virtual_mass_full_draw_g"]  # 7710 -> 9000 g mm^2


def test_bad_mass_items_raise(draw):
    d, cad, out = draw
    with pytest.raises(ValueError, match="unknown item"):
        calib.launch_models(d, cad, out, CalibrationData(items={"shot_energy.cam_masss": _meas(22.0)}))
    with pytest.raises(ValueError):
        calib.launch_models(d, cad, out, CalibrationData(items={"shot_energy.cam_mass": {**_meas(22.0), "unit": "kg"}}))


# ---------------------------------------------------------------- CLI

def test_cli_calibrate_refuses_item_without_provenance(capsys):
    from px2_twin.cli import main

    assert main(["calibrate", "--item", "latch.mu=0.1", "--source", "x"]) == 2
    assert main(["calibrate", "--item", "latch.mu=0.1", "--provenance", "measured"]) == 2
    assert main(["calibrate"]) == 2


# ---------------------------------------------------------------- audit CORE-03.1

def _friction_notes(res, cad, eng) -> set[str]:
    from px2_twin.core.cycle_adapters import CycleModel

    tl = CycleModel.from_result(res, cad=cad, engine=eng).timeline(n=41, include_shapes=False)
    notes = [f.note for s in tl.samples for f in s.forces if f.id.endswith("_friction")]
    assert len(notes) >= 20
    return {n.split(" on the ")[0] for n in notes}


def test_cycle_timeline_labels_slot_friction_with_the_label_in_force(chain):
    """Finding 1: a measured slot mu is not shown as an assumed input in the cycle timeline."""
    eng, cad, design, base, runs = chain
    assert _friction_notes(base, cad, eng) == {"Coulomb friction mu 0.2 (assumed input)"}
    _, res = runs["measured_slot_mu"]
    assert _friction_notes(res, cad, eng) == {"Coulomb friction mu 0.12 (measured input)"}
    # measured E or latch mu says nothing about the slot: it stays assumed
    _, res_e = runs["measured_latch_mu"]
    assert _friction_notes(res_e, cad, eng) == {"Coulomb friction mu 0.2 (assumed input)"}


def test_cycle_timeline_keeps_assumed_for_a_what_if_slot_friction(chain):
    eng, cad, design, _, _ = chain
    cal = CalibrationData(items={SLOT_KEY: {"value": 0.12, "provenance": "assumed", "source": "what-if"}})
    res = eng.run(design, cad=cad, calibration=cal)  # same design content as the measured run: all from cache
    assert _friction_notes(res, cad, eng) == {"Coulomb friction mu 0.12 (assumed input)"}


@pytest.mark.parametrize(
    "item,match",
    [
        ({"shot_energy.cam_masss": _meas(22.0)}, "unknown item"),
        ({"shot_energy.cam_mass": {**_meas(22.0), "unit": "kg"}}, "unit"),
        ({"shot_energy.cam_mass": _meas(-5.0)}, "> 0"),
        ({"shot_energy.cam_com_local": _meas(3.0)}, "list"),
    ],
)
def test_engine_refuses_a_mass_item_the_loader_refuses(item, match):
    """Finding 2: every door that takes a calibration refuses it, before anything runs."""
    eng = TwinEngine()
    cal = CalibrationData(items=item)
    with pytest.raises(ValueError, match=match):
        eng.run(load_preset(PRESET), calibration=cal)
    assert not eng._cache  # refused before any simulation ran
    with pytest.raises(ValueError, match=match):
        eng.sweep(load_preset(PRESET), "plates_sliders.mu", [0.1], calibration=cal)


def test_api_and_cli_refuse_a_mass_item_the_loader_refuses(tmp_path, capsys):
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.cli import main

    bad = {"items": {"shot_energy.cam_masss": _meas(22.0)}}
    client = TestClient(app)
    for route in ("/api/run", "/api/cycle"):
        r = client.post(route, json={"preset": PRESET, "calibration": bad})
        assert r.status_code == 400 and "unknown item" in r.json()["detail"], route
    p = tmp_path / "typo.json"
    p.write_text(json.dumps(bad), encoding="utf-8")
    for argv in (["run", "--calibration", str(p)], ["cycle", "--calibration", str(p)],
                 ["calibrate", "--file", str(p)]):
        assert main(argv) == 2, argv
        assert "unknown item 'cam_masss'" in capsys.readouterr().err


def test_engine_run_applies_mass_items_and_reports_what_they_changed(chain):
    """Finding 2: in a plain run a weighed cam and a measured cam inertia take effect."""
    eng, cad, design, base, _ = chain
    ref = calib.launch_models(design, cad, base.sims["draw_force"], None)
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0), "shot_energy.cam_I_axle": _meas(9000.0)})
    res = eng.run(design, cad=cad, calibration=cal, targets=["draw_force"])
    assert res.cache_hits == {"draw_force": True}  # no design item: no engine sim reruns
    assert res.sims["draw_force"] == base.sims["draw_force"]
    blk = res.summary["calibration"]
    se = blk["outside_engine"]["shot_energy"]
    assert set(se["overrides"]) == {"cam_mass", "cam_I_axle"}
    assert se["items"]["cam_mass"]["value"] == 22.0 and se["items"]["cam_mass"]["provenance"] == "measured"
    assert se["items"]["cam_I_axle"]["value"] == 9000.0 and se["items"]["cam_I_axle"]["provenance"] == "measured"
    assert se["bow_virtual_mass_full_draw_g"] > ref["bow_virtual_mass_full_draw_g"]
    direct = calib.launch_models(design, cad, base.sims["draw_force"], cal)
    assert se["bow_virtual_mass_full_draw_g"] == direct["bow_virtual_mass_full_draw_g"]
    row = blk["items"]["shot_energy.cam_mass"]
    assert row["replaces"] == {"value": ref["items"]["cam_mass"]["value"], "provenance": "assumed"}
    assert "applied in this run" in row["consumer"]
    json.dumps(res.model_dump(mode="json"))  # the block serialises


def test_summary_never_lists_an_item_nothing_consumed(chain):
    eng, cad, design, base, _ = chain
    cal = CalibrationData(items={"shot_energy.cam_mass": _meas(22.0)})
    # the sims that do not take shot_energy items (BAL-03's shot_dynamics declares the namespace; with it in
    # the set the item is consumed inside the engine), so the test holds before and after BAL-03 merges
    sims = {n: s for n, s in eng.sims.items() if s.calibration_namespace != "shot_energy"}
    with pytest.raises(ValueError, match="consumed by nothing"):
        calib.calibration_summary(base, sims, cal, design, outside={})
    with pytest.raises(ValueError, match="need draw_force"):
        calib.run_outside_engine(design, cad, {}, sims, cal)


def test_same_item_twice_must_agree_on_provenance_and_source():
    """Finding 3: a file that contradicts itself about what was measured is refused."""
    short = dict(measured_E_GPa=33.0, sources={"measured_E_GPa": "hang test"})
    with pytest.raises(ValueError, match="twice.*provenance 'measured' against 'assumed'"):
        calib.resolved_items(CalibrationData(**short, items={
            E_KEY: {"value": 33.0, "provenance": "assumed", "source": "hang test"}}))
    with pytest.raises(ValueError, match="twice.*source"):
        calib.resolved_items(CalibrationData(**short, items={E_KEY: _meas(33.0, "another test")}))
    ok = calib.resolved_items(CalibrationData(**short, items={E_KEY: _meas(33.0, "hang test")}))
    assert ok[E_KEY].provenance == "measured" and ok[E_KEY].source == "hang test"
