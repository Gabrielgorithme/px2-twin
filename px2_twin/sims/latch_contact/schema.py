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
    # TRIG-12 (docs/trigger_v3/pull_model.md): pull_model is the model F_trigger_N comes from: the largest pull of every
    # model while the simulated string seat is not the CAD's (contact arm vs the design's cad_seat arm, 25.0831 - nut pivot z, TRIG-23; string off the
    # floor; TRIG-14), else the larger of statics and statics_cad_seat. N_ns_N / N_st_N are the force envelope of the
    # held pose: the largest over the four friction senses and those models (stress checks read these). F_models_N:
    # finger force of every model at r_finger: statics (retained physics: string torque from the solved string
    # contact), statics_cad_seat (CAD NutV2 groove arm), statics_flat (string arm 8.5, TRIG-01 as merged), legacy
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
    # TRIG-20 (Gabriel's decision A): distance along the true flat from the exact contact point to the nearer
    # tangent point where an edge break starts, on the generator's features (held trigger-pull frames on the exact
    # contact only), and where it was read ("<feature>:<end>", end p1 / p0 of the flat, off_flat = 0 on the break)
    corner_true_ns_mm: float | None = None
    corner_true_ns_at: str | None = None
    corner_true_st_mm: float | None = None
    corner_true_st_at: str | None = None
    # STR-HAND: the hand-over model (px2_twin.core.string_handover) at this frame's carriage pose: which supports touch
    # the string, its tension and the force each carries (x, N), the string's torque on the nut (+ = opening, N.mm).
    # `holder` above stays this sim's own 2D contact flag (the first touch of its string point).
    handover_phase: str | None = None
    contact_set: list[str] | None = None
    string_Tp_N: float | None = None
    F_carriage_string_N: float | None = None
    F_nut_string_N: float | None = None
    nut_string_torque_Nmm: float | None = None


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
    min_midarm_gap_mm: float | None = None      # least gap of the nut to the midarm's plate, < 0 = overlap; None = no midarm in this latch
    min_midarm_gap_at_mm: float | None = None   # carriage travel where it is least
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
    # TRIG-12 rework: whether the simulated string seat is the CAD's (sim.seat_is_cad), and the latched force envelope
    # (largest N_ns, N_st over friction senses and governing models, with where each comes from) that latched_N_ns_N,
    # latched_N_st_N and the Hertz row read
    string_seat_is_cad: bool | None = None
    latched_force_envelope: dict[str, float | str | bool] = Field(default_factory=dict)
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
    # TRIG-20 (Gabriel's decision A, 2026-12-01): the measure the corner_R* values and latch_corner_contact use, per
    # contact: "true_feature" (distance along the true flat to the edge-break tangent point; R1 / R3 at the
    # trigger-pull frame at 0 deg) or "vertex" (nearest convex-corner vertex of the CORNER_EXPORT_K export, specs
    # without features). The vertex measure is reported beside it in every run (corner_vertex_*), with the body whose
    # vertex governed.
    corner_measure_R1: str | None = None
    corner_measure_R3_R4: str | None = None
    corner_vertex_R1_latch_mm: float | None = None
    corner_vertex_R3_latch_mm: float | None = None
    corner_vertex_R4_mm: float | None = None
    corner_vertex_R1_window_mm: float | None = None
    corner_vertex_R1_body: str | None = None
    corner_vertex_R4_body: str | None = None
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
    handover: dict | None = None  # STR-HAND: the hand-over table (px2_twin.core.string_handover.HandoverModel.table)
