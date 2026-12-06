"""Canonical Body frame (B) coordinate transformations for PX2.

All units are mm, deg/rad.
Body frame B = PX2.SLDASM world in the Load configuration:
  +X forward (shooting direction), +Y LeftCam / Limb-1 side, +Z up.
"""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np

# STR-MODEL note (coordinator 12-04, CAD-GND): PX2 is grounded on frame B (mate FrameB_X) and Preload now sits at
# frame B like Load, so a Preload read of today's CAD needs no shift. This 5.24 mm offset applies only to the old Run 1
# reads (Preload snapshots and handoff numbers taken before CAD-GND); the value is kept for them.
P_TO_B_X_OFFSET = 5.24
DEFAULT_NUT_ORIGIN_B = (-185.99, 17.0)
SLOTMASTER_X_OFFSET = 235.887


def _as_array_2d(pts: np.ndarray | Iterable[Iterable[float]] | Iterable[float]) -> tuple[np.ndarray, bool]:
    arr = np.asarray(pts, dtype=float)
    if arr.ndim == 1:
        if arr.shape[0] != 2:
            raise ValueError(f"Expected 2D point, got shape {arr.shape}")
        return arr[None, :], True
    if arr.ndim != 2 or arr.shape[1] != 2:
        raise ValueError(f"Expected (N, 2) array, got shape {arr.shape}")
    return arr, False


def _restore(arr: np.ndarray, was_1d: bool) -> np.ndarray:
    return arr[0] if was_1d else arr


# ---- P (Preload-config world) <-> B (Body frame) ----

def p_to_b(x_p: float | np.ndarray, y_p: float | np.ndarray = 0.0, z_p: float | np.ndarray = 0.0):
    """Convert Preload-world coordinates to Body frame B (x_B = x_P + 5.24)."""
    x_b = np.asarray(x_p, dtype=float) + P_TO_B_X_OFFSET
    if np.ndim(x_p) == 0 and np.ndim(y_p) == 0 and np.ndim(z_p) == 0:
        return float(x_b), float(y_p), float(z_p)
    return x_b, np.asarray(y_p, dtype=float), np.asarray(z_p, dtype=float)


def b_to_p(x_b: float | np.ndarray, y_b: float | np.ndarray = 0.0, z_b: float | np.ndarray = 0.0):
    """Convert Body frame B coordinates to Preload-world P (x_P = x_B - 5.24)."""
    x_p = np.asarray(x_b, dtype=float) - P_TO_B_X_OFFSET
    if np.ndim(x_b) == 0 and np.ndim(y_b) == 0 and np.ndim(z_b) == 0:
        return float(x_p), float(y_b), float(z_b)
    return x_p, np.asarray(y_b, dtype=float), np.asarray(z_b, dtype=float)


def p_xz_to_b(pts: np.ndarray | Iterable) -> np.ndarray:
    """Convert 2D (x_P, z_P) point(s) to Body XZ (x_B, z_B)."""
    arr, was_1d = _as_array_2d(pts)
    out = arr.copy()
    out[:, 0] += P_TO_B_X_OFFSET
    return _restore(out, was_1d)


def b_xz_to_p(pts: np.ndarray | Iterable) -> np.ndarray:
    """Convert Body XZ (x_B, z_B) point(s) to Preload (x_P, z_P)."""
    arr, was_1d = _as_array_2d(pts)
    out = arr.copy()
    out[:, 0] -= P_TO_B_X_OFFSET
    return _restore(out, was_1d)


# ---- N (Nut latch simulator frame) <-> B (Body XZ) ----

def n_to_b(
    x_n: float | np.ndarray,
    y_n: float | np.ndarray,
    nut_origin_b: tuple[float, float] = DEFAULT_NUT_ORIGIN_B,
):
    """Convert latch simulator N (x rearward, y up) to Body XZ (x forward, z up)."""
    ox, oz = nut_origin_b
    x_b = ox - np.asarray(x_n, dtype=float)
    z_b = oz + np.asarray(y_n, dtype=float)
    if np.ndim(x_n) == 0 and np.ndim(y_n) == 0:
        return float(x_b), float(z_b)
    return x_b, z_b


def b_to_n(
    x_b: float | np.ndarray,
    z_b: float | np.ndarray,
    nut_origin_b: tuple[float, float] = DEFAULT_NUT_ORIGIN_B,
):
    """Convert Body XZ (x forward, z up) to latch simulator N (x rearward, y up)."""
    ox, oz = nut_origin_b
    x_n = ox - np.asarray(x_b, dtype=float)
    y_n = np.asarray(z_b, dtype=float) - oz
    if np.ndim(x_b) == 0 and np.ndim(z_b) == 0:
        return float(x_n), float(y_n)
    return x_n, y_n


def n_pts_to_b(pts_n: np.ndarray | Iterable, nut_origin_b: tuple[float, float] = DEFAULT_NUT_ORIGIN_B) -> np.ndarray:
    """Convert 2D (x_N, y_N) point(s) to Body XZ (x_B, z_B)."""
    arr, was_1d = _as_array_2d(pts_n)
    ox, oz = nut_origin_b
    out = np.empty_like(arr)
    out[:, 0] = ox - arr[:, 0]
    out[:, 1] = oz + arr[:, 1]
    return _restore(out, was_1d)


