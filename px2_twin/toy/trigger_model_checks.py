"""TOY-TRIG-REF tests (collected by px2_twin/sims/toy_dynamics/test_trigger_model.py): the toy pack's trigger part
against fresh solves of latch_contact that the bake did not make, against the build's own trigger curve, and the
1-DOF trigger model (both steps) against its tables, solve_ivp and itself.

Model against model, computed here; no reference number is pinned."""

from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np
import pytest

from px2_twin.toy import toy_trigger as TT
from px2_twin.toy import trigger_model as M
from px2_twin.twin import toy_pack as TP

NAME = "p2_sized"
TGRID_N = 0.1          # T-grid floor for a force (the finger forces here peak near 12-20 N: 0.1 % is below the floor)
TGRID_DEG = 0.02


@pytest.fixture(scope="module")
def pack():
    return TP.get_pack(NAME, "trigger")


@pytest.fixture(scope="module")
def inp():
    return TT._inputs(NAME)


@pytest.fixture(scope="module")
def latched(inp):
    return TT.latched_sim(inp)


def _q(latched):
    return float(latched[0].BREAK_LATTICE_DEG)


def _curve(inp):
    return [s for s in inp["lc"]["trigger_curve"] if s.get("F_models_N")]


# ---------------------------------------------------------------------------------------------------------------
# the pack

def test_pack_is_served_with_every_column_inside_t_grid(pack):
    assert TP.refusals(pack) == []
    m = pack["manifest"]
    assert m["part"] == "trigger" and m["rest_deg"] == 0.0
    for tname, tab in pack["tables"].items():
        xs = np.array(tab["x"]["values"])
        assert np.allclose(np.diff(xs), xs[1] - xs[0], rtol=0, atol=1e-9), tname
        assert xs[1] - xs[0] <= TT.H_DEG + 1e-12
        for c, e in tab["error"].items():
            assert e["measured"] is not None and e["measured"] <= e["bound"], (tname, c, e)
    # a node at every slip-sense flip: the force tables are cut there
    ends = [(s["lo_deg"], s["hi_deg"]) for s in m["segments"]]
    for f in m["flips"]:
        assert any(abs(hi - f["deg"]) < 1e-12 for _lo, hi in ends)
        assert any(abs(lo - f["deg"]) < 1e-12 for lo, _hi in ends)
    for s in m["segments"]:
        xs = pack["tables"][s["table"]]["x"]["values"]
        assert xs[0] == s["lo_deg"] and xs[-1] == pytest.approx(s["hi_deg"], abs=1e-12)
    assert m["t_grid_affine_vs_finger_torque"]
    for k, e in m["t_grid_affine_vs_finger_torque"].items():
        assert e["kind_mismatches"] == 0 and e["measured_N"] <= e["bound_N"], (k, e)


def test_affine_law_and_poses_against_fresh_sim_solves_off_node(pack, inp, latched):
    """At angles that are not nodes of any table (seeded random), at 3 string forces and both friction senses: the
    pack's F = a + b F_string against the sim's own _finger_torque, and the pose columns against _pull_pose."""
    sim, state, _res, _curve = latched
    lt = inp["design"].latch
    m = pack["manifest"]
    mode = TT.mode_of_model(m["play_model"])
    r = m["finger_radius_mm"]
    rng = np.random.default_rng(20261215)
    brk = m["build"]["sear_break_deg"]
    angles = np.sort(rng.uniform(0.01, brk - 0.01, 8))
    S = TT.Solver(sim, state, lt, m["string_force_N"])
    pose = pack["tables"]["pose"]
    pxs = np.array(pose["x"]["values"])
    try:
        for a in angles:
            g = S(a)
            assert g is not None
            for F in TT.CHECK_FORCES_N:
                sim._pull_pose(float(a), g["ref"])
                tp, ip = sim._finger_torque(float(a), F, float(lt.mu), lt, string_mode=mode)
                sg = TT.senses_at(g)
                sim._pull_pose(float(a), g["ref"])
                tr, ir = sim._finger_torque(float(a), F, float(lt.mu), lt, string_mode=mode, fric=sg["return"])
                for sense, tau, info in (("pull", tp, ip), ("return", tr, ir)):
                    got, _ln = TT.table_force(pack, m, sense, float(a), F)
                    assert tau is not None and math.isfinite(tau)
                    assert abs(got - tau * info["tg"] / r) <= TGRID_N, (a, F, sense, got, tau * info["tg"] / r)
                # the affine law itself: the sim at F against a + b F from two other forces of the same pose
            row = TT.pose_row(g)
            for c in ("nut_deg", "sear_deg", "trigger_body_deg", "ns_normal_deg_B", "st_normal_deg_B", "neutral_deg"):
                v = float(TP.interp_column(pxs, np.array(pose["columns"][c]["values"]), np.array([a]))[0])
                assert abs(v - row[c]) <= pose["error"][c]["bound"], (a, c)
    finally:
        TT._restore(sim, state)


