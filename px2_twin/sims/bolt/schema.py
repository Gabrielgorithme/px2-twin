"""Output of the bolt plugin (BAL-08). Frame B: mm, N, MPa, J, g; speeds m/s."""

from __future__ import annotations

from pydantic import BaseModel


class Interface(BaseModel):
    """One value the bolt has to fit, read from the CAD or from an upstream simulation."""

    name: str
    value: float
    unit: str
    provenance: str  # "CAD" (read), "simulated" or "assumed"
    source: str


class StringAtNock(BaseModel):
    """Where the string bears on the nock's rear face, at one point of the stroke (BAL-08 audit #1 F1).

    The face is flat in z, so the string's z there is its free z (latch_contact at the latch, the CAD string
    plane after release) unless the BoltGuide wall tops lift it: then it is the lowest cord-centre z that clears
    the guide along the string's path near the nock."""

    stroke_mm: float  # nock travel from the latch
    string_x_B: float
    axis_z_B: float  # bolt axis at the nock (trough bottom + OD/2 at the nock's x)
    z_guide_B: float | None  # lowest string centre z that clears the guide as drawn; None: no guide under the string
    z_band_B: tuple[float, float]  # string centre z at the nock, guide as drawn: free band lifted to z_guide
    z_band_walls_cut_B: tuple[float, float]  # the same with the walls cut below the string (CAD-1796133406)
    binds_at_xy_B: tuple[float, float] | None  # where on its plan path the string bears on the guide


class NockDesign(BaseModel):
    """The flat-tang nock, common to the three bolts. All dimensions assumed (BAL-08 design)."""

    thickness_mm: float  # y, the width the string bears on
    height_mm: float  # z
    length_mm: float  # x, from its rear face to the full shaft
    plan_end_radius_mm: float  # full round in plan: the string bends over this radius
    centre_y_B: float  # = groove centre
    rear_face_x_B: float  # at the latch, on the string's front
    z_band_B: tuple[float, float]  # tang bottom and top at its rear end
    kink_y_sharp_B: float  # half the thickness: draw_force's kink if the end were square
    kink_y_equivalent_B: float  # sharp-corner kink with the same string length as the round end (latched state)
    nut_kink_y_B: float  # draw_force's kink of the string on the nut claws (STR-11)
    slack_at_release_mm: float  # per half: string the nock path does not need when the nut lets go (geometric)
    slack_at_release_square_end_mm: float  # the same with a square end (corner radius 0), for comparison
    groove_width_mm: float  # CAD
    clearance_per_side_nominal_mm: float
    clearance_per_side_min_mm: float  # worst case of the stated machining bands
    clearance_per_side_min_with_position_mm: float  # and the bolt axis off the groove centre by the stated band
    fit: str
    floor_clearance_mm: float  # tang bottom corner over the R 1.5 groove floor
    string_z_band_B: tuple[float, float]  # string centre z at the latch: latch_contact, CAD sketch
    string_z_margin_mm: float  # smallest distance from a string-contact z to a tang edge (after the edge break), latch to brace, guide as drawn
    string_z_margin_latch_mm: float  # the same at the latch only
    string_offset_below_axis_mm: tuple[float, float]  # bolt axis minus string centre z at the nock, AT THE LATCH (+: string below, nose-up)
    string_lift_off_stroke_mm: float | None  # stroke at which the guide walls first lift the string above its free band
    string_crosses_axis_stroke_mm: float | None  # stroke from which the string bears above the bolt axis (walls as drawn)
    string_above_axis_over_guide_mm: tuple[float, float]  # string centre minus bolt axis, from lift-off to brace, walls as drawn (+: above, nose-down)
    string_above_axis_walls_cut_mm: tuple[float, float]  # the same, latch to brace, walls cut below the string
    lateral_play_mm: float  # trough radius minus shaft radius: the bolt's free sideways travel in the trough
    cant_groove_contact_deg: tuple[float, float, float]  # roll angle at which the tang meets a groove wall: nominal, bands, bands + position


