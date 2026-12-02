"""Pydantic output schema for slider_beam simulation."""

from __future__ import annotations

from pydantic import BaseModel

from px2_twin.core.schema import CheckResult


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
    # TRIG-22 (defaults keep every existing construction valid)
    path_max: list["BeamPathMax"] = []
    rear_pin: "RearPinResult | None" = None
    rear_pin_points: "RearPinResult | None" = None  # the same on carriage_statics `points` (CAD Load kink curve)
    # rows built from the fields above, NOT in the scorecard: where they belong is parked (ops/parked/TRIG-22.md)
    proposed_rows: list[CheckResult] = []


# ---- TRIG-22: path maxima and the rear pin in both planes. Added fields only; every field above is unchanged. ----

class PathPoint(BaseModel):
    """Where along a carriage path a maximum sits (carriage_statics point)."""

    value: float
    list: str  # "points", "hook_points" or "overtravel_points"
    xR_B: float
    string_x_B: float
    draw_mm: float
    F_N: float


class BeamPathMax(BaseModel):
    """slider_beam's own D1/D2 quantities (same model and stations as D1/D2 above) at every point of a path."""

    path: str  # "points", "hook_points", "overtravel_points" or "hooks_to_rear_stop" (hook_points + overtravel)
    n_points: int
    flank: PathPoint  # worst_flank_peak_MPa
    bend: PathPoint  # worst_bend_MPa


class RearPinBound(BaseModel):
    """Rear pin D2 under one plate-support bound, maximum over a path."""

    support: str  # "stiff" (clamped at the plate inner faces) or "loose" (pinned at the outer faces)
    sigma_MPa: float  # resultant sqrt(Mx^2 + Mz^2) c / I, max over y and over the path
    y_mm: float
    at: PathPoint
    sigma_x_MPa: float  # x plane only (midarm -C u_x and slot friction against the plates), at the same point
    sigma_full_draw_MPa: float | None = None  # resultant at the full-draw pose of the path
    sigma_rear_stop_MPa: float | None = None  # resultant at the rear stop (overtravel_points[-1])


class RearPinResult(BaseModel):
    path: str
    n_points: int
    bounds: list[RearPinBound]
    sigma_z_max_MPa: float  # z plane alone, CAD midarm bands, max over the path
    midarm_bands_y: list[tuple[float, float]]
    plate_band_y: tuple[float, float]
    # at the rear stop: end-cap reaction when the hand overshoots to limits.hand_force_limit_N (assumed overshoot)
    rear_stop_hand_N: float | None = None
    cap_reaction_at_hand_limit_N: float | None = None
    sigma_cap_mid_MPa: dict[str, float] = {}  # bound -> resultant with that reaction on the 4.3x0 end caps
    sigma_cap_out_MPa: dict[str, float] = {}  # bound -> resultant with that reaction on the 2x2 end caps
    note: str = ""


SliderBeamOutput.model_rebuild()
