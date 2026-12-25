"""TOY-LATCH-TAB: the toy pack's latch part (px2_twin.toy.toy_latch) against the build's own latch_contact frames
and hand-over poses, and against fresh runs of the same latch sim that the bake did not make.

Model against model, computed here; no reference number is pinned."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from px2_twin.toy import latch_trace as LT
from px2_twin.toy import toy_latch as L
from px2_twin.twin import toy_pack as T

NAME = "p2_sized"


@pytest.fixture(scope="module")
def pack():
    return T.get_pack(NAME, "latch")


@pytest.fixture(scope="module")
def inp():
    return L._inputs(NAME)


def _lc(inp):
    return inp["res"].sims["latch_contact"]


def _look(tab, c, x):
    return T.interp_column(np.array(tab["x"]["values"]), np.array(tab["columns"][c]["values"]), np.atleast_1d(x))


def test_poses_reproduce_every_build_frame_within_t_grid(pack, inp):
    lc = _lc(inp)
    m = pack["manifest"]
    rs, near = m["rear_stop_x_B"], m["near_mm"]
    pa = [f for f in lc["frames"] if f["phase"] == "pull_away"]
    sets = {"close": [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop")],
            "pull_away": pa[:-1]}
    for tname, frames in sets.items():
        tab = pack["tables"][tname]
        xs = np.array(tab["x"]["values"])
        assert np.allclose(np.diff(xs), xs[1] - xs[0], rtol=0, atol=1e-9)
        n = 0
        for f in frames:
            t = f["rear_pin_B"][0] - rs
            ref = {"nut_deg": f["nut_deg"], "sear_deg": f["sear_deg"], "trigger_deg": f["trigger_deg"],
                   "string_x_B": f["string_B"][0], "string_z_B": f["string_B"][1]}
            if t <= near + 1e-9:
                got = {c: float(_look(tab, c, f["rear_pin_B"][0])[0]) for c in ref}
            else:   # far from the stop: the one pose of the manifest (nut, sear, trigger)
                key = "open_pose" if tname == "close" else "latched_far"
                got = dict(m[key]["pose"])
                ref = {c: ref[c] for c in got}
            for c, v in ref.items():
                bound = T.bound_of(tab["columns"][c], np.array(tab["columns"][c]["values"]))
                assert abs(got[c] - v) <= bound, (tname, c, t, got[c], v, bound)
            n += 1
        assert n == len(frames) and n > 100


def test_nothing_in_the_closing_tables_is_a_force(pack):
    for tname in ("close", "pull_away", "reopen"):
        for c, meta in pack["tables"][tname]["columns"].items():
            assert meta["kind"] == "pose" and not meta.get("force_result"), (tname, c)
            assert meta["provenance"].startswith("simulated")
    for tname in ("handover_carriage", "handover_shared"):
        for c, meta in pack["tables"][tname]["columns"].items():
            assert meta["kind"] == "load" and meta["force_result"] and "STR-HAND" in meta["basis"]
    assert "geometric" in pack["manifest"]["trigger_held"]["label"]


def test_handover_reproduces_the_build_poses_and_its_work(pack, inp):
    ho = _lc(inp)["handover"]
    m = pack["manifest"]["handover"]
    hx = ho["hx"]
    tr = m["transitions_rear_pin_x_B"]
    defects = {round(d["rear_pin_x_B"], 6): d for d in m["build_pose_defects"]}
    # the defects are exactly the build's nut-only poses before the teeth release, with a carriage+nut fresh solve
    assert set(defects) == {round(p["carriage_x_B"] - hx, 6) for p in ho["poses"]
                            if p["phase"] == "nut" and p["carriage_x_B"] - hx < tr["teeth_release_x_B"] - 1e-9}
    for d in defects.values():
        assert d["fresh"]["phase"] == "carriage+nut" and d["fresh"]["F_carriage_N"] > 0.9 * d["F_nut_N"]
    xs, fc = [], []
    for p in ho["poses"]:
        x = p["carriage_x_B"] - hx
        f = dict(p)
        if round(x, 6) in defects:
            f.update(defects[round(x, 6)]["fresh"])
        if x <= tr["teeth_release_x_B"] + 1e-9:
            xs.append(x)
            fc.append(f["F_carriage_N"])
        if x <= tr["nut_touch_x_B"] + 1e-9:
            tab = pack["tables"]["handover_carriage"]
        elif tr["nut_on_sear_x_B"] - 1e-9 <= x <= tr["teeth_release_x_B"] + 1e-9:
            tab = pack["tables"]["handover_shared"]
        else:
            continue
        for c in L.HO_COLS:
            bound = T.bound_of(tab["columns"][c], np.array(tab["columns"][c]["values"]))
            assert abs(float(_look(tab, c, x)[0]) - f[c]) <= bound, (c, x)
    # carriage force falls to zero, nut force rises to the latched value
    sh = pack["tables"]["handover_shared"]["columns"]
    assert abs(sh["F_carriage_N"]["values"][-1]) < 1.0
    assert abs(sh["F_nut_N"]["values"][-1] - m["latched_F_nut_N"]) < 1.0
    w = float(np.trapezoid(fc, xs)) * 1e-3
    assert abs(w - m["work_on_carriage_J"]) <= 1e-3 * abs(w), (w, m["work_on_carriage_J"])


def test_turning_back_rule_against_a_fresh_reversal_run(pack, inp):
    m = pack["manifest"]
    rs = m["rear_stop_x_B"]
    rv = m["reversal"]
    for b in rv["rule_error"].values():
        assert b["measured"] <= b["bound"]
    nm = rv["no_model"]     # sear and trigger during the reopening sweep: declared no model, with their limits
    for c, e in nm["columns"].items():
        assert e["measured_deg"] <= e["limit_deg"], (c, e)
    nr = rv["no_return"]
    for t_turn in (2.25, nr["first_miss_turn_mm"] + 0.15, nr["last_catch_turn_mm"] - 0.05):
        if any(abs(t_turn - f) < 1e-9 for f in rv["family_turns_mm"]):
            continue
        caught, rec = L.reversal_run(inp, t_turn)
        assert caught == (t_turn <= nr["last_catch_turn_mm"] + 1e-9)
        for s in rec:
            t = s["rear_pin_x_B"] - rs
            if s["leg"] != 1 or (caught and t > m["near_mm"]):
                continue
            st = L.latch_state(pack, t, "pull_away", sear_in=caught, t_turn=t_turn)
            for c in ("nut_deg", "sear_deg", "trigger_deg"):
                lim = nm["columns"][c]["limit_deg"] if c in st["no_model"] else rv["rule_error"][c]["bound"]
                assert abs(st[c] - s[c]) <= lim, (t_turn, t, c, st[c], s[c])


def test_play_and_the_check_list_give_one_margin(pack, inp):
    """CLOSER-IN-SIM: Play's point of no return and the check list's latch margin were 0.20 and 0.93 mm, on two closers. One
    closer now: the pack's turn-backs (whole strokes) and the study (docs/latch_margin) find the same step."""
    row = {c.id: c for c in inp["res"].checks}["latch_turn_back_margin"]
    nr = pack["manifest"]["reversal"]["no_return"]
    study = json.loads((Path(T.__file__).parents[2] / "docs/latch_margin/margin.json").read_text(encoding="utf-8"))["result"]
    assert nr["last_catch_turn_mm"] == pytest.approx(row.value, abs=1e-9)
    assert (row.value, nr["first_miss_turn_mm"]) == pytest.approx((study["last_catch_mm"], study["first_miss_mm"]), abs=1e-9)


