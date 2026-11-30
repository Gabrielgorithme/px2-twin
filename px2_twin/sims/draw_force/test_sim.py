"""Unit tests for draw_force simulation plugin."""

from __future__ import annotations

import math

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM


def test_draw_force_cad_baseline():
    cad = load_snapshot()
    design = load_preset("cad_baseline")
    out, checks = SIM.run(design, cad, {})

    assert math.isclose(out.peak_hook_N, 1053.5, abs_tol=5.0)
    assert math.isclose(out.stored_energy_J, 44.38, abs_tol=0.3)
    assert math.isclose(out.peak_strain_pct, 1.19, abs_tol=0.03)
    assert out.work_energy_diff_J < 0.3
    assert all(c.status == "PASS" for c in checks)


def test_draw_force_frozen_target():
    cad = load_snapshot()
    design = load_preset("frozen_2026_11_29")
    out, checks = SIM.run(design, cad, {})

    assert math.isclose(out.peak_hook_N, 517.0, abs_tol=8.0)
    assert math.isclose(out.stored_energy_J, 19.8, abs_tol=0.5)
    assert math.isclose(out.peak_strain_pct, 1.00, abs_tol=0.03)
    assert math.isclose(out.brace.x_B, -38.0, abs_tol=0.5)
    assert out.brace.Tp_N > 15.0
    assert out.work_energy_diff_J < 0.3
    assert all(c.status == "PASS" for c in checks)