def test_breaks_reproduce_the_sims_lattice_and_the_build(pack, inp, latched):
    m = pack["manifest"]
    lc = inp["lc"]
    assert m["build"]["reproduced"]
    assert m["build"]["rerun_sear_break_deg"] == lc["sear_break_deg"]
    assert m["build"]["rerun_peak_trigger_pull_N"] == lc["peak_trigger_pull_N"]
    forces = {b["F_N"] for b in m["breaks"]}
    assert {m["string_force_N"], 331.0, 517.0, 600.0} <= forces
    for b in m["breaks"]:
        assert b["agree"] and b["table_break_lattice_deg"] == b["sim_break_deg"], b
    lat = next(b for b in m["breaks"] if b["F_N"] == m["string_force_N"])
    assert lat["sim_break_deg"] == lc["sear_break_deg"]
    # one more break run here, the sim's own search at 517 N, against the pack
    sim, state, _r, _c = latched
    b517 = TT.sim_break(sim, state, 517.0, float(inp["design"].latch.mu), inp["design"].latch)
    assert b517 == next(b["sim_break_deg"] for b in m["breaks"] if b["F_N"] == 517.0)


def test_play_curve_is_the_break_model_and_the_band_holds_every_model(pack, inp):
    """Play's curve is the model the sim's break uses (hold test); the build's curve rows of that model are matched
    within T-grid, and the band columns match each model's rows."""
    m = pack["manifest"]
    F = m["string_force_N"]
    sim_mode = m["hold_string_mode"]
    assert TT.mode_of_model(m["play_model"]) == sim_mode
    for s in _curve(inp):
        a = s["trigger_deg"]
        if a >= m["build"]["sear_break_deg"]:
            continue
        got, _ = TT.table_force(pack, m, "pull", a, F)
        assert abs(got - s["F_models_N"][m["play_model"]]) <= TGRID_N + 5e-4, (a, got, s["F_models_N"])
        k = 0
        segs = m["segments"]
        while k + 1 < len(segs) and a >= segs[k]["hi_deg"]:
            k += 1
        tab = pack["tables"][segs[k]["table"]]
        xs = np.array(tab["x"]["values"])
        for model in ("statics", "statics_cad_seat", "statics_flat"):
            v = float(TP.interp_column(xs, np.array(tab["columns"][f"F_{model}_N"]["values"]), np.array([a]))[0])
            assert abs(v - s["F_models_N"][model]) <= TGRID_N + 5e-4, (a, model)
    assert set(m["band"]["models"]) == {"statics", "statics_cad_seat", "statics_flat", "legacy"}
    assert m["band"]["build_peak_pull_models_N"] == inp["lc"]["peak_pull_models_N"]


def test_self_return_band_and_neutral_angle_for_every_friction(pack):
    m = pack["manifest"]
    rows = m["return_sweep"]
    for F in (m["string_force_N"], TT.SUBAGENT_F_N, 331.0):
        for mn in TT.MU_NS_SWEEP:
            for ms in TT.MU_ST_SWEEP:
                r = next(x for x in rows if x["F_N"] == F and x["mu_ns"] == mn and x["mu_st"] == ms)
                assert 0.0 < r["self_return_below_deg"] < r["break_deg"], r
                assert r["held_band_deg"] == [r["self_return_below_deg"], r["break_deg"]]
                assert r["neutral_at_rest_deg"] < 0.0
                assert r["return_force_at_rest_N"] > 0.0


# ---------------------------------------------------------------------------------------------------------------
# the model

@pytest.fixture(scope="module")
def tables(pack):
    return M.tables_from_pack(pack)


def _slow_pull(T, scheme, deg_per_s=0.25, I_scale=1.0):
    T2 = replace(T, I=T.I * I_scale)
    end = T.x_break / M.D2R + 0.05
    r = M.simulate_trigger(T2, [(0.0, 0.0), (end / deg_per_s, end)], t_end=end / deg_per_s, scheme=scheme)
    return r


