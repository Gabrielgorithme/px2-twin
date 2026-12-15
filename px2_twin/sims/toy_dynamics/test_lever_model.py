"""TOY-LEVER-REF: the lever let go under load (px2_twin.sims.toy_dynamics.lever_model).

Model against model, computed here: the step against a tight-tolerance solution of the same equations, the held
hand force against carriage_statics solved at the held angle, the frame loop at 60 Hz against 30 Hz, the ledger
under random grabbing. Nothing is pinned to a number a build change would move; the pack's stored results are
checked against fresh runs where it is cheap."""

from __future__ import annotations

import math

import pytest

from px2_twin.sims.toy_dynamics import lever_model as L
from px2_twin.twin import toy_pack as TP

BUILD = "p2_sized"
T_GRID_N = 0.1          # T-grid floor for a force (the hand force's 0.1 % of peak is below it)


@pytest.fixture(scope="module")
def pack():
    return TP.get_pack(BUILD, "lever")


@pytest.fixture(scope="module")
def ctx():
    return L.lever_context(BUILD)


@pytest.fixture(scope="module")
def P(pack):
    return L.Tables(pack)


def test_tables_are_uniform_and_meet_t_grid(pack):
    assert TP.refusals(pack) == []
    for name in ("hooks", "stow"):
        tab = pack["tables"][name]
        xs = tab["x"]["values"]
        h = (xs[-1] - xs[0]) / (len(xs) - 1)
        assert all(abs((xs[i + 1] - xs[i]) - h) < 1e-12 for i in range(len(xs) - 1))
        assert set(tab["columns"]) == set(tab["error"])
        for c, e in tab["error"].items():
            assert e["measured"] is not None and e["measured"] <= e["bound"], (name, c, e)
    c = pack["manifest"]["constants"]
    assert pack["tables"]["hooks"]["x"]["values"][0] == pytest.approx(c["catch_rad"], abs=1e-12)
    assert pack["tables"]["stow"]["x"]["values"][-1] == pytest.approx(c["catch_rad"], abs=1e-12)
    assert c["scheme"] in L.SCHEMES


def test_potential_is_the_work_of_the_table_torque(P):
    """U between two arbitrary angles equals minus the integral of the interpolated Qc (fine trapezoid)."""
    a, b = P.th_catch + 0.1, P.th_rear - 0.05
    n = 20000
    w = 0.0
    for k in range(n):
        x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        w += 0.5 * (L.lookup(P, x0)[2] + L.lookup(P, x1)[2]) * (x1 - x0)
    assert L.potential(P, b) - L.potential(P, a) == pytest.approx(-w, rel=1e-6)


@pytest.mark.parametrize("scheme", L.SCHEMES)
def test_releases_meet_t_step_or_are_reported(P, pack, scheme):
    """Five releases at 50 us against solve_ivp rtol 1e-10 of the same equations. The shipped scheme must meet
    T-step; both schemes' errors must equal what the pack reports."""
    worst_t = worst_v = 0.0
    for th0 in L.release_angles(P):
        ref = L.reference_release(P, th0)
        r = L.release(P, th0, L.H_STEP_S, scheme)
        worst_t = max(worst_t, abs(r["t_catch"] / ref["t_catch"] - 1.0))
        worst_v = max(worst_v, abs(r["w_catch"] / ref["w_catch"] - 1.0))
    rep = pack["manifest"]["t_step"][scheme]["worst"][f"{L.H_STEP_S:g}"]
    assert worst_t == pytest.approx(rep["time"], rel=1e-6, abs=1e-12)
    assert worst_v == pytest.approx(rep["speed"], rel=1e-6, abs=1e-12)
    if scheme == pack["manifest"]["constants"]["scheme"]:
        assert worst_t <= L.T_STEP_REL and worst_v <= L.T_STEP_REL


@pytest.mark.parametrize("scheme", L.SCHEMES)
@pytest.mark.parametrize("h", [50e-6, 1e-3, 5e-3])
@pytest.mark.parametrize("hand", [1.0, 100.0])
def test_random_grabbing_cannot_misbehave(pack, P, scheme, h, hand):
    """The shipped step must pass; the other one is run and must match what the pack reports for it (acceptance 6:
    both run through the tests, the variant ships only if it passes)."""
    rec = [t for t in pack["manifest"]["stability"][scheme]["torture"] if t["h_s"] == h and t["hand_scale"] == hand]
    r = L.torture(P, scheme, h, hand, seconds=3.0, seed=1)
    assert len(rec) == 1 and r["max_ledger_J"] == pytest.approx(rec[0]["max_ledger_J"], rel=1e-9, abs=1e-15)
    assert r["created_J"] == pytest.approx(rec[0]["created_J"], rel=1e-9, abs=1e-15)
    if scheme == pack["manifest"]["constants"]["scheme"]:
        for seed in (1, 2):
            r = L.torture(P, scheme, h, hand, seconds=3.0, seed=seed)
            assert r["finite"] and r["inside"], r
            assert r["max_ledger_J"] <= L.LEDGER_TOL_J, r
            assert r["created_J"] <= L.LEDGER_TOL_J, r


@pytest.mark.parametrize("scheme", L.SCHEMES)
def test_60_and_30_hz_frames_give_the_same_motion(P, scheme):
    fc = L.frame_check(P, scheme)
    a, b = fc["60"], fc["30"]
    assert a["catch_t"] is not None and a["stop_J"] is not None and a["n"] == b["n"]
    assert fc["max_rel_diff"] <= L.T_PORT_REL, fc
    assert abs(a["w"] - b["w"]) <= L.T_PORT_REL * max(abs(a["w"]), 1e-300) or a["w"] == b["w"]


