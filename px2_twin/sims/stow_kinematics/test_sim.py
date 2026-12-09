"""Unit tests for stow_kinematics simulation plugin."""

from __future__ import annotations

import math

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.stow_kinematics.sim import SIM as STOW_SIM


def test_stow_kinematics_frozen():
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    df_out, _ = DRAW_SIM.run(design, cad, {})
    out, checks = STOW_SIM.run(design, cad, {"draw_force": df_out})

    assert math.isclose(out.stowed_tilt_deg, -55.1, abs_tol=0.5)
    assert math.isclose(out.stowed_rear_pin_x_B, -19.18, abs_tol=0.3)
    assert math.isclose(out.stowed_front_pin_B[0], 1.285, abs_tol=0.3)
    assert math.isclose(out.stowed_front_pin_B[1], -4.113, abs_tol=0.3)
    assert math.isclose(out.stowed_closer_rod_B[0], -7.112, abs_tol=0.3)
    assert math.isclose(out.stowed_closer_rod_B[1], 7.928, abs_tol=0.3)
    assert out.stowed_top_z_B <= 23.0
    assert math.isclose(out.min_return_clearance_mm, 3.79, abs_tol=0.3)
    assert out.crank_reach_margin_mm >= 1.0
    assert math.isclose(out.exact_front_outer_wall_radius_mm, 19.166, abs_tol=0.005)
    assert all(c.status == "PASS" for c in checks)


def test_arc_centre_as_machined_runs_the_straight_slot_first():
    """TWIN-COCK: stow.arc_centre_x_B (the CAD curve) ahead of the rule's (catch + dx): the carriage runs upright from the
    catch to the top of the curve, then down the same arc; unset = the rule, output identical."""
    import pytest

    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    df_out, _ = DRAW_SIM.run(design, cad, {})
    ref, _ = STOW_SIM.run(design, cad, {"draw_force": df_out})
    assert STOW_SIM.design_cache_slice(design.model_dump()) == STOW_SIM.design_cache_slice(
        {**design.model_dump(), "stow": {k: v for k, v in design.model_dump()["stow"].items() if k != "arc_centre_x_B"}})
    x_rule = ref.front_arc_center_B[0]
    d2 = design.model_copy(deep=True)
    d2.stow.arc_centre_x_B = x_rule + 4.641
    out, _ = STOW_SIM.run(d2, cad, {"draw_force": df_out})
    s0, s1 = out.samples[0], out.samples[-1]
    assert s0.progress == 0.0 and s1.progress == 1.0
    assert s0.rear_pin_x_B == pytest.approx(ref.samples[0].rear_pin_x_B, abs=1e-9) and s0.tilt_deg == 0.0
    lin = [s for s in out.samples if s.tilt_deg == 0.0]
    assert len(lin) > 40 and all(s.front_pin_z_B == design.carriage.zF for s in lin)
    assert all(b.rear_pin_x_B >= a.rear_pin_x_B for a, b in zip(out.samples, out.samples[1:]))
    assert s1.rear_pin_x_B == pytest.approx(ref.stowed_rear_pin_x_B + 4.641, abs=1e-9)
    assert s1.tilt_deg == pytest.approx(ref.stowed_tilt_deg, abs=1e-9)
    assert out.crank_reach_margin_mm < ref.crank_reach_margin_mm
    d2.stow.arc_centre_x_B = x_rule - 1.0
    with pytest.raises(ValueError, match="behind the catch"):
        STOW_SIM.run(d2, cad, {"draw_force": df_out})
