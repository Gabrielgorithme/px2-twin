"""TIMELINE-GAPS: the timeline the 3D view plays carries every force through the rear stop and back, and lets nut and
string go on one clock. Expected values are read from the cocking pack, the hand-over table and the release model; the
only limits are the task's (joins within 1 %) and the nut groove's own play."""

from __future__ import annotations

import json
import math

import pytest

from px2_twin.core import string_handover as SH
from px2_twin.twin import service as svc
from px2_twin.twin.toy_pack import get_pack

BUILD = "p2_sized"
JOIN = 0.01  # acceptance: joins within 1 %
FORCES = ("string_tension_left", "cable_tension_left", "pin_load_left", "tip_on_limb_left", "string_on_hooks",
          "midarm_on_carriage", "hand_on_lever")


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers_gaps"))
    s.warm(BUILD)
    return s


@pytest.fixture(scope="module")
def answers(service):
    return {k: json.loads(service.timeline(build=BUILD, ringdown=True, smooth=True, **kw))
            for k, kw in (("bolt", {"bolt_gr": 250.0}), ("dry", {"dry_fire": True}))}


@pytest.fixture(scope="module")
def model(service, answers):
    return service.cycle_model(BUILD, 250.0, answers["bolt"]["twin_request"]["ea_kN"], ringdown=True, smooth=True)


def _val(s, k):
    v = s["scalars"].get(k)
    return None if v is None else v["value"]


def _forces(s):
    return {f["id"]: f for f in s["forces"]}


def _hooked(p):
    return [s for s in p["samples"] if s["phase"] in ("draw", "latch") and s["string_holder"] == "carriage"]


def test_no_force_is_missing_while_the_carriage_holds_the_string(answers, model):
    for p in answers.values():
        S = _hooked(p)
        xs = [s["poses"]["carriage"]["origin_B"][0] for s in S]
        assert min(xs) == pytest.approx(model.design.carriage.rear_stop_x_B, abs=0.01)  # the stroke reaches the stop
        for s in S:
            f = _forces(s)
            assert set(FORCES) <= set(f), (s["u"], set(FORCES) - set(f))
            for k in ("string_force_N", "Tp_N", "Ts_N", "cam_phi_deg", "limb_tip_deg", "draw_mm", "carriage_hand_N"):
                assert _val(s, k) is not None, (s["u"], k)
            assert (_val(s, "limb_strain_pct") is None) != (_val(s, "limb_strain_overtravel_pct") is None)
            assert "cam_left" in s["poses"] and "limb_left_upper" in s["shapes"]


def test_the_bow_is_the_table_play_cocks_on(answers):
    tab = get_pack(BUILD, "cocking")["tables"]["hooks"]
    xs, col = tab["x"]["values"], {k: c["values"] for k, c in tab["columns"].items()}
    for s in _hooked(answers["bolt"]):
        if _forces(s).get("string_on_nut"):
            continue
        x = s["poses"]["carriage"]["origin_B"][0]
        i = max(j for j in range(len(xs) - 1) if xs[j] <= x + 1e-9)
        w = (x - xs[i]) / (xs[i + 1] - xs[i])
        for k, c in (("string_force_N", "string_force_N"), ("Tp_N", "Tp_N"), ("cam_phi_deg", "cam_phi_deg")):
            assert _val(s, k) == pytest.approx(col[c][i] + w * (col[c][i + 1] - col[c][i]), rel=1e-6, abs=1e-6)
        if s["segment"] in ("draw", "close"):  # pulling: the pack's own hand force (carriage_statics)
            hand = col["pull_hand_N"][i] + w * (col["pull_hand_N"][i + 1] - col["pull_hand_N"][i])
            assert _val(s, "carriage_hand_N") == pytest.approx(hand, rel=5e-3, abs=0.05)


