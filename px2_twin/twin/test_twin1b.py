"""TWIN-1B: p2_pick carries the drawn design (Ø5 rear pin, the lever as drawn, the steel nut's contact limit, the
latch at a converged step); each new input reaches its sim, and each sim's default path is unchanged.

Uses the disk-cached run_build('p2_pick') (about 1 min when cold). The reference numbers are recomputed from the
same sims and files, never typed here, except the CAD-C / TRIG-NUT source values the definition cites.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.schema import TwinResult
from px2_twin.twin import build as B

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def res() -> TwinResult:
    return B.run_build("p2_pick")


@pytest.fixture(scope="module")
def ctx():
    defn = B.load_definition("p2_pick")
    design = B.build_design(defn)
    return defn, design, load_snapshot(defn["cad_snapshot"]["value"])


def _chk(res: TwinResult) -> dict:
    return {c.id: c for c in res.checks}


def test_rear_pin_is_cadc_d5_and_matches_pin_options_a3(res, ctx):
    """The rear-pin rows run TRIG-22's A3 (Ø5) geometry, the call CAD-C's pin_check made; the front pin keeps 3.0."""
    from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput
    from px2_twin.sims.slider_beam.pin_options import evaluate

    defn, design, _ = ctx
    assert defn["rear_pin"]["value"] == {"dowel_d_mm": 5.0, "slider_bore_mm": 5.0, "slider_across_flats_mm": 6.1,
                                         "slot_width_mm": 6.2}
    assert res.design.plates_sliders.dowel_d_mm == 3.0  # front pin and the original beam rows untouched
    cs = CarriageStaticsOutput.model_validate(res.sims["carriage_statics"])
    a3 = evaluate(design, cs, "A3")
    c = _chk(res)
    for b in ("stiff", "loose"):
        assert c[f"rear_pin_bending_{b}"].value == pytest.approx(round(a3[b]["max_MPa"], 1), abs=0.051)
        assert c[f"rear_pin_bending_{b}"].status == "PASS"
    assert c["rear_pin_bending_loose"].limit == 500.0  # the limit is the preset's, unchanged


def test_slider_beam_default_path_unchanged(res, ctx):
    """Without rear_pin, slider_beam gives the preset's single dowel (Ø3) rows, as before TWIN-1B."""
    from px2_twin.sims.carriage_statics.schema import CarriageStaticsOutput
    from px2_twin.sims.slider_beam.pin_options import evaluate
    from px2_twin.sims.slider_beam.sim import SIM

    _, design, cad = ctx
    cs = CarriageStaticsOutput.model_validate(res.sims["carriage_statics"])
    _, checks = SIM.run(design, cad, {"carriage_statics": cs})
    c = {x.id: x for x in checks}
    a0 = evaluate(design, cs, "A0")
    assert c["rear_pin_bending_loose"].value == pytest.approx(round(a0["loose"]["max_MPa"], 1), abs=0.051)
    assert c["rear_pin_bending_loose"].status == "FAIL"  # the Ø3 pin still fails, as TRIG-22 found
    same = [k for k in c if not k.startswith("rear_pin_")]
    assert all(c[k].value == _chk(res)[k].value for k in same)


def test_lever_as_drawn_and_rule_box_kept(res, ctx):
    """stow_lever_floor with the drawn lever compares the slot bottom with the lever top at the same x; the rule box
    (no profile) still gives its own value, unchanged."""
    from px2_twin.sims.draw_force.schema import DrawForceOutput
    from px2_twin.sims.stow_kinematics.sim import SIM

    defn, design, cad = ctx
    prof = B.lever_profile(defn)
    lp = np.asarray(prof["points_B"])
    snap = json.loads((REPO / defn["lever"]["top_profile_file"]).read_text(encoding="utf-8"))
    assert lp[-1, 0] == pytest.approx(design.stow.cad_lever_tip_x_B, abs=1e-3)  # drift.py's lever_tip_x
    assert lp[:, 1].max() == pytest.approx(design.stow.cad_lever_top_z_B, abs=0.01)  # drift.py's lever_top_z_front
    assert snap["cad_cross_check"]["overlap_area_mm2"] == 0.0
    c = _chk(res)["stow_lever_floor"]
    st = res.sims["stow_kinematics"]["samples"]
    gaps = [(s["front_pin_z_B"] - design.plates_sliders.slot_width_mm / 2.0 - 1.5
             - np.interp(s["front_pin_x_B"], lp[:, 0], lp[:, 1])) for s in st if s["front_pin_x_B"] <= lp[-1, 0]]
    assert c.margin == pytest.approx(min(gaps), abs=0.006)
    df = DrawForceOutput.model_validate(res.sims["draw_force"])
    _, checks = SIM.run(design, cad, {"draw_force": df})
    box = {x.id: x for x in checks}["stow_lever_floor"]
    # the rule box. TWIN-1 reported it FAIL with the stow arc derived from the brace, 4.64 mm behind the cut slot; on
    # the slot as machined (TWIN-COCK, stow.arc_centre_x_B) the front pin is higher under the lever and it passes
    assert box.limit == design.stow.lever_top_z_B and box.status == "PASS"
    assert box.value - box.limit > 0.0 and box.margin > 0.0, (box.value, box.limit, box.margin)
    assert box.value == pytest.approx(res.sims["stow_kinematics"]["slot_bottom_min_z_under_lever_B"], abs=0.006)


def test_nut_sear_limit_selectable(res, ctx):
    """The steel nut's R9a 3000 MPa is selected; the 7075 option keeps 450 MPa (the sim's default)."""
    from px2_twin.sims.latch_contact.sim import NUT_SEAR_LIMIT_7075_MPA

    defn, _, _ = ctx
    c = _chk(res)["latch_nut_sear_stress"]
    assert defn["latch"]["nut_sear_contact_limit"]["selected"] == "steel_58_61HRC"
    assert c.limit == 3000.0 and c.status == "PASS"
    d7 = json.loads(json.dumps(defn))
    d7["latch"]["nut_sear_contact_limit"]["selected"] = "7075_T6"
    assert B.nut_sear_contact_limit(d7)["value"] == NUT_SEAR_LIMIT_7075_MPA == 450.0


def test_latch_converged_at_build_step(res, ctx):
    """latch_convergence runs (not switched off) and passes at the build's half step."""
    _, design, _ = ctx
    assert design.solver.latch_convergence_check is True
    assert (design.solver.latch_travel_step_mm, design.solver.latch_trigger_step_deg) == (0.025, 0.0625)
    c = _chk(res)["latch_convergence"]
    assert c.status == "PASS", c.note


def test_no_fail_on_the_drawn_build(res):
    assert [c.id for c in res.checks if c.status == "FAIL"] == []
