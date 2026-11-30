"""Tests for canonical Body frame (B) coordinate transformations."""

from __future__ import annotations

import math

import numpy as np

from px2_twin.core.frames import (
    b_pts_to_n,
    b_to_c,
    b_to_cam,
    b_to_n,
    b_to_p,
    b_to_slotmaster,
    c_to_b,
    c_to_latch_local,
    cam_to_b,
    latch_local_to_c,
    n_pts_to_b,
    n_to_b,
    p_to_b,
    slotmaster_to_b,
)


def test_p_to_b_roundtrip():
    xb, yb, zb = p_to_b(-235.13, 0.0, 6.0)
    assert math.isclose(xb, -229.89, abs_tol=1e-6)
    xp, yp, zp = b_to_p(xb, yb, zb)
    assert math.isclose(xp, -235.13, abs_tol=1e-6)
    assert yp == 0.0 and zp == 6.0


def test_n_to_b_cad_landmarks():
    # Sear pivot N(9.103, -2.687) -> B(-195.093, 14.313)
    sx, sz = n_to_b(9.103, -2.687)
    assert math.isclose(sx, -195.093, abs_tol=1e-3)
    assert math.isclose(sz, 14.313, abs_tol=1e-3)

    # Trigger pivot N(29.9, -11.0) -> B(-215.89, 6.00)
    tx, tz = n_to_b(29.9, -11.0)
    assert math.isclose(tx, -215.89, abs_tol=1e-3)
    assert math.isclose(tz, 6.0, abs_tol=1e-3)

    # Roundtrip batch
    pts_n = np.array([[0.0, 0.0], [9.103, -2.687], [29.9, -11.0]])
    pts_b = n_pts_to_b(pts_n)
    pts_n_back = b_pts_to_n(pts_b)
    assert np.allclose(pts_n, pts_n_back, atol=1e-9)

    nx, ny = b_to_n(tx, tz)
    assert math.isclose(nx, 29.9, abs_tol=1e-9)
    assert math.isclose(ny, -11.0, abs_tol=1e-9)


def test_c_to_b_and_latch_local():
    # String seat C(-2.8, 19.5) at catch rear pin (-35.21, 6.0), tilt=0 -> B(-38.01, 25.5)
    seat_b = c_to_b([-2.8, 19.5], rear_pin_x=-35.21, rear_pin_z=6.0, tilt_rad=0.0)
    assert np.allclose(seat_b, [-38.01, 25.5], atol=1e-6)

    # Nose-down tilt (-55.1 deg) roundtrip
    tilt = math.radians(-55.1)
    pts_c = np.array([[-2.8, 19.5], [20.0, 11.0], [5.32, 11.0]])
    pts_b = c_to_b(pts_c, rear_pin_x=-19.18, rear_pin_z=6.0, tilt_rad=tilt)
    pts_c_back = b_to_c(pts_b, rear_pin_x=-19.18, rear_pin_z=6.0, tilt_rad=tilt)
    assert np.allclose(pts_c, pts_c_back, atol=1e-9)

    # Latch local x rearward <-> C x forward
    c_pt = latch_local_to_c([-5.32, 11.0])
    assert np.allclose(c_pt, [5.32, 11.0])
    assert np.allclose(c_to_latch_local(c_pt), [-5.32, 11.0])


def test_cam_and_slotmaster_transforms():
    axle = (-69.259, 47.317)
    phi = 79.92
    pts = np.array([[0.439, -32.507], [-32.561, 7.372]])
    w = cam_to_b(pts, axle, phi)
    back = b_to_cam(w, axle, phi)
    assert np.allclose(pts, back, atol=1e-9)

    xb, zb = slotmaster_to_b(235.887, 17.0)
    assert math.isclose(xb, 0.0, abs_tol=1e-9)
    assert math.isclose(zb, 17.0, abs_tol=1e-9)
    xsm, ysm = b_to_slotmaster(xb, zb)
    assert math.isclose(xsm, 235.887, abs_tol=1e-9)
    assert math.isclose(ysm, 17.0, abs_tol=1e-9)
