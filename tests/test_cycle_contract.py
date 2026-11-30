"""Cycle timeline contract v1 (CORE-04): schema, adapters, exactness against the sims, conventions."""

from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.cycle import AXIS_XZ, CONTRACT_VERSION, PHASES, CycleSample, CycleTimeline, RigidPose, place_rigid
from px2_twin.core.cycle_adapters import SEAM_TOL, CycleModel, lever_joint
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.frames import c_to_b, cam_to_b

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_FILE = ROOT / "docs" / "core" / "cycle_contract.schema.json"


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


@pytest.fixture(scope="module")
def run():
    eng = TwinEngine()
    cad = load_snapshot()
    res = eng.run(load_preset("frozen_2026_11_29"), cad=cad)
    before = _h(res.sims)
    snapshot = copy.deepcopy(res.sims)
    cm = CycleModel.from_result(res, cad=cad, engine=eng)
    return res, cm, before, snapshot


def _seg(cm, name):
    return next(s for s in cm.segs if s.meta.name == name)


def test_phases_cover_the_cycle_in_order(run):
    _, cm, _, _ = run
    metas = [s.meta for s in cm.segs]
    assert metas[0].u0 == 0.0 and metas[-1].u1 == 1.0
    for a, b in zip(metas, metas[1:]):
        assert a.u1 == b.u0 and a.u1 > a.u0
    seen = []
    for m in metas:
        if not seen or seen[-1] != m.phase:
            seen.append(m.phase)
    assert tuple(seen) == PHASES
    assert {m.phase for m in metas if not m.simulated} == {"launch", "after_shot"}
    for u in (0.0, 0.25, 0.5, 0.75, 1.0):
        s = cm.sample(u)
        assert s.contract_version == CONTRACT_VERSION
        assert s.phase in PHASES


def test_building_the_timeline_leaves_sim_results_unchanged(run):
    res, cm, before, snapshot = run
    tl = cm.timeline()  # every native sample
    cm.timeline(n=51)
    assert len(tl.samples) == sum(s.meta.n_native for s in cm.segs)
    assert _h(res.sims) == before
    assert res.sims == snapshot


def test_draw_samples_reproduce_draw_force_and_carriage_statics_exactly(run):
    res, cm, _, _ = run
    seg = _seg(cm, "draw")
    hx = res.design.carriage.hx
    x0, x1 = seg.meta.coord_start, seg.meta.coord_end
    n = 0
    for p in res.sims["draw_force"]["points"]:
        x_r = p["string_x_B"] - hx
        if not (x1 <= x_r <= x0):
            continue
        s = cm.sample_segment(seg, x_r)
        assert s.scalars["string_force_N"].value == p["hook_N"]
        assert s.scalars["limb_strain_pct"].value == p["strain_pct"]
        assert s.poses["cam_left"].angle_deg == p["phi_deg"]
        assert s.poses["cam_left"].origin_B[:2] == tuple(p["axle_xy"])
        assert [q[:2] for q in s.shapes["limb_left_upper"].points_B] == [tuple(q) for q in p["limb_xy"]]
        n += 1
    assert n > 150
    m = 0
    for r in res.sims["carriage_statics"]["points"]:
        if not (x1 <= r["xR_B"] <= x0):
            continue
        s = cm.sample_segment(seg, r["xR_B"])
        assert s.scalars["carriage_hand_N"].value == r["hand_N"]
        assert s.scalars["carriage_N1_N"].value == r["N1_N"]
        assert (s.scalars["lever_joint_x_B"].value, s.scalars["lever_joint_z_B"].value) == tuple(r["lever_joint_B"])
        m += 1
    assert m > 150


def test_stow_and_catch_samples_reproduce_stow_kinematics_exactly(run):
    res, cm, _, _ = run
    for name in ("unstow", "tilt"):
        seg = _seg(cm, name)
        for r in res.sims["stow_kinematics"]["samples"]:
            s = cm.sample_segment(seg, r["progress"])
            c = s.poses["carriage"]
            assert (c.origin_B[0], c.origin_B[2], c.angle_deg) == (r["rear_pin_x_B"], r["rear_pin_z_B"], r["tilt_deg"])
            assert (s.scalars["lever_joint_x_B"].value, s.scalars["lever_joint_z_B"].value) == tuple(r["lever_joint_B"])
            assert s.scalars["carriage_to_string_clearance_mm"].value == r["plate_to_string_clr_mm"]
            assert s.scalars["front_pin_z_B"].value == r["front_pin_z_B"]


