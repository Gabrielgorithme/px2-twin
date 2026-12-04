"""Cycle timeline contract v1 (CORE-04): schema, adapters, exactness against the sims, conventions."""

from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.cycle import (
    AXIS_XZ,
    CONTRACT_VERSION,
    PHASES,
    CycleSample,
    CycleTimeline,
    RigidPose,
    place_rigid,
    provenance_of,
)
from px2_twin.core.cycle_adapters import FORCE_NOTE_TOL, SEAM_TOL, CycleModel, lever_joint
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
    assert {m.name for m in metas if not m.simulated} == {"return_cocked", "launch", "after_shot"}
    assert all(m.sources == [] for m in metas if not m.simulated)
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
            pa, pb = sa.poses[part], sb.poses[part]
            jump = abs(pb.angle_deg - pa.angle_deg)
            assert (jump > SEAM_TOL) == ((lbl, f"{part}.angle") in listed)
            for i, ax in enumerate("xyz"):
                jump = abs(pb.origin_B[i] - pa.origin_B[i])
                assert (jump > SEAM_TOL) == ((lbl, f"{part}.origin_{ax}") in listed), (lbl, part, ax)
        for k in ("string_x_B", "string_z_B"):
            if k in sa.scalars and k in sb.scalars:
                jump = abs(sb.scalars[k].value - sa.scalars[k].value)
                assert (jump > SEAM_TOL) == ((lbl, k) in listed), (lbl, k)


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


# ---------------------------------------------------------------------------
# Audit CORE-04 #1
# ---------------------------------------------------------------------------


def _items(s):
    """Every labelled value of a sample: (kind, id, object)."""
    yield from (("pose", k, v) for k, v in s.poses.items())
    yield from (("shape", k, v) for k, v in s.shapes.items())
    yield from (("scalar", k, v) for k, v in s.scalars.items())
    yield from (("force", f.id, f) for f in s.forces)
    yield from (("contact", c.id, c) for c in s.contacts)


@pytest.fixture(scope="module")
def native(run):
    _, cm, _, _ = run
    return [(seg, c, cm.sample_segment(seg, c)) for seg in cm.segs for c in seg.keys]


def test_trigger_finger_force_only_while_the_trigger_is_pulled(run, native):
    """Finding 1: no finger load is listed while nobody touches the trigger."""
    res, cm, _, _ = run
    lc = res.sims["latch_contact"]
    n_force = 0
    for seg, c, s in native:
        f = [x for x in s.forces if x.id == "trigger_finger"]
        if seg.meta.name == "trigger_pull":
            fr = cm.lc.trigger_pull.rows[int(c)]
            assert s.scalars["trigger_finger_force_N"].value == fr["F_trigger_N"]
            assert [x.value_N for x in f] == ([fr["F_trigger_N"]] if fr["F_trigger_N"] > 0 else [])
            assert "trigger_breakaway_force_N" not in s.scalars
            n_force += len(f)
        elif seg.meta.name == "release" and c == 0.0:
            assert len(f) == 1  # the last trigger_pull frame opens the release segment
        else:
            assert f == [], (seg.meta.name, c)
            assert "trigger_finger_force_N" not in s.scalars
    assert n_force > 20
    # Latched and stowing: the sim's value is there as the break-away pull, not as a force.
    for u in (0.64, 0.75):
        s = cm.sample(u)
        b = s.scalars["trigger_breakaway_force_N"]
        assert b.value == cm.lc.pull_end["F_trigger_N"] and abs(b.value - lc["peak_trigger_pull_N"]) < 0.05
        assert (b.basis, b.provenance) == ("held", "assumed")
        assert abs(s.poses["trigger"].angle_deg) < 1e-9 and not any(x.on == "trigger" for x in s.forces)
    # No finger force anywhere on a uniform scrub outside the pull (interpolated samples too).
    for s in cm.timeline(n=801).samples:
        if any(x.id == "trigger_finger" for x in s.forces):
            assert s.phase in ("trigger_pull", "release") and s.poses["trigger"].basis == "sim"
            assert s.phase == "trigger_pull" or s.coord_value < 0.5


