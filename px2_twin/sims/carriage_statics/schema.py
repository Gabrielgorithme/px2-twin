"""Pydantic output schema for carriage_statics simulation."""

from __future__ import annotations

from pydantic import BaseModel


class CarriagePoint(BaseModel):
    draw_mm: float
    string_x_B: float
    xR_B: float
    F_N: float
    C_N: float
    N1_N: float
    N2_N: float
    hand_N: float
    p1_MPa: float
    p2_MPa: float
    sb1_MPa: float
    sb2_MPa: float
    lever_joint_B: tuple[float, float]
    lever_angle_deg: float
    u_coupler: tuple[float, float]
    jam: bool


class CarriageStaticsOutput(BaseModel):
    flank_area_per_pin_mm2: float
    points: list[CarriagePoint]
    worst_flank_MPa: float
    worst_flank_at_draw_mm: float
    worst_bend_MPa: float
    worst_hand_N: float
    worst_N_abs_N: float
    worst_C_N: float
    full_draw_lever_deg: float
    jam_detected: bool
    # STR-12: from full draw to the rear stop. Every field above is over the old range (brace to the rear pin
    # at full draw) and unchanged. `overtravel_points` is solved on draw_force's `overtravel_points`, i.e. with
    # the string on the hook plates (bent at `overtravel_kink_y_B`), NOT on the 517 N `points` curve: its first
    # entry is at the full-draw carriage position with the hook-held force, which differs from points[-1].
    # Do not join the two lists into one curve. Sorted by draw_mm ascending; the last entry is the rear stop.
    overtravel_points: list[CarriagePoint] = []
    overtravel_kink_y_B: float | None = None  # where the string bends in overtravel_points (draw_force)
    overtravel_note: str = ""
    rear_stop: CarriagePoint | None = None  # = overtravel_points[-1], rear pin at carriage.rear_stop_x_B
    rear_stop_string_x_B: float | None = None  # rear_stop_x_B + carriage.hx
    rear_stop_lever_deg: float | None = None
    worst_flank_overtravel_MPa: float | None = None  # max over overtravel_points
    worst_bend_overtravel_MPa: float | None = None
    worst_hand_overtravel_N: float | None = None
    worst_N_abs_overtravel_N: float | None = None
    worst_C_overtravel_N: float | None = None
    jam_overtravel: bool | None = None
    # Limb strain over the same range (draw_force overtravel_points up to the rear stop), E-free
    overtravel_strain_pct: float | None = None  # bending, max
    overtravel_strain_at_string_x_B: float | None = None
    overtravel_strain_total_pct: float | None = None  # bending + membrane, max
    # STR-12 rework (audit STR-12.1 finding 1): brace -> full draw with the string on the carriage hooks, the
    # curve the hand drives while cocking (draw_force `hook_points`, bent at `hook_kink_y_B`), on the same
    # samples as `points`. Its last entry is the full-draw state on the hooks, the same as overtravel_points[0].
    # `points` stays on draw_force's `points` (string bent at the CAD Load kink, y 5.352), unchanged.
    hook_points: list[CarriagePoint] = []
    hook_kink_y_B: float | None = None
    hook_note: str = ""
    worst_hand_hook_N: float | None = None  # max over hook_points
    # Hand-force peak over the whole travel, brace -> rear stop, on ONE holder (the hooks): hook_points then
    # overtravel_points. None when either list is missing or they are not on the same holder (see the note).
    hand_peak_whole_travel_N: float | None = None
    hand_peak_xR_B: float | None = None
    hand_peak_draw_mm: float | None = None
    hand_peak_list: str | None = None  # "hook_points" or "overtravel_points"
    hand_peak_kink_y_B: float | None = None
    hand_peak_note: str = ""
