"""HANDLE-CONCEPT, shared part: what every folding rear handle mechanism has to fit (frame B: x forward, y left, z up).

One pivot, one fold angle, one grip outline, one mounting face, one arm sweep, one hand: any latch can go with any shape.
Geometry: CAD (mesh set px2_2026-12-22). Arm sweep: CAD arm turned about its pivot to the simulated rear stop.
Hand: ANSUR II 95th % male, as in docs/handles/HANDLE_SKETCHES.md. Loads: see loads().

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/interface.py   -> interface.json
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely import affinity, wkt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MESH_SET = "px2_2026-12-22"
CACHE = ROOT / "scratch" / "handle_fold"

# ---- the interface: named dimensions, mm and deg
PIVOT = (-334.0, -16.0)      # (x, z) of the folding pin, along y
FOLD = 150.0                 # turn from down to folded, rearward and up
FACE_N = (-0.9205, 0.3907)   # outward normal of today's inclined rear face (HandleLeft / Middle / Right)
FACE_D = 290.65              # n . (x, z) on that face
FACE_Z = (-10.0, 23.0)       # the face runs over these heights, |y| <= 23.5
M6_Y = (-15.0, 0.0, 15.0)    # the three M6 holes of today's TopHandle
M6_Z = 15.67                 # height where their axes meet the face (fitted to the holes in HandleLeft and HandleMiddle)
PLATE_Y = 20.5               # up to |y| 20.5 a base plate may use the face to its top; further out the riser is in the way
PLATE_TOP_Z = 22.2           # its top edge there: 7 mm above the screws. This edge takes the push when a lowered grip is
#                              knocked rearward, so a shorter plate overloads the screws (found 12-24)
CHEEK_CUT_Z = -24.0          # HandleLeft, HandleRight and the tip of HandleMiddle are cut flat here: the down stop
NECK = (-303.0, -31.5)       # middle of the neck (beavertail) between pivot and grip; 7.5 mm radius: 15 mm deep
NECK_R, HUB_R = 7.5, 11.0
HAND_U0 = 13.0               # the web of the hand sits under the neck, 13 mm down the grip
ARM_PIVOT = (-229.8867, 6.0)
ARM_CAD_DEG, ARM_STOP_DEG = -7.0132, -139.689
ARM_BAND = 16.9              # the arm sits inside |y| <= 16.9
GRIP_RADIUS = 216.77         # lever pivot to the pulling hand
CLR = 2.0                    # to the moving arm
RAKE, REACH, DEPTH, WIDTH, CLEAR = 18.0, 76.0, 42.0, 32.0, 115.0   # the 12-13 grip, unchanged
TRIGGER_FACE = (-214.2, -35.0)
Z_WEB = -30.0
HAND_BREADTH, FINGER = 96.0, 28.0   # 95th % breadth (sourced); finger or palm thickness round a grip (assumed)
_a = math.radians(RAKE)
AX = np.array([-math.sin(_a), -math.cos(_a)])   # down the grip
NRM = np.array([math.cos(_a), -math.sin(_a)])   # towards the fingers
W0 = np.array([TRIGGER_FACE[0] - REACH + (Z_WEB + 35.0) * math.tan(_a), Z_WEB])   # web of the hand
U_END = CLEAR + 6.0          # bottom of the grip, along AX


def g(u, v):
    """Point at u mm down the grip and v mm forward from the back of the grip."""
    return tuple(W0 + AX * u + NRM * v)


def grip_outline():
    pts = [g(2, 0), g(55, 0), g(95, -2.5), g(U_END, -3), g(U_END, DEPTH - 2), g(U_END - 9, DEPTH + 2),
           g(75, DEPTH - 2.5), g(30, DEPTH), (-245.0, CHEEK_CUT_Z - 1.0), (g(0, 0)[0], CHEEK_CUT_Z - 1.0)]
    return Polygon(pts).buffer(-4).buffer(4)


def fold(geom, deg=FOLD):
    """Turn a side-view shape about the pivot, rearward and up."""
    return affinity.rotate(geom, -deg, origin=PIVOT)


@lru_cache(1)
def bow():
    s = trimesh.load(ROOT / "data/meshes" / MESH_SET / "px2.glb")
    out = {}
    for n in s.graph.nodes_geometry:
        T, k = s.graph[n]
        m = s.geometry[k].copy()
        m.apply_transform(T)
        out[n] = m
    return out


REPLACED = ("HandleSwivel#1", "TopHandle#1", "M4x30#5", "M6x16#1", "M6x16#2", "M6x16#3")
ARM = ("PlateArm#1", "PlateArm_ M#1", "ArmSpacer#1", "M3x25#3", "M3x25#4")


def side(m, ymax=None):
    if ymax is not None:
        m = m.slice_plane([0, ymax, 0], [0, -1, 0])
        m = m.slice_plane([0, -ymax, 0], [0, 1, 0]) if len(m.faces) else m
    if not len(m.faces):
        return Polygon()
    t = np.asarray(m.vertices)[m.faces][:, :, [0, 2]]
    p = shapely.polygons(t)
    return shapely.union_all(p[shapely.area(p) > 1e-6], grid_size=1e-3).buffer(0.01).simplify(0.01)


def cut(m, ymax):
    """Solid outline of what lies inside |y| <= ymax: union of 13 true sections. side(m, ymax) alone is WRONG for a part
    wider than the cut: its flat faces lie outside and the metal between them vanishes (found 12-24)."""
    out = [side(m, ymax)]
    for y in np.linspace(-ymax + 0.05, ymax - 0.05, 13):
        s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if s is None:
            continue
        p, T = s.to_2D()
        xz = lambda c: [(T @ np.array([a, b, 0, 1]))[[0, 2]] for a, b in c]
        out += [Polygon(xz(q.exterior.coords), [xz(h.coords) for h in q.interiors]).buffer(0) for q in p.polygons_full]
    return unary_union(out)


def _cached(name, fn):
    f = CACHE / f"{name}.wkt"
    if f.exists():
        return wkt.loads(f.read_text())
    CACHE.mkdir(parents=True, exist_ok=True)
    geom = fn()
    f.write_text(geom.wkt)
    return geom


def arm_outline():
    return _cached("arm", lambda: unary_union([side(bow()[n]) for n in ARM]).simplify(0.02))


def arm_at(deg):
    return affinity.rotate(arm_outline(), deg - ARM_CAD_DEG, origin=ARM_PIVOT)


def sweep():
    """Everything the arm passes through, from rest to the rear stop (side view, for |y| <= ARM_BAND)."""
    a = [*np.arange(ARM_CAD_DEG, ARM_STOP_DEG, -0.5), ARM_STOP_DEG]
    return _cached("sweep", lambda: unary_union([arm_at(d) for d in a]).simplify(0.02))


def body(ymax):
    """The bow's fixed parts inside |y| <= ymax near the handle, without the replaced parts, cheeks cut."""
    def make():
        out = []
        for n, m in bow().items():
            if n in REPLACED or n in ARM or n.startswith(("PlateMidarm", "Trigger")) or m.bounds[0][0] > -240:
                continue
            s = cut(m, ymax)
            if n in ("HandleLeft#1", "HandleRight#1", "HandleMiddle#1"):
                s = s.intersection(box(-400, CHEEK_CUT_Z, -150, 60))
            out.append(s)
        return unary_union(out)
    return _cached(f"solid24_{ymax:g}", make)      # new name: every body24_* file may hold the old bug


