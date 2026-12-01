"""Pydantic output schema for latch_contact simulation."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LatchEvent(BaseModel):
    t_mm: float
    msg: str


class TriggerPullSample(BaseModel):
    trigger_deg: float
    sear_deg: float
    nut_deg: float
    N_ns_N: float
    N_st_N: float
    F_trigger_N: float
    sear_held: bool
    neutral_deg: float | None = None  # hold angle at this trigger position (+ = self-opening)
    # TRIG-12: model that gave F_trigger_N / N_ns_N / N_st_N (the larger pull while TRIG-12 is unaudited) and the
    # finger force of every model at r_finger: statics (settled), statics_cad_seat, statics_flat, legacy
    pull_model: str | None = None
    F_models_N: dict[str, float] | None = None


class LatchFrame(BaseModel):
    """Single animation frame in canonical Body XZ frame B."""

    phase: str  # "approach" | "rear_stop" | "pull_away" | "trigger_pull" | "fire"
    t_mm: float
    rear_pin_B: tuple[float, float]
    carriage_tilt_deg: float
    nut_deg: float
    sear_deg: float | None
    trigger_deg: float | None
    string_B: tuple[float, float]
    holder: str
    bushings_B: list[list[list[float]]]
    F_trigger_N: float = 0.0
    N_ns_N: float = 0.0
    N_st_N: float = 0.0
    contact_ns_B: tuple[float, float] | None = None
    contact_st_B: tuple[float, float] | None = None
    fn_ns_B: tuple[float, float] | None = None
    fn_st_B: tuple[float, float] | None = None


class LatchContactOutput(BaseModel):
    captured: bool
    released: bool | None
    ok: bool
    th_rear_deg: float
    th_latched_deg: float
    latch_t_mm: float | None
    overtravel_mm: float | None
    max_interf_mm: float
    interf_at_mm: float | None
    interf_what: str
    min_pin_gap_mm: float
    min_pin_gap_at_mm: float | None
    max_string_lift_mm: float
    min_push_deg: float
    min_push_at_mm: float | None
    min_push_limit_deg: float
    F_string_N: float
    nut_width_mm: float
    latched_N_ns_N: float
    latched_N_st_N: float
    nut_sear_line_load_Nmm: float
    nut_sear_hertz_MPa: float
    trigger_neutral_angle_deg: float
    mu_min_self_hold: float
    peak_trigger_pull_N: float
    # TRIG-12 (docs/trigger_v3/pull_model.md): peak finger force of each pull model, the latched forces of each,
    # the model peak_trigger_pull_N comes from, and the string arms (flat, contact, CAD seat) at the latched pose
    peak_pull_models_N: dict[str, float] = Field(default_factory=dict)
    latched_pull_models: dict[str, dict[str, float]] = Field(default_factory=dict)
    pull_model_governing: str | None = None
    string_arm_mm: dict[str, float | None] = Field(default_factory=dict)
    sear_break_deg: float | None
    # sear-trigger contact used by the pull statics: "exact" (tail dowel circle on the blade's true lines and arcs,
    # every pose), "polygon" (faceted outlines), "mixed" (some poses fell back to polygons: another feature touched
    # first); with the pose counts
    st_contact_model: str = "polygon"
    st_exact_poses: int = 0
    st_fallback_poses: int = 0
    nut_pivot_B: tuple[float, float]
    sear_pivot_B: tuple[float, float]
    trigger_pivot_B: tuple[float, float]
    nut_poly_rel_B: list[list[float]]
    sear_poly_rel_B: list[list[float]]
    trigger_poly_rel_B: list[list[float]]
    sear_vs_nut_rings_rel_B: list[list[list[float]]] | None = None  # forked sear: what the nut meets
    slider_poly_C: list[list[float]] = Field(default_factory=list)
    trigger_curve: list[TriggerPullSample] = Field(default_factory=list)
    events: list[LatchEvent]
    frames: list[LatchFrame]