def test_trigger_held_limit_with_fresh_runs(pack, inp):
    th = pack["manifest"]["trigger_held"]
    assert th["catches_up_to_deg"] < th["no_catch_from_deg"]
    assert L.held_run(inp, th["catches_up_to_deg"] - 0.5)
    assert not L.held_run(inp, th["no_catch_from_deg"] + 0.5)


def test_events_at_the_sims_own_travel(pack, inp):
    lc = _lc(inp)
    ev = {e["event"]: e for e in pack["manifest"]["events"]}
    catch = next(e for k, e in ev.items() if k.startswith("sear holds the nut"))
    assert catch["travel_mm"] == lc["latch_t_mm"]
    lever = pack["manifest"]["lever"]
    for e in ev.values():
        if e["travel_mm"] is not None:
            assert abs(e["lever_deg"] - T.lever_closure(lever, e["rear_pin_x_B"])["lever_deg"]) < 1e-12
    # the nut's zero crossing sits between the two closing frames whose nut angles change sign
    fr = sorted((f["t_mm"], f["nut_deg"]) for f in lc["frames"] if f["phase"] == "approach")
    t0 = next(ev[k]["travel_mm"] for k in ev if k.startswith("nut passes 0"))
    lo = max(t for t, n in fr if n < 0.0)
    hi = min(t for t, n in fr if n > 0.0)
    assert lo <= t0 <= hi


def test_trace_is_the_sim_state(inp):
    """latch_trace's recorder changes nothing: the sim stepped with and without it ends in the same state."""
    d, c = inp["design"], inp["cad"]
    a = LT.make_sim(d, c)
    rec = LT.run_legs(d, c, [(1.0, "approach")], float(d.solver.latch_travel_step_mm), sim=a)
    b = LT.make_sim(d, c)
    b.move_to(1.0, "approach", None, travel_step=float(d.solver.latch_travel_step_mm))
    assert rec[-1]["nut_deg"] == float(b.nut.deg) and rec[-1]["sear_deg"] == float(b.searB.deg)
