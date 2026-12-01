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
    axle_peak_launch_N: float
    # whole run: release to the end of the run (the bolt gone for good, or 3 ms after it left)
    Tp_peak_N: float
    Tp_peak_t_ms: float
    Tp_peak_draw_mm: float
    Ts_peak_N: float
    Ts_peak_t_ms: float
    axle_peak_N: float
    axle_peak_t_ms: float
    axle_peak_draw_mm: float
    t_end_ms: float
    T_release_N: float  # per primary half at the instant of release (the nut-held state on the nock path)
    axle_release_N: float
    slack_ms: float  # total time with the string slack (tension 0), release to the end of the run
    t_first_taut_ms: float  # slack at release: the string first carries tension this long after release
    exit_partition_J: dict[str, float]  # where E_shot is when the bolt leaves
    left_in_bow_J: float  # bow kinetic + bow potential above brace + string stretch + nock/string kinetic at exit
    energy_residual_max_J: float  # |E(t) + losses - E(0)|, max over the run
    free_recoil_mps: float
    free_recoil_J: float
    bal02_v_mps: float | None = None  # BAL-02 (shot_energy, as merged) on its own path, same bolt
    bal02_diff_pct: float | None = None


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
    axle_force_xy_N: tuple[float, float]  # strings on the left axle (load on the limb tips), plan view
    axle_xy_B: tuple[float, float]
    cam_phi_deg: float
    tip_deg: float
    beta_mm: float  # string paid out by the cam per half from brace (the bow's coordinate)
    limb_xy_B: list[list[float]]  # left limb centreline, the static family's shape at this beta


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
    E_shot_J: float  # bow energy above brace at release (nut-held latched state)
    E_shot_basis: str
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
    calibration_applied: list[str]
    not_modelled: list[str]