def hand_zone():
    """Side view of a 95th % hand closed round the grip: 96 mm along it, FINGER all round."""
    a, b = HAND_U0, HAND_U0 + HAND_BREADTH
    return Polygon([g(a, -FINGER), g(b, -FINGER), g(b, DEPTH + FINGER), g(a, DEPTH + FINGER)])


def neck_outline():
    """Hub round the pivot and neck to the grip: the shape every handle bone shares (15 mm deep at the neck)."""
    n = unary_union([Point(PIVOT).buffer(HUB_R), Point(NECK).buffer(NECK_R)]).convex_hull
    pad = box(-311.0, NECK[1], -290.0, CHEEK_CUT_Z)             # flat top that meets the down stop
    root = Polygon([(-311.0, NECK[1]), (-311, CHEEK_CUT_Z), (-262, CHEEK_CUT_Z - 0.5), g(26, 20), g(26, 1), g(16, -9)])
    return clear_of_bow(unary_union([n, pad, root]).buffer(-3).buffer(3).buffer(4).buffer(-4))


def clear_of_bow(shape, gap=0.5, ymax=17):
    """Cut away what would touch the bow while turning; only the flat at CHEEK_CUT_Z touches, in the down position."""
    b = body(ymax).intersection(box(-360, -40, -230, 40))
    if gap:
        # the flat keeps its contact at 0 deg; everything keeps `gap` from 1.5 deg on
        shape = shape.difference(b.buffer(gap).intersection(box(-400, CHEEK_CUT_Z + 0.01, -100, 100)))
        for a in np.arange(1.5, FOLD + 0.1, 1.5):
            shape = shape.difference(affinity.rotate(b.buffer(0.3 if a > 3 else 0), a, origin=PIVOT))
    return max(getattr(shape, "geoms", [shape]), key=lambda q: q.area)


