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


# ------------------------------------------------------------------ rework 3 (audit STR-14.3 F1): the primary post
def _cam_frame():
    import json

    tr = json.loads((cv.REPO / "data" / "cad_exports" / "2026-11-30_v1" / "transforms.json").read_text())
    v = tr["components"]["A. Cam-1/LeftCam-1"]["Load"]
    Rm, T = np.array(v["R_rowvec"]).reshape(3, 3), np.array(v["T_mm"])
    return lambda b: np.linalg.solve(Rm.T, np.array([b[0], b[1], T[2]]) - T)[:2]


def test_cad02_primary_end_eye_is_on_h2_and_leaves_r10():
    """The facts the post is built on: CAD-02's Load primary leaves the dead end's R10 at -19.8 deg, runs a 7.176
    tail to the throat, and its eye (6.450 + 5.550 construction, 10.119 legs) is on H2 (Cut-Revolve1, R6.45)."""
    import json

    from px2_twin.sims.string_opt import cam_report as cr

    sk = json.loads((cv.REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json").read_text())
    lines = sk["strings"]["Load"]["primary"]["sketch"]["Sketch2"]["lines"]
    to_c = _cam_frame()
    h2 = np.array(cr.H2_BOSS["centre"])
    con = [ln for ln in lines if ln["construction"] and abs(ln["length"] - cr.PRIMARY_EYE["r"]) < 1e-3]
    assert con and min(np.hypot(*(to_c(con[0][k]) - h2)) for k in ("p0_B", "p1_B")) < 0.01
    legs = [ln for ln in lines if not ln["construction"] and abs(ln["length"] - cr.PRIMARY_EYE["legs"]) < 1e-3]
    assert len(legs) == 2
    q, r = cr.PRIMARY_EYE["throat"], cr.PRIMARY_EYE["r"]
    assert math.sqrt(q * q - r * r) == pytest.approx(cr.PRIMARY_EYE["legs"], abs=1e-3)
    tail = [ln for ln in lines if not ln["construction"] and abs(ln["length"] - cr.TODAY_PRIMARY_TAIL["tail"]) < 1e-3]
    assert len(tail) == 1
    p = to_c(tail[0]["p0_B"])
    c10 = np.array(cr.PRIMARY_R10["c"])
    assert np.hypot(*(p - c10)) == pytest.approx(cr.PRIMARY_R10["r"], abs=0.01)
    assert math.degrees(math.atan2(*(p - c10)[::-1])) == pytest.approx(cr.TODAY_PRIMARY_TAIL["a_deg"], abs=0.1)
    # today's layout on the same construction lands on H2
    lay = cr._post_layout(11.0, cr.TODAY_PRIMARY_TAIL["a_deg"], cr.TODAY_PRIMARY_TAIL["tail"] + q, -46.0)
    assert np.hypot(*(lay["c"] - h2)) < 0.02


def test_post_layout_is_todays_eye_on_a_tangent_tail_and_a_filleted_lug():
    from px2_twin.sims.string_opt import cam_report as cr

    R, ang, L, th_last = 11.0, -5.0, 34.0, -46.0
    lay = cr._post_layout(R, ang, L, th_last)
    c10, u = np.array(cr.PRIMARY_R10["c"]), lay["u"]
    assert abs((lay["T"] - c10) @ u) < 1e-9  # tail tangent to R10 at its leaving point
    assert np.hypot(*(lay["c"] - lay["T"])) == pytest.approx(L)
    assert np.hypot(*(lay["c"] - lay["thr"])) == pytest.approx(cr.PRIMARY_EYE["throat"])
    for g in lay["legs"]:
        assert np.hypot(*(g - lay["c"])) == pytest.approx(cr.PRIMARY_EYE["r"])
        assert abs((g - lay["c"]) @ (g - lay["thr"])) < 1e-9  # leg tangent to the pitch circle
        assert np.hypot(*(g - lay["thr"])) == pytest.approx(cr.PRIMARY_EYE["legs"], abs=1e-3)
    lug = lay["lug"]
    tl = math.radians(lug["theta_L"])
    n = np.array([math.cos(tl), math.sin(tl)])
    assert abs((lug["t_line"] - lug["PL"]) @ n) < 1e-9  # lower edge tangent to the disc
    assert R * (1 - math.cos(math.radians(lug["theta_L"] - th_last))) >= cv.CORD_R + cr.LUG_EDGE_DESIGN_CLEAR_MM - 1e-9
    f = lug["fillet_c"]
    assert abs((f - lug["PL"]) @ n) == pytest.approx(cr.POST_FILLET_R)  # fillet tangent to the edge
    assert np.hypot(*(f - lay["c"])) == pytest.approx(cr.PRIMARY_EYE["r"] + cr.POST_FILLET_R)  # and to the pillar


def test_primary_post_leaves_h2_and_places_a_post_that_passes_every_check():
    """D's circle (R11, its leaving range as a fan): a pillar at today's H2 is in the free cable; primary_post finds a
    point where every clearance holds, past the cable groove end. The primary free span is put out of the way here
    (one ray far off), so this tests the cable side and the primary lobe; the report uses the solved spans."""
    from px2_twin.sims.string_opt import cam_report as cr

    R, a_lead = 11.0, -240.0
    s_lo, s_hi = 18.2474, 37.1707
    a0, a1 = a_lead + math.degrees(s_lo / R), a_lead + math.degrees(s_hi / R)
    fan = _fan(R, a0, a1)
    anc = cr.cable_anchor_on_boss(R, a_lead, s_lo, s_hi, 1e3, fan)
    cab = [[list(p), list(u)] for p, u in fan]
    far = [[[-200.0, 200.0], [-1.0, 0.0]]]
    P0c, Uc = np.array([p for p, _ in cab]), np.array([u for _, u in cab])
    P0p, Up = np.array([p for p, _ in far]), np.array([u for _, u in far])
    today = cr._post_layout(R, cr.TODAY_PRIMARY_TAIL["a_deg"], cr.TODAY_PRIMARY_TAIL["tail"] + 12.0, a1)
    ch = cr._post_checks(today, P0c, Uc, P0p, Up, anc["eye_segs"])
    assert ch["pillar_to_free_cable"] < 0  # H2's support is in the cable's way
    post = cr.primary_post(R, cab, far, anc["eye_segs"], anc["a_end"])
    assert post["ok"]
    for k, v in post["minimums"].items():
        assert post["checks"][k] >= v - 1e-9, k
    assert np.hypot(*(np.array(post["post"]["centre"]) - np.array(cr.H2_BOSS["centre"]))) > 2 * cr.PRIMARY_EYE["r"]
    assert cr.PRIMARY_R10["a0"] < post["tail"]["leaves_R10_at_deg"] < cr.PRIMARY_R10["a1"]
    assert post["lug"]["lower_edge_past_cable_groove_end_deg"] > 0


def test_post_load_hand_formula():
    from px2_twin.sims.string_opt import cam_report as cr

    lay = {"lug": {"lower_edge": {"p0": [11.0, 0.0], "p1": [11.0, 4.0]}, "upper_edge": {"p0": [11.0, 16.0], "p1": [-4.0, 10.0]}},
           "post": {"centre": [13.5, 10.5]}, "tail": {"leaving_point": [10.4, -23.4], "throat": [12.5, -1.4]}}
    out = cr.post_load(300.0, lay)
    ro, ri = cr.H2_BOSS["groove_bottom_r"], cr.H2_BOSS["hole_r"]
    assert out["boss_groove_bottom_bending_MPa"] == pytest.approx(
        round(300.0 * 1.8 * ro / (math.pi / 4 * (ro**4 - ri**4)), 1))
    assert out["boss_groove_bottom_shear_MPa"] == pytest.approx(round(600.0 / (math.pi * (ro**2 - ri**2)), 1))


def _lobe_checks(cr, eye_r=None):
    """D's rework-3 post (leaves R10 at -5.15 deg, tail 22.12) against the primary lobe only (free spans far off)."""
    far_p, far_u = np.array([[-200.0, 200.0]]), np.array([[-1.0, 0.0]])
    lay = cr._post_layout(11.0, -5.15, 22.12 + cr.PRIMARY_EYE["throat"], 0.0, eye_r)
    return cr._post_checks(lay, far_p, far_u, far_p, far_u, [])


LOBE_KEYS = ("eye_to_primary_lobe", "legs_to_primary_lobe", "tail_to_primary_lobe")


def test_primary_lobe_clearances_are_the_known_values():
    """Audit STR-14.4 F2: the lobe check measures the export mesh's primary lobe, not nothing. Known values of D's
    rework-3 post (doc section 3: 1.68 / 1.38 / 3.46); a lobe moved out of the way (the surviving mutation of the
    audit: one point 1000 mm off) changes them and fails this test."""
    from px2_twin.sims.string_opt import cam_report as cr

    ch = _lobe_checks(cr)
    assert [ch[k] for k in LOBE_KEYS] == pytest.approx([1.679, 1.381, 3.455], abs=0.002)


def test_primary_lobe_check_fails_when_the_lobe_is_reversed(monkeypatch):
    """Audit STR-14.4 F2 (mutation test): reverse today's primary lobe (mirror y -> -y, as the other-hand cam; and
    turned 180 deg about the axle). The same post then fails the lobe check, and primary_post's margin is negative."""
    from px2_twin.sims.string_opt import cam_report as cr

    pts, pts_no_r10 = cr._primary_lobe_points()
    assert all(_lobe_checks(cr)[k] >= cr.POST_MINS[k] for k in LOBE_KEYS)  # the real lobe passes
    for flip in (np.array([1.0, -1.0]), np.array([-1.0, -1.0])):
        monkeypatch.setattr(cr, "_PRIM_SECTION", (pts * flip, pts_no_r10 * flip))
        ch = _lobe_checks(cr)
        assert min(ch[k] - cr.POST_MINS[k] for k in LOBE_KEYS) < -0.5, flip
        assert cr._post_margin(ch) < 0, flip
    # a lobe point placed on the eye's cord is caught too
    monkeypatch.setattr(cr, "_PRIM_SECTION", (np.vstack([pts, [[13.4618 + 6.45, 10.5778]]]), pts_no_r10))
    assert _lobe_checks(cr)["eye_to_primary_lobe"] < 0


def test_post_band_holds_every_clearance_over_the_band():
    """Audit STR-14.4 F1: the committed band study (docs/strings/cam_post_band.json, post_band.py). The R4.0
    solid-core post of D and E passes every POST_MINS clearance at every grid point of the stated band, on every
    solved state; rework 3's R6.45 post does not (the reason for the tweak)."""
    import json

    from px2_twin.sims.string_opt import cam_report as cr
    from px2_twin.sims.string_opt import post_band as pb

    res = json.loads(pb.OUT.read_text(encoding="utf-8"))
    assert res["band"]["primary"] == list(pb.BAND["primary"]) and res["band"]["cable"] == list(pb.BAND["cable"])
    assert pb.BAND["primary"][0] <= -2.0 and pb.BAND["primary"][1] >= 2.0 + 2.0 and pb.BAND["cable"] == (-2.0, 2.0)
    for case in pb.CASES:
        o = res["cases"][case]
        assert not o["failed_or_invalid"], case
        cells = [c for c in o["band_post_cells"] if pb.in_band(c["dp"], c["ds"])]
        assert len(cells) == sum(pb.in_band(p, s) for p in pb.DP_GRID for s in pb.DS_GRID)
        for c in cells:
            for k, v in cr.POST_MINS.items():
                assert c["checks"][k] >= v - 1e-9, (case, c["dp"], c["ds"], k)
        assert o["band_post"]["eye"]["pitch_r"] == pb.EYE_R_BAND
        assert o["rework3_post_R6_45"]["worst"]["smallest_margin_mm"] < 0


def test_largest_band_and_in_band():
    from px2_twin.sims.string_opt import post_band as pb

    cells = [dict(dp=p, ds=s, smallest_margin_mm=(0.1 if abs(s) <= 1 and -1 <= p <= 2 else -0.1))
             for p in pb.DP_GRID for s in pb.DS_GRID]
    assert pb.largest_band(cells) == dict(primary=[-1.0, 2.0], cable=[-1.0, 1.0])
    assert pb.in_band(6.0, -2.0) and not pb.in_band(-3.0, 0.0) and not pb.in_band(0.0, 2.5)


def test_post_load_includes_the_out_of_plane_term():
    """Audit STR-14.4 O1: the lug's combined figure carries the out-of-plane bending of the pull at the cord centre,
    3.95 mm off the lug's mid-plane; on rework 3's D neck (12.78 x 4.3, 301.9 N) that is 30.3 MPa, combined ~48."""
    from px2_twin.sims.string_opt import cam_report as cr

    assert cr.LUG_OUT_OF_PLANE_ARM_MM == pytest.approx(2.1 - (-4.0 + 0.3) / 2)
    lay = {"lug": {"lower_edge": {"p0": [11.0, 0.0], "p1": [11.0, 4.0]}, "upper_edge": {"p0": [11.0, 16.0], "p1": [-4.0, 10.0]}},
           "post": {"centre": [13.5, 10.5]}, "tail": {"leaving_point": [10.4, -23.4], "throat": [12.5, -1.4]}}
    out = cr.post_load(300.0, lay)
    w, t = out["lug_neck_width_mm"], cr.CABLE_LAYER_T_MM
    assert out["lug_out_of_plane_bending_MPa"] == pytest.approx(6 * 300.0 * 3.95 / (w * t * t), abs=0.3)
    assert out["lug_combined_MPa"] == pytest.approx(out["lug_neck_stress_MPa"] + out["lug_out_of_plane_bending_MPa"], abs=0.11)
    assert 6 * 301.9 * 3.95 / (12.78 * 4.3**2) == pytest.approx(30.3, abs=0.05)
    import json

    g = json.loads((cr.cv.OUT_DIR / "cam_proposal_metrics.json").read_text(encoding="utf-8"))["geometry"]["D"]
    assert g["primary"]["end_eye_post"]["load"]["at_that_load"]["lug_combined_MPa"] == pytest.approx(47.7, abs=0.1)
