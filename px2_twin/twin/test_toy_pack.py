"""TOY-TAB: the cocking toy pack (px2_twin.twin.toy_pack) and GET /api/twin/toy_pack.

Model against model, computed here: the table's look-up against the sims solved at points that are not table nodes
(the midpoints), the lever closure against every carriage_statics sample, the three friction senses against each
other and against virtual work. No reference number is pinned."""

from __future__ import annotations

import math
import time

import numpy as np
import pytest
from fastapi.testclient import TestClient

from px2_twin.twin import toy_pack as T

BUILDS = ("p2_sized", "p2_pick")
PACK_BAKE_TIMEOUT_S = 1200  # a cold cocking pack bakes in about 118 s (unloaded PC); the merge suite runs loaded


@pytest.fixture(scope="module")
def raw():
    return T.solve_cocking("p2_sized")


@pytest.fixture(scope="module")
def pack(raw):
    return T.build_cocking(raw)


def test_every_column_meets_t_grid_at_points_that_are_not_nodes(raw, pack):
    for tname, mids, mid_rows in (("hooks", raw["mid_h"], raw["hook_mid"]), ("stow", raw["mid_s"], raw["stow_mid"])):
        tab = pack["tables"][tname]
        xs = np.array(tab["x"]["values"])
        h = xs[1] - xs[0]
        assert np.allclose(np.diff(xs), h, rtol=0, atol=1e-9)
        # check points are not nodes: each sits half a cell from its neighbours
        k = np.clip(np.floor((mids - xs[0]) / h).astype(int), 0, len(xs) - 2)
        assert np.allclose(mids - xs[k], h / 2, atol=1e-9)
        assert set(tab["columns"]) == set(tab["error"])
        for c, meta in tab["columns"].items():
            e = tab["error"][c]
            assert e["n_check"] == len(mids) and e["measured"] is not None
            assert e["measured"] <= e["bound"], (tname, c, e)
            # the bound is T-grid of this column's own values (never looser)
            v = np.array(meta["values"], dtype=float)
            floor = T.T_GRID_FLOORS.get(meta["unit"], 0.0)
            assert e["bound"] == pytest.approx(T.bound_of(meta, v), rel=1e-12) and e["bound"] >= floor
            # recompute the measured error here, with numpy's own interpolation
            ref = np.array([r[c] for r in mid_rows], dtype=float)
            got = (np.stack([np.interp(mids, xs, v[:, j]) for j in range(v.shape[1])], axis=1) if v.ndim == 2
                   else np.interp(mids, xs, v))
            if meta["kind"] == "shape":
                d = (got - ref).reshape(len(mids), -1, 2)
                m = float(np.max(np.hypot(d[..., 0], d[..., 1])))
            else:
                m = float(np.max(np.abs(got - ref)))
            assert m == pytest.approx(e["measured"], rel=1e-9, abs=1e-12), (tname, c)


def test_a_coarse_table_is_refused(raw, monkeypatch, tmp_path):
    n = len(raw["xs_h"]) - 1
    every = next(d for d in range(24, n + 1) if n % d == 0)      # a hooks node every >= 12 mm
    coarse = T.build_cocking(raw, every=every)
    bad = T.refusals(coarse)
    assert bad
    assert any("hooks.string_force_N" in b for b in bad)
    with pytest.raises(T.ToyPackRefused) as ei:
        T.assert_servable(coarse)
    msg = str(ei.value)
    e = coarse["tables"]["hooks"]["error"]["string_force_N"]
    assert f"{e['bound']:.6g} N" in msg and f"{e['measured']:.6g} N" in msg
    # the endpoint answers with that plain error instead of the pack
    from px2_twin.api.server import app

    monkeypatch.setitem(T.BAKERS, "cocking", lambda name: coarse)
    monkeypatch.setattr(T, "pack_path", lambda name, part: (tmp_path / f"{name}_{part}.json", "k"))
    # TOY-PLAY-FIX bakes cocking in a child process (px2_twin.api.toy_bake), which the patches above do not reach;
    # the child runs get_pack, which writes the baked pack before refusing it: do that bake here, then ask the endpoint
    with pytest.raises(T.ToyPackRefused):
        T.get_pack("p2_sized", "cocking")
    r = TestClient(app).get("/api/twin/toy_pack", params={"build": "p2_sized", "part": "cocking"})
    assert r.status_code == 409
    assert "string_force_N" in r.json()["detail"] and "bound" in r.json()["detail"]