def lever_hand(alpha):
    """Centre of the pulling hand at crank angle alpha (deg below the slot line, 7 at rest, 139.7 at the stop)."""
    a = math.radians(alpha)
    return np.array([ARM_PIVOT[0] + GRIP_RADIUS * math.cos(a), ARM_PIVOT[1] - GRIP_RADIUS * math.sin(a)])


def pull_dir(alpha):
    a = math.radians(alpha)
    return np.array([-math.sin(a), -math.cos(a)])


def torque(r, f):
    """Moment about y in N m, positive = unfolds a folded handle / presses a lowered handle on its stop
    (counter-clockwise in the side view with the front on the right)."""
    return (r[0] * f[1] - r[1] * f[0]) / 1000.0


def neck_depth(r):
    """Depth of the neck across its axis, r mm from the pivot."""
    d = (np.array(NECK) - np.array(PIVOT)) / np.linalg.norm(np.array(NECK) - np.array(PIVOT))
    c, n = np.array(PIVOT) + d * r, np.array([-d[1], d[0]])
    s = neck_outline().intersection(LineString([c - n * 13, c + n * 25]))
    return s.length


# ---- loads
HAND_CAP = 120.0     # N, his limit at the lever grip
KNOCK = 400.0        # N at the grip end, once, no yield (assumed: 2.3 kg set down hard, 0.1 m on 60 N/mm = 520 N at the
#                      floor, of which the hand and the bow's turning take a part)
AIM = 100.0          # N at mid-grip, any direction (12-13 value, assumed; bow weight 19.5 N)
SIDE = 150.0         # N sideways at mid-grip (assumed)
YANK = 300.0         # N on the lever with the grip still down (assumed: both hands, not seeing what is stuck)


def stroke():
    """Pull on the lever along the stroke from the twin's linkage (p2_sized, simulated)."""
    from px2_twin.twin.build import run_build
    cs = run_build("p2_sized").sims["carriage_statics"]
    cs = cs if isinstance(cs, dict) else cs.model_dump()
    return [(p["lever_angle_deg"], p["hand_N"]) for p in cs["hook_points"] + cs["overtravel_points"]]


