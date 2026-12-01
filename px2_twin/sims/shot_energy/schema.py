"""Output schema of the shot_energy simulation (BAL-02 energy-balance launch model). Frame B, J, m/s, g, mm."""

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
    s_decouple_mm: float
    time_to_decouple_ms: float
    Tp_dyn_at_decouple_N: float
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
    kappa: float
    m0_g: float
    dry_fire_nock_mps: float
    rows: list[LaunchRow]
    rigid_upper_bound: list[LaunchRow]
    waiting_for: str