def test_stowed_to_rear_stop_without_a_gap(raw, pack):
    d = raw["design"]
    hk, st = pack["tables"]["hooks"], pack["tables"]["stow"]
    assert hk["valid"][0] == pytest.approx(d.carriage.rear_stop_x_B, abs=1e-12)
    assert hk["valid"][1] == pytest.approx(st["valid"][0], abs=1e-12) == pytest.approx(raw["x_catch"], abs=1e-12)
    assert st["valid"][1] == pytest.approx(min(s["rear_pin_x_B"] for s in raw["sk"]["samples"][-1:]), abs=1e-12)
    # the brace gap (draw 0 .. the sim's first point) and the over-travel are solved at the node spacing
    xs = np.array(hk["x"]["values"])
    draw = np.array(hk["columns"]["draw_mm"]["values"])
    first = min(p["draw_mm"] for p in raw["df"]["hook_points"])
    assert np.sum((draw > 0) & (draw < first)) >= int(first / (xs[1] - xs[0])) - 1
    x_full = raw["full_draw_string_x"] - d.carriage.hx
    assert np.sum(xs < x_full) >= int((x_full - xs[0]) / (xs[1] - xs[0])) >= 2
    # the string force is 0 at the catch (brace) and continuous across the two tables
    for c in ("string_force_N", "Tp_N", "limb_energy_J", "carriage_tilt_deg", "lever_deg"):
        a, b = hk["columns"][c]["values"][-1], st["columns"][c]["values"][0]
        assert a == pytest.approx(b, abs=1e-9), c
    assert hk["columns"]["string_force_N"]["values"][-1] == 0.0


def test_table_reproduces_the_builds_hook_curve(raw, pack):
    """The build's own hook_points and overtravel_points against the table (within the column's T-grid bound)."""
    hk = pack["tables"]["hooks"]
    xs = np.array(hk["x"]["values"])
    hx = raw["design"].carriage.hx
    for c, k in (("string_force_N", "hook_N"), ("Tp_N", "Tp_N"), ("limb_energy_J", "U_J"), ("cam_phi_deg", "phi_deg")):
        v = np.array(hk["columns"][c]["values"])
        for p in raw["df"]["hook_points"] + raw["df"]["overtravel_points"]:
            xr = p["string_x_B"] - hx
            if xs[0] <= xr <= xs[-1]:
                assert abs(np.interp(xr, xs, v) - p[k]) <= hk["error"][c]["bound"], (c, xr)
    assert raw["hook_points_dev_N"] < 1e-6


def test_friction_senses_bracket_and_virtual_work(raw, pack):
    """Pulling >= frictionless >= returning at every node and midpoint; frictionless torque = F dxR/dtheta."""
    lv = pack["manifest"]["lever"]
    for rows in (raw["hook_nodes"], raw["hook_mid"], raw["stow_nodes"]):
        for r in rows:
            assert r["pull_hand_N"] >= r["frictionless_hand_N"] - 1e-9 >= r["return_hand_N"] - 2e-9
    xs = np.array(pack["tables"]["hooks"]["x"]["values"])
    for i in range(1, len(xs) - 1, 7):
        x, r = xs[i], raw["hook_nodes"][i]
        if r["string_force_N"] < 1.0:
            continue
        e = 1e-5
        th = [math.radians(T.lever_closure(lv, x + s * e)["lever_deg"]) for s in (-1, 1)]
        vw = r["string_force_N"] * abs(2 * e / (th[1] - th[0]))
        assert r["frictionless_tau_Nmm"] == pytest.approx(vw, rel=1e-6), x
        assert r["frictionless_hand_N"] == pytest.approx(vw / lv["grip_radius_mm"], rel=1e-6)


