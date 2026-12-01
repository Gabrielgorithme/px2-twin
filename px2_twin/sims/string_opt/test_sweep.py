"""STR-02 tests: the section/E separation the map relies on, the cable-length reference, status rules."""

from __future__ import annotations

import math

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.string_opt.sweep import (
    POST0,
    REF_T,
    I_single,
    classify,
    ref_cable_length,
    scale_row,
    solve_case,
    width_for_peak,
)

# A geometry well away from the frozen build: anchor moved forward and inward, cable shortened.
GEOM = (20.0, -10.0, (-150.0, 10.0))


@pytest.fixture(scope="module")
def ref_row():
    return solve_case(*GEOM)


def test_cable_reference_is_the_load_string():
    # With the CAD post the reference cable length is the CAD Load secondary, 165.02 (HANDOFF 3.1).
    assert math.isclose(ref_cable_length(POST0, load_snapshot()), 165.02, abs_tol=0.005)


def test_frozen_build_reproduced_through_the_sweep():
    r = solve_case(20.0, 0.0, POST0)
    assert r["status"] == "ok"
    assert math.isclose(r["peak_N"], 517.0, abs_tol=0.5)
    assert math.isclose(r["fill"], 0.2625, abs_tol=0.0005)


@pytest.mark.parametrize("width,thick,E,mode", [(30.0, 6.0, 40.0, "scaled_25mm"), (24.0, 5.0, 30.0, "rectangular")])
def test_section_and_E_are_exact_scalings(ref_row, width, thick, E, mode):
    """Positions/fill/rotation are geometry only; forces and energy scale with E*I; strain with t."""
    assert ref_row["status"] == "ok"
    direct = solve_case(*GEOM, width=width, thick=thick, E=E, section_mode=mode)
    scaled = scale_row(ref_row, width, thick, E, mode)
    for k in ("peak_N", "stored_J", "full_Tp_N", "full_Ts_N", "brace_Tp_N", "axle_full_N", "hand_N"):
        assert math.isclose(direct[k], scaled[k], rel_tol=1e-6), k
    assert math.isclose(direct["strain_pct"], scaled["strain_pct"], rel_tol=1e-6)
    for k in ("fill", "stroke_mm", "cam_rot_deg", "brace_x", "column_angle_deg"):
        assert math.isclose(direct[k], ref_row[k], rel_tol=1e-6, abs_tol=1e-6), k


def test_width_for_peak_inverts_the_scaling():
    for mode in ("scaled_25mm", "rectangular", "stadium"):
        for t in (5.0, 6.0):
            w = width_for_peak(400.0, t, mode=mode)
            k = I_single(w, t, mode) / I_single(20.0, REF_T, "scaled_25mm")
            assert math.isclose(400.0 * k, 517.0, rel_tol=1e-6), (mode, t)


def test_status_rules():
    class M:
        slack = False
        cam_rotation_deg = 100.0

    m = M()
    assert classify(m) == "ok"
    m.cam_rotation_deg = 120.5
    assert classify(m) == "cam_rotation"
    m.slack = True
    assert classify(m) == "slack"  # slack takes precedence: the curve itself is invalid


# ----------------------------------------------------------------------------- rework after audit STR-02.1

def test_cam_keep_out_is_cam_radius_plus_knob():
    from px2_twin.sims.string_opt.sweep import KNOB_WITH_CABLE_R, cam_swept_radius, keep_out_mm

    # largest pitch radius of the frozen cam: R33 arc about (0.439, 0.493) -> 33.0 + 0.66 (LeftCam mesh: 33.56)
    assert math.isclose(cam_swept_radius(), 33.0 + math.hypot(0.439, 0.493), abs_tol=0.1)
    assert math.isclose(keep_out_mm(), cam_swept_radius() + KNOB_WITH_CABLE_R, rel_tol=1e-12)
    assert KNOB_WITH_CABLE_R == 9.0  # CAD-02: groove centre circle R 7.5 + cable radius 1.5


def test_frozen_build_clears_the_cam_and_sits_on_the_catch():
    from px2_twin.sims.string_opt.sweep import CATCH_SEAT_X, keep_out_mm

    r = solve_case(20.0, 0.0, POST0)
    # CAD post to the cam axle: more than 100 mm at every draw position
    assert r["post_axle_min_mm"] > 100.0 > keep_out_mm()
    assert r["cable_span_min_mm"] > 50.0
    # the frozen build braces at the catch seat (x -38.01): behind it, by less than 0.5 mm
    assert CATCH_SEAT_X - 0.5 < r["brace_x"] <= CATCH_SEAT_X


def test_post_inside_the_cam_is_rejected_whatever_else_holds():
    from px2_twin.sims.string_opt import map_report as mr

    base = solve_case(20.0, 0.0, POST0)
    ok = dict(base, cam_clear_mm=10.0, catch_ok=True)
    assert mr.reject(ok, 5.0, 1.2) == "" and mr.feasible(ok, 5.0, 1.2)
    inside = dict(ok, cam_clear_mm=-0.01)
    assert mr.reject(inside, 5.0, 1.2) == "cam_keep_out" and not mr.feasible(inside, 5.0, 1.2)
    fwd = dict(ok, catch_ok=False)
    assert mr.reject(fwd, 5.0, 1.2) == "brace_forward_of_catch" and not mr.feasible(fwd, 5.0, 1.2)
    # width: the frozen build needs 20 mm; a 15 mm cap must reject it, a 25 mm cap must not
    assert mr.reject(ok, 5.0, 1.2, wmax=15.0) == "width" and mr.reject(ok, 5.0, 1.2, wmax=25.0) == ""
    # strain: 1.009 % with the membrane bound, so the 1.0 % cap rejects the frozen build itself
    assert mr.reject(ok, 5.0, 1.0) == "strain"


def test_post_axle_distance_is_the_least_over_the_stroke():
    # an anchor near the cam: the least distance must be no larger than at brace or at full draw
    r = solve_case(30.0, 0.0, (-115.0, 60.0))
    assert r["status"] == "ok"
    d_b = math.hypot(-115.0 - r["axle_bx"], 60.0 - r["axle_by"])
    d_f = math.hypot(-115.0 - r["axle_fx"], 60.0 - r["axle_fy"])
    assert r["post_axle_min_mm"] <= min(d_b, d_f) + 1e-9
