"""STOW-01 rework, audit STOW-01.1 finding 2: every stow check must be seen to FAIL on an input that breaks it,
and to switch at its limit. Inputs are changed in memory only (no preset, threshold or check is edited).

Each test names the mutations of sim.py it was run against (docs/stow/stow.md section 10, runner
docs/stow/mutate_sim.py). A1..A7 are the auditor's (ops/audits/STOW-01.1.md, block B).
"""

from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.stow_kinematics import independent as I
from px2_twin.sims.stow_kinematics import stops as ST
from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM

ASB = "asbuilt_2026_12_01"


@lru_cache(maxsize=None)
def _up(preset: str):
    cad = load_snapshot()
    design = load_preset(preset)
    df, _ = DRAW_SIM.run(design, cad, {})
    return cad, design, df


def _stow(design, cad, df):
    out, checks = STOW_SIM.run(design, cad, {"draw_force": df})
    return out, {c.id: c for c in checks}


@lru_cache(maxsize=None)
def _nominal(preset: str):
    cad, design, df = _up(preset)
    return _stow(design, cad, df)


def _with(model, **kw):
    return model.model_copy(update=kw)


def test_cad_baseline_fails_top_height_and_crank_margin():
    """The shipped cad_baseline preset (old carriage, front pin C(5.32, 11), arc R 11 x 75.7 deg, lever 85 / 114.75)
    breaks two stow rules; the sim must say FAIL, for the value the independent route gives.
    Mutations caught: A3 stow_top_height status always PASS; A4 stow_crank_margin status always PASS."""
    cad, design, df = _up("cad_baseline")
    out, ch = _nominal("cad_baseline")
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    rings = I.sim_plate_rings_C(design.carriage.dx, design.carriage.zF - design.carriage.zR)
    ps = I.pose(inp, 1.0)
    top, crank = I.stowed_top(inp, rings, ps), I.crank_margin(inp, ps)
    assert top > design.stow.zmax_mm + 0.5 and crank < design.limits.crank_min_reach_margin_mm - 1.0
    assert ch["stow_top_height"].status == "FAIL" and abs(ch["stow_top_height"].value - top) < 0.006
    assert ch["stow_crank_margin"].status == "FAIL" and abs(ch["stow_crank_margin"].value - crank) < 0.006
    assert ch["stow_top_height"].margin < 0 and ch["stow_crank_margin"].margin < 0


def test_return_clearance_penetration_fails():
    """A string thick enough (r 6.0 instead of 1.5) to cut into the plate where |tilt| > 2 deg: the plate penetrates
    the string, the check value is negative and the status FAIL; the independent route (true circle) agrees on the
    sign at the sim's minimum sample. On the nominal input the seat contact at the catch is a penetration too
    (-0.04), excluded by the 2 deg window, and the check passes.
    Mutations caught: A1 stow_return_clearance status always PASS; A2 penetration reported positive."""
    cad, design, df = _up(ASB)
    out0, ch0 = _nominal(ASB)
    assert out0.samples[0].plate_to_string_clr_mm < 0.0 and ch0["stow_return_clearance"].status == "PASS"

    cad6 = _with(cad, hook_pin_r_mm=6.0)
    out, ch = _stow(design, cad6, df)
    c = ch["stow_return_clearance"]
    assert c.status == "FAIL" and c.value < -0.5 and out.min_return_clearance_mm < -0.5
    n = len(out.samples) - 1
    s = out.samples[int(round(out.min_return_clearance_at * n))]
    assert abs(s.tilt_deg) > 2.0
    inp = I.inputs_from(design, df.brace.x_B, string_r=6.0)
    rings = I.sim_plate_rings_C(design.carriage.dx, design.carriage.zF - design.carriage.zR)
    indep, _, _ = I.clearance_at(inp, rings, s.progress, (inp.brace_x, inp.zs))
    assert indep < 0.0
    # every windowed sample the true circle penetrates by more than 0.05 mm is reported negative by the sim
    for s in out.samples:
        if abs(s.tilt_deg) > 2.0:
            ci, _, _ = I.clearance_at(inp, rings, s.progress, (inp.brace_x, inp.zs))
            if ci < -0.05:
                assert s.plate_to_string_clr_mm < 0.0, (s.progress, ci, s.plate_to_string_clr_mm)


def test_top_height_switches_at_zmax():
    """Plate outline raised in its own frame C by dz: the stowed top rises by cos(tilt) * dz. Raised 0.20 mm it stays
    under 23.0 (PASS), raised 0.50 mm it goes over (FAIL); both values match the independent route.
    Mutation caught: A3 stow_top_height status always PASS."""
    cad, design, df = _up(ASB)
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    for dz, expect in ((0.20, "PASS"), (0.50, "FAIL")):
        raised = [[float(x), float(z) + dz] for x, z in cad.plate_outer_C]
        out, ch = _stow(design, _with(cad, plate_outer_C=raised), df)
        ring = np.asarray(out.plate_local_with_bridge_C, dtype=float)
        top = I.stowed_top(inp, [ring], I.pose(inp, 1.0))
        assert abs(out.stowed_top_z_B - top) < 2e-3  # the returned ring is rounded to 0.001 mm
        assert ch["stow_top_height"].status == expect, (dz, out.stowed_top_z_B)
        assert (top > design.stow.zmax_mm) == (expect == "FAIL")