def test_lever_closure_reproduces_every_carriage_statics_sample(raw, pack):
    lv = pack["manifest"]["lever"]
    cs = raw["cs"]
    pts = list(cs["points"]) + list(cs.get("hook_points") or []) + list(cs.get("overtravel_points") or [])
    assert len(pts) > 300
    for p in pts:
        c = T.lever_closure(lv, p["xR_B"])
        assert abs(c["J"][0] - p["lever_joint_B"][0]) < 1e-9 and abs(c["J"][1] - p["lever_joint_B"][1]) < 1e-9
        assert abs(c["lever_deg"] - p["lever_angle_deg"]) < 1e-9
    for k in ("pivot_B", "crank_mm", "midarm_mm", "grip_radius_mm", "catch_deg", "full_draw_deg", "rear_stop_deg",
              "stowed_deg"):
        assert lv[k] is not None
    assert lv["stowed_deg"] < lv["catch_deg"] < lv["full_draw_deg"] < lv["rear_stop_deg"]
    # the stow pose function is stow_kinematics' own equations
    assert raw["stow_pose_dev"] < 1e-9


def test_every_column_carries_unit_provenance_and_source_version(pack):
    sv = pack["manifest"]["sim_versions"]
    for tab in pack["tables"].values():
        assert tab["interp"] == "linear"
        n = len(tab["x"]["values"])
        for c, meta in tab["columns"].items():
            assert meta["unit"] and meta["provenance"] == "simulated" and meta["basis"]
            assert any(f"{s} {v}" in meta["source"] for s, v in sv.items()) or meta["source"].startswith("definition")
            assert len(meta["values"]) == n
            if "shape" in meta:
                assert all(len(v) == meta["shape"][0] * meta["shape"][1] for v in meta["values"])
    # the three friction senses side by side
    cols = pack["tables"]["hooks"]["columns"]
    assert {"pull_hand_N", "return_hand_N", "frictionless_hand_N"} <= set(cols)


@pytest.mark.parametrize("build", BUILDS)
def test_endpoint_serves_the_pack(build):
    from px2_twin.api.server import app

    # TOY-PLAY-FIX: a cold cocking pack bakes in the background (202 while it bakes, ~2 min cold); wait for it
    c, t0 = TestClient(app), time.time()
    r = c.get("/api/twin/toy_pack", params={"build": build, "part": "cocking"})
    while r.status_code == 202 and time.time() - t0 < PACK_BAKE_TIMEOUT_S:
        time.sleep(r.json().get("retry_after_s") or 2)
        r = c.get("/api/twin/toy_pack", params={"build": build, "part": "cocking"})
    assert r.status_code == 200, r.text
    j = r.json()
    m = j["manifest"]
    assert m["build"] == build and m["part"] == "cocking" and m["build_hash"] and m["sim_versions"]
    assert set(j["tables"]) == {"hooks", "stow"}
    assert not T.refusals(j)
    path, key = T.pack_path(build, "cocking")
    assert path.exists() and path.parent == T.pack_path(build, "cocking")[0].parent and key == m["build_hash"]


def test_unknown_part_is_a_plain_400():
    from px2_twin.api.server import app

    r = TestClient(app).get("/api/twin/toy_pack", params={"build": "p2_sized", "part": "nope"})
    assert r.status_code == 400


def test_toy_code_packs_carry_the_toy_code_fingerprint(monkeypatch):
    # COORD-CACHE (12-21): packs baked by px2_twin/toy (outside build.cache_key) are named by that code too, so a build
    # cache shared by main and the worktrees never serves one checkout's latch/trigger packs to another's toy code
    monkeypatch.setattr(T, "build_key", lambda name: "k" * 64)
    fp = T.toy_code_fingerprint()
    assert len(fp) == 64 and fp == T.toy_code_fingerprint()
    for part in T.PARTS:  # baked here, from fingerprinted code: name unchanged
        assert T.pack_path("p2_sized", part)[0].name == f"p2_sized_{'k' * 24}_toy_{part}_{T.TOY_PACK_VERSION}.json"
    for part in ("latch", "trigger", "trigger_loads", "bolt_rail"):
        assert T.pack_path("p2_sized", part)[0].name == f"p2_sized_{'k' * 24}_toy_{part}_{T.TOY_PACK_VERSION}_t{fp[:12]}.json"
    monkeypatch.setattr(T, "_TOY_CODE_FP", "0" * 64)  # other toy code: other file
    assert T.pack_path("p2_sized", "latch")[0].name.endswith("_t000000000000.json")
