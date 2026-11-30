"""Pydantic output schema for carriage_statics simulation."""

from __future__ import annotations

from pydantic import BaseModel


class CarriagePoint(BaseModel):
    draw_mm: float
    string_x_B: float
    xR_B: float
    F_N: float
    C_N: float
    N1_N: float
    N2_N: float
    hand_N: float
    p1_MPa: float
    p2_MPa: float
    sb1_MPa: float
    sb2_MPa: float
    lever_joint_B: tuple[float, float]
    lever_angle_deg: float
    u_coupler: tuple[float, float]
    jam: bool


class CarriageStaticsOutput(BaseModel):
    flank_area_per_pin_mm2: float
    points: list[CarriagePoint]
    worst_flank_MPa: float
    worst_flank_at_draw_mm: float
    worst_bend_MPa: float
    worst_hand_N: float
    worst_N_abs_N: float
    worst_C_N: float
    full_draw_lever_deg: float
    jam_detected: bool
