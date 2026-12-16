"""TOY-SHOT-REF: the baked shot (px2_twin.twin.toy_shot_pack) and GET /api/twin/toy_pack?part=shot.

Model against model, computed here: the bake's row against the build run's own rows and rerun_shot's, the replay
against every full-rate record of a fresh run, the portable replay against the vectorised one, the shapes against the
timeline's own shot samples. No reference number is pinned."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from fastapi.testclient import TestClient

from px2_twin.twin import toy_shot_pack as P

BUILD = "p2_sized"


@pytest.fixture(scope="module")
def svc():
    from px2_twin.twin.service import SERVICE

    SERVICE.warm(BUILD)
    return SERVICE


@pytest.fixture(scope="module")
def ea(svc):
    return P._ea_default(svc.warm(BUILD))


@pytest.fixture(scope="module")
def raw154(svc, ea):
    return P.run_setting(svc, BUILD, 154.0, ea)


@pytest.fixture(scope="module")
def pack154(raw154):
    return P.attach_bow(P.build_pack(raw154), raw154)


@pytest.fixture(scope="module")
def rawdry(svc, ea):
    return P.run_setting(svc, BUILD, None, ea)


@pytest.fixture(scope="module")
def packdry(rawdry):
    return P.attach_bow(P.build_pack(rawdry), rawdry)


def test_the_bake_is_the_sims_own_run(svc, raw154, rawdry, ea):
    """Same row as the build's run (its reference bolt 154 gr and its dry fire at its own EA) and as rerun_shot;
    the ring-down answer is the service's own."""
    from px2_twin.sims.shot_dynamics.sim import rerun_shot

    b = svc.warm(BUILD)
    sd = b.res.sims["shot_dynamics"]
    own = next(r for r in sd["rows"] if float(r["bolt_gr"]) == 154.0)
    assert raw154["row"] == own
    assert rawdry["row"] == sd["dry_fire"]
    f = svc._fields(b, ea * 1e3)
    out, _ = rerun_shot(sd, f, 154.0, b.res.sims.get("shot_energy"), with_dry=False)
    assert out["rows"][0] == raw154["row"]
    assert out["timeline"] == raw154["out"]["timeline"]
    with svc._solve:
        ring = svc.ring_output(BUILD, 154.0, ea, out)
    assert ring["summary"] == raw154["ring"]["summary"]
    assert ring["samples"] == raw154["ring"]["samples"]


@pytest.mark.parametrize("which", ["bolt", "dry"])
def test_replay_meets_its_tolerances_at_every_full_rate_record(which, raw154, pack154, rawdry, packdry):
    raw, pack = (raw154, pack154) if which == "bolt" else (rawdry, packdry)
    full = P.full_series(raw)
    # the stored samples are a subset of the records
    t_all = full["t_s"]
    T = np.asarray(pack["series"]["t"])
    assert np.isin(T, t_all).all() and len(T) < len(t_all)
    e_shot = raw["e_shot"]
    peak = {k: float(np.max(np.abs(full[k]))) for k in P.LOADS}
    worst = {}
    step = 1 if which == "dry" else 3      # the portable replay at every third record (all records: vectorised)
    for i in range(0, len(t_all), step):
        got = P.replay(pack, float(t_all[i]))
        for k, (unit, kind, _b) in P.COLS.items():
            worst[k] = max(worst.get(k, 0.0), abs(got[k] - full[k][i]))
    allv = P.replay_many(pack, t_all, list(P.COLS))
    for k, (unit, kind, _b) in P.COLS.items():
        worst[k] = max(worst[k], float(np.max(np.abs(allv[k] - full[k]))))
        if k in ("s_mm", "bolt_s_mm", "beta_mm"):
            assert worst[k] <= 0.01, (k, worst[k])
        elif kind == "speed":
            assert worst[k] <= 0.01, (k, worst[k])
        elif kind == "load":
            assert worst[k] <= 1e-3 * peak[k], (k, worst[k], peak[k])
        elif kind == "energy":
            assert worst[k] <= 1e-3 * e_shot, (k, worst[k])
        elif k == "contact":
            assert worst[k] == 0.0
        # the manifest reports the same measurement
        assert pack["manifest"]["replay_error"][k]["measured"] == pytest.approx(
            float(np.max(np.abs(allv[k] - full[k]))), rel=1e-9, abs=1e-12)


def test_portable_replay_equals_the_vectorised_one(pack154):
    T = pack154["series"]["t"]
    ts = np.linspace(T[0], T[-1], 997).tolist() + [T[5], T[-1], 0.5 * (T[10] + T[11])]
    vec = P.replay_many(pack154, np.asarray(ts))
    for j, t in enumerate(ts):
        one = P.replay(pack154, t)
        for k in P.COLS:
            assert one[k] == pytest.approx(float(vec[k][j]), rel=1e-12, abs=1e-9), (k, t)


