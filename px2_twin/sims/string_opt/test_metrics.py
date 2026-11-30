"""STR-01 tests: baseline reproduction, metric definitions, conservation, E scaling."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.schema import BraceState, DrawForceOutput, DrawPoint
from px2_twin.sims.string_opt.metrics import curve_metrics, run_metrics, with_overrides


@pytest.fixture(scope="module")
def cad():
    return load_snapshot()


@pytest.fixture(scope="module")
def frozen(cad):
    d = load_preset("frozen_2026_11_29")
    out, m = run_metrics(d, cad)
    return d, out, m


def test_reproduces_target_build(frozen):
    _, _, m = frozen
    # HANDOFF 3.1 / North Star 3: 517 N, 19.8 J, 1.00 %, 145.6 mm (E 35 GPa assumed)
    assert math.isclose(m.peak_hook_N, 517.0, abs_tol=0.5)
    assert math.isclose(m.stored_energy_J, 19.8, abs_tol=0.05)
    assert math.isclose(m.peak_strain_pct, 1.00, abs_tol=0.005)
    assert math.isclose(m.stroke_mm, 145.6, abs_tol=0.05)
    assert math.isclose(m.brace_x_B, -38.05, abs_tol=0.05)
    assert m.draw_at_peak_mm == m.stroke_mm  # no let-off: the peak is at the nut
    assert m.monotonic
    assert not m.slack


def test_fill_factor_definition(frozen):
    _, _, m = frozen
    assert math.isclose(m.fill_factor, m.stored_energy_J * 1000.0 / (m.peak_hook_N * m.stroke_mm), rel_tol=1e-12)
    # North Star 3: "about 26 %"
    assert 0.255 < m.fill_factor < 0.27


def test_work_equals_energy_gain(frozen):
    _, _, m = frozen
    # Integral: 0.01 J tolerance (0.05 % of 19.8 J). Pointwise: dU/dx within 0.1 N of the hook force.
    assert abs(m.work_energy_diff_J) < 0.01
    assert m.pointwise_dUdx_err_max_N < 0.1


def test_forces_scale_with_E_positions_do_not(cad, frozen):
    d, _, m35 = frozen
    _, m30 = run_metrics(with_overrides(d, E_GPa=30.0), cad)
    r = 30.0 / 35.0
    assert math.isclose(m30.peak_hook_N, m35.peak_hook_N * r, rel_tol=1e-6)
    assert math.isclose(m30.stored_energy_J, m35.stored_energy_J * r, rel_tol=1e-5)
    assert math.isclose(m30.full_Ts_N, m35.full_Ts_N * r, rel_tol=1e-6)
    assert math.isclose(m30.peak_strain_pct, m35.peak_strain_pct, rel_tol=1e-9)
    assert math.isclose(m30.stroke_mm, m35.stroke_mm, abs_tol=1e-9)
    assert math.isclose(m30.cam_rotation_deg, m35.cam_rotation_deg, abs_tol=1e-6)
    assert math.isclose(m30.fill_factor, m35.fill_factor, rel_tol=1e-5)


def test_axle_load_is_mostly_column(frozen):
    _, out, m = frozen
    a = m.axle_full
    assert math.isclose(a.F_N, math.hypot(out.points[-1].Fx_N, out.points[-1].Fy_N), rel_tol=1e-12)
    assert math.isclose(a.F_N, math.hypot(a.axial_N, a.transverse_N), rel_tol=1e-9)
    assert a.axial_N > 0.0  # compresses the limb
    assert a.column_angle_deg < 30.0


def test_cam_rotation_and_tensions(frozen):
    _, out, m = frozen
    assert math.isclose(m.cam_rotation_deg, out.cam_rotation_deg, abs_tol=1e-9)
    assert m.cam_rotation_margin_deg > 0.0
    assert m.brace_Tp_N > 0.0 and m.brace_Ts_N > 0.0
    # cam moment balance: Ts = -Tp dp/ds
    p = out.points[-1]
    assert math.isclose(p.Ts_N, -p.Tp_N * p.dp_mm / p.ds_mm, rel_tol=1e-9)
    # hook = 2 Tp (-u_px)
    assert math.isclose(p.hook_N, 2.0 * p.Tp_N * -p.u_primary[0], rel_tol=1e-9)


def _synthetic(draws, hooks, cad):
    """DrawForceOutput with a prescribed hook curve and consistent U (limiting-case test of the metric code)."""
    u = np.r_[0.0, np.cumsum(0.5 * (hooks[1:] + hooks[:-1]) * np.diff(draws))] / 1000.0
    zero2 = (0.0, 0.0)
    pts = [
        DrawPoint(pin_x_B=-x, string_x_B=-x, draw_mm=x, hook_N=h, Tp_N=h / 2, Ts_N=h / 2, Fx_N=-h, Fy_N=0.0,
                  axle_xy=(-60.0, 70.0), phi_deg=0.0, dp_mm=1.0, ds_mm=-1.0, sigma_MPa=0.0, strain_pct=0.0,
                  U_J=float(ui), tip_deg=180.0, u_primary=(-1.0, 0.0), u_secondary=(-1.0, 0.0),
                  primary_tangent_xy=zero2, secondary_tangent_xy=zero2, limb_xy=[])
        for x, h, ui in zip(draws, hooks, u)
    ]
    b = BraceState(x_B=0.0, Tp_N=1.0, Ts_N=1.0, Fx_N=-1.0, Fy_N=0.0, axle_xy=(-60.0, 70.0), phi_deg=0.0,
                   dp_mm=1.0, ds_mm=-1.0, sigma_MPa=0.0, strain_pct=0.0, U_J=0.0, tip_deg=180.0,
                   primary_tangent_xy=zero2, secondary_tangent_xy=zero2, limb_xy=[])
    return DrawForceOutput(Lp0_mm=0, Ls0_mm=0, Lp_mm=0, Ls_mm=0, EI_2limbs_Nmm2=1.0, brace=b, points=pts,
                           peak_hook_N=float(max(hooks)), stored_energy_J=float(u[-1]), work_hook_J=float(u[-1]),
                           work_energy_diff_J=0.0, peak_strain_pct=0.0, peak_sigma_MPa=0.0,
                           stroke_mm=float(draws[-1]), cam_rotation_deg=0.0, cam_primary_local_xy=[],
                           cam_secondary_local_xy=[])


def test_fill_factor_limiting_cases(cad):
    d = load_preset("frozen_2026_11_29")
    x = np.linspace(0.0, 150.0, 301)
    lin = curve_metrics(_synthetic(x, 4.0 * x, cad), d, cad)
    assert math.isclose(lin.fill_factor, 0.5, abs_tol=1e-9)  # linear spring
    const = curve_metrics(_synthetic(x, np.full_like(x, 500.0), cad), d, cad)
    assert math.isclose(const.fill_factor, 1.0, abs_tol=1e-9)  # constant force