def _at_rear_pin(cm, x):
    """The pull_away sample whose rear pin is at x (the segment's coordinate is latch_contact's frame index)."""
    seg = next(g for g in cm.segs if g.meta.name == "pull_away")
    lo, hi = seg.meta.coord_start, seg.meta.coord_end
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if seg.state(mid).rear_pin[0] < x:
            lo = mid
        else:
            hi = mid
    return cm.sample_segment(seg, hi)


def test_forces_join_within_one_percent(model):
    cm = model
    seg = {g.meta.name: g for g in cm.segs}
    hx, tr = float(cm.ho["hx"]), cm.ho["transitions"]
    pairs = {"draw -> latch": (cm.sample_segment(seg["draw"], seg["draw"].meta.coord_end),
                               cm.sample_segment(seg["close"], seg["close"].meta.coord_start)),
             "onto the rear stop": (cm.sample_segment(seg["close"], seg["close"].meta.coord_end),
                                    cm.sample_segment(seg["ease_off"], 0.0)),
             "off the rear stop": (cm.sample_segment(seg["ease_off"], 1.0),
                                   cm.sample_segment(seg["pull_away"], seg["pull_away"].meta.coord_start))}
    for k in ("nut_touch_x_B", "nut_on_sear_x_B", "teeth_release_x_B"):
        pairs[k] = tuple(_at_rear_pin(cm, tr[k] - hx + d) for d in (-1e-4, 1e-4))
    pairs["pull-away -> return"] = (cm.sample_segment(seg["pull_away"], seg["pull_away"].meta.coord_end),
                                    cm.sample_segment(seg["return_cocked"], seg["return_cocked"].meta.coord_start))
    for name, (a, b) in pairs.items():
        fa, fb = ({f.id: f.value_N for f in s.forces} for s in (a, b))
        ref = float(a.scalars["string_force_N"].value)
        for k in sorted(set(fa) | set(fb)):
            va, vb = fa.get(k, 0.0), fb.get(k, 0.0)
            # a force that starts or ends does so within 1 % of the string force; one on both sides within 1 % of itself
            limit = JOIN * max(abs(va), abs(vb)) + 0.05 if k in fa and k in fb else JOIN * ref
            assert abs(va - vb) <= limit, (name, k, va, vb)
        for k in ("string_force_N", "Tp_N", "Ts_N"):
            assert b.scalars[k].value == pytest.approx(a.scalars[k].value, rel=JOIN), (name, k)


STEP_MM = 0.1  # BOW-JUMP's rule: the drawn bow's step across the hand-over, beyond the steps just before and after it


def _drawn_bow(s):
    """Limb line, limb tip, cable, and 36 points on a circle of the cam's own size (r 40 mm holds its outline), mm."""
    cam, tip = s.poses["cam_left"], s.poses["limb_tip_left"]
    a = [math.radians(cam.angle_deg + 10 * k) for k in range(36)]
    return {"cam": [(cam.origin_B[0] + 40 * math.cos(q), cam.origin_B[1] + 40 * math.sin(q), 0.0) for q in a],
            "limb tip": [tip.origin_B], "limb": s.shapes["limb_left_upper"].points_B,
            "cable": s.shapes["cable_secondary_left"].points_B}


def _step(a, b):
    a, b = _drawn_bow(a), _drawn_bow(b)
    return {k: max(math.dist(p, q) for p, q in zip(a[k], b[k])) for k in a}


