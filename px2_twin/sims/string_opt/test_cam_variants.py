"""STR-14 tests: cam proposal geometry and the draw_force cam_polylines argument."""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM, _build_cam_polylines
from px2_twin.sims.string_opt import cam_variants as cv


@pytest.fixture(scope="module")
def cad():
    return load_snapshot()


@pytest.fixture(scope="module")
def base():
    return load_preset(cv.PRESET)


def _h(seg, a_deg):
    n = (math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg)))
    return seg["r"] + seg["c"][0] * n[0] + seg["c"][1] * n[1]


def test_cable_chain_is_g1_and_follows_its_lever_law():
    h_s, h_e, a_s, a_e = 33.0, 13.0, -40.0, 15.0
    segs = cv.cable_chain(h_s, h_e, a_s, a_e)
    for s0, s1 in zip(segs[:-1], segs[1:]):
        p0 = cv._arc_end(s0["c"], s0["r"], s0["a1"])
        p1 = cv._arc_end(s1["c"], s1["r"], s1["a0"])
        assert math.hypot(p0[0] - p1[0], p0[1] - p1[1]) < 1e-9  # position continuous
        assert s0["a1"] == s1["a0"]  # same normal angle on both sides: tangent continuous
    lin = lambda a: h_s + (h_e - h_s) * (a - a_s) / (a_e - a_s)  # noqa: E731
    for seg in segs:
        lo, hi = max(seg["a0"], -65.0), min(seg["a1"], 35.0)
        for a in np.linspace(lo, hi, 7):
            assert abs(_h(seg, a) - lin(a)) < 0.25  # arcs follow the linear lever law to 0.25 mm


def test_cable_chain_matches_today_when_flat(cad):
    """A constant 25 mm lever law gives today's cable track to within 0.5 % in energy and peak."""
    base = load_preset(cv.PRESET)
    r0 = cv.solve(dict(kind="today"), base, cad, 20.0, "scaled_25mm", 20.0, 0.0)
    r1 = cv.solve(dict(kind="variant", s_p=1.0, h_s=25.0, h_e=24.0), base, cad, 20.0, "scaled_25mm", 20.0, 0.0)
    assert r0["ok"] and r1["ok"]
    assert abs(r1["peak_N"] / r0["peak_N"] - 1.0) < 0.005
    assert abs(r1["dU_J"] / r0["dU_J"] - 1.0) < 0.005


def test_cad11_primary_reproduces_today(cad, base):
    """CAD-11's primary (R6 ends at 132.079 deg, then a straight and the R8 hub) solves today's build: the
    string never leaves the R6 past 132 deg, so the result equals the twin's track to the polyline step."""
    d = cv._design(base, 20.0, "scaled_25mm", 20.0, 0.0)
    _, p2 = _build_cam_polylines(cad.cam, step=cv.STEP)
    p1_new = cv._chain_to_polyline(cv.primary_segments(1.0))
    out0, _ = SIM.solve_at_string_x(d, cad, [], length_kink_y=cv.LENGTH_KINK_Y)
    out1, _ = SIM.solve_at_string_x(d, cad, [], length_kink_y=cv.LENGTH_KINK_Y, cam_polylines=(p1_new, p2))
    assert abs(out1.peak_hook_N - out0.peak_hook_N) < 0.01
    assert abs(out1.stored_energy_J - out0.stored_energy_J) < 1e-3
    assert abs(out1.Lp0_mm - out0.Lp0_mm) < 1e-3
    assert cv.primary_segments(1.0)[2]["a1"] == pytest.approx(cv.CAD11_PRIMARY_R6_GROOVE_END_DEG)


def test_default_cam_is_bit_identical(cad, base):
    """cam_polylines=None and the snapshot's own polylines passed explicitly give the same output."""
    d = cv._design(base, 20.0, "scaled_25mm", 20.0, 0.0)
    polys = _build_cam_polylines(cad.cam, step=d.solver.cam_polyline_step_mm)
    a, _ = SIM.solve_at_string_x(d, cad, [], length_kink_y=cv.LENGTH_KINK_Y)
    b, _ = SIM.solve_at_string_x(d, cad, [], length_kink_y=cv.LENGTH_KINK_Y, cam_polylines=polys)
    assert a.model_dump() == b.model_dump()