def test_carriage_force_set_is_complete_and_balances(run):
    """Finding 2: friction and the flank contact points of carriage_statics are in the contract."""
    res, cm, _, _ = run
    seg = _seg(cm, "draw")
    cg, ps = res.design.carriage, res.design.plates_sliders
    mu, hw = ps.mu, ps.slot_width_mm / 2.0
    n = 0
    for r in res.sims["carriage_statics"]["points"]:
        if not (seg.meta.coord_end <= r["xR_B"] <= seg.meta.coord_start):
            continue
        s = cm.sample_segment(seg, r["xR_B"])
        fs = {f.id: f for f in s.forces if f.on == "carriage"}
        assert set(fs) == {"string_on_hooks", "midarm_on_carriage", "front_pin_slot_normal",
                           "front_pin_slot_friction", "rear_pin_slot_normal", "rear_pin_slot_friction"}
        assert fs["string_on_hooks"].value_N == r["F_N"] == s.scalars["carriage_F_N"].value
        assert fs["string_on_hooks"].point_B == (r["string_x_B"], 0.0, cg.zs)
        for cid, nk, pin in (("front_pin_slot", "N1_N", (r["xR_B"] + cg.dx, cg.zF)),
                             ("rear_pin_slot", "N2_N", (r["xR_B"], cg.zR))):
            sgn = 1.0 if r[nk] >= 0 else -1.0
            flank = (pin[0], 0.0, pin[1] - sgn * hw)
            assert fs[f"{cid}_normal"].value_N == abs(r[nk]) and fs[f"{cid}_normal"].direction_B == (0.0, 0.0, sgn)
            assert fs[f"{cid}_friction"].value_N == mu * abs(r[nk])
            assert fs[f"{cid}_friction"].direction_B == (1.0, 0.0, 0.0)
            assert fs[f"{cid}_normal"].point_B == flank and fs[f"{cid}_friction"].point_B == flank
            c = next(k for k in s.contacts if k.id == cid)
            assert c.point_B == flank and c.friction_force_N == mu * abs(r[nk]) and c.normal_on == "carriage"
        rp = s.poses["carriage"].origin_B
        fx = sum(f.value_N * f.direction_B[0] for f in fs.values())
        fz = sum(f.value_N * f.direction_B[2] for f in fs.values())
        mom = sum((f.point_B[0] - rp[0]) * f.value_N * f.direction_B[2]
                  - (f.point_B[2] - rp[2]) * f.value_N * f.direction_B[0] for f in fs.values())
        scale = max(1.0, r["F_N"])
        assert abs(fx) < 1e-9 * scale and abs(fz) < 1e-9 * scale and abs(mom) < 1e-8 * scale, (r["xR_B"], fx, fz, mom)
        n += 1
    assert n > 150


def test_provenance_follows_basis_and_nothing_held_is_called_simulated(run, native):
    """Finding 3: held, mirrored and adapter-written values are flagged and labelled assumed."""
    _, cm, _, _ = run
    sim_window = {  # segments in which each group's sim solved the point
        "carriage": {"rest", "unstow", "draw", "close", "pull_away", "tilt"},
        "nut": {"close", "pull_away", "trigger_pull", "release"},
        "sear": {"close", "pull_away", "trigger_pull", "release"},
        "trigger": {"close", "pull_away", "trigger_pull", "release"},
    }
    uniform = [(cm._seg_at(i / 800), None, cm.sample(i / 800)) for i in range(801)]
    seen = set()
    for seg, _c, s in [*native, *uniform]:
        name = seg.meta.name
        for kind, key, v in _items(s):
            seen.add(v.basis)
            if v.basis == "derived":
                assert v.provenance in ("simulated", "assumed")
            else:
                assert v.provenance == provenance_of(v.basis), (name, kind, key)
            if kind in ("pose", "shape") and ("right" in key):
                assert v.basis == "mirrored" and v.provenance == "assumed", (name, key)
            if not seg.meta.simulated:
                assert v.provenance != "simulated", (name, kind, key)
        for part, window in sim_window.items():
            if part in s.poses:
                assert (s.poses[part].basis == "sim") == (name in window), (name, part, s.poses[part].basis)
        if name == "return_cocked":
            assert s.poses["carriage"].basis == "adapter"
            assert (s.poses["lever"].basis, s.poses["lever"].provenance) == ("derived", "assumed")
        if s.string_holder == "free":
            assert s.poses["cam_left"].basis == "held" and s.shapes["limb_left_upper"].provenance == "assumed"
            assert any("string is free" in n for n in s.notes)
        if any(v.basis == "held" for _, _, v in _items(s)):
            assert any("held" in n for n in s.notes), name
    assert seen == {"sim", "derived", "held", "mirrored", "adapter"}
    # The audit's three probes.
    assert cm.sample(0.30).poses["nut"].provenance == "assumed"
    assert cm.sample(0.64).poses["carriage"].provenance == "assumed"
    assert all(p.provenance == "assumed" for p in cm.sample(0.92).poses.values())


def _frame_has_force_info(fr) -> bool:
    """Independent of the adapter: a latch_contact frame the sim evaluated carries a contact point or a force."""
    return (fr["contact_ns_B"] is not None or fr["contact_st_B"] is not None
            or fr["N_ns_N"] != 0 or fr["N_st_N"] != 0 or fr["F_trigger_N"] != 0)


