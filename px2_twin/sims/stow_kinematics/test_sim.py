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