def _read(r, angles):
    x, f = r["phi_deg"], r["finger_N"]
    out = []
    for a in angles:
        i = int(np.argmax(x >= a))
        out.append(float(f[i]) if x[i] >= a else math.nan)
    return np.array(out)


@pytest.mark.parametrize("scheme", M.SCHEMES)
def test_slow_pull_reads_the_sims_finger_force(pack, inp, tables, scheme):
    m = pack["manifest"]
    r = _slow_pull(tables, scheme)
    assert any(e["event"] == "break" for e in r["events"])
    rows = [s for s in _curve(inp) if 0.0 < s["trigger_deg"] < m["build"]["sear_break_deg"]]
    got = _read(r, [s["trigger_deg"] for s in rows])
    want = np.array([s["F_models_N"][m["play_model"]] for s in rows])
    assert np.all(np.isfinite(got))
    assert float(np.max(np.abs(got - want))) <= TGRID_N, np.max(np.abs(got - want))
    brk = next(e for e in r["events"] if e["event"] == "break")
    assert brk["x"] / M.D2R >= m["build"]["sear_break_deg"] and brk["x"] - tables.x_break < 1e-5 * M.D2R


@pytest.mark.parametrize("scheme", M.SCHEMES)
def test_release_inside_the_band_stays_exactly_where_left(pack, tables, scheme):
    m = pack["manifest"]
    lim = next(x for x in m["return_sweep"] if x["F_N"] == m["string_force_N"] and x["mu_ns"] == m["friction"]["mu_ns"]
               and x["mu_st"] == m["friction"]["mu_st"])
    lo, hi = lim["self_return_below_deg"], m["build"]["sear_break_deg"]
    for a in np.linspace(lo + 0.03, hi - 0.03, 5):
        # the finger brings it there and holds it until it sticks, then lets go
        r = M.simulate_trigger(tables, [(0.0, 0.0), (0.4, a + 0.01), (0.5, a + 0.01), (0.5 + 1e-9, None)],
                               t_end=0.5, scheme=scheme)
        s = r["state"]
        # while the finger still pushes, the trigger may creep on toward the finger's equilibrium (|v| ~ 1e-13 rad/s
        # with the baseline step: the finger force sits at the friction limit); letting go stops it in one step
        assert lo < s.x / M.D2R < hi and abs(s.v) < 1e-9
        x_rel, v_rel = s.x, s.v
        M.step(tables, s, M.DT, None, scheme)
        assert s.v == 0.0 and abs(s.x - x_rel) <= M.DT * abs(v_rel)
        x0 = s.x
        for _ in range(20000):
            M.step(tables, s, M.DT, None, scheme)
            assert s.x == x0 and s.v == 0.0
    # and below the limit it goes back to rest
    for a in (0.5, 1.5, lo - 0.05):
        assert M.release_outcome(tables, a, scheme=scheme)["outcome"] == "rest"


@pytest.mark.parametrize("scheme", M.SCHEMES)
def test_return_time_meets_t_step(tables, scheme):
    for x0 in (1.0, 2.0, 2.5, 2.9):
        ref = M.reference_release_time(tables, x0)
        t = M.release_time(tables, x0, scheme=scheme)
        assert ref is not None and t is not None
        assert abs(t - ref) / ref <= 0.005, (scheme, x0, t, ref)


@pytest.mark.parametrize("scheme", M.SCHEMES)
@pytest.mark.parametrize("h", [10e-6, 1e-3, 10e-3])
def test_random_finger_torture_stays_finite_and_inside_the_stops(tables, scheme, h):
    rng = np.random.default_rng(int(h * 1e6) + len(scheme))
    s = M.State()
    n = 30000 if h < 1e-4 else 3000
    tgt = None
    for i in range(n):
        if i % 7 == 0:
            k = int(rng.integers(0, 3))
            tgt = None if k == 0 else float(rng.uniform(-5.0, 30.0)) * M.D2R
        M.step(tables, s, h, tgt, scheme)
        assert math.isfinite(s.x) and math.isfinite(s.v)
        assert 0.0 <= s.x <= tables.x_over
        assert 0.0 <= s.tau <= tables.tau_max + 1e-12