def test_contacts_not_evaluated_by_the_sim_say_so(run, native):
    """Audit 2 finding 1: latch_contact evaluates nut/sear/trigger forces only once its nut is latched.

    The frame data decides, not the phase name: the first pull_away frames hold placeholders.
    """
    _, cm, _, _ = run
    tracks = {"close": cm.lc.close, "pull_away": cm.lc.pull_away, "trigger_pull": cm.lc.trigger_pull,
              "release": cm.lc.release}
    n = {"placeholder_pull_away": 0, "placeholder_nut_held": 0, "evaluated": 0}
    for seg, c, s in native:
        if seg.meta.name not in tracks:
            continue
        fr = tracks[seg.meta.name].rows[int(c)]
        ev = _frame_has_force_info(fr)
        if fr["phase"] in ("approach", "rear_stop", "fire"):
            assert not ev  # the sim passes no force info to these frames
        if fr["phase"] == "trigger_pull":
            assert ev
        for cid in ("nut_sear", "sear_trigger"):
            k = next(x for x in s.contacts if x.id == cid)
            assert k.evaluated == ev, (seg.meta.name, c)
            if not ev:
                assert not k.active and k.point_B is None and k.normal_B is None and k.normal_force_N == 0.0
        if ev:
            n["evaluated"] += 1
            assert not any("does not evaluate" in m.reason for m in s.missing)
            assert ("trigger_breakaway_force_N" in s.scalars) != ("trigger_finger_force_N" in s.scalars)
        else:
            # A placeholder is never shown as a result: no break-away pull, no finger force, a missing entry.
            assert "trigger_breakaway_force_N" not in s.scalars and "trigger_finger_force_N" not in s.scalars
            assert not any(f.on in ("sear", "trigger") for f in s.forces)
            assert any("does not evaluate" in m.reason for m in s.missing)
            if fr["phase"] == "pull_away":
                n["placeholder_pull_away"] += 1
                if fr["holder"] == "nut":
                    # The string is already on the nut and the sim has no sear reaction yet: say so.
                    n["placeholder_nut_held"] += 1
                    assert s.string_holder == "nut"
                    assert next(k for k in s.contacts if k.id == "nut_string").active
                    assert any("not computed" in m.reason for m in s.missing)
    # Frozen preset: 45 pull_away frames without force info, 15 of them with the string on the nut.
    assert n["placeholder_pull_away"] == 45 and n["placeholder_nut_held"] == 15 and n["evaluated"] > 100
    # The audit's probe.
    s = cm.sample(0.5307)
    assert s.phase == "latch" and s.string_holder == "nut" and "trigger_breakaway_force_N" not in s.scalars
    assert all(not k.evaluated for k in s.contacts if k.id in ("nut_sear", "sear_trigger"))
    # Between an unevaluated frame and an evaluated one nothing is interpolated toward the evaluated value.
    pa = cm.lc.pull_away
    first = next(i for i, fr in enumerate(pa.rows) if _frame_has_force_info(fr))
    assert first > 0 and pa.rows[first]["N_ns_N"] > 100
    seg = _seg(cm, "pull_away")
    for c in (first - 0.5, first - 0.01):
        s = cm.sample_segment(seg, c)
        for k in s.contacts:
            if k.id in ("nut_sear", "sear_trigger"):
                assert (k.evaluated, k.active, k.normal_force_N, k.point_B) == (False, False, 0.0, None)
        assert "trigger_breakaway_force_N" not in s.scalars
    s = cm.sample_segment(seg, first + 0.5)
    assert next(k for k in s.contacts if k.id == "nut_sear").evaluated
    for s in cm.timeline(n=2001).samples:
        for k in s.contacts:
            if k.id in ("nut_sear", "sear_trigger") and not k.evaluated:
                assert not k.active and k.normal_force_N == 0.0 and k.point_B is None


def test_carriage_bushings_are_in_the_contract(run, native):
    """Audit 2 finding 3: the bushing that closes the nut is placed by the contract, as latch_contact has it."""
    res, cm, _, _ = run
    frames = {id(f): f for f in res.sims["latch_contact"]["frames"]}
    car = next(p for p in cm.parts() if p.id == "carriage")
    polys_c = car.geometry_ref["bushings_C"]
    assert len(polys_c) == len(res.sims["latch_contact"]["frames"][0]["bushings_B"]) >= 1
    assert car.geometry_ref["bushings_C_max_dev_mm"] < 0.003  # frozen preset: rigid with the carriage
    tracks = {"close": cm.lc.close, "pull_away": cm.lc.pull_away}
    n = 0
    for seg, c, s in native:
        has = [k for k in s.shapes if k.startswith("carriage_bushing_")]
        if seg.meta.name not in tracks:
            assert has == []  # only where latch_contact's carriage is the carriage shown
            continue
        fr = tracks[seg.meta.name].rows[int(c)]
        assert id(fr) in frames
        for i, poly_b in enumerate(fr["bushings_B"]):
            sh = s.shapes[f"carriage_bushing_{i}"]
            assert (sh.basis, sh.provenance) == ("sim", "simulated")
            assert [(q[0], q[2]) for q in sh.points_B] == [tuple(q) for q in poly_b]  # the sim's own points
            placed = place_rigid(s.poses["carriage"], polys_c[i], "XZ")
            assert max(math.hypot(a[0] - q[0], a[2] - q[1]) for a, q in zip(placed, poly_b)) < 0.003
            n += 1
    assert n > 400


