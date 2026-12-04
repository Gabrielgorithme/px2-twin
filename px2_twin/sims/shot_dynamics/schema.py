"""Output of the time-domain shot model (BAL-03). Frame B: mm, N, J, deg; time in s (timeline) or ms."""

from __future__ import annotations

from pydantic import BaseModel


class ShotRow(BaseModel):
    """One shot, from sear release to the bolt's departure (and on to the end of the run for the peaks)."""

    bolt_gr: float
    bolt_g: float
    v_bolt_mps: float  # dry fire: nock speed at brace
    v_bolt_fps: float
    KE_bolt_J: float
    efficiency: float  # KE_bolt / E_shot
    t_exit_ms: float  # time of the (last) separation after release; dry fire: nock at brace
    exit_draw_mm: float  # nock draw at departure, 0 = brace, + rearward
    separations: int
    # launch: while the bolt is on the string (dry fire: to brace). Per primary half / per cable / per axle.
    Tp_peak_launch_N: float
    Tp_peak_launch_draw_mm: float
    Ts_peak_launch_N: float
    axle_peak_launch_N: float  # load of the cam on its axle pin (see axle_peak_N)
    # whole run: release to the end of the run (the bolt gone for good, or 3 ms after it left). These run maxima are
    # loads (audit BAL-03.2 F2: since the bow mass is referred to beta from the kinematics, mu(beta) is smooth through
    # brace and the pre-brace jolt of the first two builds is gone; the run maxima converge with draw_force's step).
    # Each is the larger of the stroke peak and the stop peak below; peak_phase says which.
    Tp_peak_N: float
    Tp_peak_t_ms: float
    Tp_peak_draw_mm: float
    Ts_peak_N: float  # cable, from the cam's moment balance (I alpha and m r x a included), per cable
    Ts_peak_t_ms: float
    axle_peak_N: float  # cam on its axle pin, run maximum: string + cable force on the cam less m_cam a_CoM (BAL-03.1 F2)
    axle_peak_t_ms: float
    axle_peak_draw_mm: float
    t_end_ms: float
    T_release_N: float  # per primary half at the instant of release (the nut-held state on the nock path)
    axle_release_N: float
    slack_ms: float  # total time with the string slack (tension 0), release to the end of the run
    t_first_taut_ms: float  # slack at release: the string first carries tension this long after release
    exit_partition_J: dict[str, float]  # where E_shot is when the bolt leaves (dry fire: at the brace crossing)
    left_in_bow_J: float  # bow kinetic + bow potential above brace + string stretch + nock/string kinetic at exit
    energy_residual_max_J: float  # |E(t) + losses - E(0)|, max over the run
    free_recoil_mps: float
    free_recoil_J: float
    bal02_v_mps: float | None = None  # BAL-02 (shot_energy, as merged) on its own path, same bolt
    bal02_diff_pct: float | None = None
    bal02_diff_same_E_pct: float | None = None  # this model's speed scaled to BAL-02's start energy (sqrt E) against BAL-02
    # audit BAL-03.1 F2, per side: string + cable force on the cam (the first build's "axle load"); the tip assembly
    # on the limb at the clamp (pin load less the tip rest's inertia); at the end of draw_force's free limb (less the
    # rigid limb tip's inertia too); the smallest cable tension of the run (> 0: the cable stays taut, the
    # cam-slaved kinematics hold; the study gives it over the whole EA x bolt sweep)
    cam_load_peak_N: float = 0.0
    cam_load_peak_launch_N: float = 0.0
    clamp_peak_N: float = 0.0
    clamp_peak_launch_N: float = 0.0
    clamp_peak_t_ms: float = 0.0
    limb_end_peak_N: float = 0.0
    Ts_min_N: float = 0.0
    at_brace: dict[str, float] = {}  # every load at the nock's brace crossing (s = 0 exactly, interpolated)
    release_loads: dict[str, float] = {}  # the same at t = 0
    # The run maximum split by where the bow is (audit BAL-03.2 F1), keys Tp, Ts, cam, pin, clamp, limb_end, each with
    # its time after release and the nock draw (mm, + rearward of brace):
    # - stroke: the bow before its first arrival at brace. Holds the release snap: with the nock narrower than the
    #   nut the string is slack at release and snaps taut about 1 ms later, nock 145 mm behind brace; with heavy
    #   bolts and stiff strings the snap is the largest clamp, pin and cable load of the shot. Its height rests on an
    #   instant release and a string whose mass is lumped at the nock (string waves: BAL-11; nut dynamics: TRIG).
    # - stop: the bow at or past brace, where the string stops the limbs and cams.
    # Quote max(stroke, stop) = the run maximum, with peak_phase / the matching t and draw for where it occurs.
    stop_peaks: dict[str, float] = {}
    stop_peaks_t_ms: dict[str, float] = {}
    stop_peaks_draw_mm: dict[str, float] = {}
    stroke_peaks: dict[str, float] = {}
    stroke_peaks_t_ms: dict[str, float] = {}
    stroke_peaks_draw_mm: dict[str, float] = {}
    peak_phase: dict[str, str] = {}  # per key: 'stroke' or 'stop', whichever holds the run maximum
    end_partition_J: dict[str, float] = {}  # where E_shot is at the end of the run (exit_partition_J: at exit)