def test_crank_margin_switches_at_limit():
    """Crank radius set in memory so the stowed margin is 0.99 (FAIL) and 1.01 (PASS) against the 1.0 limit; the
    margin is linear in the crank radius at a fixed stowed pose.
    Mutation caught: A4 stow_crank_margin status always PASS."""
    cad, design, df = _up(ASB)
    out0, _ = _nominal(ASB)
    lim = design.limits.crank_min_reach_margin_mm
    for target, expect in ((lim - 0.01, "FAIL"), (lim + 0.01, "PASS")):
        lv = _with(design.lever, crank_radius_mm=design.lever.crank_radius_mm - (out0.crank_reach_margin_mm - target))
        out, ch = _stow(_with(design, lever=lv), cad, df)
        assert abs(out.crank_reach_margin_mm - target) < 1e-9
        assert ch["stow_crank_margin"].status == expect, (target, ch["stow_crank_margin"])


def test_lever_floor_switches_at_lever_top():
    """Lever top z (rule value -2.4) moved in memory to 0.01 mm above / below the slot-bottom minimum under the lever
    (3.97 at 360 steps): FAIL above, PASS below.
    Mutation caught: A7 stow_lever_floor status always PASS."""
    cad, design, df = _up(ASB)
    out0, _ = _nominal(ASB)
    floor = out0.slot_bottom_min_z_under_lever_B
    for top, expect in ((floor + 0.01, "FAIL"), (floor - 0.01, "PASS")):
        sw = _with(design.stow, lever_top_z_B=top)
        _, ch = _stow(_with(design, stow=sw), cad, df)
        assert ch["stow_lever_floor"].status == expect, (top, ch["stow_lever_floor"])


@pytest.mark.parametrize("preset", ["frozen_2026_11_29", ASB, "cad_baseline"])
def test_windowed_minimum_is_window_edge_value(preset):
    """SUP 14:15 line: the |tilt| > 2 deg window of stow_return_clearance stays, and its minimum is the value at the
    window edge: the sim's minimum sample is the first sample past 2 deg, and the step-free minimum (independent)
    lies on the window edge. Mutations caught: M8 window 0.5 deg; M9 no window."""
    cad, design, df = _up(preset)
    out, _ = _nominal(preset)
    n = len(out.samples) - 1
    first = next(i for i, s in enumerate(out.samples) if abs(s.tilt_deg) > 2.0)
    assert int(round(out.min_return_clearance_at * n)) == first
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    rings = I.sim_plate_rings_C(design.carriage.dx, design.carriage.zF - design.carriage.zR)
    _, p_at, p_excl = I.min_clearance_continuous(inp, rings, (inp.brace_x, inp.zs), n_coarse=801)
    assert p_excl is not None and abs(p_at - p_excl) < 1e-6


def test_report_only_geometric_minimum_at_the_sim_catch():
    """The report-only row (no limit): smallest plate-to-string distance over the whole stow, string seat excluded.
    As-built plate, string at brace: 0.864 mm (Preload z 25.5) / 0.754 mm (Load z 25.389), at the catch, the hook's
    lower tip under the string. The pose is the sim's catch pose (sample 0).
    Mutations caught: M1 rear-pin branch flipped, M12 catch = brace + hx (the sim's catch is no longer that pose)."""
    cad, design, df = _up(ASB)
    out, _ = _nominal(ASB)
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    ring = I.asbuilt_plate_rings_C()[0][0]
    pre = I.non_seat_min_continuous(inp, ring, (inp.brace_x, 25.5))
    load = I.non_seat_min_continuous(inp, ring, (inp.brace_x, 0.5 * sum(I.cad_strings()["load_z_band"])))
    assert abs(pre["value_mm"] - 0.8639) < 1e-3 and abs(load["value_mm"] - 0.7538) < 1e-3
    assert pre["progress"] < 1e-6 and pre["feature"] == "hook lower tip" and load["feature"] == "hook lower tip"
    s0 = out.samples[0]
    assert abs(s0.rear_pin_x_B - pre["rear_pin_x_B"]) < 1e-9 and abs(s0.tilt_deg) < 1e-9


def test_sim_stowed_pose_within_cad_stops():
    """The slot end caps (CAD) bound the stow. The stop model reproduces the CAD rear path end (rear cap R 2.1,
    slider end R 2.05, half flat 1.5: -19.1797) and the front-cap contact gap (2.133 - 2.05). The sim's stowed pose
    must be one the hardware can reach: rear pin not past the rear-cap stop, front pin not past the front-cap stop
    of its own arc. With the CAD arc and no play, the rear cap engages first (CAD saved pose 0.002 mm past it).
    Mutation caught: M4 arc swept to 105 deg (rear pin 0.03 mm past the rear-cap stop)."""
    cad, design, df = _up(ASB)
    out, _ = _nominal(ASB)
    a1 = json.loads(I.SNAP_ASBUILT.read_text(encoding="utf-8"))
    caps = ST.cad_caps()
    assert abs(ST.rear_stop_x(caps, 0.0) - a1["pin_paths"]["rear"]["x_to"]) < 1e-4
    inp = I.inputs_from(design, df.brace.x_B, string_r=float(cad.hook_pin_r_mm))
    c_sim = caps.shifted_front(inp.arc_c[0] - a1["pin_paths"]["front"]["arc"]["c"][0])
    phi_f = ST.front_stop_phi(inp, c_sim)
    gap = np.linalg.norm(ST.front_end_centre(inp, c_sim, phi_f) - np.asarray(c_sim.front_c))
    assert abs(gap - (caps.front_r - caps.end_r)) < 1e-9
    assert out.stowed_rear_pin_x_B <= ST.rear_stop_x(caps, 0.0) + 1e-9
    assert design.stow.arc_deg <= phi_f
    from dataclasses import replace

    inp_cad = replace(inp, arc_centre_x=a1["pin_paths"]["front"]["arc"]["c"][0])
    st = ST.stop_pose(inp_cad, caps)
    assert st.stop == "rear cap"
    assert abs(a1["linkage"]["pins_at_stow_B"]["rear_pin"]["value"][0] - st.pose.rear[0] - 0.002) < 1e-3
