"""Output schema of the shot_energy simulation (BAL-02 energy-balance launch model). Frame B, J, m/s, g, mm, N."""

from __future__ import annotations

from pydantic import BaseModel


class LaunchRow(BaseModel):
    bolt_gr: float
    bolt_g: float
    v_mps: float
    v_fps: float
    KE_bolt_J: float
    efficiency: float
    KE_string_exit_J: float
    KE_bow_retained_J: float
    KE_bow_retained_by_term_J: dict[str, float]
    E_string_stretch_J: float
    E_string_damping_J: float
    E_left_in_bow_J: float
    T_peak_N: float | None  # primary string, per half, on the way to brace; None on the rigid bound
    time_to_brace_ms: float
    balance_residual_J: float


class ShotEnergyOutput(BaseModel):
    provenance: str
    latched_string_x_B: float
    latched_source: str
    s_release_mm: float
    E_shot_J: float
    E_full_draw_J: float
    U_brace_J: float
    ea_N: float
    zeta: float
    m0_g: float
    dry_fire_nock_mps: float
    rows: list[LaunchRow]
    rigid_upper_bound: list[LaunchRow]
    efficiency_needed_for_floor: float
    waiting_for: str