def test_slider_beam_flank_contacts_are_in_the_point_result(run):
    """Audit 2 finding 4: slider_beam's contacts along y and the loads it solved with are exported."""
    res, cm, _, _ = run
    sb = res.sims["slider_beam"]
    pr = cm.timeline(n=3).point_results[0]
    for k in ("evaluated_F_N", "evaluated_C_N", "evaluated_N1_N", "evaluated_N2_N", "worst_flank_peak_MPa",
              "worst_bore_peak_MPa", "worst_bend_MPa"):
        assert pr.values[k].value == sb[k]
    want = [(f"{d}_{fl['name']}", pin, tuple(fl["flank_y_range"]), fl["load_N"], fl["p_mean_MPa"], fl["p_peak_MPa"],
             fl["p_bore_peak_MPa"])
            for d, pin in (("D1", "front_pin"), ("D2", "rear_pin")) for fl in sb[d]["flanks"]]
    got = [(c.id, c.on_pin, c.y_range_B, c.load_N, c.p_mean_MPa, c.p_peak_MPa, c.p_bore_peak_MPa)
           for c in pr.line_contacts]
    assert got == want and len(got) == 8
    for d, key in (("D1", "evaluated_N1_N"), ("D2", "evaluated_N2_N")):
        assert pr.values[f"{d}_total_normal_N"].value == sb[key]
        assert pr.values[f"{d}_sigma_bend_MPa"].value == sb[d]["sigma_bend_MPa"]
    assert max(c.p_peak_MPa for c in pr.line_contacts) == sb["worst_flank_peak_MPa"]


def test_latch_close_shows_both_string_forces(run):
    """Finding 4: draw_force's and carriage_statics' string force are both in the sample, with a note."""
    res, cm, _, _ = run
    seg = _seg(cm, "close")
    cs = cm.cs
    n = 0
    for c in seg.keys:
        s = cm.sample_segment(seg, c)
        if "carriage_F_N" not in s.scalars:
            continue
        x_r = s.poses["carriage"].origin_B[0]
        assert s.scalars["carriage_F_N"].value == cs.at(-x_r)["F_N"]
        soh = next(f for f in s.forces if f.id == "string_on_hooks")
        assert soh.value_N == s.scalars["carriage_F_N"].value and soh.source == "carriage_statics"
        diff = abs(s.scalars["string_force_N"].value - s.scalars["carriage_F_N"].value)
        assert (diff > FORCE_NOTE_TOL) == any("two string forces" in t for t in s.notes)
        n += diff > FORCE_NOTE_TOL
    assert n > 50
    s0 = cm.sample_segment(seg, 0.0)
    assert abs(s0.scalars["carriage_F_N"].value - s0.scalars["string_force_N"].value) > 4.0  # 219.31 vs 214.24 N


def test_limb_tip_pose_carries_the_clamp_assembly(run, native):
    """Finding 5: the parts on the limb tips have their own pose; it reproduces the cam axle."""
    _, cm, _, _ = run
    parts = {p.id: p for p in cm.parts()}
    off = parts["limb_tip_left"].geometry_ref["axle_offset_local"]
    off_r = parts["limb_tip_right"].geometry_ref["axle_offset_local"]
    assert parts["limb_tip_left"].cad_components and parts["cam_left"].cad_components == ["A. Cam-1/LeftCam-1"]
    n = 0
    for _seg_, _c, s in native:
        assert ("limb_tip_left" in s.poses) == ("cam_left" in s.poses) == ("limb_tip_right" in s.poses)
        if "cam_left" not in s.poses:
            continue
        tip = s.shapes["limb_left_upper"].points_B[-1]
        assert s.poses["limb_tip_left"].origin_B[:2] == tip[:2]
        assert s.poses["limb_tip_left"].angle_deg == s.scalars["limb_tip_deg"].value
        for side, o in (("left", off), ("right", off_r)):
            axle = place_rigid(s.poses[f"limb_tip_{side}"], [o], "XY")[0]
            assert math.dist(axle, s.poses[f"cam_{side}"].origin_B) < 0.02  # limb_xy is rounded to 0.01 mm
        n += 1
    assert n > 1000


