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
