"""Pydantic v2 contracts for PX2 Digital Twin state, CAD snapshots, and outputs."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, model_serializer

Provenance = Literal["assumed", "simulated", "measured"]
CheckStatus = Literal["PASS", "WARN", "FAIL"]


class CheckResult(BaseModel):
    id: str
    sim: str
    name: str
    value: float | str | bool
    limit: float | str | bool | None = None
    unit: str = ""
    margin: float | None = None
    status: CheckStatus
    validation_level: Provenance = "simulated"
    fix_id: str | None = None
    note: str = ""


# ---- Layer 1: Read-only CAD Snapshot ----

class ArcSeg(BaseModel):
    center: tuple[float, float]
    radius: float
    a0_deg: float
    a1_deg: float


class LineSeg(BaseModel):
    p0: tuple[float, float]
    p1: tuple[float, float]


class CamGeometry(BaseModel):
    primary_fixed_cam: tuple[float, float]
    primary_arcs: list[ArcSeg]
    primary_flat: LineSeg
    secondary_fixed_cam: tuple[float, float]
    secondary_arcs: list[ArcSeg]
    primary_track_z_B: float = 25.51
    secondary_track_z_B: float = 21.29
    axle_z_B: float = 23.279


class LimbCadGeometry(BaseModel):
    clamp_B: tuple[float, float] = (-286.43, 72.74)
    clamp_angle_deg: float = 15.0
    free_length_mm: float = 182.0
    axle_offset_local: tuple[float, float] = (40.0, 7.76)
    base_width_mm: float = 25.0
    base_thickness_mm: float = 5.0
    z_centres_B: list[float] = Field(default_factory=lambda: [42.5, 4.3])


class CadPoseRef(BaseModel):
    axle_B: tuple[float, float]
    phi_deg: float
    pin_x_B: float | None = None


class LatchCadGeometry(BaseModel):
    """Latch polygons & pivots stored in canonical Body XZ frame B."""

    nut_pivot_cad_B: tuple[float, float] = (-185.99, 16.0)
    nut_pivot_sim_B: tuple[float, float] = (-185.99, 17.0)
    sear_pivot_B: tuple[float, float]
    trigger_pivot_B: tuple[float, float]
    nut_poly_rel: list[list[float]]       # relative to nut pivot, in B axes (x forward, z up)
    sear_poly_rel: list[list[float]]      # relative to sear pivot, in B axes
    trigger_poly_rel: list[list[float]]   # relative to trigger pivot, in B axes
    slider_poly_C: list[list[float]]      # carriage outline around rear pin, in C frame
    bush_upper_plate_C: list[list[float]] # trimmed bushing relative to old upper pin in C frame
    bush_lower_track_C: list[list[float]] # rear bushing relative to rear pin in C frame
    bush_upper_track_N: list[list[float]] = Field(default_factory=list) # trimmed bushing in upper-track frame (N)
    bush_lower_track_N: list[list[float]] = Field(default_factory=list) # rear bushing in lower-track frame (N)
    step_pin_lower_B: tuple[float, float]
    step_pin_upper_C: tuple[float, float] # old D1 in C frame at STEP pose
    step_string_B: tuple[float, float]


class CadSnapshot(BaseModel):
    version: str = "2026-11-29_baseline"
    source_note: str = ""
    cam: CamGeometry
    limb: LimbCadGeometry
    load_pose: CadPoseRef
    preload_pose: CadPoseRef
    secondary_post_B: tuple[float, float] = (-188.187, 27.677)
    hook_pin_y_B: float = 5.352
    hook_pin_r_mm: float = 1.5
    plate_outer_C: list[list[float]]
    plate_holes_C: list[list[list[float]]] = Field(default_factory=list)
    legacy_stations_Y: dict[str, Any] = Field(default_factory=dict)
    latch: LatchCadGeometry


# ---- Layer 2: Tunable Design Specification ----

class LimbsStringsSpec(BaseModel):
    # Defaults are the picked build's limb (LIMB-CLEAN, 12-10): 30 x 5 full-width stadium strip, no rip
    # (str03_pick_camD_30x5, CAD-Z 12-07). Every preset states both fields; none relies on these defaults.
    limb_width_mm: float = 30.0
    limb_thickness_mm: float = 5.0
    limbs_per_cam: int = 2
    E_GPa: float = 35.0
    E_provenance: Provenance = "assumed"
    # Section formulas: px2_twin/core/sections.py. 'scaled_25mm' and 'ripped_one_edge' (CORE-08, a 25 mm
    # stadium strip ripped to width) are kept for the frozen and history presets only.
    section_mode: Literal["scaled_25mm", "stadium", "rectangular", "ripped_one_edge"] = "stadium"
    delta_Lp_mm: float = 20.0
    delta_Ls_mm: float = 0.0
    secondary_post_B: tuple[float, float] = (-188.187, 27.677)
    # LIMB-TWIN (coordinator 12-17, option a): the limb root draw_force runs on. 'rigid' = the clamp at B with the
    # 11-29 snapshot's tip (the default, bit-identical to before); 'crown_tpu' = STR-10's two-support root on the
    # f_R300e crown with the pre-squeezed TPU pad (E 30 MPa assumed) and the CAD tip grip (free 212, axle 10 mm), the
    # model LIMB-PATH drew the limbs from (px2_twin/sims/draw_force/sim.py twin_root_option).
    root_model: Literal["rigid", "crown_tpu"] = "rigid"
    # STRETCH-ON (Gabriel 12-22 "what's needed for the twin to be accurate"): the strings' stiffness EA (N) while they are
    # drawn slowly. None = strings of fixed length (the default, bit-identical to before). With a value every draw_force
    # solve of the design lets the strings stretch (draw_force/stretch.py, lengths true at brace); the shot runs on that
    # same draw curve, its own EA (shot_dynamics ea_n) acting on what the string moves away from it.
    string_ea_draw_N: float | None = None

    def limb_E_label(self) -> str:
        """The limb modulus in a note, as this build labels it (TWIN-LABELS-2). Text only: no number depends on it."""
        if self.E_provenance != "measured":
            return f"limb E {self.E_provenance} (preset)"
        if self.E_GPa != 35.0:  # another value comes from a calibration, not from the 12-09 bench test
            return f"limb E {self.E_GPa:g} GPa, measured (source in the run's calibration items)"
        w, t = self.limb_width_mm, self.limb_thickness_mm
        own = "" if (w, t) == (25.0, 5.0) else f"; the {w:g} x {t:g} limb has no test of its own"
        return f"limb E 35 GPa, measured on a 25 x 5 blank{own}"


class CarriageSpec(BaseModel):
    zR: float = 6.0
    zF: float = 17.0
    dx: float = 20.0
    hx: float = -2.8
    zs: float = 25.5
    qx: float = 0.0
    qz: float = 0.0
    has_closer_rod: bool = True
    closer_rod_C: tuple[float, float] = (5.32, 11.0)
    rear_stop_x_B: float = -183.52


class PlatesSlidersSpec(BaseModel):
    t_mid_mm: float = 4.0
    t_out_mm: float = 2.0
    mid_outer_y_mm: float = 7.5
    out_inner_y_mm: float = 10.5
    out_bore_outer_y_mm: float = 14.5
    mid_bore_inner_y_mm: float = 4.5
    plate_y_band: tuple[float, float] = (8.1, 10.0)
    t_midarm_mm: float = 3.0
    midarm_gap_half_mm: float = 0.5
    slider_flat_mm: float = 3.0
    slider_across_flats_mm: float = 4.1
    slider_bore_mm: float = 3.0
    slot_width_mm: float = 4.2
    slot_wall_clearance_mm: float = 0.05
    E_slider_MPa: float = 3500.0
    dowel_d_mm: float = 3.0
    dowel_E_MPa: float = 210000.0
    K_uneven: float = 1.1
    pin_bending_a_mm: float = 1.8
    mu: float = 0.2
    use_legacy_y_stations: bool = False


class LeverSpec(BaseModel):
    pivot_B: tuple[float, float] = (-229.89, 6.0)
    crank_radius_mm: float = 85.0
    midarm_length_mm: float = 126.75
    grip_radius_mm: float = 228.96
    usable_angle_deg: float = 112.0
    max_cad_angle_deg: float = 135.0


class StowSpec(BaseModel):
    Rc_mm: float = 17.0
    arc_deg: float = 104.0
    overshoot_zone_mm: float = 400.0
    zmax_mm: float = 23.0
    lever_tip_x_B: float = 0.0
    lever_top_z_B: float = -2.4
    cad_lever_tip_x_B: float = 1.9
    cad_lever_top_z_B: float = -0.65
    # TWIN-COCK: x of the front stow-curve centre as machined in the body plates (the CAD's), when it is not where
    # the sim's rule puts it (catch + carriage.dx, from the simulated brace). The front slot is a fixed cut: with a
    # brace that moved since the plates were laid out, the carriage runs along the straight slots from the catch to
    # the top of the curve, then down it. None = the rule (every result before is unchanged).
    arc_centre_x_B: float | None = None


class LatchSpec(BaseModel):
    nut_pivot_B: tuple[float, float] = (-185.99, 17.0)
    mu: float = 0.15
    # TRIG-CHK1: sear-trigger friction when it differs from the nut-sear one (DESIGN_LOCK 3: oil allowed on the
    # sear-trigger contact, rejected on the nut-sear contact). None = mu at both contacts (every result before).
    mu_st: float | None = None
    travel_max_mm: float = 40.0
    rear_curve_enabled: bool = False
    nut_th_min_deg: float = -15.0
    nut_th_max_deg: float = 46.0
    closer_offset_B: tuple[float, float] = (0.0, 0.0)
    trigger_finger_radius_mm: float = 38.0
    trigger_spring_torque_Nmm: float = 30.0
    sear_spring_torque_Nmm: float = 15.0
    nut_material_E_MPa: float = 71000.0
    nut_sear_contact_radius_mm: float = 1.0
    nut_thickness_mm: float | None = None  # None -> legacy 2*(mid_outer - t_mid) - 0.5; CAD NutV2 is 6.8
    profile_spec_file: str | None = None
    bolt_groove_width_mm: float = 6.0
    bolt_nock_tang_width_mm: float = 6.0
    bolt_groove_floor_z_B: float = 22.5
    nut_yield_MPa: float = 503.0
    nut_material_name: str = "7075-T6"
    sear_material_name: str = "4140 steel"

    @model_serializer(mode="wrap")
    def _drop_unset_mu_st(self, handler):
        """mu_st is written only when set, so presets and design hashes made before TRIG-CHK1 are unchanged."""
        d = handler(self)
        if isinstance(d, dict) and d.get("mu_st", 0.0) is None:
            d.pop("mu_st")
        return d


class DesignTarget(BaseModel):
    """A named design target: the value a design aims for, beside (never instead of) a fail limit.

    Exceeding a target gives a WARN row (px2_twin/core/targets.py); the fail limit keeps its own row.
    The same type carries the other named values of LimitsSpec that need a source and a provenance
    (lever_rear_stop_cap, lever_pivot_bolt_onset); their `note` says how the row uses them.
    To replace a target (e.g. a fatigue-derived strain), change `value`, `source` and `provenance`
    here, in one place, or override `limits.<name>.value` in a new preset.
    """

    value: float
    unit: str
    provenance: Provenance = "assumed"
    source: str
    note: str = ""


def _hand_force_target() -> DesignTarget:
    return DesignTarget(
        value=100.0,
        unit="N",
        provenance="assumed",
        source="ops/NORTH_STAR.md sec. 4, 'Cocking hand force: about 100 N, at the lever grip' (default)",
        note="Governs design. The fail limit stays hand_force_limit_N 150 N (check carriage_hand_force). "
        "Grip point: lever.grip_radius_mm, itself assumed (no grip feature in the CAD).",
    )


def _limb_strain_target() -> DesignTarget:
    return DesignTarget(
        value=1.0,
        unit="%",
        provenance="assumed",
        source="ops/NORTH_STAR.md sec. 4, 'Limb strain at full draw: 1.0 %' (default; may be relaxed or "
        "tightened with fatigue evidence by the supervisor)",
        note="Fail limit stays limb_strain_fail_pct 1.5 %, warn 1.2 % (check draw_force strain row). "
        "Fatigue evidence: docs/strings/fatigue.md (STR-05, merged) gives 0.77 % (0.40-1.23) for 1e5 cycles, "
        "free span, factor 10 on life, assumed (literature), an upper bound at the limb root.",
    )


def _lever_rear_stop_cap() -> DesignTarget:
    return DesignTarget(
        value=140.0,
        unit="deg",
        provenance="assumed",
        source="CAD_CHANGES_2026-11-29.md sec. 1: 'Gabriel chose to cap the crank at 140 deg' (a document, "
        "his choice as recorded on 2026-11-29; R 86.4 / L 125.4 were solved for alpha 140 at the rear stop)",
        note="FAIL bound of the row lever_rear_stop_angle, next to lever.max_cad_angle_deg 135 (unchanged), "
        "not instead of it: WARN above 135 up to and including this cap, FAIL above it "
        "(SUP decision 2026-12-01 05:45). Whether 140 replaces 135 is an open question for Gabriel.",
    )


def _lever_pivot_bolt_onset() -> DesignTarget:
    return DesignTarget(
        value=141.5,
        unit="deg",
        provenance="assumed",
        source="CAD_CHANGES_2026-11-29.md sec. 1: 'From about 141.5 deg it hits the HandleSwivel pivot bolt "
        "(M4x30-6 at x -304.7, z -36.9)' (a document; 'about', not a CAD read)",
        note="Not a status bound. The row lever_rear_stop_angle prints the margin to it. CAD-04 measures the "
        "clearance in today's CAD.",
    )


class LimitsSpec(BaseModel):
    w300_static_limit_MPa: float = 60.0
    flank_pressure_target_MPa: float = 30.0
    pin_bending_limit_MPa: float = 500.0
    hand_force_limit_N: float = 150.0
    limb_strain_warn_pct: float = 1.2
    limb_strain_fail_pct: float = 1.5
    crank_min_reach_margin_mm: float = 1.0
    latch_max_interf_mm: float = 0.05
    # Design targets (CORE-02): beside the fail limits above, which are unchanged.
    hand_force_target: DesignTarget = Field(default_factory=_hand_force_target)
    limb_strain_target: DesignTarget = Field(default_factory=_limb_strain_target)
    # Lever opening at the rear stop (CORE-02 rework): named values beside lever.max_cad_angle_deg 135.
    lever_rear_stop_cap: DesignTarget = Field(default_factory=_lever_rear_stop_cap)
    lever_pivot_bolt_onset: DesignTarget = Field(default_factory=_lever_pivot_bolt_onset)


class SolverSpec(BaseModel):
    draw_step_mm: float = 0.5
    elastica_rk4_steps: int = 60
    cam_polyline_step_mm: float = 0.025
    carriage_samples: int = 300
    beam_dy_mm: float = 0.025
    stow_steps: int = 360
    latch_travel_step_mm: float = 0.05
    latch_frame_spacing_mm: float = 0.5
    latch_trigger_step_deg: float = 0.25    # trigger-pull increment during creep / sear break
    latch_convergence_check: bool = True    # re-run latch at half travel AND half trigger step (R14)


class DesignSpec(BaseModel):
    name: str = "frozen_2026_11_29"
    description: str = ""
    limbs_strings: LimbsStringsSpec = Field(default_factory=LimbsStringsSpec)
    carriage: CarriageSpec = Field(default_factory=CarriageSpec)
    plates_sliders: PlatesSlidersSpec = Field(default_factory=PlatesSlidersSpec)
    lever: LeverSpec = Field(default_factory=LeverSpec)
    stow: StowSpec = Field(default_factory=StowSpec)
    latch: LatchSpec = Field(default_factory=LatchSpec)
    limits: LimitsSpec = Field(default_factory=LimitsSpec)
    solver: SolverSpec = Field(default_factory=SolverSpec)


# ---- Layer 3: Physical Calibration Data ----

class CalibrationItem(BaseModel):
    """One calibration value, handed to its consumer exactly in this shape (CORE-03).

    ``provenance`` and ``source`` have no default: a value that does not say what it is
    is refused, never labelled ``measured`` by default. ``unit`` is optional; a consumer
    that knows the item's unit refuses a different one. Applied by px2_twin.core.calibration
    (docs/core/calibration.md).
    """

    model_config = ConfigDict(extra="forbid")

    value: Any
    provenance: Provenance
    source: str = Field(min_length=1)
    unit: str | None = None


class CalibrationData(BaseModel):
    """Layer 3. Empty = no calibration: the engine runs exactly as without it.

    ``items`` keys: a registered design item (``limbs_strings.E_GPa``, ``plates_sliders.mu``,
    ``latch.mu``; list in px2_twin.core.calibration.DESIGN_ITEMS) or ``<sim>.<item>`` for an
    item a simulation reads itself (``shot_energy.cam_mass``). The three ``measured_*`` fields
    are the original short form: each is a ``measured`` value of the matching design item and
    needs its source in ``sources`` under the field name.
    """

    model_config = ConfigDict(extra="forbid")

    measured_E_GPa: float | None = None
    measured_slot_mu: float | None = None
    measured_latch_mu: float | None = None
    latch_physical_tested: bool = False
    notes: str = ""
    sources: dict[str, str] = Field(default_factory=dict)
    items: dict[str, CalibrationItem] = Field(default_factory=dict)


# ---- Unified Twin Output ----

class TwinResult(BaseModel):
    preset_name: str
    design: DesignSpec
    cad_version: str
    sims: dict[str, dict[str, Any]]
    checks: list[CheckResult]
    summary: dict[str, Any]
    timings_ms: dict[str, float]
    cache_hits: dict[str, bool]