@pytest.mark.parametrize("build", [BUILD, "p2_pick"])
def test_the_drawn_bow_does_not_jump_at_the_hand_over(build, service, model):
    """0.02 mm of carriage travel across the nut's touch, its landing on the sear and the teeth letting go, against the
    same travel just before and just after. The poses hang on the position alone, so both ways are the same samples."""
    if build != BUILD:
        service.warm(build)
    cm = model if build == BUILD else service.cycle_model(build, 250.0, 300.0, smooth=True)
    hb = get_pack(build, "cocking")["handover_bow"]
    assert hb["joined"] == (hb["table"] is not None) == (hb["off_by"] <= 0.01) == (build == BUILD), hb["why"]
    d, hx, tr = 0.01, float(cm.ho["hx"]), cm.ho["transitions"]
    t0, t1, t2 = (tr[k] - hx for k in ("nut_touch_x_B", "nut_on_sear_x_B", "teeth_release_x_B"))
    for lo, hi in ((t0 - d, t1 + d), (t2 - d, t2 + d)):
        w = hi - lo
        P = [_at_rear_pin(cm, x) for x in (lo - w, lo, hi, hi + w)]
        before, across, after = (_step(a, b) for a, b in zip(P, P[1:]))
        print(build, round(lo, 3), {k: round(v, 4) for k, v in across.items()})
        for k, v in across.items():
            assert v <= max(before[k], after[k]) + STEP_MM, (build, lo, k, before[k], v, after[k])


def test_the_load_passes_to_the_nut_one_way(model):
    """Every 0.05 mm of the first 6 mm off the stop: the teeth's share only falls, the nut's only grows."""
    x0 = float(model.design.carriage.rear_stop_x_B)
    S = [_at_rear_pin(model, x0 + 0.05 * i) for i in range(1, 121)]
    car = [next(f.value_N for f in s.forces if f.id == "string_on_hooks") for s in S]
    nut = [next((f.value_N for f in s.forces if f.id == "string_on_nut"), 0.0) for s in S]
    assert all(b <= a + 1e-6 for a, b in zip(car, car[1:])) and all(b >= a - 1e-6 for a, b in zip(nut, nut[1:]))
    assert nut[0] == 0.0 and nut[-1] > 200.0


def test_carriage_is_in_balance_at_every_sample(answers):
    """Along X and Z, the friction turning round at the rear stop included."""
    for s in _hooked(answers["bolt"]):
        f = _forces(s)
        ids = ("string_on_hooks", "midarm_on_carriage", "front_pin_slot_normal", "rear_pin_slot_normal",
               "front_pin_slot_friction", "rear_pin_slot_friction")
        for ax in (0, 2):
            assert sum(f[i]["value_N"] * f[i]["direction_B"][ax] for i in ids) == pytest.approx(0.0, abs=0.05), s["u"]


def test_hand_eases_off_on_the_stop_and_the_missing_hand_force_is_said(answers):
    S = answers["bolt"]["samples"]
    ease = [s for s in S if s["segment"] == "ease_off"]
    assert len(ease) >= 2 and all(any("the hand eases off" in n for n in s["notes"]) for s in ease)
    assert len({s["poses"]["lever"]["angle_deg"] for s in ease}) == 1, "the lever stands still"
    hand = [_val(s, "carriage_hand_N") for s in ease]
    assert all(b < a for a, b in zip(hand, hand[1:]))
    off = [s for s in S if s["segment"] in ("pull_away", "return_cocked", "tilt") and s["string_holder"] == "nut"]
    assert off
    for s in off:
        assert _val(s, "carriage_hand_N") is None and "hand_on_lever" not in _forces(s)
        assert any("hand force on the return stroke" in m["item"] and "not modelled" in m["reason"] for m in s["missing"])


