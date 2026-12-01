"""STR-02 second rework (audit STR-02.2): primary track from the CAD mesh, absolute cable length, own-side rule."""

from __future__ import annotations

import math

import numpy as np
import pytest

import px2_twin.sims.draw_force.sim as DF
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.string_opt import map_report as mr
from px2_twin.sims.string_opt import mesh_track as mt
from px2_twin.sims.string_opt.sweep import (
    OWN_SIDE_Y_MIN,
    POST0,
    PRI_R6_MESH_END_DEG,
    SEC_R28_END_DEG,
    ref_cable_length,
    solve_case,
)
from px2_twin.sims.string_opt.sweep_stages import NO_REFERENCE_ANCHORS

MAX_FILL_TWIN = dict(dLp=50.89, post=(-107.5, 45.0), ls_abs=73.56)  # the 0.373 point of the second issue


def test_track_file_is_what_the_mesh_shows():
    t = mt.load_track()
    assert t["provenance"].startswith("assumed")
    assert math.isclose(t["r6_end_deg"], 131.8, abs_tol=0.1)
    assert math.isclose(t["flat_len_mm"], 23.0, abs_tol=0.1)
    assert math.isclose(t["corner_bottom_r_mm"], 6.5, abs_tol=0.05) and t["corner_fit_residual_mm"] < 0.05
    # the flat is tangent to the R6 arc where the groove ends
    assert abs(t["flat_dir_deg"] - t["r6_tangent_dir_at_end_deg"]) < 0.5


def test_track_file_reproduces_from_the_mesh():
    pytest.importorskip("trimesh")
    if not mt.MESH_STL.exists():
        pytest.skip("CAD export mesh not present")
    new, old = mt.read_from_mesh(), mt.load_track()
    for k in ("r6_end_deg", "flat_len_mm", "flat_dir_deg", "corner_bottom_r_mm", "corner_sweep_deg"):
        assert math.isclose(new[k], old[k], rel_tol=1e-9), k


def test_mesh_polyline_is_the_twin_polyline_inside_the_groove_and_smooth_after():
    cam = load_snapshot().cam
    (p, s, tau), (q, _, _) = mt.build_mesh_polylines(cam, 0.025)
    (p0, s0, _), (q0, _, _) = mt._TWIN_BUILDER(cam, 0.025)
    assert np.array_equal(q, q0)  # cable track untouched
    c6 = np.array(cam.primary_arcs[1].center)
    ang = np.degrees(np.arctan2(*(p0 - c6).T[::-1])) % 360.0
    on6 = np.isclose(np.hypot(*(p0 - c6).T), 6.0, atol=1e-6) & (s0 > 33.0 * math.pi / 2 + 6.0)
    n_same = int(np.sum(~(on6 & (ang < PRI_R6_MESH_END_DEG))))
    assert n_same > 2000 and np.array_equal(p[:n_same], p0[:n_same])
    # no kink: the heading turns by less than 0.5 deg between consecutive segments, everywhere
    h = np.degrees(np.arctan2(tau[:, 1], tau[:, 0]))
    assert np.abs((np.diff(h) + 180.0) % 360.0 - 180.0).max() < 0.5
    # the mesh track is longer than the twin's (flat 23 mm instead of 7.3 mm of R6 arc) and no wider
    assert s[-1] > s0[-1] + 10.0
    assert np.hypot(*p.T).max() <= np.hypot(*p0.T).max() + 1e-9


def test_track_switch_is_local_and_restored():
    twin = DF._build_cam_polylines
    with pytest.raises(RuntimeError):
        with mt.primary_track("mesh"):
            assert DF._build_cam_polylines is not twin
            raise RuntimeError("solver failed")
    assert DF._build_cam_polylines is twin
    with pytest.raises(ValueError):
        with mt.primary_track("other"):
            pass


