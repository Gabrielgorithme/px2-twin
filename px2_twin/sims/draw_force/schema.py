"""Pydantic output schema for draw_force simulation."""

from __future__ import annotations

from pydantic import BaseModel


class DrawPoint(BaseModel):
    pin_x_B: float
    string_x_B: float
    draw_mm: float
    hook_N: float
    Tp_N: float
    Ts_N: float
    Fx_N: float
    Fy_N: float
    axle_xy: tuple[float, float]
    phi_deg: float
    dp_mm: float
    ds_mm: float
    sigma_MPa: float
    strain_pct: float
    U_J: float
    tip_deg: float
    u_primary: tuple[float, float]
    u_secondary: tuple[float, float]
    primary_tangent_xy: tuple[float, float]
    secondary_tangent_xy: tuple[float, float]
    limb_xy: list[list[float]]


class BraceState(BaseModel):
    x_B: float
    Tp_N: float
    Ts_N: float
    Fx_N: float
    Fy_N: float
    axle_xy: tuple[float, float]
    phi_deg: float
    dp_mm: float
    ds_mm: float
    sigma_MPa: float
    strain_pct: float
    U_J: float
    tip_deg: float
    primary_tangent_xy: tuple[float, float]
    secondary_tangent_xy: tuple[float, float]
    limb_xy: list[list[float]]


class DrawForceOutput(BaseModel):
    Lp0_mm: float
    Ls0_mm: float
    Lp_mm: float
    Ls_mm: float
    EI_2limbs_Nmm2: float
    brace: BraceState
    points: list[DrawPoint]  # ordered from brace/front toward full draw (or sorted by draw_mm ascending)
    peak_hook_N: float
    stored_energy_J: float
    work_hook_J: float
    work_energy_diff_J: float
    peak_strain_pct: float
    peak_sigma_MPa: float
    stroke_mm: float
    cam_rotation_deg: float
    cam_primary_local_xy: list[list[float]]
    cam_secondary_local_xy: list[list[float]]