def test_primary_string_wraps_the_hook_pins_as_draw_force_models_it(run):
    res, cm, _, _ = run
    cad = cm.cad
    r, py = cad.hook_pin_r_mm, cad.hook_pin_y_B
    s = cm.sample(0.3)
    assert s.string_holder == "carriage"
    for side, sg in (("left", 1.0), ("right", -1.0)):
        pts = s.shapes[f"string_primary_{side}"].points_B
        sx = s.scalars["string_x_B"].value
        assert pts[0] == (sx, 0.0, s.scalars["string_z_B"].value) and pts[1][:2] == (sx, sg * py)
        pc = (sx + r, sg * py)
        arc = pts[1:-1]
        assert all(abs(math.dist(p[:2], pc) - r) < 1e-9 for p in arc)
        b, c = arc[-1], pts[-1]
        leg = math.dist(b[:2], c[:2])
        assert abs((b[0] - pc[0]) * (c[0] - b[0]) + (b[1] - pc[1]) * (c[1] - b[1])) / (r * leg) < 1e-3  # tangent
    assert s.shapes["string_primary_left"].provenance == "simulated"
    assert s.shapes["string_primary_right"].basis == "mirrored"
    held_by_nut = cm.sample(0.56)
    assert held_by_nut.string_holder == "nut" and "not modelled" in held_by_nut.shapes["string_primary_left"].note


@pytest.fixture(scope="module")
def run_cad_baseline():
    eng = TwinEngine()
    cad = load_snapshot()
    res = eng.run(load_preset("cad_baseline"), cad=cad)
    return res, CycleModel.from_result(res, cad=cad, engine=eng)


def test_another_preset_builds_and_round_trips(run_cad_baseline):
    res, cm = run_cad_baseline
    tl = cm.timeline(n=121)
    js = tl.model_dump_json()
    assert CycleTimeline.model_validate_json(js).model_dump_json() == js
    assert len(cm.timeline().samples) == sum(s.meta.n_native for s in cm.segs)
    # This preset's latch_contact tilts the carriage in the latch window; the draw segment does not.
    tilt = [s for s in tl.seams if s.quantity == "carriage.angle" and s.between == "draw.draw -> latch.close"]
    entry = res.sims["latch_contact"]["frames"][0]["carriage_tilt_deg"]
    assert len(tilt) == 1 and tilt[0].after == entry and abs(entry) > 1.0


def test_carriage_forces_on_a_tilted_carriage_say_so(run_cad_baseline, run):
    """Audit 2 finding 2: carriage_statics solves tilt 0; a sample that shows them on a tilted carriage says it."""
    _, cm = run_cad_baseline
    n = 0
    for seg in cm.segs:
        for c in seg.keys:
            s = cm.sample_segment(seg, c)
            has_set = any(f.id == "midarm_on_carriage" for f in s.forces)
            tilted = abs(s.poses["carriage"].angle_deg) > 1e-3
            noted = any("for a carriage at tilt 0" in x for x in s.notes)
            assert noted == (has_set and tilted), (seg.meta.name, c)
            n += noted
    assert n == 67
    s = cm.sample_segment(_seg(cm, "close"), 0.0)
    note = next(x for x in s.notes if "for a carriage at tilt 0" in x)
    assert "2.276" in note and "-0.441" in note
    # Frozen preset: the carriage is never tilted while the forces are attached.
    _, cm0, _, _ = run
    for u in (0.2, 0.39, 0.45):
        assert not any("for a carriage at tilt 0" in x for x in cm0.sample(u).notes)


def test_string_back_on_the_sims_parked_carriage_is_not_placed_on_the_stowed_one(run):
    """latch_contact can report holder "slider" in a fire frame; the contract's carriage is stowed then."""
    res, _, _, _ = run
    sims = copy.deepcopy(res.sims)
    fire = [f for f in sims["latch_contact"]["frames"] if f["phase"] == "fire"]
    fire[-1]["holder"] = "slider"
    cm = CycleModel(sims, res.design, load_snapshot())
    seg = _seg(cm, "release")
    s = cm.sample_segment(seg, seg.keys[-1])
    assert s.string_holder == "carriage"  # the sim's statement is kept
    hook = next(k for k in s.contacts if k.id == "hook_string")
    assert not hook.active and hook.point_B is None
    assert not any(f.on == "carriage" for f in s.forces)
    assert any("hook_string is not placed" in x for x in s.notes)