def test_frozen_build_is_the_same_on_both_tracks():
    # today's build leaves the cam at 151 deg at the least: inside the groove, where the tracks are one curve
    a, b = solve_case(20.0, 0.0, POST0), solve_case(20.0, 0.0, POST0, track="mesh")
    assert a["pri_leave_min_deg"] > PRI_R6_MESH_END_DEG
    for k in ("peak_N", "stored_J", "fill", "brace_x", "strain_pct", "cam_rot_deg"):
        assert math.isclose(a[k], b[k], rel_tol=1e-9), k
    assert mr.track_ok(a) and mr.track_ok(b)


def test_long_primary_build_changes_on_the_mesh_track_and_the_twin_row_is_rejected():
    a = solve_case(MAX_FILL_TWIN["dLp"], None, MAX_FILL_TWIN["post"], ls_abs=MAX_FILL_TWIN["ls_abs"])
    b = solve_case(MAX_FILL_TWIN["dLp"], None, MAX_FILL_TWIN["post"], ls_abs=MAX_FILL_TWIN["ls_abs"], track="mesh")
    assert math.isclose(a["fill"], 0.3733, abs_tol=0.0005) and a["pri_leave_brace_deg"] < PRI_R6_MESH_END_DEG
    assert math.isclose(b["fill"], 0.319, abs_tol=0.002)  # audit STR-02.2 F1: 0.3187
    assert math.isclose(b["brace_x"], -40.1, abs_tol=0.3) and math.isclose(a["brace_x"], -59.4, abs_tol=0.3)
    ra = dict(a, cam_clear_mm=10.0, catch_ok=True)
    assert not mr.track_ok(ra) and mr.reject(ra, 5.0, 1.2) == "primary_track" and not mr.feasible(ra, 5.0, 1.2)
    rb = dict(b, cam_clear_mm=10.0, catch_ok=True)
    assert mr.track_ok(rb) and mr.reject(rb, 5.0, 1.2) != "primary_track"
    # a twin row with no leaving angle recorded is not confirmed either
    assert not mr.track_ok(dict(ra, pri_leave_brace_deg=None, pri_leave_full_deg=None))


def test_absolute_cable_length_is_the_same_solve():
    a = solve_case(20.0, -10.0, (-150.0, 10.0))
    b = solve_case(20.0, None, (-150.0, 10.0), ls_abs=a["Ls_mm"])
    for k in ("peak_N", "stored_J", "fill", "brace_x", "strain_pct", "Ls_mm"):
        assert math.isclose(a[k], b[k], rel_tol=1e-9), k
    assert math.isclose(b["dLs_rel_mm"], -10.0, abs_tol=1e-6)


def test_anchor_without_a_load_pose_reference_solves_with_an_absolute_length():
    post = (-180.0, -40.0)
    assert post in NO_REFERENCE_ANCHORS
    assert solve_case(29.17, 0.0, post)["status"] == "no_reference"
    r = solve_case(29.17, None, post, ls_abs=200.70, track="mesh")
    assert r["status"] == "ok" and r["dLs_rel_mm"] is None
    # audit STR-02.2 F2: 25.07 J at 517 N, and the cable leaves the R28 arc far from its end
    assert math.isclose(517.0 * r["fill"] * r["stroke_mm"] / 1000.0, 25.07, abs_tol=0.03)
    assert r["sec_leave_max_deg"] < SEC_R28_END_DEG - 5.0
    assert r["min_Ts_N"] > 0.0 and r["min_Tp_N"] > 0.0


def test_the_forty_anchors_are_the_ones_without_a_reference():
    cad = load_snapshot()
    assert len(NO_REFERENCE_ANCHORS) == len(set(NO_REFERENCE_ANCHORS)) == 40
    for a in NO_REFERENCE_ANCHORS:
        with pytest.raises(ValueError):
            ref_cable_length(a, cad)
    assert ref_cable_length((-135.0, 20.0), cad) > 0.0  # a neighbour that has one