@pytest.mark.parametrize("scheme", L.SCHEMES)
def test_a_held_lever_has_exactly_zero_speed(pack, P, scheme):
    """Both steps are run; the pack's record of this check must match, and the shipped step must pass it."""
    ws = [L.hold_at(P, th, sense, scheme=scheme)["w"] for th in L.held_angles(P, 6) for sense in ("pull", "return")]
    rec = pack["manifest"]["stability"][scheme]["held_still_w"]
    assert [L.hold_at(P, th, "pull", scheme=scheme)["w"] for th in L.held_angles(P, 5)] == rec
    if scheme == pack["manifest"]["constants"]["scheme"]:
        assert all(w == 0.0 for w in ws), ws


@pytest.mark.parametrize("scheme", L.SCHEMES)
def test_held_hand_force_is_carriage_statics(ctx, P, scheme):
    hc = L.held_check(ctx, P, scheme)
    for sense in ("pull", "return"):
        assert len(hc[sense]["hand_N"]) == 20
        assert hc[sense]["max_err_N"] <= T_GRID_N, (sense, hc[sense]["max_err_N"])
        assert hc[sense]["max_lag_deg"] <= 1.5


def test_hand_is_stiffer_than_the_steepest_fall_and_stops_anywhere(pack, P):
    hooks = pack["tables"]["hooks"]
    sf = L.steepest_fall(hooks["columns"], P.grip_m, hooks["x"]["values"])
    assert sf["steepest_fall_Nm_per_rad"] > 0.0          # the pull torque does fall after its peak
    assert P.K > sf["steepest_fall_Nm_per_rad"]
    # past the peak, where the pull falls, the hand stops the lever and holds it (exactly still)
    for d in (sf["at_deg"] - 2.0, sf["at_deg"], sf["at_deg"] + 2.0):
        th = math.radians(d)
        if P.th_catch + 0.05 < th < P.th_rear - 0.05:
            r = L.hold_at(P, th, "pull")
            assert r["w"] == 0.0 and abs(r["lag_deg"]) < 1.5


def test_a_saturated_hand_past_the_peak_runs_away(pack, P):
    """Hand at its 150 N limit (target far behind the rear stop) from past the force peak: the lever accelerates
    all the way and arrives at the rear stop with the energy the work-energy balance gives."""
    hooks = pack["tables"]["hooks"]
    sf = L.steepest_fall(hooks["columns"], P.grip_m, hooks["x"]["values"])
    th0 = math.radians(sf["peak_deg"] + 5.0)
    s = L.new_state(P, th0)
    ws = []
    for _ in range(int(0.5 / L.H_STEP_S)):
        tau = L.lever_step(P, s, L.H_STEP_S, P.th_rear + 1.0)
        if s["events"]:
            break
        assert tau == pytest.approx(P.tau_max)
        ws.append(s["w"])
    assert all(b >= a for a, b in zip(ws, ws[1:]))       # it only speeds up
    stop = [e for e in s["events"] if e[0] == "rear_stop"]
    assert stop and stop[0][2] > 0.1
    assert L.ledger_residual(s) <= L.LEDGER_TOL_J


def test_no_self_lock_is_established_for_each_mu(pack):
    nsl = pack["manifest"]["no_self_lock"]
    for mu in L.MU_BAND:
        r = nsl[f"{mu:g}"]
        P = L.Tables(pack, mu=mu)
        assert len(r["releases"]) == 10
        for rel in r["releases"]:
            fresh = L.release(P, math.radians(rel["release_deg"]), L.H_STEP_S)
            assert bool(fresh["moves"]) == rel["reaches_catch"]
        if r["stay_band_deg"] is None:
            assert r["min_net_return_Nm"] > 0.0 and r["all_reach_catch"]


def test_invariance_of_held_numbers(pack):
    inv = pack["manifest"]["invariance"]
    assert set(inv["variants"]) == {"nominal", "inertia_x0.5", "inertia_x2", "hand_x0.1", "hand_x10"}
    for k, v in inv["variants"].items():
        assert v["held_max_err_N"] <= T_GRID_N, k
        assert v["event_angles"]["catch_fired"] and v["event_angles"]["stop_fired"], k
    assert inv["largest_event_angle_change_deg"] == 0.0
    assert inv["largest_held_err_vs_statics_N"] <= T_GRID_N


def test_elastic_check_and_hook_force(pack):
    el = pack["manifest"]["elastic_check"]
    assert len({round(r["release_deg"], 3) for r in el["rows"]}) == 4
    assert not el["elasticity_needed"], el          # otherwise the string's elasticity must be added (acceptance 3)
    for r in pack["manifest"]["release_band"]["rows"]:
        assert r["hook_ratio_min"] > 0.0, r          # the string stays on the hooks in every run


def test_scheme_choice_follows_the_rule(pack):
    ch = pack["manifest"]["scheme_choice"]
    w = ch["t_step_at_50us"]
    better = w["half"]["time"] < w["baseline"]["time"] and w["half"]["speed"] < w["baseline"]["speed"]
    expect = "half" if (ch["stability_passes"]["half"] and better) else "baseline"
    assert ch["shipped"] == expect == pack["manifest"]["constants"]["scheme"]