def b_pts_to_n(pts_b: np.ndarray | Iterable, nut_origin_b: tuple[float, float] = DEFAULT_NUT_ORIGIN_B) -> np.ndarray:
    """Convert Body XZ (x_B, z_B) point(s) to latch simulator N (x_N, y_N)."""
    arr, was_1d = _as_array_2d(pts_b)
    ox, oz = nut_origin_b
    out = np.empty_like(arr)
    out[:, 0] = ox - arr[:, 0]
    out[:, 1] = arr[:, 1] - oz
    return _restore(out, was_1d)


# ---- C (Carriage local frame, origin=rear pin, upright) <-> B (Body XZ) ----

def c_to_b(
    pts_c: np.ndarray | Iterable,
    rear_pin_x: float,
    rear_pin_z: float = 6.0,
    tilt_rad: float = 0.0,
) -> np.ndarray:
    """Convert carriage-local C points (x forward, z up) to Body XZ."""
    arr, was_1d = _as_array_2d(pts_c)
    c, s = math.cos(tilt_rad), math.sin(tilt_rad)
    rot_t = np.array([[c, s], [-s, c]], dtype=float)
    out = arr @ rot_t + np.array([rear_pin_x, rear_pin_z], dtype=float)
    return _restore(out, was_1d)


def b_to_c(
    pts_b: np.ndarray | Iterable,
    rear_pin_x: float,
    rear_pin_z: float = 6.0,
    tilt_rad: float = 0.0,
) -> np.ndarray:
    """Convert Body XZ points to carriage-local C (x forward, z up)."""
    arr, was_1d = _as_array_2d(pts_b)
    c, s = math.cos(tilt_rad), math.sin(tilt_rad)
    rot = np.array([[c, -s], [s, c]], dtype=float)
    shifted = arr - np.array([rear_pin_x, rear_pin_z], dtype=float)
    out = shifted @ rot
    return _restore(out, was_1d)


# ---- Latch-local carriage frame (x rearward, y up) <-> C (x forward, z up) ----

def latch_local_to_c(pts_l: np.ndarray | Iterable) -> np.ndarray:
    """Convert latch-local carriage points (x rearward, y up) to C (x forward, z up)."""
    arr, was_1d = _as_array_2d(pts_l)
    out = arr.copy()
    out[:, 0] = -out[:, 0]
    return _restore(out, was_1d)


def c_to_latch_local(pts_c: np.ndarray | Iterable) -> np.ndarray:
    """Convert C (x forward, z up) to latch-local carriage points (x rearward, y up)."""
    arr, was_1d = _as_array_2d(pts_c)
    out = arr.copy()
    out[:, 0] = -out[:, 0]
    return _restore(out, was_1d)


# ---- Cam local frame <-> B (Body XY) ----

def cam_to_b(pts_cam: np.ndarray | Iterable, axle_xy: tuple[float, float] | np.ndarray, phi_deg: float) -> np.ndarray:
    """Convert LeftCam pitch-curve coordinates to Body XY (+Y side)."""
    arr, was_1d = _as_array_2d(pts_cam)
    rad = math.radians(phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    # p_B = A + px * (c, s) + py * (-s, c)
    rot_t = np.array([[c, s], [-s, c]], dtype=float)
    out = arr @ rot_t + np.asarray(axle_xy, dtype=float)
    return _restore(out, was_1d)


def b_to_cam(pts_b: np.ndarray | Iterable, axle_xy: tuple[float, float] | np.ndarray, phi_deg: float) -> np.ndarray:
    """Convert Body XY (+Y side) to LeftCam local coordinates."""
    arr, was_1d = _as_array_2d(pts_b)
    rad = math.radians(phi_deg)
    c, s = math.cos(rad), math.sin(rad)
    rot = np.array([[c, -s], [s, c]], dtype=float)
    out = (arr - np.asarray(axle_xy, dtype=float)) @ rot
    return _restore(out, was_1d)


# ---- SliderBody_SlotMaster sketch frame <-> B (Body XZ) ----

def slotmaster_to_b(x_sm: float | np.ndarray, y_sm: float | np.ndarray):
    """Convert SliderBody_SlotMaster Top Plane sketch (x, y) to Body XZ (x_B, z_B)."""
    x_b = np.asarray(x_sm, dtype=float) - SLOTMASTER_X_OFFSET
    z_b = np.asarray(y_sm, dtype=float)
    if np.ndim(x_sm) == 0 and np.ndim(y_sm) == 0:
        return float(x_b), float(z_b)
    return x_b, z_b


def b_to_slotmaster(x_b: float | np.ndarray, z_b: float | np.ndarray):
    """Convert Body XZ (x_B, z_B) to SliderBody_SlotMaster Top Plane sketch (x, y)."""
    x_sm = np.asarray(x_b, dtype=float) + SLOTMASTER_X_OFFSET
    y_sm = np.asarray(z_b, dtype=float)
    if np.ndim(x_b) == 0 and np.ndim(z_b) == 0:
        return float(x_sm), float(y_sm)
    return x_sm, y_sm