@pytest.mark.parametrize("scheme", M.SCHEMES)
def test_60_and_30_hz_frame_loops_give_the_same_result(pack, tables, scheme):
    # TRIG-INSERT: the release point inside the held band is taken from the pack (mid band) instead of a fixed 3.25 deg:
    # with the CAD's roller and release block the band is 3.258-3.899 deg, so 3.25 had fallen just below it (both loops
    # then returned to rest, one frame apart). Same check, same intent (Gabriel 12-20: obsolete tests are tweaked).
    m = pack["manifest"]
    lim = next(x for x in m["return_sweep"] if x["F_N"] == m["string_force_N"] and x["mu_ns"] == m["friction"]["mu_ns"]
               and x["mu_st"] == m["friction"]["mu_st"])
    lo, hi = lim["self_return_below_deg"], m["build"]["sear_break_deg"]
    a_in = 0.5 * (lo + hi)
    assert 2.6 < lo - 0.1

    def cursor(t):
        if t < 0.4:
            return 2.6 * t / 0.4
        if t < 0.6:
            return 2.6
        if t < 0.9:
            return None                    # let go below the limit: back to rest
        if t < 1.3:
            return a_in * (t - 0.9) / 0.4
        if t < 1.5:
            return a_in
        return None                        # let go inside the band: stays

    a = M.frame_loop(tables, cursor, 60.0, 2.0, scheme=scheme)
    b = M.frame_loop(tables, cursor, 30.0, 2.0, scheme=scheme)
    ra = {round(t, 6): x for t, x, _ in a["rows"]}
    common = [(t, x) for t, x, _ in b["rows"] if round(t, 6) in ra]
    assert len(common) > 30
    for t, x in common:
        assert abs(ra[round(t, 6)] - x) <= TGRID_DEG, (t, ra[round(t, 6)], x)
    assert [e["event"] for e in a["events"]] == [e["event"] for e in b["events"]]
    assert abs(a["state"].x - b["state"].x) / M.D2R <= TGRID_DEG and a["state"].v == b["state"].v == 0.0


def test_inertia_is_derived_from_the_cad_export(pack):
    m = pack["manifest"]
    again = TT.trigger_inertia(m["inertia"]["mesh_set"])
    assert again["I_kg_m2"] == pytest.approx(m["inertia"]["I_kg_m2"], rel=1e-12)
    assert m["inertia"]["provenance"] == "assumed"
    assert {p["node"] for p in m["inertia"]["parts"]} >= {"TriggerLeft#1", "TriggerRight#1"}
    assert m["constants"]["I_kg_m2"] == m["inertia"]["I_kg_m2"]
    rows = {r["x0_deg"]: r for r in m["return_times_ms"]["rows"]}
    assert set(rows) == {1.0, 2.0, 3.0}
    for r in rows.values():
        if r["I"] is not None:
            assert r["I_x0.8"] < r["I"] < r["I_x1.2"]
    # the sear and nut ride along without inertia before the break: bounded against the trigger's
    assert m["sear_nut_reflected_inertia"]["ratio_to_trigger"] < 0.05


def _limit(T, scheme, q):
    lo, hi = 0.0, T.x_break / M.D2R
    lo_i, hi_i = 0, int(math.ceil(hi / q))
    while hi_i - lo_i > 1:
        mid = (lo_i + hi_i) // 2
        if M.release_outcome(T, mid * q, scheme=scheme, t_run=2e-4)["outcome"] != "held":
            lo_i = mid
        else:
            hi_i = mid
    return hi_i * q


def test_inertia_scaled_by_half_and_two_moves_no_held_value(pack, tables, latched):
    q = _q(latched)
    m = pack["manifest"]
    scheme = m["constants"]["scheme"]
    base = _limit(tables, scheme, q)
    lim = next(x for x in m["return_sweep"] if x["F_N"] == m["string_force_N"] and x["mu_ns"] == m["friction"]["mu_ns"]
               and x["mu_st"] == m["friction"]["mu_st"])
    assert abs(base - lim["self_return_below_deg"]) <= q, (base, lim["self_return_below_deg"])
    r1 = _slow_pull(tables, scheme)
    angles = np.linspace(0.1, m["build"]["sear_break_deg"] - 0.05, 20)
    f1 = _read(r1, angles)
    # Compare only held values: points where the base hold (finger) force is above 0.2 N (2 x TGRID_N). Near the
    # break the hold force runs out, and a half-inertia trigger may let go a hair earlier (within the break lattice),
    # reading 0 against ~0.14 N. Gabriel approved this cut-off on 12-18 ("Ok" to option (a), LIMB-TWIN decision 41);
    # the 0.1 N tolerance is unchanged. On p2_sized (crown + TPU root) it keeps 19 of the 20 points.
    held = f1 > 2 * TGRID_N
    assert int(held.sum()) >= 19, f1
    b1 = next(e for e in r1["events"] if e["event"] == "break")["x"]
    for k in (0.5, 2.0):
        Tk = replace(tables, I=tables.I * k)
        assert _limit(Tk, scheme, q) == base
        rk = _slow_pull(tables, scheme, I_scale=k)
        assert abs(next(e for e in rk["events"] if e["event"] == "break")["x"] - b1) / M.D2R <= q
        assert float(np.max(np.abs(_read(rk, angles)[held] - f1[held]))) <= TGRID_N
    assert lim["break_lattice_deg"] == m["build"]["sear_break_deg"]


