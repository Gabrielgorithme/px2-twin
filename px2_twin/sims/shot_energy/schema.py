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
    time_to_brace_ms: float  # closure: rigid-path time to brace; reference_2dof: time to separation
    balance_residual_J: float  # closure: 0 by construction; reference_2dof: the solution's energy drift
    method: str = "closure"  # "closure", "reference_2dof" (outside the closure's domain) or "rigid" (bound)
    closure_kept_fraction: float | None = None  # (bow KE + stretch + damping) / E from the closure, before any switch


class EnergyCase(BaseModel):
    label: str
    E_shot_J: float
    source: str  # where the energy comes from, with its provenance
    rows: list[LaunchRow]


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
    dry_fire_nock_mps: float  # simulated: elastic string, nock speed at brace with no bolt (limit of rows as bolt -> 0)
    dry_fire_rigid_bound_mps: float  # rigid string, sqrt(2 E / m0): an upper bound, not a result
    E_shot_basis: str  # what E_shot_J is: draw_force's string kink at the latched x, not the as-built nut
    E_shot_range_J: list[float]  # [low, high] at E 35 over the open string and nut cases (docs section 2)
    energy_cases: list[EnergyCase]  # 154 / 250 / 400 gr at each energy case
    rows: list[LaunchRow]
    rigid_upper_bound: list[LaunchRow]
    efficiency_needed_for_floor: float
    waiting_for: str
