"""Pydantic output schema for slider_beam simulation."""

from __future__ import annotations

from pydantic import BaseModel


class FlankResult(BaseModel):
    name: str
    part: str
    flank_y_range: tuple[float, float]
    load_N: float
    p_mean_MPa: float
    p_peak_MPa: float
    p_bore_peak_MPa: float


class DowelBeamResult(BaseModel):
    dowel: str
    total_normal_N: float
    k_found_Nmm2: float
    M_max_Nmm: float
    sigma_bend_MPa: float
    flanks: list[FlankResult]
    y_mm: list[float]
    w_mm: list[float]
    q_Nmm: list[float]
    M_Nmm: list[float]


class SliderBeamOutput(BaseModel):
    evaluated_draw_mm: float
    evaluated_F_N: float
    evaluated_C_N: float
    evaluated_N1_N: float
    evaluated_N2_N: float
    D1: DowelBeamResult
    D2: DowelBeamResult
    worst_flank_peak_MPa: float
    worst_bore_peak_MPa: float
    worst_bend_MPa: float
    midarm_slider_overlap_mm: float