def test_scheme_constant_is_in_the_pack_and_the_model_follows_it(pack):
    m = pack["manifest"]
    st = m["scheme_study"]
    assert m["constants"]["scheme"] == st["scheme"] in M.SCHEMES
    for sch in M.SCHEMES:
        assert st["stability"][sch]["finite_inside_stops"]
        assert st["stability"][sch]["max_created_J_at_10us"] <= 1e-9     # the step never creates energy (round-off)
        assert st["max_abs_err_pct_at_10us"][sch] <= st["t_step_limit_pct"]
    if st["scheme"] == "halfstep":
        assert st["max_abs_err_pct_at_10us"]["halfstep"] < st["max_abs_err_pct_at_10us"]["baseline"]
    assert M.tables_from_pack(pack).meta["scheme"] == m["constants"]["scheme"]
    other = json.loads(json.dumps(pack))
    other["manifest"]["constants"]["scheme"] = "baseline" if st["scheme"] == "halfstep" else "halfstep"
    assert M.tables_from_pack(other).meta["scheme"] == other["manifest"]["constants"]["scheme"]
    assert m["constants"]["dt_s"] == M.DT


def test_trig_hold_crosscheck_lists_every_case(pack):
    m = pack["manifest"]
    data = json.loads(TT.HOLD_TWIN.read_text(encoding="utf-8"))
    rows = m["trig_hold_crosscheck"]
    assert [r["case"] for r in rows] == [r["case"] for r in data["rows"]]
    for r in rows:
        if r["compared"]:
            assert (r["return_agrees"] and r["break_agrees"]) or r["cause"], r
        else:
            assert r["reason"], r
    assert any(r["compared"] for r in rows)


def test_release_replay_reproduces_release_model(pack):
    m = pack["manifest"]
    rel = m["release_replay"]
    again = TT.release_replay(rel["F0_N"], rel["bolt_gr"], rel["every_steps"], rel["latched"], rel["rest"])
    assert again["rows"] == rel["rows"] and again["events"] == rel["events"]
    assert rel["reproduces_run"] and "not coupled to the shot" in rel["label"]
    assert rel["F0_N"] == m["string_force_N"]
    # the opening angles are counted from the build's own latched pose: Play's pose at the break plus the last row is
    # latch_contact's open pose, the nut on its stop and the sear on the nut (CAD-RESYNC-NEXT moved the latched pose
    # 1.8 and 2.9 deg off the zero the release model was drawn at, and Play stopped both short by that much)
    pt = pack["tables"]["pose"]
    x, brk = np.array(pt["x"]["values"]), m["build"]["sear_break_deg"]
    at = {k: float(np.interp(brk, x, pt["columns"][k]["values"])) for k in ("nut_deg", "sear_deg")}
    assert abs(at["nut_deg"] + rel["rows"][-1][2] - rel["rest"]["nut_deg"]) < 0.05
    assert abs(at["sear_deg"] - rel["rows"][-1][3] - rel["rest"]["sear_deg"]) < 0.05
    t = [r[0] for r in rel["rows"]]
    assert all(b > a for a, b in zip(t, t[1:]))


def test_api_serves_the_trigger_part():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    r = TestClient(app).get("/api/twin/toy_pack", params={"build": NAME, "part": "trigger"})
    assert r.status_code == 200, r.text[:300]
    assert r.json()["manifest"]["part"] == "trigger"


# ---------------------------------------------------------------------------------------------------------------
# TOY-SAFE: the cross-bolt safety

