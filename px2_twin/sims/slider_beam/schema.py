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
    # kept empty for compatibility: since DESIGN_LOCK section 5 the TRIG-22 rows are in the scorecard (checks)
    proposed_rows: list[CheckResult] = []
    # SLIDE-CHK (additive): each of the 8 sliders at every carriage_statics point, on the drawn pins (per_slider.py)
    per_slider: "PerSliderResult | None" = None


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


# ---- SLIDE-CHK: per-slider flank pressure along the whole stroke (per_slider.py). Added fields only. ----

class SliderSeries(BaseModel):
    """One slider along one carriage_statics list (one value per point, the list's order)."""

    id: str  # D1_/D2_ + slider key; the cycle's line contact id
    on_pin: str  # "front_pin" or "rear_pin"
    cad_part: str
    y_range_B: tuple[float, float]  # the flank (slider on its slot wall), y in B
    dowel_d_mm: float
    load_N: list[float]  # integral |p| * flat over the flank
    net_N: list[float]  # signed: + = the slider bears on the upper slot wall
    p_mean_MPa: list[float]
    p_peak_MPa: list[float]
    p_peak_max_MPa: float
    p_peak_max_draw_mm: float
    pv_max_MPa_mps: float  # max p_mean * the assumed speed


class PerSliderPath(BaseModel):
    path: str  # carriage_statics list: "points", "hook_points" or "overtravel_points"
    n_points: int
    xR_B: list[float]
    draw_mm: list[float]
    F_N: list[float]
    sliders: list[SliderSeries]


class PerSliderCross(BaseModel):
    """One slider at slider_beam's evaluated pose: the twin (drawn pins), the bench page's engine on the same inputs,
    slider_beam's own D1/D2 (preset dowel on both pins), and the twin's model on slider_beam's geometry."""

    id: str
    on_pin: str
    cad_part: str
    twin_p_peak_MPa: float
    twin_p_mean_MPa: float
    bench_p_peak_MPa: float
    bench_p_mean_MPa: float
    bench_diff_peak_pct: float | None  # (twin - bench) / bench
    bench_diff_mean_pct: float | None
    slider_beam_p_peak_MPa: float
    slider_beam_p_mean_MPa: float
    slider_beam_diff_peak_pct: float | None  # (twin - slider_beam) / slider_beam
    slider_beam_diff_mean_pct: float | None
    twin_on_slider_beam_geometry_p_peak_MPa: float
    twin_on_slider_beam_geometry_p_mean_MPa: float


class PerSliderResult(BaseModel):
    source: str
    rear_pin: dict[str, float] | None  # the build's rear-pin override (CAD-C), None = the preset's dowel
    front_pin_d_mm: float
    rear_pin_d_mm: float
    front_wall_mm: float
    rear_wall_mm: float
    flat_mm: float
    midarm_bands_y: list[tuple[float, float]]
    static_limit_MPa: float
    target_MPa: float
    speed_mps: float  # assumed
    speed_note: str
    pv_limit_MPa_mps: float
    pv_source: str
    paths: list[PerSliderPath]
    worst: dict[str, dict]  # per path: worst slider, its peak, margins, the largest pv
    cross_check_at: str
    cross_check: list[PerSliderCross]
    note: str = ""


SliderBeamOutput.model_rebuild()