def loads(st):
    P, mid = np.array(PIVOT), W0 + AX * 60 + NRM * DEPTH / 2
    end = np.array(g(U_END, DEPTH / 2))
    rows = []
    scale = HAND_CAP / max(h for _, h in st)
    for al, h in st:
        t = -torque(lever_hand(al) - P, pull_dir(al) * h)     # on the handle, opposite to the bow
        rows.append((al, h, t))
    pk = max(rows, key=lambda r: r[2])
    cap = max(((al, -torque(lever_hand(al) - P, pull_dir(al) * HAND_CAP)) for al, h, _ in rows if h > 5),
              key=lambda r: r[1])
    c = np.array(fold(Point(g(HAND_U0 + HAND_BREADTH / 2, DEPTH / 2))).coords[0])     # middle of the holding hand
    wrist = max(-torque(lever_hand(al) - c, pull_dir(al) * h) for al, h, _ in rows)
    old = max(-torque(lever_hand(al) - np.array([-360.0, 0.0]), pull_dir(al) * h) for al, h, _ in rows)
    line = []                                      # the same lever turned by pulling straight towards the other hand
    for al, h, _ in rows:
        d = (c - lever_hand(al)) / np.linalg.norm(c - lever_hand(al))
        f = h / float(np.dot(d, pull_dir(al)))
        line.append((al, f, torque(c - P, -d * f)))
    ax_f = np.array([math.cos(math.radians(252 - FOLD)), math.sin(math.radians(252 - FOLD))])   # up the folded grip
    hold = [(al, *(-pull_dir(al) * h), float(np.dot(-pull_dir(al) * h, ax_f)) + 19.5 * ax_f[1]) for al, h, _ in rows]
    # the arm meets a grip that was left down
    gr = grip_outline()
    hit = next(a for a in np.arange(ARM_CAD_DEG, ARM_STOP_DEG, -0.25) if arm_at(a).intersects(gr))
    c = np.array(arm_at(hit).intersection(gr).centroid.coords[0])
    rc = c - np.array(ARM_PIVOT)
    n = np.array([rc[1], -rc[0]]) / np.linalg.norm(rc)
    n = n if n[0] < 0 else -n
    f_arm = YANK * GRIP_RADIUS / np.linalg.norm(rc)
    return {
        "arm_to_hand_peak_N": round(max(h for _, h in st), 1),
        "cocking_unfold_torque_peak_Nm_simulated": [round(v, 1) for v in pk],
        "cocking_unfold_torque_same_stroke_at_120N_peak_Nm": round(pk[2] * scale, 1),
        "lever_stuck_120N_worst_angle_Nm": [round(v, 1) for v in cap],
        "cocking_unfold_torque_min_Nm": round(min(r[2] for r in rows if r[1] > 5), 2),
        "wrist_torque_if_the_lever_is_pulled_square_Nm": round(wrist, 1), "same_at_todays_loop_Nm": round(old, 1),
        "hands_pulled_towards_each_other": {"largest_force_N": round(max(r[1] for r in line), 0),
                                            "unfold_torque_range_Nm": [round(min(r[2] for r in line), 1), round(max(r[2] for r in line), 1)],
                                            "at_the_88_N_peak": [round(v, 1) for v in max(zip(line, rows), key=lambda q: q[1][1])[0]]},
        "holding_hand_force_x_z_and_along_grip_N": [[round(x, 1) for x in hold[i]] for i in
                                                    (0, len(hold) // 4, len(hold) // 2, 3 * len(hold) // 4, -1)],
        "aim_torque_Nm": round(AIM * float(np.linalg.norm(mid - P)) / 1000, 1),
        "weight_on_down_stop_Nm": round(torque(mid - P, (0, 19.5)), 2),
        "knock_torque_Nm": round(KNOCK * float(np.linalg.norm(end - P)) / 1000, 1),
        "side_moment_at_pivot_Nm": round(SIDE * float(np.linalg.norm(mid - P)) / 1000, 1),
        "shot_jerk_torque_Nm": round(0.25 * (408 / 2.0) * float(P[1] - mid[1]) / 1000 * 3, 1),
        "yank_hits_grip_at_lever_deg": round(float(hit), 1), "yank_contact_B": [round(float(v), 1) for v in c],
        "yank_force_on_grip_N": round(float(f_arm), 0), "yank_torque_Nm": round(torque(c - P, n * f_arm), 1),
        "pivot_to_grip_end_mm": round(float(np.linalg.norm(end - P)), 1),
    }


def checks(moving=None, deg=FOLD):
    gr = unary_union([grip_outline(), neck_outline()]) if moving is None else moving
    sw, b46, b17 = sweep(), body(46), body(17)
    f = fold(gr, deg)
    hz = fold(hand_zone(), deg)
    lh = Point(lever_hand(-ARM_STOP_DEG)).buffer(45)
    path = [round(min(fold(gr, a).distance(b17) for a in np.arange(4, deg + 0.1, 2)), 2)]
    gap = min(LineString([fold(Point(g(u, 0)), deg), fold(Point(g(u, -90)), deg)]).intersection(b46).distance(
        fold(Point(g(u, 0)), deg)) if LineString([fold(Point(g(u, 0)), deg), fold(Point(g(u, -90)), deg)]).intersects(b46)
        else 90.0 for u in np.arange(HAND_U0, HAND_U0 + 97, 4))
    return {"folded_grip_to_arm_sweep_mm": round(f.distance(sw), 1), "folded_grip_to_bow_mm": round(f.distance(b46), 1),
            "hand_folded_to_bow_mm": round(hz.distance(b46), 1), "hand_overlap_mm2": round(hz.intersection(b46).area, 1),
            "finger_room_in_front_of_folded_grip_mm": round(gap, 1),
            "hand_folded_to_arm_sweep_mm": round(hz.distance(sw), 1),
            "holding_hand_to_pulling_hand_mm": round(hz.distance(lh), 1), "motion_min_gap_to_bow_mm": path[0],
            "neck_depth_mm_at_r": {r: round(neck_depth(r), 1) for r in (16, 20, 24, 28, 32, 36)},
            "folded_x_z": [round(v, 1) for v in f.bounds],
            "hand_to_limb_holder_sideways_mm": round(55.6 - (WIDTH / 2 + FINGER), 1)}


# ---- the raised handle (grip_a/, environment LIFT=21; 0: options 1 to 6 as they were): handle and hinge go up LIFT mm on the bow. Everything here stays in the HANDLE's old frame, so the bow comes DOWN by LIFT.
#      Real place in frame B = this frame + (0, 0, LIFT).
import os  # noqa: E402
LIFT = float(os.environ.get("LIFT", 0.0))
ARM_PIVOT = (ARM_PIVOT[0], ARM_PIVOT[1] - LIFT)
FACE_D = FACE_D - FACE_N[1] * LIFT
M6_Z = M6_Z - LIFT
PLATE_TOP_Z = PLATE_TOP_Z - LIFT
TRIGGER_GROOVE = (-217.6, -22.8 - LIFT)
_down = lambda g: affinity.translate(g, 0, -LIFT)
_body0, _arm0, _sweep0 = body, arm_outline, sweep


def body(ymax):
    return _down(_body0(ymax)).intersection(box(-400, CHEEK_CUT_Z, -150, 60)) if LIFT else _body0(ymax)


def arm_outline():
    return _down(_arm0())


def sweep():
    return _down(_sweep0())


def bow_part(name, y):
    """True section of one CAD part at height y, in this frame."""
    m = bow()[name]
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return Polygon()
    p, T = s.to_2D()
    xz = lambda c: [(T @ np.array([a, b, 0, 1]))[[0, 2]] for a, b in c]
    return _down(unary_union([Polygon(xz(q.exterior.coords), [xz(h.coords) for h in q.interiors]).buffer(0) for q in p.polygons_full]))


@lru_cache(1)
def side_plates():
    """[(outline, |y| from, |y| to)] of the frame's side plates near the handle: his, unchanged."""
    f = lambda n, y: Polygon(bow_part(n, y).exterior)
    k = box(-340, -80, -236, 40)
    return [(f("SliderBody_MidPlate2#1", 9.0).intersection(k), 7.5, 10.5), (f("SliderBody_MidPlateV2#1", 5.5).union(f("MirrorSliderBody_MidPlateV2#1", -5.5)).intersection(k), 3.5, 7.5),
            (f("SliderBody_OutPlateV2#1", 11.5).union(f("MirrorSliderBody_OutPlateV2#1", -11.5)).intersection(k), 10.5, 12.5)]


if __name__ == "__main__":
    st = stroke()
    c = checks()
    out = {"labels": "geometry CAD px2_2026-12-22; arm sweep and hand pull simulated (p2_sized); 120 N his limit; "
                     "100/150/300/400 N and the hand thickness assumed; hand breadth sourced (ANSUR II)",
           "pivot_xz": PIVOT, "fold_deg": FOLD, "loads": loads(st), "checks": c,
           "stroke_alpha_deg_hand_N": [[round(a, 1), round(h, 1)] for a, h in st[::6]]}
    (HERE / "interface.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1)[:5000])