def test_valid_rejects_slack_and_track_end():
    # rework 1: valid() now also needs the brace x (catch); the row carries one 4 mm behind the seat
    r = dict(ok=True, brace_Tp=5.0, brace_Ts=50.0, rot=90.0, W_minus_dU=0.0, dU_J=20.0,
             prim_s=[10.0, 20.0], prim_track_len=100.0, cab_s=[10.0, 20.0], cab_track_len=100.0,
             brace_x=cv.CATCH_SEAT_X_B - 4.0, catch_margin_mm=4.0)
    assert not cv.valid(r)[0]
    r.update(brace_Tp=50.0, cab_s=[10.0, 98.5])
    assert not cv.valid(r)[0]
    r.update(cab_s=[10.0, 90.0])
    assert cv.valid(r)[0]


def test_valid_rejects_a_brace_the_frozen_carriage_cannot_catch():
    """Audit STR-14.1 F1: B braced at x -31.0, 7 mm forward of the hook seat -38.01."""
    r = dict(ok=True, brace_Tp=50.0, brace_Ts=50.0, rot=90.0, W_minus_dU=0.0, dU_J=20.0,
             prim_s=[10.0, 20.0], prim_track_len=100.0, cab_s=[10.0, 20.0], cab_track_len=100.0)
    assert not cv.valid(r)[0]  # no brace x: not checked, so not valid
    for bx, ok in ((-31.0, False), (cv.CATCH_SEAT_X_B, False), (cv.CATCH_SEAT_X_B - cv.CATCH_MARGIN_MM + 0.01, False),
                   (cv.CATCH_SEAT_X_B - cv.CATCH_MARGIN_MM - 0.01, True), (-42.74, True)):
        r.update(brace_x=bx, catch_margin_mm=cv.CATCH_SEAT_X_B - bx)
        assert cv.valid(r)[0] is ok, bx


def test_cam_polylines_is_used(cad, base):
    """Audit STR-14.1 F4: fails if draw_force ignores cam_polylines. With a cable circle R17 on the axle the
    cable lever is 17.000 mm at every point of the draw (today's track gives 24-25 mm); variant A, 30 mm, dLp 51."""
    spec = dict(kind="variant", s_p=1.0, h_s=17.0, h_e=17.0)
    polys = cv.polylines(cv.primary_segments(1.0), cv.spec_cable(spec))
    d = cv._design(base, 30.0, "stadium", 51.0, 0.0)
    out, _ = SIM.solve_at_string_x(d, cad, [], length_kink_y=cv.LENGTH_KINK_Y, cam_polylines=polys)
    ds = np.array([abs(p.ds_mm) for p in out.points])
    assert np.abs(ds - 17.0).max() < 1e-3
    assert out.peak_hook_N == pytest.approx(428.11, abs=0.05)  # audit STR-14.1 F4, solved
    assert out.stored_energy_J == pytest.approx(15.970, abs=0.002)
    assert abs(out.work_energy_diff_J) < 0.01


def test_hand_on_hooks_reproduces_str12(cad, base):
    """The hook-held hand force (whole travel, string on the hook plates) equals STR-12's as-built value on the
    handoff string: 127.07 N outer face, 121.5 N inner, 84.8 N at the rear stop (E 35, mu 0.2), and is above the
    `points` value (114.0 N) it replaces."""
    polys = _build_cam_polylines(cad.cam, step=base.solver.cam_polyline_step_mm)
    h10 = cv.hand_on_hooks(base, cad, polys, 10.0, length_kink_y=None)
    h81 = cv.hand_on_hooks(base, cad, polys, 8.1, length_kink_y=None)
    assert h10["hand_peak_N"] == pytest.approx(127.07, abs=0.05)
    assert h81["hand_peak_N"] == pytest.approx(121.46, abs=0.05)
    assert h10["hand_rear_stop_N"] == pytest.approx(84.80, abs=0.05)
    assert h10["F_rear_stop_N"] == pytest.approx(611.27, abs=0.05)
    assert h10["hand_peak_in"] == "draw"