class TimelineSample(BaseModel):
    """One instant of the shot for the cycle timeline (cycle contract section 8). Left side; the right side
    is its mirror in y."""

    time_s: float
    nock_B: tuple[float, float, float]  # string at the nock (x, y = kink, z = the latched string z)
    bolt_x_B: float  # nock end of the bolt
    v_bolt_mps: float
    contact: bool
    Tp_N: float  # per primary half
    Ts_N: float  # per cable
    pin_load_xy_N: tuple[float, float]  # left cam on its axle pin (strings on the cam less the cam's inertia), plan view
    strings_on_cam_xy_N: tuple[float, float]  # primary + cable on the left cam
    clamp_load_xy_N: tuple[float, float]  # left tip assembly on the limb at the clamp (pin load less the tip rest's inertia)
    axle_xy_B: tuple[float, float]
    cam_phi_deg: float
    tip_deg: float
    beta_mm: float  # string paid out by the cam per half from brace (the bow's coordinate)
    limb_xy_B: list[list[float]]  # left limb centreline, the static family's shape at this beta
    # TWIN-5 (additive, default None = not exported by an older run). What the model already uses at this beta and did
    # not export: the unit directions it applies Tp and Ts along (u_primary: cam tangent point toward the nock;
    # u_secondary: cam tangent point toward the cable post; family columns, held at their brace value past brace),
    # and, like limb_xy_B, the static family's tangent points and limb stress/strain at this beta (linear between
    # family points, the brace value past brace).
    u_primary_xy: tuple[float, float] | None = None
    u_secondary_xy: tuple[float, float] | None = None
    primary_tangent_xy_B: tuple[float, float] | None = None
    secondary_tangent_xy_B: tuple[float, float] | None = None
    limb_sigma_MPa: float | None = None
    limb_strain_pct: float | None = None
    # TWIN-CHK (additive, default None = not exported by an older run): the nock's own speed, forward positive, the
    # model's history column v_nock_mps (model.py simulate). Equal to v_bolt_mps while the bolt is on the string; in a
    # dry fire (no bolt) the only speed there is, which v_bolt_mps (0) did not carry.
    v_nock_mps: float | None = None


class ShotDynamicsOutput(BaseModel):
    provenance: str
    model: str
    nock_kink_y_B: float
    nock_kink_source: str
    string_length_kink_y_B: float | None  # None: the preset's string (draw_force's default)
    Lp_mm: float
    Ls_mm: float
    latched_string_x_B: float
    latched_source: str
    E_shot_J: float  # bow energy above brace at release: the nut-held latched state (see E_shot_basis)
    E_shot_basis: str
    E_shot_nut_held: bool  # False only if the nut probe failed (the basis then says what was used)
    nut_kink_y_B: float  # where the nut holds the string (kink-arc centre y)
    nut_kink_source: str
    E_energy_balance_J: float | None  # BAL-02's start energy (shot_energy, draw_force's 5.352 kink), for the comparison
    E_nock_path_at_latch_J: float  # what the nock-path family holds at the same x (static)
    ea_N: float
    zeta: float
    rail_mu: float
    limb_loss: float
    dt_us: float
    crossbow_mass_g: float
    crossbow_mass_source: str
    wrap_table: dict[str, float | int | str | None]
    Uc_residual_J: float  # bow potential of the model against draw_force's U along the family
    rows: list[ShotRow]
    dry_fire: ShotRow
    timeline_bolt_gr: float
    timeline: list[TimelineSample]
    # TWIN-5: the dry fire's timeline (no bolt), same decimation; it ends with the last 10 us record before the nock's
    # brace crossing, where simulate() stops a dry fire (the crossing itself is dry_fire.t_exit_ms / at_brace).
    dry_fire_timeline: list[TimelineSample] = []
    calibration_applied: list[str]
    not_modelled: list[str]