def test_safety_block_is_safe_reals_stop_on_the_drawn_pocket(pack):
    sf = pack["manifest"]["safety"]
    sr = json.loads((TT.REPO / "docs" / "safe_new" / "safe_real.json").read_text(encoding="utf-8"))
    v = sr["variants"][sf["shape"]]
    assert sf["available"] and sf["mesh_set"] == TT.MESH_SET
    # SAFE-REAL counts from the frame zero, the pack from the drawn pose: the same offset at both ends of the window
    assert sf["stop_deg"] - sf["frame_zero_deg"] == pytest.approx(v["stop_abs_deg"], abs=1e-9)
    assert sf["window_deg"][0] - sf["frame_zero_deg"] == pytest.approx(v["safe_engages"]["window_abs_deg"][0], abs=1e-9)
    assert abs(sf["mesh_window_deg"][1] - sf["stop_deg"]) < 0.05          # the pocket the twin draws, cut here
    assert sf["slide_mm"] == pytest.approx(3.0, abs=0.05)                # CAD-SAFE's push, off the bolt's own grooves
    assert sf["window_deg"][0] < pack["manifest"]["rest_deg"] < sf["stop_deg"]
    assert sf["band_deg"][0] < sf["stop_deg"] < sf["band_deg"][1]
    assert sf["stop_deg"] < min(b["sim_break_deg"] for b in pack["manifest"]["breaks"])


def test_safety_without_a_computed_stop_is_refused(pack, tables):
    from px2_twin.toy.toy_safety import check_below_break

    sf = pack["manifest"]["safety"]
    late = check_below_break(sf, sf["stop_deg"])
    assert late["available"] is False and late["why"]
    T = M.tables_from_pack({**pack, "manifest": {**pack["manifest"], "safety": late}})
    s = M.State()
    assert T.x_safe is None and M.set_safety(T, s, True) is False and s.safe is False
    s = M.State(x=tables.x_safe * 1.001)                                  # past the stop the bolt meets the trigger
    assert M.set_safety(tables, s, True) is False and s.safe is False


@pytest.mark.parametrize("scheme", M.SCHEMES)
def test_on_safe_the_hands_limit_stops_at_the_pocket(tables, scheme):
    r_m = tables.tau_max / 45.0
    r = M.simulate_trigger(tables, [(0.0, 0.0), (0.05, 20.0)], t_end=0.1, scheme=scheme, safe=True)
    s = r["state"]
    assert s.x == tables.x_safe and s.v == 0.0 and not s.broken
    assert s.tau / r_m == pytest.approx(45.0, abs=1e-9)                   # the gauge shows the cap
    assert [e["event"] for e in s.events] == ["safe_stop"] and s.events[0]["E_J"] > 0.0
    assert max(r["phi_deg"]) <= tables.x_safe / M.D2R + 1e-12
    assert s.created(tables.I) < 1e-9
    # the same pull on Fire breaks
    assert "break" in [e["event"] for e in M.simulate_trigger(tables, [(0.0, 0.0), (0.05, 20.0)], t_end=0.1, scheme=scheme)["events"]]
    # a finger only just past the stop presses with its spring alone
    past = 0.05
    q = M.simulate_trigger(tables, [(0.0, 0.0), (0.1, tables.x_safe / M.D2R + past)], t_end=0.15, scheme=scheme, safe=True)
    assert q["state"].tau == pytest.approx(tables.K * past * M.D2R, rel=1e-9)
    # let go on the stop: back to rest in the time of a release from that angle
    n = len(s.events)
    t0 = s.t
    while len(s.events) == n and s.t < t0 + 0.05:
        M.step(tables, s, M.DT, None, scheme)
    assert s.events[-1]["event"] == "rest"
    assert s.events[-1]["t"] - t0 == pytest.approx(M.release_time(tables, tables.x_safe / M.D2R, scheme=scheme), rel=1e-9)


@pytest.mark.parametrize("fps", [60.0, 30.0])
def test_on_safe_the_frame_rate_does_not_matter(tables, fps):
    r = M.frame_loop(tables, lambda t: min(20.0, 200.0 * t), fps, 0.2, scheme=tables.meta["scheme"], safe=True)
    assert r["state"].x == tables.x_safe and not r["state"].broken
    assert [e["event"] for e in r["events"]] == ["safe_stop"]


def test_on_fire_nothing_changes(tables):
    ev = [(0.0, 0.0), (0.05, 2.5), (0.06, 2.5), (0.06 + 1e-9, None), (0.08, 0.0), (0.2, 6.0)]
    a = M.simulate_trigger(tables, ev, t_end=0.22)
    b = M.simulate_trigger(replace(tables, x_safe=None), ev, t_end=0.22)
    assert np.array_equal(a["phi_deg"], b["phi_deg"]) and np.array_equal(a["finger_N"], b["finger_N"]) and a["events"] == b["events"]