def test_cable_anchor_is_tangent_and_clear_of_the_bore():
    """F3: the lead is tangent to the circle at the fixed point and to the hub; the hub's eye keeps the wall."""
    from px2_twin.sims.string_opt import cam_report as cr

    R, a_fix = 11.0, -197.0
    states = [(np.array([0.0, -11.0]), np.array([1.0, 0.0]))]
    anc = cr.cable_anchor(R, a_fix, -15.0, states)
    p0, p1 = np.array(anc["lead"]["p0"]), np.array(anc["lead"]["p1"])
    c = np.array(anc["hub"]["centre"])
    u = (p1 - p0) / np.linalg.norm(p1 - p0)
    assert abs(p0 @ u) < 1e-3 and np.linalg.norm(p0) == pytest.approx(R, abs=1e-3)  # tangent to the circle
    assert np.linalg.norm(c - p1) == pytest.approx(cr.ANCHOR_HUB_R, abs=1e-3)  # hub tangent point
    assert abs((c - p1) @ u) < 1e-3  # lead tangent to the hub
    # hub on the same side of the lead as the axle: the cord turns one way only
    nrm = np.array([-u[1], u[0]])
    assert np.sign((c - p0) @ nrm) == np.sign((np.zeros(2) - p0) @ nrm)
    assert anc["checks"]["wall_bore_to_hub_eye_mm"] >= cv.ANCHOR_WALL_MIN_MM
    assert anc["lead"]["length"] >= cr.ANCHOR_LEAD_MIN


def _fan(R, a0, a1, n=60):
    """Leaving states of a concentric cable circle: point on the circle, direction tangent CCW (cam frame)."""
    out = []
    for a in np.linspace(a0, a1, n):
        r = math.radians(a)
        out.append((np.array([R * math.cos(r), R * math.sin(r)]), np.array([-math.sin(r), math.cos(r)])))
    return out


def test_anchor_on_boss_aims_the_lead_at_todays_h1_boss():
    """Rework 2 (audit STR-14.2 F1): the lead is tangent to the circle at the fixed point and passes through the
    centre of today's Cut-Revolve2 boss (H1); the boss clears the disc for a Ø2 end mill; the free cable crosses H2."""
    from px2_twin.sims.string_opt import cam_report as cr

    R, a_lead = 11.0, -240.0
    s_lo, s_hi = 18.2474, 37.1707  # D's leaving range on the solver polyline (cam_proposal_metrics.json)
    a0, a1 = a_lead + math.degrees(s_lo / R), a_lead + math.degrees(s_hi / R)
    anc = cr.cable_anchor_on_boss(R, a_lead, s_lo, s_hi, 1e3, _fan(R, a0, a1))
    p0, h1 = np.array(anc["lead"]["p0"]), np.array(cr.H1_BOSS["centre"])
    u = (h1 - p0) / np.linalg.norm(h1 - p0)
    assert np.linalg.norm(p0) == pytest.approx(R, abs=1e-3) and abs(p0 @ u) < 1e-3  # tangent at the fixed point
    assert anc["lead"]["p1"] == pytest.approx(list(cr.H1_BOSS["centre"]), abs=1e-4)
    assert anc["checks"]["lead_line_miss_of_boss_centre_mm"] < 1e-6
    assert anc["a_fix"] < a0  # the fixed point is behind the first leaving point
    c = anc["checks"]
    assert c["boss_to_disc_air_gap_mm"] == pytest.approx(np.hypot(*h1) - 8.0 - R, abs=1e-3)
    assert c["ok"] and c["cable_wrapped_at_brace_mm"] >= 3.0
    assert c["free_cable_centreline_to_H2_centre_min_mm"] < 1.0 and c["H2_support_must_go"]


@pytest.mark.parametrize("R", [13.0, 17.0])
def test_anchor_on_boss_rejects_circles_that_reach_todays_h1_boss(R):
    """A (R17) and C (R13): the disc comes within 2.1 mm of (or into) today's H1 boss, which stays."""
    from px2_twin.sims.string_opt import cam_report as cr

    a0, a1 = -120.0, -30.0
    anc = cr.cable_anchor_on_boss(R, -240.0, math.radians(a0 + 240.0) * R, math.radians(a1 + 240.0) * R, 1e3,
                                  _fan(R, a0, a1))
    assert not anc["checks"]["ok"]
    assert "H1 boss" in anc["checks"]["reject"]


def test_thirty_mm_stack_is_labelled_outside_the_allowance():
    """Audit STR-14.2 F2 / SUP 14:55 (c): +5.0 mm per limb is outside Gabriel's ~4.5 mm and says so."""
    from px2_twin.sims.string_opt import cam_report as cr

    lab = cr.stack_label(30.0)
    assert lab["widening_per_limb_mm"] == pytest.approx(5.0)
    assert lab["label"].startswith("OUTSIDE")
    assert "OUTSIDE" not in cr.stack_label(29.5)["label"]