def test_latch_samples_reproduce_latch_contact_frames_exactly(run):
    res, cm, _, _ = run
    frames = res.sims["latch_contact"]["frames"]
    tracks = {"close": cm.lc.close, "pull_away": cm.lc.pull_away, "trigger_pull": cm.lc.trigger_pull,
              "release": cm.lc.release}
    covered = set()
    for name, tr in tracks.items():
        seg = _seg(cm, name)
        for i, fr in enumerate(tr.rows):
            s = cm.sample_segment(seg, float(i))
            assert s.poses["nut"].angle_deg == -fr["nut_deg"]
            assert s.poses["sear"].angle_deg == -fr["sear_deg"]
            assert s.poses["trigger"].angle_deg == -fr["trigger_deg"]
            assert (s.scalars["string_x_B"].value, s.scalars["string_z_B"].value) == tuple(fr["string_B"])
            ns = next(c for c in s.contacts if c.id == "nut_sear")
            assert ns.normal_force_N == fr["N_ns_N"]
            assert ns.active == (fr["contact_ns_B"] is not None)
            if name in ("close", "pull_away"):
                c = s.poses["carriage"]
                assert (c.origin_B[0], c.origin_B[2], c.angle_deg) == (*fr["rear_pin_B"], fr["carriage_tilt_deg"])
            covered.add(id(fr))
    assert all(id(f) in covered for f in frames), "every latch_contact frame maps onto the timeline"


def test_lever_closure_matches_both_sims(run):
    res, cm, _, _ = run
    lv = res.design.lever
    for r in res.sims["carriage_statics"]["points"]:
        j = lever_joint(tuple(lv.pivot_B), lv.crank_radius_mm, lv.midarm_length_mm, (r["xR_B"], res.design.carriage.zR))
        assert math.dist(j, r["lever_joint_B"]) < 1e-9
    for r in res.sims["stow_kinematics"]["samples"]:
        j = lever_joint(tuple(lv.pivot_B), lv.crank_radius_mm, lv.midarm_length_mm, (r["rear_pin_x_B"], r["rear_pin_z_B"]))
        assert math.dist(j, r["lever_joint_B"]) < 1e-9


def test_pose_conventions_match_frames_module(run):
    res, cm, _, _ = run
    # Carriage (XZ, about -Y): placing C-frame points equals frames.c_to_b at a stowed, tilted pose.
    s = cm.sample(_seg(cm, "tilt").meta.u1 - 1e-9)
    car = s.poses["carriage"]
    pts_c = [[20.0, 11.0], [-2.8, 19.5], [5.32, 11.0]]
    exp = c_to_b(pts_c, car.origin_B[0], car.origin_B[2], math.radians(car.angle_deg))
    got = place_rigid(car, pts_c, "XZ")
    for g, e in zip(got, exp):
        assert abs(g[0] - e[0]) < 1e-9 and g[1] == 0.0 and abs(g[2] - e[1]) < 1e-9
    assert car.angle_deg < -50.0  # stowed nose-down, tilt negative as in the handoff
    # Cam (XY, about +Z) equals frames.cam_to_b; the right cam is the mirror image.
    s = cm.sample(0.3)
    cl, cr = s.poses["cam_left"], s.poses["cam_right"]
    prof = cm.df.cam_primary_local_xy[:20]
    exp = cam_to_b(prof, cl.origin_B[:2], cl.angle_deg)
    got = place_rigid(cl, prof, "XY")
    assert max(abs(g[0] - e[0]) + abs(g[1] - e[1]) for g, e in zip(got, exp)) < 1e-9
    got_r = place_rigid(cr, [[p[0], -p[1]] for p in prof], "XY")
    assert max(abs(gr[0] - g[0]) + abs(gr[1] + g[1]) for gr, g in zip(got_r, got)) < 1e-9
    # Nut: contract angle = -latch_contact angle; placement equals the existing latch panel's rotPt(p, -deg).
    fr = cm.lc.pull_end
    nut = RigidPose(origin_B=(cm.lc.geometry["nut_pivot_B"][0], 0.0, cm.lc.geometry["nut_pivot_B"][1]),
                    axis_B=AXIS_XZ, angle_deg=-fr["nut_deg"], source="test")
    a = math.radians(-fr["nut_deg"])
    for p, g in zip(cm.lc.geometry["nut_poly_rel_B"], place_rigid(nut, cm.lc.geometry["nut_poly_rel_B"], "XZ")):
        ex = nut.origin_B[0] + p[0] * math.cos(a) - p[1] * math.sin(a)
        ez = nut.origin_B[2] + p[0] * math.sin(a) + p[1] * math.cos(a)
        assert abs(g[0] - ex) < 1e-9 and abs(g[2] - ez) < 1e-9