def test_every_peak_and_its_time_exactly_as_stored(raw154, pack154):
    row, r = raw154["row"], raw154["r"]
    cases = [("Tp_N", row["Tp_peak_t_ms"], row["Tp_peak_N"]), ("Ts_N", row["Ts_peak_t_ms"], row["Ts_peak_N"]),
             ("pin_N", row["axle_peak_t_ms"], row["axle_peak_N"]), ("clamp_N", row["clamp_peak_t_ms"],
                                                                     row["clamp_peak_N"]),
             ("cam_N", r.cam_load_peak_t_ms, r.cam_load_peak_N)]
    for k, tk in row["stop_peaks_t_ms"].items():
        if row["stop_peaks"].get(k) and k in P.PEAK_COL:
            cases.append((P.PEAK_COL[k], tk, row["stop_peaks"][k]))
    T = np.asarray(pack154["series"]["t"])
    for col, t_ms, v in cases:
        got = P.replay(pack154, t_ms * 1e-3)[col]
        # exact when the peak is a knot; a peak on a record is stored at 7 digits
        on_record = np.min(np.abs(T - t_ms * 1e-3)) < 1e-10
        assert got == (pytest.approx(v, rel=1e-6) if on_record else v), (col, t_ms, got, v)
    # nothing replays above the run peaks
    ts = np.linspace(T[0], T[-1], 20001)
    allv = P.replay_many(pack154, ts, ["Tp_N", "pin_N", "clamp_N"])
    assert allv["Tp_N"].max() <= row["Tp_peak_N"] * (1 + 1e-6)
    assert allv["pin_N"].max() <= row["axle_peak_N"] * (1 + 1e-6)
    assert allv["clamp_N"].max() <= row["clamp_peak_N"] * (1 + 1e-6)
    ev = {e["name"]: e for e in pack154["events"]}
    assert ev["exit"]["t_ms"] == row["t_exit_ms"] and ev["taut"]["t_ms"] == row["t_first_taut_ms"]
    assert ev["end_bal03"]["t_ms"] == row["t_end_ms"]
    assert ev["end"]["t_ms"] == raw154["ring"]["summary"]["run_end_ms"]
    assert pack154["headline"]["row"] == row


def test_shapes_from_the_bow_table_meet_t_state_against_the_timeline(raw154, pack154, rawdry, packdry):
    chk = pack154["bow"]["check_vs_timeline"]
    assert all(v["ok"] for v in chk.values()), chk
    # recomputed here on the dry fire, whose ring-down goes past brace
    tl = list(rawdry["out"]["dry_fire_timeline"]) + list(rawdry["ring"]["samples"])
    chk2 = P.check_bow(packdry, tl)
    assert all(v["ok"] for v in chk2.values()), chk2
    # past brace: brace limb shape held, poses follow the sim's extrapolation, marked
    g0, gm = P.bow_at(pack154, 0.0), P.bow_at(pack154, -1.0)
    assert gm["past_brace_held"] and not g0["past_brace_held"]
    assert gm["limb_xy_B"] == g0["limb_xy_B"]
    f = raw154["f"]
    row = f.bow(-1.0)
    assert gm["cam_phi_deg"] == pytest.approx(row[f.ix["phi"]], abs=1e-6)
    assert gm["axle_x_B"] == pytest.approx(row[f.ix["axx"]], abs=1e-6)
    # the chosen bow table keeps half of T-state to spare
    assert all(v["measured"] <= P.BOW_MARGIN * v["bound"] for v in chk.values())


def test_dry_fire_ends_where_the_sim_ends_and_says_what_is_not_modelled(rawdry, packdry):
    s = rawdry["ring"]["summary"]
    T = packdry["series"]["t"]
    rr = rawdry["ring_run"].history["t_s"]
    end = rr[-1] if s["window_ms"] > 0 else rawdry["r"].history["t_s"][-1]
    assert T[-1] == end
    assert "not" in packdry["manifest"]["not_modelled_after_end"]
    assert packdry["manifest"]["mode"] == "dry_fire"
    assert packdry["headline"]["ring_summary"]["stop_reason"] == s["stop_reason"]


def test_endpoint_bakes_caches_and_reports_grid_progress(svc, tmp_path, monkeypatch):
    from px2_twin.api.server import app

    sp = P.ShotPacks(svc, tmp_path, grid=[110.0])
    monkeypatch.setattr(P, "_PACKS", sp)
    c = TestClient(app)
    r = c.get("/api/twin/toy_pack", params={"build": BUILD, "part": "shot", "bolt_gr": "250"})
    assert r.status_code == 200, r.text
    assert r.headers["X-Toy-Shot-Cache"] in ("baked", "hit")
    body = r.json()
    m = body["manifest"]
    assert m["part"] == "shot" and m["bolt_gr"] == 250.0 and "grid" in m
    assert body["headline"]["row"]["bolt_gr"] == 250.0
    sp.join(300)
    assert sp.progress(BUILD, m["ea_kN"])["state"] == "done"
    r2 = c.get("/api/twin/toy_pack", params={"build": BUILD, "part": "shot", "bolt_gr": "250"})
    assert r2.headers["X-Toy-Shot-Cache"] == "hit"
    g = r2.json()["manifest"]["grid"]
    assert g["done"] == g["total"] == 1 and g["state"] == "done"
    assert sp.path(BUILD, svc.warm(BUILD).key, m["ea_kN"], 110.0).exists()
    for bad in ("99", "154.5", "nope"):
        assert c.get("/api/twin/toy_pack", params={"build": BUILD, "part": "shot", "bolt_gr": bad}).status_code == 400
    assert c.get("/api/twin/toy_pack", params={"build": BUILD, "part": "shot"}).status_code == 400
