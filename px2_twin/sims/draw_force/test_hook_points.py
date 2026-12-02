"""STR-12 rework (audit STR-12.1 finding 1): draw_force `hook_points`, the whole draw with the string on the hooks."""

from __future__ import annotations

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM


@pytest.fixture(scope="module")
def runs():
    cad = load_snapshot()
    d = load_preset("frozen_2026_11_29")
    out, _ = DRAW_SIM.run(d, cad, {})
    ref, _ = DRAW_SIM.solve_at_string_x(d, cad, [], kink_y=out.overtravel_kink_y_B)
    return out, ref


def test_hook_points_same_string_x_as_points_on_the_overtravel_holder(runs):
    out, _ = runs
    hp = out.hook_points
    assert len(hp) == len(out.points)
    assert [p.string_x_B for p in hp] == [p.string_x_B for p in out.points]
    assert out.hook_kink_y_B == out.overtravel_kink_y_B == pytest.approx(10.0)
    assert all(p.kink_y_B == out.hook_kink_y_B for p in hp)
    assert all(b.draw_mm > a.draw_mm for a, b in zip(hp, hp[1:]))
    # the full-draw entry is the state that starts the over-travel
    assert hp[-1].model_dump() == out.overtravel_points[0].model_dump()
    assert "brace -> full draw" in out.hook_note


def test_hook_points_equal_the_whole_run_on_the_hooks(runs):
    """Same system, same holder: equal to solve_at_string_x(kink_y=hook) to solver tolerance at every x."""
    out, ref = runs
    a = {round(p.string_x_B, 9): p for p in out.hook_points}
    b = {round(p.string_x_B, 9): p for p in ref.points}
    common = sorted(set(a) & set(b))
    assert len(common) == len(out.hook_points)
    for k in common:
        assert a[k].hook_N == pytest.approx(b[k].hook_N, abs=1e-6)
        assert a[k].strain_pct == pytest.approx(b[k].strain_pct, abs=1e-9)
        assert a[k].phi_deg == pytest.approx(b[k].phi_deg, abs=1e-6)
    assert ref.hook_points == [] and "kink_y" in ref.hook_note  # explicit holder: `points` are on it


def test_hook_points_work_equals_energy(runs):
    """Conservation on the new curve: work of the hook force from the brace equals the limb energy at full draw,
    within the tolerance draw_force achieves on `points`."""
    out, _ = runs
    hp = out.hook_points
    w = float(np.trapezoid([p.hook_N for p in hp], [p.draw_mm for p in hp]) / 1000.0)
    du = hp[-1].U_J - out.brace.U_J
    assert abs(w - du) <= max(0.05, 3.0 * out.work_energy_diff_J), (w, du, out.work_energy_diff_J)
    # more energy at full draw on the hooks than on `points`: the string is bent further out
    assert hp[-1].U_J > out.points[-1].U_J
    assert hp[-1].hook_N > out.points[-1].hook_N


def test_points_unchanged_by_the_hook_sweep(runs):
    """Everything draw_force had is computed before the hook sweep; spot values of frozen_2026_11_29 at the
    merge base (draw_force 1.2.0, WINDER)."""
    out, _ = runs
    assert len(out.points) == 288
    assert out.peak_hook_N == pytest.approx(out.points[-1].hook_N, rel=1e-12)
    assert out.kink_y_B == pytest.approx(5.352)
