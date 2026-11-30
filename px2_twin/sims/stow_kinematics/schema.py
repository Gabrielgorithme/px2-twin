"""Pydantic output schema for stow_kinematics simulation."""

from __future__ import annotations

from pydantic import BaseModel


class StowSample(BaseModel):
    progress: float  # 0 = catch (upright), 1 = stowed
    rear_pin_x_B: float
    rear_pin_z_B: float
    tilt_deg: float
    front_pin_x_B: float
    front_pin_z_B: float
    closer_rod_x_B: float
    closer_rod_z_B: float
    string_seat_x_B: float
    string_seat_z_B: float
    lever_joint_B: tuple[float, float]
    plate_to_string_clr_mm: float


class StowKinematicsOutput(BaseModel):
    catch_rear_pin_x_B: float
    front_arc_center_B: tuple[float, float]
    front_arc_radius_mm: float
    front_arc_deg: float
    stowed_tilt_deg: float
    stowed_rear_pin_x_B: float
    rear_pin_travel_past_catch_mm: float
    stowed_front_pin_B: tuple[float, float]
    stowed_closer_rod_B: tuple[float, float]
    stowed_top_z_B: float
    min_return_clearance_mm: float
    min_return_clearance_at: float
    crank_reach_margin_mm: float
    front_slot_min_z_B: float
    slot_bottom_min_z_under_lever_B: float
    exact_front_outer_wall_radius_mm: float
    exact_front_arc_widening_mm: float
    legacy_sagitta_widening_mm: float
    closer_branch_min_radius_mm: float | None
    closer_branch_max_widening_mm: float | None
    plate_local_with_bridge_C: list[list[float]]
    samples: list[StowSample]
