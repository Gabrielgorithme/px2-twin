"""Draw-curve metrics for the STR lane (Frame B: mm, N, J, deg).

Every metric is computed from a full draw_force solution (whole system solved at every hook
position); nothing is back-solved from a single pose.

Definitions (STR-01, docs/strings/baseline.md section 2):

- stroke_mm        draw at full draw = brace string x - full-draw string x.
- stored_energy_J  dU = U(full draw) - U(brace), U = sum over both sides of int M^2/(2 EI) ds.
- work_hook_J      int F_hook d(draw) over the solved points (trapezoid). Must equal dU.
- fill_factor      dU / (F_peak * stroke). Mean hook force over peak hook force.
                   A linear spring from zero gives 0.5, a constant force gives 1.0.
- peak strain      max over the stroke of the limb surface strain (t/2 * |M|max / (E I)); E-free.
- axle load        F = Tp*u_p + Ts*u_s on the cam axle (per cam, i.e. on its 2 limbs). Reported as
                   magnitude, direction in B XY, and split along the limb chord (clamp -> axle):
                   axial (+ = compresses the limb) and transverse. column_angle_deg is the angle
                   between F and the chord pointing back to the clamp: 0 deg = pure column,
                   90 deg = pure bending load.
- cam rotation     |phi(full) - phi(brace)|, against the ~120 deg string-track/bearing limit.
- brace tension    Tp and Ts at brace. Either <= 0 means a slack string: invalid combination.
- string/cable     Tp (primary half, one string across both cams), Ts (one cable per side), max
  tension          over the stroke, and the lever ratio Ts/Tp = -dp/ds.
"""

from __future__ import annotations

import math

import numpy as np
from pydantic import BaseModel

from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.draw_force.sim import _compute_I

CAM_ROTATION_LIMIT_DEG = 120.0  # assumed: "about 120 deg", string track meets the bearing (lane brief)


class AxleLoad(BaseModel):
    draw_mm: float
    F_N: float
    Fx_N: float
    Fy_N: float
    direction_deg: float  # atan2(Fy, Fx) in B XY
    axial_N: float  # along the clamp->axle chord, + = compression
    transverse_N: float  # perpendicular to the chord, signed (+ = toward +90 deg from the chord)
    column_angle_deg: float  # angle between F and the chord toward the clamp
    tip_tangent_angle_deg: float  # angle between F and the limb tip tangent pointing back
    axle_xy: tuple[float, float]


class CurveMetrics(BaseModel):
    E_GPa: float
    EI_2limbs_Nmm2: float
    delta_Lp_mm: float
    delta_Ls_mm: float
    secondary_post_B: tuple[float, float]
    Lp_mm: float
    Ls_mm: float
    n_points: int
    first_draw_mm: float
    # Curve
    stroke_mm: float
    brace_x_B: float
    peak_hook_N: float
    draw_at_peak_mm: float
    stored_energy_J: float
    work_hook_J: float
    work_energy_diff_J: float
    work_energy_rel: float
    pointwise_dUdx_err_max_N: float  # max |dU/dx - F_hook| over interior points (central diff)
    mean_hook_N: float
    fill_factor: float
    fill_factor_work: float
    monotonic: bool
    # Limb
    peak_strain_pct: float
    peak_sigma_MPa: float
    brace_strain_pct: float
    U_brace_J: float
    U_full_J: float
    # Axle
    axle_brace: AxleLoad
    axle_full: AxleLoad
    euler_cantilever_N: float  # pi^2 EI / (2L)^2, both limbs of one cam; indicator only
    axial_over_euler_full: float  # indicator only, not a check
    # Cam
    phi_brace_deg: float
    phi_full_deg: float
    cam_rotation_deg: float
    cam_rotation_margin_deg: float
    # Strings
    brace_Tp_N: float
    brace_Ts_N: float
    full_Tp_N: float
    full_Ts_N: float
    max_Tp_N: float
    max_Ts_N: float
    lever_ratio_brace: float  # Ts/Tp at brace
    lever_ratio_full: float  # Ts/Tp at full draw
    slack: bool


def _axle_load(draw_mm: float, fx: float, fy: float, axle: tuple[float, float], tip_deg: float,
               clamp: np.ndarray) -> AxleLoad:
    f = np.array([fx, fy], dtype=float)
    chord = np.array(axle, dtype=float) - clamp
    c_hat = chord / np.linalg.norm(chord)
    axial = float(-(f @ c_hat))  # + = pushes the axle toward the clamp = compression
    transverse = float(c_hat[0] * f[1] - c_hat[1] * f[0])
    fmag = float(np.linalg.norm(f))
    col = math.degrees(math.atan2(abs(transverse), axial))
    t_back = -np.array([math.cos(math.radians(tip_deg)), math.sin(math.radians(tip_deg))])
    cos_t = float(np.clip((f @ t_back) / fmag, -1.0, 1.0)) if fmag > 0 else 1.0
    return AxleLoad(
        draw_mm=draw_mm,
        F_N=fmag,
        Fx_N=fx,
        Fy_N=fy,
        direction_deg=math.degrees(math.atan2(fy, fx)),
        axial_N=axial,
        transverse_N=transverse,
        column_angle_deg=col,
        tip_tangent_angle_deg=math.degrees(math.acos(cos_t)),
        axle_xy=(float(axle[0]), float(axle[1])),
    )


