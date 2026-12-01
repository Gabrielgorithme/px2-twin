"""STR-09 tests: over-travel to the rear stop, latched position, membrane strain, conservation, STR-01 unchanged."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.string_opt.metrics import with_overrides
from px2_twin.sims.string_opt.positions import work_to

REPO = Path(__file__).resolve().parents[3]
FULL_X, LATCHED_X, REAR_X, REAR_HX_X = -183.643, -183.126, -185.440, -186.320  # frame B, string x


@pytest.fixture(scope="module")
def cad():
    return load_snapshot()


@pytest.fixture(scope="module")
def frozen(cad):
    d = load_preset("frozen_2026_11_29")
    out, probes = DRAW_SIM.solve_at_string_x(d, cad, [FULL_X, LATCHED_X, REAR_X, REAR_HX_X])
    return d, out, dict(zip(("full", "latched", "rear", "rear_hx"), probes))


def test_points_to_full_draw_unchanged_from_str01(frozen):
    """Every committed STR-01 curve value (docs/strings/baseline_curve_E35.csv) is reproduced exactly."""
    _, out, _ = frozen
    rows = list(csv.DictReader(open(REPO / "docs" / "strings" / "baseline_curve_E35.csv", encoding="utf-8")))
    pts = out.points
    assert len(rows) == len(pts) + 1  # brace row + points
    for r, p in zip(rows[1:], pts):
        assert float(r["draw_mm"]) == round(p.draw_mm, 3)
        assert float(r["string_x_B"]) == round(p.string_x_B, 3)
        assert float(r["hook_N"]) == round(p.hook_N, 3)
        assert float(r["Ts_N"]) == round(p.Ts_N, 3)
        assert float(r["strain_pct"]) == round(p.strain_pct, 5)
        assert float(r["U_J"]) == round(p.U_J, 5)
        assert float(r["phi_deg"]) == round(p.phi_deg, 3)
    # Full-draw results are still defined at full draw, not at the rear stop
    assert out.points[-1].string_x_B == pytest.approx(FULL_X, abs=1e-9)
    assert out.peak_hook_N == pytest.approx(517.0122, abs=1e-3)
    assert out.stroke_mm == pytest.approx(145.5957, abs=1e-3)


def test_overtravel_reaches_rear_stop(frozen):
    d, out, pr = frozen
    ov = out.overtravel_points
    cg = d.carriage
    assert out.overtravel_end_string_x_B == pytest.approx(cg.rear_stop_x_B + cg.hx, abs=1e-9)  # -186.320
    assert ov[-1].string_x_B == pytest.approx(out.overtravel_end_string_x_B, abs=1e-9)
    assert ov[-1].string_x_B < REAR_X  # covers latch_contact's rear stop too
    assert "solved to" in out.overtravel_note
    xs = [out.points[-1].string_x_B] + [p.string_x_B for p in ov]
    assert all(b < a for a, b in zip(xs, xs[1:]))
    f = [out.points[-1].hook_N] + [p.hook_N for p in ov]
    assert all(b > a for a, b in zip(f, f[1:]))  # still rising: the over-travel peak is at the rear stop
    phi = [out.points[-1].phi_deg] + [p.phi_deg for p in ov]
    assert max(abs(b - a) for a, b in zip(phi, phi[1:])) < 1.0  # continuous, unwrapped
    assert all(p is not None for p in pr.values())


def test_probes_match_the_list(frozen):
    _, out, pr = frozen
    full = out.points[-1]
    assert pr["full"].hook_N == pytest.approx(full.hook_N, abs=1e-6)
    assert pr["full"].U_J == pytest.approx(full.U_J, abs=1e-9)
    assert pr["rear_hx"].hook_N == pytest.approx(out.overtravel_points[-1].hook_N, abs=1e-6)
    sx = np.array([p.string_x_B for p in out.points + out.overtravel_points])
    fh = np.array([p.hook_N for p in out.points + out.overtravel_points])
    o = np.argsort(sx)
    for k in ("latched", "rear"):
        assert pr[k].hook_N == pytest.approx(float(np.interp(pr[k].string_x_B, sx[o], fh[o])), abs=0.05)


def test_values_at_three_positions(frozen):
    """CORE-04 read 511.6 N / 19.78 J (U absolute) at the latched position; simulated, E 35 assumed."""
    _, out, pr = frozen
    assert pr["latched"].hook_N == pytest.approx(511.57, abs=0.01)
    assert pr["latched"].U_J == pytest.approx(19.782, abs=0.001)
    assert pr["latched"].U_J - out.brace.U_J == pytest.approx(19.497, abs=0.001)
    assert pr["rear"].hook_N == pytest.approx(536.32, abs=0.01)
    assert pr["rear_hx"].hook_N == pytest.approx(546.00, abs=0.01)
    assert pr["rear"].strain_pct == pytest.approx(1.0181, abs=1e-4)


def test_work_equals_energy_to_rear_stop(frozen):
    _, out, pr = frozen
    for k in ("latched", "rear", "rear_hx"):
        w = work_to(out, pr[k])
        assert abs(w["diff_J"]) < 0.01  # STR-01 tolerance
    # pointwise over the over-travel: dU/dx equals the hook force
    pts = [out.points[-1]] + out.overtravel_points
    d = np.array([p.draw_mm for p in pts])
    u = np.array([p.U_J for p in pts])
    f = np.array([p.hook_N for p in pts])
    dudx = np.diff(u) / np.diff(d) * 1000.0
    assert np.abs(dudx - 0.5 * (f[1:] + f[:-1])).max() < 0.05


def test_membrane_strain(frozen, cad):
    d, out, pr = frozen
    for p in out.points + out.overtravel_points:
        assert p.strain_total_pct >= p.strain_pct
    # audit STR-01.1 O1, independent check: 614.9 N at the clamp, 1.0096 % with the membrane term
    full = out.points[-1]
    assert full.axial_clamp_N == pytest.approx(614.9, abs=0.1)
    assert full.strain_total_pct == pytest.approx(1.0096, abs=1e-4)
    # E-free (membrane force scales with E*I, the strain does not)
    _, pr30 = DRAW_SIM.solve_at_string_x(with_overrides(d, E_GPa=30.0), cad, [REAR_X])
    assert pr30[0].strain_total_pct == pytest.approx(pr["rear"].strain_total_pct, rel=1e-9)
    assert pr30[0].hook_N == pytest.approx(pr["rear"].hook_N * 30.0 / 35.0, rel=1e-6)


def test_probe_outside_range_is_none(frozen, cad):
    d, _, _ = frozen
    _, pr = DRAW_SIM.solve_at_string_x(d, cad, [-30.0, -190.0])
    assert pr == [None, None]