def test_seams_are_reported_not_smoothed(run):
    res, cm, _, _ = run
    tl = cm.timeline(n=11)
    entry = res.sims["latch_contact"]["frames"][0]
    hx, zs = res.design.carriage.hx, res.design.carriage.zs
    sx = next(s for s in tl.seams if s.between == "draw.draw -> latch.close" and s.quantity == "string_x_B")
    sz = next(s for s in tl.seams if s.between == "draw.draw -> latch.close" and s.quantity == "string_z_B")
    assert sx.before == entry["rear_pin_B"][0] + hx and sx.after == entry["string_B"][0]
    assert sz.before == zs and sz.after == entry["string_B"][1]
    # Every boundary jump larger than SEAM_TOL is in the list, and nothing else is.
    listed = {(s.between, s.quantity) for s in tl.seams}
    for a, b in zip(cm.segs, cm.segs[1:]):
        sa = cm.sample_segment(a, a.meta.coord_end, u=a.meta.u1)
        sb = cm.sample_segment(b, b.meta.coord_start, u=b.meta.u0)
        lbl = f"{a.meta.phase}.{a.meta.name} -> {b.meta.phase}.{b.meta.name}"
        for part in set(sa.poses) & set(sb.poses):
            jump = abs(sb.poses[part].angle_deg - sa.poses[part].angle_deg)
            assert (jump > SEAM_TOL) == ((lbl, f"{part}.angle") in listed)


def test_within_segment_motion_is_continuous(run):
    _, cm, _, _ = run
    bounds = [s.meta.u0 for s in cm.segs]
    n = 4001
    prev = cm.sample(0.0)
    for i in range(1, n):
        u = i / (n - 1)
        cur = cm.sample(u)
        if any(prev.u < b <= u for b in bounds):
            prev = cur
            continue
        for part in set(prev.poses) & set(cur.poses):
            pa, pb = prev.poses[part], cur.poses[part]
            assert math.dist(pa.origin_B, pb.origin_B) < 2.0, (u, part)
            assert abs(pa.angle_deg - pb.angle_deg) < 5.0, (u, part)
        prev = cur


def test_unsimulated_phases_say_so(run):
    _, cm, _, _ = run
    for phase, owner in (("launch", "BAL-03"), ("after_shot", "BAL-04")):
        seg = next(s for s in cm.segs if s.meta.phase == phase)
        s = cm.sample((seg.meta.u0 + seg.meta.u1) / 2)
        assert s.simulated is False
        assert any(m.owner == owner and "string" in m.item for m in s.missing)
        assert not s.shapes and "cam_left" not in s.poses and "string_x_B" not in s.scalars
    assert all(any(m.item == "bolt" for m in cm.sample(u).missing) for u in (0.1, 0.5, 0.9))


def test_carriage_forces_only_while_the_hooks_hold_the_string(run):
    _, cm, _, _ = run
    for s in cm.timeline(n=401).samples:
        has_cs = "carriage_hand_N" in s.scalars
        if has_cs:
            assert s.string_holder == "carriage"
        if s.phase == "draw":
            assert has_cs
    s = cm.sample(_seg(cm, "pull_away").meta.u1 - 1e-6)
    assert s.string_holder == "nut" and "carriage_hand_N" not in s.scalars


def test_out_of_range_values_are_missing_not_extrapolated(run):
    res, cm, _, _ = run
    rear_stop = cm.sample_segment(_seg(cm, "close"), _seg(cm, "close").meta.coord_end)
    full_draw_x = min(p["string_x_B"] for p in res.sims["draw_force"]["points"])
    assert rear_stop.scalars["string_x_B"].value < full_draw_x
    assert "string_force_N" not in rear_stop.scalars and "cam_left" not in rear_stop.poses
    assert any("outside draw_force range" in m.reason for m in rear_stop.missing)


def test_json_schema_file_is_current():
    exp = {
        "contract_version": CONTRACT_VERSION,
        "timeline": CycleTimeline.model_json_schema(),
        "sample": CycleSample.model_json_schema(),
    }
    assert json.loads(SCHEMA_FILE.read_text(encoding="utf-8")) == exp, (
        "regenerate with: python -m px2_twin.core.cycle_schema_dump"
    )


def test_api_cycle(run):
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    client = TestClient(app)
    r = client.post("/api/cycle", json={"u": 0.3})
    assert r.status_code == 200
    body = r.json()
    assert body["contract_version"] == CONTRACT_VERSION and body["sample"]["phase"] == "draw"
    r = client.post("/api/cycle", json={"n": 21, "include_shapes": False})
    assert r.status_code == 200
    tl = r.json()
    assert len(tl["samples"]) == 21 and tl["samples"][5]["shapes"] == {}
    assert [s["phase"] for s in tl["segments"]][0] == "return"
    assert client.get("/api/cycle/schema").status_code == 200