class BoltRow(BaseModel):
    """One bolt design with its launch from the energy balance (BAL-02, shot_energy as merged)."""

    id: str
    material: str
    target_gr: float
    length_mm: float
    mass_g: float
    mass_gr: float
    mass_provenance: str
    com_from_nock_mm: float
    foc_pct: float
    tip_x_B: float
    shaft_free_length_mm: float
    # BOLT-VANES: the printed fletch (BOLT-WING option A), part of the complete bolt; assumed
    rod_mass_g: float = 0.0
    vane_mass_g: float = 0.0  # vanes + CA + saddle
    rod_foc_pct: float = 0.0  # the bare rod, for comparison
    static_margin_cal: float | None = None  # Barrowman, weaker plane, assumed
    static_margin_pct_L: float | None = None
    static_margin_body5_cal: float | None = None  # with slender-body lift at alpha 5 deg (BOLT-WING's pessimistic case)
    static_margin_body5_pct_L: float | None = None
    cg_from_tip_mm: float | None = None
    cp_from_tip_mm: float | None = None
    static_margin_provenance: str = ""
    # launch, energy balance (shot_energy.launch); simulated on assumed masses, EA and zeta, and the build's limb E
    E_shot_J: float
    v_mps: float
    v_fps: float
    KE_bolt_J: float
    efficiency: float
    method: str  # closure or reference_2dof (BAL-02's own label)
    left_in_bow_J: float
    T_peak_N: float | None  # string tension peak per half from the closure, None on reference rows
    # North Star's 65 % placeholder (assumed), for comparison only
    KE_at_65pct_J: float
    v_at_65pct_mps: float
    # hand formulas, assumed constants: for BAL-05, not checks
    euler_const_N: float  # pinned-pinned, constant load over the free shaft
    euler_linear_N: float  # load falling to 0 along the rod
    F_latch_N: float  # force on the string holder at the latch (draw_force at the latched x)
    tang_stress_MPa: float  # compression + bending from the string offset, at F_design_N
    tang_buckling_N: float  # fixed-free, about the thin direction
    yield_MPa: float
    string_shaft_clearance_mm: float  # plan, at the latch (the smallest over the stroke)
    spring_gap_mm: float  # BoltSpring underside minus the bolt top, lowest over the bolt's length (> 0: no contact)


class BoltOutput(BaseModel):
    provenance: str
    design_file: str
    interfaces: list[Interface]
    nock: NockDesign
    rows: list[BoltRow]
    E_shot_basis: str
    F_design_N: float
    string_clearance_stroke_min_mm: float
    string_clearance_cad_pose_mm: float  # on the CAD's drawn Load pose (string 20 mm shorter than the build)
    guide_over_string_mm: tuple[float, float]  # how far the BoltGuide walls reach above the free string's underside
    string_at_nock: list[StringAtNock]  # latch to brace
    spring_hump_xz_B: tuple[float, float]  # lowest point of the BoltSpring underside over the bolt
    spring_lip_bottom_z_B: float  # the upturned lead-in lip (the first version's read, for reference)
    spring_gap_mm: float  # hump minus the bolt top under it, at the latch (> 0: no contact)
    spring_string_clearance_mm: tuple[float, float]  # spring underside minus the cord top as the string passes: walls as drawn, walls cut
    E_shot_strain_pct: tuple[float, float] | None  # limb strain of the energy case: bending, with membrane (None: not the STR-11 case)
    findings: list[str]
    notes: list[str]
    # BOLT-VANES: the fletch in the bolt's local frame (mesh the twin draws, tip corners, mass), assumed; None = bare rods
    fletch: dict | None = None
    # BOLT-NOCK: where the twin draws the bolt from the payload's bolt pose (string centre): rear-face offset, rest line
    display_pose: dict | None = None
    # BOLT-NOCK: the tang's round rear end with the cross groove, bolt-local mesh (drawn as is), assumed
    tang_end: dict | None = None