def test_latch_that_does_not_capture_still_builds(run):
    """latch_contact with no trigger_pull or fire frames (captured false): fallbacks, no finger force."""
    res, _, _, _ = run
    sims = copy.deepcopy(res.sims)
    lc = sims["latch_contact"]
    lc["frames"] = [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop", "pull_away")]
    cm = CycleModel(sims, res.design, load_snapshot())
    tl = cm.timeline(n=201)
    js = tl.model_dump_json()
    assert CycleTimeline.model_validate_json(js).model_dump_json() == js
    for s in tl.samples:
        assert not any(f.id == "trigger_finger" for f in s.forces)
        if s.phase in ("trigger_pull", "release"):
            assert "trigger_finger_force_N" not in s.scalars


# ---------------------------------------------------------------------------
# TWIN-5 (contract 1.2.0): the shot from shot_dynamics, the bolt, dry fire, tension and load arrows
# ---------------------------------------------------------------------------

TWIN5_FORCES = ("string_tension_", "cable_tension_", "pin_load_", "tip_on_limb_")
PRELAUNCH_REF = ROOT / "tests" / "cycle_prelaunch_reference.json"


@pytest.fixture(scope="module")
def shot_models(run):
    res, _, _, _ = run
    cad = load_snapshot()
    return {m: CycleModel(res.sims, res.design, cad, shot=m) for m in ("timeline", "dry_fire")}


def _shot_natives(cm):
    out = []
    for seg in cm.segs:
        if seg.meta.phase in ("launch", "after_shot") and seg.meta.simulated:
            out += [(seg, c, cm.sample_segment(seg, c)) for c in seg.keys]
    return out


def _force(s, fid):
    return next(f for f in s.forces if f.id == fid)


def _prelaunch_rows(cm, strip_new: bool):
    rows = []
    for seg in cm.segs:
        if seg.meta.phase in ("launch", "after_shot"):
            continue
        for c in seg.keys:
            d = cm.sample_segment(seg, c).model_dump(mode="json")
            d.pop("contract_version")
            if strip_new:
                d["forces"] = [f for f in d["forces"] if not f["id"].startswith(TWIN5_FORCES)]
            rows.append(d)
    return rows


def test_shot_samples_are_the_shot_dynamics_timeline_samples(run, shot_models):
    """Every launch / after_shot native sample is its shot_dynamics timeline sample, re-indexed: equal, not close."""
    res, _, _, _ = run
    sd = res.sims["shot_dynamics"]
    cad = load_snapshot()
    for mode, src in (("timeline", sd["timeline"]), ("dry_fire", sd["dry_fire_timeline"])):
        nat = _shot_natives(shot_models[mode])
        assert len(nat) == len(src) and len(src) > 50
        for (seg, c, s), t in zip(nat, src):
            assert c == t["time_s"] and s.scalars["time_s"].value == t["time_s"] and s.simulated
            assert s.scalars["Tp_N"].value == t["Tp_N"] and s.scalars["Ts_N"].value == t["Ts_N"]
            assert s.scalars["beta_mm"].value == t["beta_mm"] and s.scalars["cam_phi_deg"].value == t["cam_phi_deg"]
            assert s.scalars["string_x_B"].value == t["nock_B"][0] and s.scalars["string_z_B"].value == t["nock_B"][2]
            cl, cr = s.poses["cam_left"], s.poses["cam_right"]
            assert cl.origin_B == (t["axle_xy_B"][0], t["axle_xy_B"][1], cad.cam.axle_z_B)
            assert cl.angle_deg == t["cam_phi_deg"] and cr.angle_deg == -t["cam_phi_deg"]
            assert cr.origin_B[1] == -t["axle_xy_B"][1] and cr.basis == "mirrored"
            assert s.poses["limb_tip_left"].angle_deg == t["tip_deg"]
            assert [p[:2] for p in s.shapes["limb_left_upper"].points_B] == [tuple(p) for p in t["limb_xy_B"]]
            assert [(p[0], -p[1]) for p in s.shapes["limb_right_lower"].points_B] == [tuple(p) for p in t["limb_xy_B"]]
            for fid, key, mag_key in (("pin_load_left", "pin_load_xy_N", None), ("tip_on_limb_left", "clamp_load_xy_N", None)):
                f = _force(s, fid)
                fx, fy = t[key]
                assert f.value_N == math.hypot(fx, fy)
                assert abs(f.value_N * f.direction_B[0] - fx) < 1e-9 and abs(f.value_N * f.direction_B[1] - fy) < 1e-9
            f = _force(s, "string_tension_left")
            assert f.value_N == t["Tp_N"] and f.direction_B[:2] == tuple(t["u_primary_xy"])
            assert f.point_B[:2] == tuple(t["primary_tangent_xy_B"])
            f = _force(s, "cable_tension_left")
            assert f.value_N == t["Ts_N"] and f.direction_B[:2] == tuple(t["u_secondary_xy"])
            if mode == "timeline":
                assert s.poses["bolt"].origin_B[0] == t["bolt_x_B"] and s.scalars["bolt_x_B"].value == t["bolt_x_B"]
                assert s.scalars["v_bolt_mps"].value == t["v_bolt_mps"] and s.scalars["bolt_on_string"].value == t["contact"]
    # launch ends at the bolt's departure, after_shot runs to the end of the sim's run
    cm = shot_models["timeline"]
    row = next(r for r in sd["rows"] if r["bolt_gr"] == sd["timeline_bolt_gr"])
    lau, aft = (next(g for g in cm.segs if g.meta.phase == p) for p in ("launch", "after_shot"))
    assert max(lau.keys) <= row["t_exit_ms"] * 1e-3 < min(aft.keys)
    assert lau.meta.coord_name == "time_s" and aft.meta.coord_end == sd["timeline"][-1]["time_s"]
    assert lau.meta.sources == aft.meta.sources == ["shot_dynamics"]


def test_shot_phases_labels(shot_models):
    """In the shot nothing is written by the adapter; held parts are flagged; the right side is mirrored."""
    for mode, cm in shot_models.items():
        for seg, _c, s in _shot_natives(cm):
            for kind, key, v in _items(s):
                # the one exception (handoff TWIN-5): the null "bolt" placeholder of every bolt-less sample
                assert v.basis != "adapter" or (mode == "dry_fire" and key == "bolt" and v.value is None), (mode, kind, key)
                assert v.source and v.provenance in ("simulated", "assumed")
                if v.basis != "derived":
                    assert v.provenance == provenance_of(v.basis), (mode, kind, key)
                if key.endswith("_right") or (kind in ("pose", "shape") and "right" in key):
                    assert v.basis == "mirrored" and v.provenance == "assumed", (mode, key)
            for part in ("carriage", "lever", "midarm", "nut", "sear", "trigger"):
                assert s.poses[part].basis == "held", (mode, part)
            assert any("held" in n for n in s.notes)
            assert s.poses["cam_left"].basis == "sim" and s.string_holder == "free"


def test_dry_fire_ends_at_the_brace_crossing_without_a_bolt(run, shot_models):
    res, _, _, _ = run
    sd = res.sims["shot_dynamics"]
    cm = shot_models["dry_fire"]
    row = sd["dry_fire"]
    lau, aft = (next(g for g in cm.segs if g.meta.phase == p) for p in ("launch", "after_shot"))
    t_last = lau.keys[-1]
    # simulate() stops a dry fire inside the step that crosses brace; the last 10 us record is just before it
    assert row["at_brace"]["t_ms"] == row["t_exit_ms"]
    assert 0.0 <= row["t_exit_ms"] * 1e-3 - t_last <= 10e-6
    assert not aft.meta.simulated and lau.meta.simulated
    for _seg, _c, s in _shot_natives(cm):
        assert "bolt" not in s.poses and s.scalars["bolt"].value is None
        assert any(m.item == "bolt" and "dry fire" in m.reason for m in s.missing)
        assert "v_nock_mps" in s.scalars and "v_bolt_mps" not in s.scalars
    assert next(p for p in cm.parts() if p.id == "bolt").kind == "not_simulated"
    s = cm.sample((aft.meta.u0 + aft.meta.u1) / 2)
    assert any("brace crossing" in m.reason for m in s.missing)
    pr = next(p for p in cm.timeline(n=11).point_results if p.sim == "shot_dynamics")
    assert pr.values["at_brace_Tp"].value == row["at_brace"]["Tp"] and pr.values["Tp_peak_N"].value == row["Tp_peak_N"]


def test_release_to_launch_seam_is_reported(run, shot_models):
    res, _, _, _ = run
    sd = res.sims["shot_dynamics"]
    for cm in shot_models.values():
        rel = next(g for g in cm.segs if g.meta.phase == "release")
        end = cm.sample_segment(rel, rel.meta.coord_end)
        seams = {s.quantity: s for s in cm.timeline(n=11).seams if s.between == "release.release -> launch.launch"}
        sx = seams["string_x_B"]
        assert sx.before == end.scalars["string_x_B"].value and sx.after == sd["timeline"][0]["nock_B"][0]
        assert abs(sx.after - sd["latched_string_x_B"]) < 1e-9
        se = seams["bow_energy_above_brace_J"]
        assert se.after == sd["E_shot_J"] and se.delta == se.after - se.before
        assert "nut-held" in se.note or "basis" in se.note


def test_tension_and_load_arrows_in_loading(run):
    """string / cable tension, pin load and tip-on-limb per side, with source, provenance and basis."""
    _, cm, _, _ = run
    n = 0
    for seg in cm.segs:
        if seg.meta.name not in ("draw", "close", "pull_away"):
            continue
        for c in seg.keys[::7]:
            s = cm.sample_segment(seg, c)
            if "Tp_N" not in s.scalars:
                assert not any(f.id.startswith(TWIN5_FORCES) for f in s.forces)
                continue
            n += 1
            tl, tr = _force(s, "string_tension_left"), _force(s, "string_tension_right")
            assert tl.value_N == s.scalars["Tp_N"].value == tr.value_N
            assert tl.basis == "derived" and tl.provenance == "simulated" and tr.basis == "mirrored"
            assert abs(math.hypot(*tl.direction_B[:2]) - 1.0) < 1e-12 and tl.on == "cam_left"
            assert tr.direction_B == (tl.direction_B[0], -tl.direction_B[1], 0.0)
            pts = s.shapes["string_primary_left"].points_B
            leg = (pts[-2][0] - pts[-1][0], pts[-2][1] - pts[-1][1])
            assert abs(leg[0] * tl.direction_B[1] - leg[1] * tl.direction_B[0]) < 1e-9 * math.hypot(*leg)
            assert _force(s, "cable_tension_left").value_N == s.scalars["Ts_N"].value
            axle = _force(s, "strings_on_axle_left")
            for fid in ("pin_load_left", "tip_on_limb_left"):
                f = _force(s, fid)
                assert f.value_N == axle.value_N and f.direction_B == axle.direction_B and f.basis == "sim"
            assert _force(s, "pin_load_right").basis == "mirrored" and _force(s, "tip_on_limb_right").on == "limbs"
            assert _force(s, "pin_load_left").point_B == s.poses["cam_left"].origin_B
    assert n > 30


def test_everything_before_launch_is_unchanged(run, run_cad_baseline, shot_models):
    """Shot mode changes nothing before launch, and before launch only the TWIN-5 arrows were added: sample for
    sample against the pre-TWIN-5 reference (skipped if a cycle sim's version moved past it)."""
    res, cm0, _, _ = run
    base = _prelaunch_rows(cm0, strip_new=False)
    for cm in shot_models.values():
        assert _prelaunch_rows(cm, strip_new=False) == base
    ref = json.loads(PRELAUNCH_REF.read_text(encoding="utf-8"))
    res_b, cm_b = run_cad_baseline
    moved = {n: v for n, v in cm0.sim_versions.items() if n in ref["sim_versions"] and v != ref["sim_versions"][n]}
    if moved:
        pytest.skip(f"cycle sims moved past the TWIN-5 reference: {moved}")
    for name, model in (("frozen_2026_11_29", cm0), ("cad_baseline", cm_b)):
        rows = _prelaunch_rows(model, strip_new=True)
        raw = json.dumps(rows, sort_keys=True, separators=(",", ":"))
        assert len(rows) == ref["n_samples"][name]
        assert hashlib.sha256(raw.encode()).hexdigest() == ref["sha256"][name], name
    cm_bs = CycleModel(res_b.sims, res_b.design, load_snapshot(), shot="timeline")
    assert _prelaunch_rows(cm_bs, strip_new=False) == _prelaunch_rows(cm_b, strip_new=False)


def test_shot_timeline_round_trips_and_default_is_unchanged(run, shot_models):
    _, cm0, _, _ = run
    for cm in shot_models.values():
        tl = cm.timeline(n=61)
        js = tl.model_dump_json()
        assert CycleTimeline.model_validate_json(js).model_dump_json() == js
        assert tl.contract_version == CONTRACT_VERSION == "1.2.0"
    assert next(p for p in shot_models["timeline"].parts() if p.id == "bolt").kind == "rigid_xz"
    assert next(p for p in cm0.parts() if p.id == "bolt").kind == "not_simulated"
    assert not any(p.sim == "shot_dynamics" for p in cm0.timeline(n=5).point_results)
    with pytest.raises(ValueError):
        CycleModel.from_result(run[0], shot="nonsense")


def test_api_cycle_shot_mode(run):
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app

    client = TestClient(app)
    r = client.post("/api/cycle", json={"n": 41, "include_shapes": False, "shot": "timeline"})
    assert r.status_code == 200
    segs = {s["phase"]: s for s in r.json()["segments"]}
    assert segs["launch"]["simulated"] and segs["launch"]["coord_name"] == "time_s"
    r = client.post("/api/cycle", json={"n": 41, "include_shapes": False})
    segs = {s["phase"]: s for s in r.json()["segments"]}
    assert not segs["launch"]["simulated"] and segs["launch"]["coord_name"] == "progress"
    assert client.post("/api/cycle", json={"u": 0.3, "shot": "bogus"}).status_code == 422