def curve_metrics(out: DrawForceOutput, design: DesignSpec, cad: CadSnapshot) -> CurveMetrics:
    ls = design.limbs_strings
    pts = out.points
    draws = np.array([p.draw_mm for p in pts], dtype=float)
    hooks = np.array([p.hook_N for p in pts], dtype=float)
    us = np.array([p.U_J for p in pts], dtype=float)
    clamp = np.array(cad.limb.clamp_B, dtype=float)
    b = out.brace
    full = pts[-1]

    stroke = float(full.draw_mm)
    peak = float(hooks.max())
    i_pk = int(hooks.argmax())
    du = float(full.U_J - b.U_J)
    work = float(np.trapezoid(hooks, draws) / 1000.0)
    # pointwise conservation: dU/d(draw) [J/mm *1000 = N] vs hook force
    if len(pts) >= 3:
        dudx = (us[2:] - us[:-2]) / (draws[2:] - draws[:-2]) * 1000.0
        pw_err = float(np.abs(dudx - hooks[1:-1]).max())
    else:
        pw_err = float("nan")

    ei = out.EI_2limbs_Nmm2
    lfree = cad.limb.free_length_mm
    p_euler = math.pi**2 * ei / (2.0 * lfree) ** 2

    ax_b = _axle_load(0.0, b.Fx_N, b.Fy_N, b.axle_xy, b.tip_deg, clamp)
    ax_f = _axle_load(full.draw_mm, full.Fx_N, full.Fy_N, full.axle_xy, full.tip_deg, clamp)
    cam_rot = float(abs(full.phi_deg - b.phi_deg))
    tps = np.array([p.Tp_N for p in pts])
    tss = np.array([p.Ts_N for p in pts])

    return CurveMetrics(
        E_GPa=ls.E_GPa,
        EI_2limbs_Nmm2=ei,
        delta_Lp_mm=ls.delta_Lp_mm,
        delta_Ls_mm=ls.delta_Ls_mm,
        secondary_post_B=tuple(ls.secondary_post_B),
        Lp_mm=out.Lp_mm,
        Ls_mm=out.Ls_mm,
        n_points=len(pts),
        first_draw_mm=float(draws[0]),
        stroke_mm=stroke,
        brace_x_B=b.x_B,
        peak_hook_N=peak,
        draw_at_peak_mm=float(draws[i_pk]),
        stored_energy_J=du,
        work_hook_J=work,
        work_energy_diff_J=work - du,
        work_energy_rel=(work - du) / du if du else float("nan"),
        pointwise_dUdx_err_max_N=pw_err,
        mean_hook_N=du / stroke * 1000.0,
        fill_factor=du * 1000.0 / (peak * stroke),
        fill_factor_work=work * 1000.0 / (peak * stroke),
        monotonic=bool(np.all(np.diff(hooks) >= -1e-9)),
        peak_strain_pct=out.peak_strain_pct,
        peak_sigma_MPa=out.peak_sigma_MPa,
        brace_strain_pct=b.strain_pct,
        U_brace_J=b.U_J,
        U_full_J=float(full.U_J),
        axle_brace=ax_b,
        axle_full=ax_f,
        euler_cantilever_N=p_euler,
        axial_over_euler_full=ax_f.axial_N / p_euler,
        phi_brace_deg=b.phi_deg,
        phi_full_deg=float(full.phi_deg),
        cam_rotation_deg=cam_rot,
        cam_rotation_margin_deg=CAM_ROTATION_LIMIT_DEG - cam_rot,
        brace_Tp_N=b.Tp_N,
        brace_Ts_N=b.Ts_N,
        full_Tp_N=float(full.Tp_N),
        full_Ts_N=float(full.Ts_N),
        max_Tp_N=float(tps.max()),
        max_Ts_N=float(tss.max()),
        lever_ratio_brace=b.Ts_N / b.Tp_N if b.Tp_N else float("nan"),
        lever_ratio_full=float(full.Ts_N / full.Tp_N),
        slack=bool(b.Tp_N <= 0.0 or b.Ts_N <= 0.0),
    )


def run_metrics(design: DesignSpec, cad: CadSnapshot) -> tuple[DrawForceOutput, CurveMetrics]:
    out, _ = DRAW_SIM.run(design, cad, {})
    return out, curve_metrics(out, design, cad)


def with_overrides(design: DesignSpec, **limbs_strings) -> DesignSpec:
    """Copy of design with limbs_strings fields replaced (no mutation of presets)."""
    ls = design.limbs_strings.model_copy(update=limbs_strings)
    return design.model_copy(update={"limbs_strings": ls})


def with_solver(design: DesignSpec, **solver) -> DesignSpec:
    sv = design.solver.model_copy(update=solver)
    return design.model_copy(update={"solver": sv})


def single_limb_I(design: DesignSpec) -> float:
    ls = design.limbs_strings
    return _compute_I(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
