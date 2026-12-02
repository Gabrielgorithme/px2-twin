"""STR-15: the cam tracks as the part has them (CAD-11) and the swap into draw_force."""

from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np

import px2_twin.sims.draw_force.sim as DF
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt import cad_grooves as cg
from px2_twin.sims.string_opt import cad_grooves_study as st


def test_tracks_have_the_snapshot_lengths_and_ends():
    g = cg.load_grooves()
    p = cg.cad_primary_points(0.01, g=g)
    c = cg.cad_cable_points(0.01, g=g)
    lp = float(np.hypot(*np.diff(p, axis=0).T).sum())
    lc = float(np.hypot(*np.diff(c, axis=0).T).sum())
    assert math.isclose(lp, g["primary"]["length_to_groove_end"], abs_tol=2e-3)  # 108.264
    assert math.isclose(lc, g["cable"]["length_to_last_seated"], abs_tol=2e-3)  # 69.073
    assert np.allclose(p[-1], g["primary"]["end_point"], atol=2e-3)  # groove end (-0.6867, 18.3618)
    assert math.isclose(g["cable"]["R5_seated_end_deg"], 148.798)  # not the sweep end 166.119
    assert np.allclose(p[0], g["primary"]["fixed_point"], atol=1e-3)


def test_primary_is_the_twin_curve_up_to_the_R6_end_and_not_after():
    cam = load_snapshot().cam
    (p, s, _), _ = cg.build_cad_polylines(cam, 0.05)
    a33, a6 = cam.primary_arcs
    fl = cam.primary_flat
    inside = s <= 63.733

    def dist_twin(q, sv):
        if sv < 51.836:
            return abs(math.hypot(q[0] - a33.center[0], q[1] - a33.center[1]) - a33.radius)
        if sv < 58.715:
            return abs(q[0] - fl.p0[0])
        return abs(math.hypot(q[0] - a6.center[0], q[1] - a6.center[1]) - a6.radius)

    assert max(dist_twin(q, sv) for q, sv in zip(p[inside], s[inside])) < 1e-3  # rounding of the twin's centres
    # 5 mm past the R6 end the CAD track is on the straight, 0.5 mm off the twin's R6 circle and beyond
    q = p[np.searchsorted(s, 63.733 + 5.0)]
    assert math.hypot(q[0] - a6.center[0], q[1] - a6.center[1]) - a6.radius > 0.5


def test_tracks_are_convex_and_smooth():
    cam = load_snapshot().cam
    (_, _, tp), (_, _, tc) = cg.build_cad_polylines(cam, 0.05)
    for tau, sign in ((tp, -1.0), (tc, 1.0)):
        h = np.degrees(np.arctan2(tau[:, 1], tau[:, 0]))
        dh = (np.diff(h) + 180.0) % 360.0 - 180.0
        assert np.all(sign * dh > -0.1)  # one turning direction (0.05 deg chord lag at the R6/straight joint)
        assert np.abs(dh).max() < 1.0  # G1: no corner
    assert math.isclose(abs(float(np.sum((np.diff(np.degrees(np.arctan2(tp[:, 1], tp[:, 0]))) + 180) % 360 - 180))),
                        90.0 + (180.0 - 132.0789) + (132.0789 + 21.794), abs_tol=0.3)  # less half a chord at each end


def test_swap_is_scoped_and_turns_the_memo_off():
    assert DF._module_pristine()
    with cg.cad_track():
        assert DF._build_cam_polylines is not cg._TWIN_BUILDER
        assert not DF._module_pristine()
    assert DF._build_cam_polylines is cg._TWIN_BUILDER and DF._module_pristine()
    with cg.cad_track("twin", "twin"):
        assert DF._module_pristine()


def test_leave_point_is_located_on_the_right_segment():
    g = cg.load_grooves()
    seg = g["primary"]["segments"][3]  # the 23.046 straight
    mid = (np.array(seg["p0"]) + np.array(seg["p1"])) / 2.0
    state = SimpleNamespace(primary_tangent_xy=tuple(mid), axle_xy=(0.0, 0.0), phi_deg=0.0,
                            secondary_tangent_xy=(-3.8771 + 28.0, -0.4287))
    r = cg.primary_leave(state, g)
    assert r["name"] == "straight" and r["past_R6_groove_end"] and r["dist_mm"] < 1e-5
    assert math.isclose(r["s_mm"], 63.733 + 23.0462 / 2.0, abs_tol=2e-3)
    c = cg.cable_leave(state, g)
    assert c["name"] == "R28" and abs(c["angle_about_R28_deg"]) < 1e-9 and not c["past_R28_end"]
    # rotated cam: the same cam point seen in B
    ph = 30.0
    rot = np.array([[math.cos(math.radians(ph)), -math.sin(math.radians(ph))],
                    [math.sin(math.radians(ph)), math.cos(math.radians(ph))]])
    ax = np.array([-150.0, 60.0])
    st2 = SimpleNamespace(primary_tangent_xy=tuple(ax + rot @ mid), axle_xy=tuple(ax), phi_deg=ph)
    assert math.isclose(cg.primary_leave(st2, g)["s_mm"], r["s_mm"], abs_tol=1e-9)


def test_todays_build_is_the_same_on_both_tracks_and_stays_in_the_R6_groove():
    """STR-11 build on the nut at the latch: the wrap stays on R6 above 132.079 deg, so the CAD grooves change
    nothing but the rounding of the twin's centres."""
    cad = load_snapshot()
    d = load_preset(st.PRESET)
    res = {}
    for tr in ("twin", "cad"):
        with st._track_ctx(tr):
            out, pr = DF.SIM.solve_at_string_x(d, cad, [st.LATCHED_X], kink_y=st.NUT_KINK_Y,
                                               length_kink_y=st.BUILD_LENGTH_KINK_Y)
        res[tr] = (out, pr[0])
    (o1, p1), (o2, p2) = res["twin"], res["cad"]
    assert abs(p2.hook_N - p1.hook_N) < 0.01 and abs(p2.U_J - p1.U_J) < 1e-3
    w = st.wrap_summary(o2, [p2])
    assert not w["primary_passes_132_079"] and w["primary_min_angle_about_R6_deg"] > 150.0
    assert not w["cable_passes_R28_end"]
