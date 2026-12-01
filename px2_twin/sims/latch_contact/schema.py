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
    sear_break_deg: float | None
    # sear-trigger contact used by the pull statics: "exact" (tail dowel circle on the blade's true lines and arcs,
    # every pose), "polygon" (faceted outlines), "mixed" (some poses fell back to polygons: another feature touched
    # first); with the pose counts
    st_contact_model: str = "polygon"
    st_exact_poses: int = 0
    st_fallback_poses: int = 0
    # nut-sear contact used by the pull statics (TRIG-11): "exact" (nose cross dowel circle on the nut catch
    # blade's true face line, catch edge break and insert end), "polygon", "mixed"; with the pose counts
    ns_contact_model: str = "polygon"
    ns_exact_poses: int = 0
    ns_fallback_poses: int = 0
    # outline export the run used (TRIG-11): refinement factor of the generator's export (1 = the committed spec
    # file or the CAD polygons) and where the outlines came from
    export_facet_k: float = 1
    export_source: str = "cad snapshot"
    # corner measure (TRIG-11): the export it is read on (CORNER_EXPORT_K, chord tolerance / k^2) and its values
    # before the check rounds them: R1 / R3 at latch (nut-sear, sear-trigger to the trigger blade), and the worst
    # R4 (sear-trigger) / R1 (nut-sear) over the latched frame and the D10 window, as latch_corner_contact reads them
    corner_export_facet_k: float = 1
    corner_export_source: str = "cad snapshot"
    corner_R1_latch_mm: float | None = None
    corner_R3_latch_mm: float | None = None
    corner_R4_mm: float | None = None
    corner_R1_window_mm: float | None = None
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
