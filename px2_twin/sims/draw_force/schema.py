"""Pydantic output schema for draw_force simulation."""

from __future__ import annotations

from pydantic import BaseModel


class DrawPoint(BaseModel):
    pin_x_B: float
    string_x_B: float
    draw_mm: float
    hook_N: float
    Tp_N: float
    Ts_N: float
    Fx_N: float
    Fy_N: float
    axle_xy: tuple[float, float]
    phi_deg: float
    dp_mm: float
    ds_mm: float
    sigma_MPa: float
    strain_pct: float
    U_J: float
    tip_deg: float
    u_primary: tuple[float, float]
    u_secondary: tuple[float, float]
    primary_tangent_xy: tuple[float, float]
    secondary_tangent_xy: tuple[float, float]
    limb_xy: list[list[float]]
    # STR-09 (audit STR-01.1 O1): bending + membrane strain. strain_pct above stays bending only.
    axial_clamp_N: float | None = None  # compression (+) carried by the limbs of one cam at the clamp
    strain_total_pct: float | None = None  # max over s of |M| t/2/(EI) + |N|/(EA), E-free
    # STR-09 rework: y of the centre of the string's kink arc at this point, i.e. what holds the string
    kink_y_B: float | None = None
    kink_r_mm: float | None = None  # STR-SEAT: radius of that kink arc (string centreline)


class BraceState(BaseModel):
    x_B: float
    Tp_N: float
    Ts_N: float
    Fx_N: float
    Fy_N: float
    axle_xy: tuple[float, float]
    phi_deg: float
    dp_mm: float
    ds_mm: float
    sigma_MPa: float
    strain_pct: float
    U_J: float
    tip_deg: float
    primary_tangent_xy: tuple[float, float]
    secondary_tangent_xy: tuple[float, float]
    limb_xy: list[list[float]]
    axial_clamp_N: float | None = None
    strain_total_pct: float | None = None


class DrawForceOutput(BaseModel):
    Lp0_mm: float
    Ls0_mm: float
    Lp_mm: float
    Ls_mm: float
    EI_2limbs_Nmm2: float
    brace: BraceState
    points: list[DrawPoint]  # ordered from brace/front toward full draw (or sorted by draw_mm ascending)
    peak_hook_N: float
    stored_energy_J: float
    work_hook_J: float
    work_energy_diff_J: float
    peak_strain_pct: float
    peak_sigma_MPa: float
    stroke_mm: float
    cam_rotation_deg: float
    cam_primary_local_xy: list[list[float]]
    cam_secondary_local_xy: list[list[float]]
    # STR-09: over-travel past full draw, up to the rear-stop string position. Kept out of `points` so
    # that every result defined at full draw (peak, stored energy, stroke, checks, downstream sims) is
    # unchanged. Sorted by draw_mm ascending.
    # Rework (audit STR-09.1): `points` has the string bent at `kink_y_B` = snapshot hook_pin_y_B, the CAD
    # Load kink that defines the string length (a string-on-the-nut pose of the 2026-11-29 CAD). In an
    # engine run the over-travel has the string on the carriage hooks, bent at `overtravel_kink_y_B` =
    # outer face of plates_sliders.plate_y_band (assumed bearing edge, worse end of the band). Its first
    # entry is then the hook-held state AT full-draw string x, which differs from points[-1].
    overtravel_points: list[DrawPoint] = []
    overtravel_end_string_x_B: float | None = None  # requested end (most rearward rear-stop string x)
    overtravel_note: str = ""
    kink_y_B: float | None = None  # where the string bends in `points`
    overtravel_kink_y_B: float | None = None  # where it bends in `overtravel_points`
    string_length_kink_y_B: float | None = None  # kink y of the pose that fixes Lp0 (never changes)
    # STR-12 rework (audit STR-12.1 finding 1): the draw with the string on the carriage hooks, brace to full
    # draw, at the string x of every entry of `points` (same string lengths), bent at `hook_kink_y_B` (the
    # over-travel's holder). This is the curve the hand drives while cocking; `points` is the string bent at
    # the CAD Load kink. Its last entry is the same state as overtravel_points[0]. Sorted by draw_mm
    # ascending. Empty when solve_at_string_x is given a kink_y (then `points` are on that holder).
    hook_points: list[DrawPoint] = []
    hook_note: str = ""
    hook_kink_y_B: float | None = None
    # STR-SEAT (px2_twin.core.string_seat): arc radius of the string centreline at the holder of `points` and of the
    # hook-held lists (hook_points, overtravel_points). None in outputs from before STR-SEAT (= hook_pin_r_mm).
    kink_r_mm: float | None = None
    overtravel_kink_r_mm: float | None = None