@pytest.mark.parametrize("shot", ["bolt", "dry"])
def test_nut_and_string_leave_together(answers, service, shot):
    p = answers[shot]
    S = p["samples"]
    rel = [s for s in S if s["segment"] == "release"]
    held = [s for s in S if s["phase"] == "trigger_pull"][-1]
    for s in rel:  # nothing opens before the shot's clock starts
        for part in ("nut", "sear", "trigger"):
            assert s["poses"][part]["angle_deg"] == rel[0]["poses"][part]["angle_deg"]
    assert abs(rel[0]["poses"]["nut"]["angle_deg"] - held["poses"]["nut"]["angle_deg"]) < 0.1
    shot_s = [s for s in S if s["phase"] in ("launch", "after_shot")]
    ea = p["twin_request"]["ea_kN"]
    rm = service._builds[BUILD].gaps.release(service.cycle_model(BUILD, 250.0 if shot == "bolt" else None, ea, smooth=True))
    n0, x0 = rel[0]["poses"]["nut"]["angle_deg"], _val(shot_s[0], "string_x_B")
    assert _val(shot_s[0], "time_s") == 0.0 and shot_s[0]["poses"]["nut"]["angle_deg"] == pytest.approx(n0, abs=1e-6)
    for s in shot_s:
        t = _val(s, "time_s") * 1e3
        assert n0 - s["poses"]["nut"]["angle_deg"] == pytest.approx(rm.at(t)[0], abs=1e-6)
    # the string the release model turns the nut with, against the shot's, for as long as the nut holds it: never left
    # behind by more than the cord's play in the nut groove, never ahead by more than the served cord's radius
    cord_r = 2.25 - SH.GROOVE_PLAY_MM
    for s in shot_s:
        t = _val(s, "time_s") * 1e3
        if t <= rm.events["string_clear_ms"]:
            behind = rm.string_x(t) - (_val(s, "string_x_B") - x0)
            assert -cord_r <= behind <= SH.GROOVE_PLAY_MM, (t, behind)
            # and the drawn string is never through the nut's front horn (0.3 mm: the contact spring's own give is 0.21)
            assert _val(s, "string_x_B") - x0 <= rm.horn_x(n0 - s["poses"]["nut"]["angle_deg"]) + 0.3, t


@pytest.mark.parametrize("shot", ["bolt", "dry"])
def test_the_drawn_string_leaves_the_nut_when_the_jaws_let_it_go(service, answers, shot):
    """STRING-JAW: from the break on the string is never inside the CAD nut; once let go it is the sim's own straight line."""
    from importlib import import_module

    import numpy as np
    import trimesh

    SC = import_module("px2_twin.web.3d.checks.string_clearance")
    index = json.loads((SC.REPO / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
    mesh = index["builds"].get(BUILD, index["default"])
    part = json.loads((SC.REPO / f"px2_twin/web/3d/twin/partmap_{mesh}.json").read_text(encoding="utf-8"))["parts"]["nut"]
    node = next(n for n in part["nodes"] if n.startswith("NutV2"))
    sc = trimesh.load(SC.REPO / "data" / "meshes" / mesh / "px2.glb", force="scene")
    T, g = sc.graph[node]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    tri, closed = SC.closed_mesh(m)
    cad = np.linalg.inv(SC.pose_matrix(part["cad_pose"]))
    r = SC.string_spec()["runs"]["string_primary"]["d_mm"] / 2
    S = [s for s in answers[shot]["samples"] if s["segment"] == "release" or s["phase"] == "launch"]
    n_round = 0
    for s in S:
        P = np.array(s["shapes"]["string_primary_left"]["points_B"])
        assert s["phase"] != "launch" or P[0][0] == pytest.approx(_val(s, "string_x_B"), abs=1e-9)  # the nock is the sim's
        n_round += s["phase"] == "launch" and len(P) > 3
        M = np.linalg.inv(SC.pose_matrix(s["poses"]["nut"]) @ cad)
        X = SC.densify(P, 0.2)
        X = (np.c_[X, np.ones(len(X))] @ M.T)[:, :3]
        X = X[np.all((X > tri.min((0, 1)) - 2) & (X < tri.max((0, 1)) + 2), axis=1)]
        if len(X):
            depth, k, _ = SC.worst_depth(tri, closed, X, r)
            assert depth[k] <= 0.03, (s["u"], depth[k])
    assert n_round >= 5 and len(S[-1]["shapes"]["string_primary_left"]["points_B"]) == 3


def test_answers_without_the_display_layer_do_not_use_it(service, answers):
    cm = service.cycle_model(BUILD, 250.0, answers["bolt"]["twin_request"]["ea_kN"], ringdown=True)
    assert cm.gaps is None
