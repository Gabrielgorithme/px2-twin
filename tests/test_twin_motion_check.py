"""TWIN-SMOOTH: the motion checker (tools/twin_motion_check.py) and the display layer's helpers (core/cycle_smooth.py).

Synthetic timelines with known motion: a smooth motion has no jump, an injected step is found with its stage boundary,
the loop back is a snap, a bolt that appears is listed apart, the speed ratio uses the item's own neighbourhood. The
real answer is checked in px2_twin/web/3d/test_motion.py (it needs the warm twin server).
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from px2_twin.core import cycle_smooth as cs
from tools import twin_motion_check as tmc

NUT_CAD = {"origin_B": [-185.9867, 0.0, 16.0], "axis_B": [0.0, -1.0, 0.0], "angle_deg": 0.7831}


def _payload(angles, phases, string_x=None, bolt=None):
    n = len(angles)
    S = []
    for i, (a, (ph, seg)) in enumerate(zip(angles, phases)):
        s = {"u": i / (n - 1), "phase": ph, "segment": seg, "scalars": {}, "missing": [],
             "poses": {"nut": {**NUT_CAD, "angle_deg": a}}, "shapes": {}}
        if string_x is not None:
            x = string_x[i]
            s["shapes"]["string_primary_left"] = {"points_B": [[x, 0.0, 25.0], [-65.0, 80.0, 23.0]]}
        if bolt is not None and bolt[i] is not None:
            s["poses"]["bolt"] = {"origin_B": [bolt[i], 0.0, 25.0], "axis_B": [0.0, -1.0, 0.0], "angle_deg": 0.0}
        S.append(s)
    return {"samples": S, "twin_request": {"build": "p2_pick", "bolt_gr": 250.0, "ea_kN": 300.0}}


def test_smooth_motion_has_no_jump_and_the_loop_back_is_closed():
    n = 40
    ang = [0.7831 + 40.0 * math.sin(2 * math.pi * i / (n - 1)) for i in range(n)]  # last sample = first: closed
    ph = [("draw", "draw")] * 20 + [("latch", "close")] * 20
    r = tmc.check(_payload(ang, ph))
    assert r["n_at_stage_change"] == 0 and r["jumps"] == []
    # the old viewer rule (no blend across segments) makes the stage change a snap: found there
    r0 = tmc.check(_payload(ang, ph), viewer="segment")
    assert [j["boundary"] for j in r0["jumps"]] == ["draw.draw -> latch.close"] and r0["jumps"][0]["snap"]


def test_injected_step_is_found_with_its_boundary_and_the_loop_back():
    n = 40
    ang = [0.7831 + 0.2 * i for i in range(n)]  # 0.2 deg per sample, about 0.1 mm at the nut's far corner
    ang[25:] = [a + 8.0 for a in ang[25:]]  # an 8 deg jump between samples 24 and 25
    ph = [("release", "release")] * 25 + [("launch", "launch")] * 15
    r = tmc.check(_payload(ang, ph))
    by = {(j["i"], j["boundary"]) for j in r["jumps"]}
    assert (24, "release.release -> launch.launch") in by
    loop = [j for j in r["jumps"] if j["boundary"].startswith("loop back")]
    assert loop and loop[0]["snap"] and loop[0]["i"] == n - 1  # 8 + 7.8 deg back to the start, never blended
    assert r["n_at_stage_change"] == 2 and all(j["at_stage_change"] for j in r["jumps"])
    lines = tmc.summary(r)
    assert 5 <= len(lines) <= 12 and "jumps at stage changes: 2" in lines[1]


def test_a_bounce_is_not_a_jump_but_a_lone_fast_step_is():
    # string bouncing with sharp turning points (the ring-down): fast straight runs, slow steps that straddle the turn
    xs = []
    x, v = -40.0, 6.0
    for i in range(60):
        xs.append(x)
        x += v if i % 5 != 4 else v * 0.1
        if i % 5 == 4:
            v = -v
    ph = [("after_shot", "ring_down")] * 60
    r = tmc.check(_payload([0.7831] * 60, ph, string_x=xs))
    assert not [j for j in r["jumps"] if j["item"] == "string_primary_left" and not j["boundary"].startswith("loop")]
    xs2 = [-40.0 + 0.05 * i for i in range(60)]
    xs2[30:] = [x + 6.0 for x in xs2[30:]]
    r2 = tmc.check(_payload([0.7831] * 60, ph, string_x=xs2))
    j = [j for j in r2["jumps"] if j["item"] == "string_primary_left" and not j["boundary"].startswith("loop")]
    assert [x["i"] for x in j] == [29] and j[0]["boundary"] == "inside after_shot.ring_down"


def test_bolt_presence_is_listed_not_a_jump():
    n = 20
    bolt = [None] * 5 + [-183.0 + (0.0 if i < 12 else 40.0 * (i - 11)) for i in range(5, n)]
    ph = [("stow", "tilt")] * 5 + [("trigger_pull", "trigger_pull")] * 7 + [("launch", "launch")] * 8
    r = tmc.check(_payload([0.7831] * n, ph, bolt=bolt))
    ev = [(p["event"], p["i"]) for p in r["presence"] if p["item"] == "bolt"]
    assert ev == [("appears", 4), ("disappears", n - 1)]
    assert r["bolt"]["contiguous"] and r["bolt"]["first"].startswith("trigger_pull")
    assert r["bolt"]["n_samples"] == 15 and r["bolt"]["last_x_B"] == pytest.approx(-183.0 + 40.0 * 8)


def test_blend_polyline_keeps_both_ends_exact_and_thin_keys_bounds_the_error():
    a = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0)]
    b = [(0.0, 0.0, 1.0), (2.0, 1.0, 1.0)]
    assert cs.blend_polyline(a, b, 0.0) == a and cs.blend_polyline(a, b, 1.0) == b
    mid = cs.blend_polyline(a, b, 0.5)
    assert all(abs(p[2] - 0.5) < 1e-12 for p in mid) and len(mid) == 3  # union of breakpoints 0, 0.5, 1
    # thin_keys: a straight line between kept samples within the tolerance of every native one
    keys = [i * 1e-4 for i in range(400)]
    rows = [{"nock_B": [-40.0 + 15.0 * math.sin(k * 2e3), 0.0, 25.0], "beta_mm": 0.0, "cam_phi_deg": 278.0,
             "tip_deg": 0.0} for k in keys]
    kept = cs.thin_keys(keys, rows, tol=1.0)
    assert kept[0] == keys[0] and kept[-1] == keys[-1] and 10 < len(kept) < 200
    xs = {k: r["nock_B"][0] for k, r in zip(keys, rows)}
    for k0, k1 in zip(kept, kept[1:]):
        for k in keys:
            if k0 < k < k1:
                w = (k - k0) / (k1 - k0)
                assert abs(xs[k0] + (xs[k1] - xs[k0]) * w - xs[k]) <= 1.0 + 1e-9
    assert cs.smoothstep(0.0) == 0.0 and cs.smoothstep(1.0) == 1.0 and cs.smoothstep(0.5) == 0.5


# ---------------------------------------------------------------------------- TWIN-SNAP: the hand-over check
IDENT = {"origin_B": [0.0, 0.0, 0.0], "axis_B": [0.0, -1.0, 0.0], "angle_deg": 0.0}


def _notch_seat(pid, x_face, y_half, z_c):
    """A seat part: a U notch open to the rear (back face at x_face, jaws 1.6 above and below z_c reaching 3 mm back),
    |y| <= y_half, at its CAD pose = IDENT. The cord pulled forward rests in it at z_c, centre x_face - offset."""
    import numpy as np
    import trimesh

    def box(x0, x1, z0, z1):
        b = trimesh.creation.box(extents=[x1 - x0, 2 * y_half, z1 - z0])
        b.apply_translation([(x0 + x1) / 2, 0.0, (z0 + z1) / 2])
        return b

    m = trimesh.util.concatenate([box(x_face, x_face + 3.0, z_c - 4.0, z_c + 4.0),
                                  box(x_face - 3.0, x_face, z_c + 1.6, z_c + 4.0),
                                  box(x_face - 3.0, x_face, z_c - 4.0, z_c - 1.6)])
    sp, _ = trimesh.sample.sample_surface_even(m, 60000, radius=0.03, seed=1)
    return {"pid": pid, "tri": np.asarray(m.triangles), "pts": np.vstack([sp, m.vertices]), "cad_inv": np.eye(4)}


def _handover_payload(car_x, nut_x, drawn):
    """Carriage seat face at car_x(i), nut seat face at nut_x(i) (both moved by pose translation); drawn (x, seat)."""
    S = [{"u": 0.0, "phase": "draw", "segment": "draw", "poses": {}, "shapes": {}, "scalars": {}}]
    phases = [("latch", "close")] * (len(car_x) - 2) + [("stow", "return_cocked")] * 2
    for i, (cx, nx, (dx, seatname)) in enumerate(zip(car_x, nut_x, drawn)):
        pts = [[dx, 0.0, 25.0], [dx, 12.0, 25.0], [-60.0, 60.0, 25.0]]
        S.append({"u": (i + 1) / (len(car_x) + 1), "phase": phases[i][0], "segment": phases[i][1],
                  "string_holder": "carriage" if seatname == "sliders" else "nut",
                  "poses": {"carriage": {**IDENT, "origin_B": [cx, 0.0, 0.0]},
                            "nut": {**IDENT, "origin_B": [nx, 0.0, 0.0]}},
                  "shapes": {"string_primary_left": {"points_B": pts},
                             "string_primary_right": {"points_B": [[p[0], -p[1], p[2]] for p in pts]}},
                  "scalars": {"string_seat": {"value": seatname}}})
    S[0]["shapes"] = S[1]["shapes"]
    S[0]["scalars"] = S[1]["scalars"]
    S[0]["poses"] = S[1]["poses"]
    return {"samples": S, "twin_request": {"build": "p2_pick"}}


@pytest.fixture()
def seat_boxes(monkeypatch):
    seats = {"sliders": _notch_seat("carriage", 0.0, 5.9, 25.0), "nut": _notch_seat("nut", 0.0, 3.3125, 25.0)}
    monkeypatch.setattr(tmc, "_seat_meshes", lambda pm, mesh: seats)
    monkeypatch.setattr(tmc, "_mesh_files", lambda mesh, build=None: ({"parts": {}}, {}))
    return seats


def test_handover_contact_and_gap_in_a_notch():
    import numpy as np

    from px2_twin.core.string_seat import seat

    M = _notch_seat("nut", 10.0, 3.3125, 25.0)
    off = seat("nut").offset_mm
    x, z = tmc._contact(M, IDENT, seat("nut"), 8.0, 25.4, off)
    assert x == pytest.approx(10.0 - off, abs=0.03) and z == pytest.approx(25.0, abs=0.3)
    g, _ = tmc._gap(M, IDENT, np.array([[9.0, 0.0, 25.0]]), off)
    assert g == pytest.approx(1.0 - off, abs=0.01)  # centreline 1.0 from the back face: 0.336 into the served cord
    g, _ = tmc._gap(M, IDENT, np.array([[7.5, 0.0, 25.0]]), off)
    assert g == pytest.approx(1.6 - off, abs=0.01)  # in the notch, 1.6 from both jaws
    g, _ = tmc._gap(M, IDENT, np.array([[10.5, 0.0, 25.0]]), off)
    assert g < -off  # centreline inside the part


def test_handover_smooth_takeover_passes_and_each_fault_is_found(seat_boxes):
    back = 1.336  # served cord offset: the centre run rests this far behind the notch's back face
    n = 8
    car = [-190.5 + 1.0 * i for i in range(n)]  # the carriage goes forward 1 mm per sample (no tie with the nut)
    nut = [-186.0] * n  # the nut is closed
    good = [(min(c, -186.0) - back, "sliders" if c < -186.0 else "nut") for c in car]
    h = tmc.handover(_handover_payload(car, nut, good), mesh="x")
    assert h["n_fail"] == 0, [(r["i"], r["deviation_mm"], r["gap_mm"], r["gap_mid_mm"]) for r in h["rows"] if not r["pass"]]
    assert h["handover"] == h["handover_drawn"] and len(h["handover"]) == 1
    # the old fault: the string stays drawn on the carriage after the nut has taken it, then snaps onto the nut
    late = [(c - back, "sliders") if i < 6 else (-186.0 - back, "nut") for i, c in enumerate(car)]
    h = tmc.handover(_handover_payload(car, nut, late), mesh="x")
    assert h["n_dev"] >= 1 and h["n_pen"] >= 1  # drawn through the closed nut, on the wrong seat
    # an injected step of 2 mm of the drawn contact while the theory stays
    jumpy = list(good)
    jumpy[6] = (jumpy[6][0] + 2.0, jumpy[6][1])
    h = tmc.handover(_handover_payload(car, nut, jumpy), mesh="x")
    assert h["n_jump"] >= 1 and h["n_pen"] >= 1
    assert len(tmc.handover_summary(h)) <= 10


def test_taut_half_wraps_the_second_seat_only_while_it_is_under_the_cord():
    on_nut = cs.taut_half(-183.0, [(-183.0 + 1.836, 2.8125, 1.836)], (-75.0, 40.0))
    assert on_nut[0] == (-183.0, 0.0) and on_nut[1] == pytest.approx((-183.0, 2.8125))
    near = cs.taut_half(-183.0, [(-183.0 + 1.836, 2.8125, 1.836), (-182.0 + 1.336, 10.0, 1.336)], (-75.0, 40.0))
    assert max(p[1] for p in near[:-1]) > 10.0  # the carriage edge still bends the cord
    far = cs.taut_half(-183.0, [(-183.0 + 1.836, 2.8125, 1.836), (-150.0 + 1.336, 10.0, 1.336)], (-75.0, 40.0))
    assert far == on_nut  # released: the carriage edge is inside the cord's hull


# ---------------------------------------------------------------------------- TWIN-COCK: tuck, pins, cushions
# Synthetic cocking strokes on the p2_pick mesh's part map (px2_2026-12-04, exported stowed): the carriage on the CAD
# pin paths (rear pin on z 6, front pin on z 17 then the stow arc about (-15.2097, 0) R 17), lever and midarm by the
# crank closure, the cushions posed by cycle_smooth.cushion_poses; then the same stroke with the faults Gabriel saw
# (12-09): the stow arc 4.64 mm behind the cut slot, the cushions carried rigidly with the carriage.

from px2_twin.core.cycle_adapters import lever_joint  # noqa: E402

PIVOT, CRANK, MIDARM = (-229.89, 6.0), 86.4, 125.4  # p2_pick design.lever
FRONT_C, CLOSER_C = (20.0, 11.0), (5.32, 11.0)


def _xz_pose(x, z, a):
    return {"origin_B": [x, 0.0, z], "axis_B": [0.0, -1.0, 0.0], "angle_deg": a}


def _carriage_on_arc(ph_deg, arc_x):
    pitch = math.hypot(*FRONT_C)
    ph = math.radians(ph_deg)
    fx, fz = arc_x + 17.0 * math.sin(ph), 17.0 * math.cos(ph)
    h = fz - 6.0
    rx = fx - math.sqrt(pitch * pitch - h * h)
    return rx, math.degrees(math.atan2(h, fx - rx) - math.atan2(FRONT_C[1], FRONT_C[0]))


def _cock_payload(arc_x=-15.2097, cushions=True):
    stroke = [("draw", "draw", x, 0.0) for x in np.linspace(-170.0, -40.0, 14)]
    stroke += [("stow", "tilt", *_carriage_on_arc(a, arc_x)) for a in np.linspace(0.0, 104.0001, 27)]
    stroke.insert(14, ("stow", "return_cocked", arc_x - 20.0, 0.0))  # straight run to the top of the curve
    stroke += [("trigger_pull", "trigger_pull", *_carriage_on_arc(104.0001, arc_x))] * 2
    path = [_carriage_on_arc(a, arc_x) for a in np.linspace(0.0, 104.0001, 400)]
    closer = []
    for rx, t in path:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        closer.append((rx + CLOSER_C[0] * c - CLOSER_C[1] * s, 6.0 + CLOSER_C[0] * s + CLOSER_C[1] * c))
    S = []
    for i, (ph, seg, rx, tilt) in enumerate(stroke):
        j = lever_joint(PIVOT, CRANK, MIDARM, (rx, 6.0))
        P = {"carriage": _xz_pose(rx, 6.0, tilt),
             "lever": _xz_pose(PIVOT[0], PIVOT[1], math.degrees(math.atan2(j[1] - PIVOT[1], j[0] - PIVOT[0]))),
             "midarm": _xz_pose(j[0], j[1], math.degrees(math.atan2(6.0 - j[1], rx - j[0])))}
        if cushions:
            for pid, ((x, z), a) in cs.cushion_poses((rx, 6.0), tilt, FRONT_C, CLOSER_C, (arc_x, 0.0), 17.0,
                                                     closer).items():
                P[pid] = _xz_pose(x, z, a)
        S.append({"u": i / (len(stroke) - 1), "phase": ph, "segment": seg, "scalars": {}, "missing": [], "poses": P,
                  "shapes": {}})
    return {"samples": S, "twin_request": {"build": "p2_pick", "bolt_gr": 250.0, "ea_kN": 300.0}}


def test_cock_check_passes_on_the_cad_paths_with_cushions_along_the_slot():
    c = tmc.cock(_cock_payload())
    assert c["cushions_in_map"] == ["cushion_closer", "cushion_front", "cushion_rear"]
    assert c["tuck_pass"] and c["pins_pass"] and c["axis_pass"] and c["n_fail"] == 0, tmc.cock_summary(c)
    held = c["tuck"]["held stowed pose (first trigger_pull sample)"]
    assert abs(held["lever_off_deg"]) <= tmc.TUCK_DEG and held["carriage_origin_off_mm"] <= tmc.TUCK_MM
    assert max(v["mm"] for v in c["worst_on_path"].values()) <= tmc.PATH_MM
    assert max(v["deg"] for v in c["worst_axis"].values()) <= tmc.AXIS_DEG


def test_cock_check_finds_the_short_stow_and_the_pins_off_the_slot():
    c = tmc.cock(_cock_payload(arc_x=-15.2097 - 4.641))  # the brace-derived arc of 12-09
    held = c["tuck"]["held stowed pose (first trigger_pull sample)"]
    assert not c["tuck_pass"] and held["carriage_origin_off_mm"] == pytest.approx(4.641, abs=0.01)
    assert held["lever_off_deg"] < -8.0  # the lever short of tucked
    assert not c["pins_pass"]
    assert c["worst_on_path"]["pin front"]["mm"] == pytest.approx(4.641, abs=0.05)
    assert c["worst_on_path"]["pin rear"]["mm"] <= tmc.PATH_MM  # the rear pin stays in its straight slot


def test_cock_check_finds_cushions_carried_rigidly_with_the_carriage():
    c = tmc.cock(_cock_payload(cushions=False))  # no cushion pose: they ride with the carriage (animate.js rideWith)
    assert c["tuck_pass"] and not c["axis_pass"]
    # the rear cushion, straight in the CAD (stowed, tilt -55.1), is drawn turned 55.1 deg in the upright draw
    assert c["worst_axis"]["cushion_rear"]["deg"] == pytest.approx(55.11, abs=0.05)
    assert c["worst_on_path"]["cushion_rear centre"]["mm"] > 0.5  # its centre, ahead of the pin, leaves the slot


def test_closer_cushion_has_no_step_at_a_path_vertex():
    """TOY-ACC-PER-QUANTITY: a carriage on a vertex of the closer-rod path (a stow sample is one), a rounding error to
    either side of it: the same angle, not the direction of one or the other segment."""
    arc_x, phis = -15.2097, np.linspace(0.0, 104.0001, 200)

    def closer(ph):
        rx, t = _carriage_on_arc(ph, arc_x)
        return cs.cushion_poses((rx, 6.0), t, FRONT_C, CLOSER_C, (arc_x, 0.0), 17.0, path)["cushion_closer"]

    path = []
    for ph in phis:
        rx, t = _carriage_on_arc(ph, arc_x)
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        path.append((rx + CLOSER_C[0] * c - CLOSER_C[1] * s, 6.0 + CLOSER_C[0] * s + CLOSER_C[1] * c))
    seg = [math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) for p, q in zip(path, path[1:])]
    turns = 0
    for k in range(1, len(phis) - 1):
        lo, at, hi = (closer(phis[k] + d)[1] for d in (-1e-6, 0.0, 1e-6))
        assert abs(hi - lo) < 1e-3 and abs(at - lo) < 1e-3, (k, lo, at, hi)
        assert at == pytest.approx(0.5 * (seg[k - 1] + seg[k]), abs=1e-3), k  # between its two segments
        turns += abs(seg[k] - seg[k - 1]) > 0.05
    assert turns > 100  # the segments do turn at the vertices: a law that picks one of them fails above


# ---------------------------------------------------------------------------- TWIN-MEAS: the 2D carriage close-up
def _panel_geometry():
    import json as _json
    from pathlib import Path as _Path

    from px2_twin.twin.slot_geometry import carriage_slots

    pre = _json.loads((_Path(__file__).resolve().parents[1] / "data" / "presets" / "str03_pick_camD_30x5.json")
                      .read_text(encoding="utf-8"))
    return {"carriage": pre["carriage"], "slot_paths": carriage_slots(pre["carriage"])}


def _cad_cocking_payload(n_draw=60, n_stow=80):
    """Carriage poses on the CAD pin paths: upright along the slots, then down the stow curve (front pin on the arc
    R 17 about (-15.2097, 0), rear pin on z 6)."""
    (cx, cz), R = tmc.SLOT["arc_c"], tmc.SLOT["arc_r"]
    S = []
    for x in np.linspace(-183.5197, cx - 20.0, n_draw):
        S.append({"phase": "draw", "segment": "draw", "poses": {"carriage": {"origin_B": [float(x), 0.0, 6.0],
                                                                             "axis_B": [0.0, -1.0, 0.0], "angle_deg": 0.0}}})
    pitch = math.hypot(20.0, 11.0)
    for a in np.linspace(0.0, tmc.SLOT["arc_deg"], n_stow):
        fx, fz = cx + R * math.sin(math.radians(a)), cz + R * math.cos(math.radians(a))
        h = fz - 6.0
        rx = fx - math.sqrt(pitch * pitch - h * h)
        tilt = math.degrees(math.atan2(h, fx - rx) - math.atan2(11.0, 20.0))
        S.append({"phase": "stow", "segment": "tilt", "poses": {"carriage": {"origin_B": [rx, 0.0, 6.0],
                                                                             "axis_B": [0.0, -1.0, 0.0], "angle_deg": tilt}}})
    return {"samples": S}


def test_panel_slots_follow_the_cad_paths_and_carry_the_pins():
    geo = _panel_geometry()
    ids = [s["id"] for s in geo["slot_paths"]["slots"]]
    assert ids == ["rear", "front", "stow_curve", "closer_branch"]
    r = tmc.panel_slots(_cad_cocking_payload(), geo)
    assert r["path_pass"] and r["pins_pass"], r
    # the stow curve is drawn on its walls' mid radius (R 17.033), the pin path is R 17.0
    assert 0.02 < r["centreline_vs_cad"]["front"]["mm"] <= tmc.PANEL_PATH_MM
    assert r["centreline_vs_cad"]["rear"]["mm"] < 1e-9
    assert r["pins_on_drawn_slots"]["closer"]["mm"] <= tmc.PANEL_PIN_MM


def test_straight_band_panel_slots_fail_the_check():
    """The drawing before TWIN-MEAS (straight bands at z 6 and z 17) leaves the stowed pins off their slots."""
    geo = _panel_geometry()
    straight = [{"id": "rear", "centreline_B_xz": [[-184.9697, 6.0], [40.0, 6.0]]},
                {"id": "front", "centreline_B_xz": [[-179.6497, 17.0], [40.0, 17.0]]},
                {"id": "stow_curve", "centreline_B_xz": [[-179.6497, 17.0], [40.0, 17.0]]},
                {"id": "closer_branch", "centreline_B_xz": [[-179.6497, 17.0], [40.0, 17.0]]}]
    r = tmc.panel_slots(_cad_cocking_payload(), {**geo, "slot_paths": {"slots": straight}})
    assert not r["pins_pass"] and r["pins_on_drawn_slots"]["front"]["mm"] > 20.0