def test_own_side_uses_the_knob_radius():
    # plate outer face y 12.50 + CableKnob with its cable R 9.0
    assert OWN_SIDE_Y_MIN == 21.5
    assert not mr.ANCHOR_SETS["own"](dict(post_y=20.0)) and not mr.ANCHOR_SETS["own"](dict(post_y=21.49))
    assert mr.ANCHOR_SETS["own"](dict(post_y=21.5)) and mr.ANCHOR_SETS["own"](dict(post_y=27.677))
    assert not mr.ANCHOR_SETS["own235"](dict(post_y=21.5)) and mr.ANCHOR_SETS["own235"](dict(post_y=23.5))


def test_width_capped_scales_peak_and_energy_together():
    # audit STR-02.2 O4: a limb at the width cap that peaks below 517 N is also a build
    r = dict(solve_case(20.0, 0.0, POST0), cam_clear_mm=10.0, catch_ok=True)
    full = mr.best_width_capped([r], 5.0, 1.2, wmax=30.0)
    assert math.isclose(full["peak_N"], 517.0, rel_tol=1e-9) and math.isclose(full["width_mm"], 20.0, abs_tol=0.01)
    capped = mr.best_width_capped([r], 5.0, 1.2, wmax=15.0)
    k = 15.0 / full["width_mm"]
    assert math.isclose(capped["peak_N"], 517.0 * k, rel_tol=1e-9)
    assert math.isclose(capped["energy_J"], full["energy_J"] * k, rel_tol=1e-9)
    assert capped["width_mm"] == 15.0 and math.isclose(capped["fill"], full["fill"], rel_tol=1e-12)
    # the other tests are kept: strain 1.009 % fails the 1.0 % cap, a post inside the cam fails
    assert mr.best_width_capped([r], 5.0, 1.0, wmax=30.0) is None
    assert mr.best_width_capped([dict(r, cam_clear_mm=-0.1)], 5.0, 1.2, wmax=30.0) is None


def test_flat_radius_limit_is_the_one_over_r_extrapolation():
    keys = ("fill_factor", "stored_energy_J", "stroke_mm", "brace_x_B", "peak_hook_N", "cam_rotation_deg")

    def run(radius):  # a quantity that goes as a + b / R
        return dict(inputs=dict(flat_radius=radius), metrics={k: 2.0 + 30.0 / (radius or 400.0) for k in keys})

    details = {"pick": run(None), "flat | pick | flat radius 1600": run(1600.0), "flat | pick | flat radius 6400": run(6400.0),
               "flat | other | flat radius 200": run(200.0)}  # 'other' has no base run: ignored
    t = mr.flat_radius_table(details)
    assert list(t) == ["pick"] and list(t["pick"]["runs"]) == ["400", "1600", "6400"]
    assert all(math.isclose(t["pick"]["limit"][k], 2.0, abs_tol=1e-12) for k in keys)


def test_committed_map_keeps_no_row_on_the_arc_the_cam_does_not_have():
    import csv
    from pathlib import Path

    path = Path(__file__).resolve().parents[3] / "docs" / "strings" / "map_sweep.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    valid = [r for r in rows if r["valid_1.0_w30"] == "True"]
    assert len(valid) > 500
    for r in valid:
        on_shown_track = r["track"] == "mesh" or (float(r["pri_leave_brace_deg"]) >= PRI_R6_MESH_END_DEG
                                                   and float(r["pri_leave_full_deg"]) >= PRI_R6_MESH_END_DEG)
        assert on_shown_track and r["status"] == "ok" and float(r["strain_t5_pct"]) <= 1.0
        assert float(r["width517_t5_mm"]) <= 30.0 and float(r["brace_x"]) <= -38.01 and float(r["cam_clear_mm"]) >= 0.0
    assert not any(r["status"] == "no_tangent" for r in rows)
    solved = {(float(r["post_x"]), float(r["post_y"])) for r in rows if r["status"] in ("ok", "cam_rotation", "slack")}
    assert all(a in solved for a in NO_REFERENCE_ANCHORS)  # F2: every one of the 40 anchors has a solution
    # the cable never reaches the end of its track in any solved row that recorded it
    assert max(float(r["sec_leave_max_deg"]) for r in rows if r["sec_leave_max_deg"] != "") < SEC_R28_END_DEG
