"""HANDLE-DESIGN-2, side views: a wooden grip between and beside two aluminium bones that show as fine lines, locked by the
"Thumb bolt" of the handle catalogue (card pins_thumb-bolt: nose, notches, grooves and springs copied from it).

Frame B, mm, everything drawn with the handle DOWN. All sizes are in DIM. |y| tells the layers apart:
  0 to 6.0 bolt and hub | 0 to 6.2 wooden core | 6.2 to 12.2 bone at the neck | 6.2 to 10.2 bone in the grip | outside: wood
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/shape.py   -> dims.json and a check of the side views
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402
import mechanisms as M  # noqa: E402

DIM = {
    "pivot_d": 8.0, "pin_len": 24.0, "dowel_len": 20.0,       # bought dowels in a stock length, nothing to shorten
    # layers, |y|
    "hub_half": 6.0, "bone_in": 6.2, "bone_neck_out": 12.2, "bone_grip_out": 10.2, "core_half": 6.15,
    "step_r": 55.0,                 # from the folding pin: the bone gets thinner and the outer wood starts
    # neck and tail of the bones
    "bone_round_r": 13.5, "bone_round": 3.0, "arch_r": 15.0, "web_r": 11.0, "neck_run_in": (30.0, 60.0, 6.5), "neck_to_r": 68.0, "tail_len": 25.5, "tail_t": 9.0, "tail_r": 4.4, "tail_foot_r": 5.0,
    "neck_under": ((-329.3, -32.9), (-306.6, -45.35)), "bow_edge": ((-320.75, -14.55), (-312.4, -20.45), (-310.0, -24.0)), "bow_corner_r": 5.0, "bow_edge_r": 4.0,
    # windows in the bones under the wood, u from-to, v from-to, web between them
    "window_uv": (64.0, 91.0, 6.0, 30.0), "window_web": 6.0, "window_corner_r": 5.0,
    # hub on the bow
    "hub_r": 19.0, "root_r": 4.0, "root_top_z": 10.0,
    "root_side_r": 2.5, "root_low_r": 0.8,      # where the hub runs into the plate: 2.5, shrinking to 0.8 where the tail of the bones swings past 0.5 mm off the plate
    # base plate
    "base_t": 9.0, "base_t_screws": 12.0, "base_z": (0.3 - I.LIFT, 22.2 - I.LIFT) if I.LIFT else (-7.0, 22.2), "base_half": 20.5, "base_out": 23.3, "base_low_half": 20.0 if I.LIFT else 14.5, "base_corner_r": 5.0,
    "m6_head_d": 11.0, "stop_screw_y": 8.7, "stop_screw_s": 19.6, "stop_screw_proud": 0.5, "base_edge_r": 3.0 if I.LIFT else 4.5, "base_ramp_r": 4.0 if I.LIFT else 8.0, "bow_corner_free_r": 1.1,
    # bolt (pins_thumb-bolt)
    "bolt_deg_under_neck": 7.0, "nose_tip_r": 13.5, "nose_half": 3.4, "wedge_deg": 4.0, "slope_end_r": 22.08, "bolt_half": 4.0,
    "bolt_wide_from_r": 39.5, "bolt_wide_half": 5.5, "bolt_end_r": 76.0, "bolt_corner_r": 3.0, "rib_wide_from_r": 41.0, "rib_step_r": 2.0, "rib_out": 8.1, "travel": 6.0, "deeper": 2.0, "notch_pocket": 0.8,
    "notch_r": 1.9, "notch_free": 0.5, "stud_r": 70.0, "stud_d": 6.0, "spring_window": (40.0, 64.5), "spring_window_half": 3.1, "dowel_r": 59.0, "dowel_d": 5.0,
    "groove_half": (3.35, 6.0), "groove_out": 8.2, "groove_floor_r": 0.8, "groove_rear_r": 3.0, "room_r": 3.0, "rib_edge_r": 0.9,
    # front ribs: beside the hub, so the hub presses the bolt between them and not in front of them; a little narrower than the nose,
    # so a cutter coming from the side reaches the nose and the ribs
    "rib_from_r": 10.3, "rib_to_r": 39.5, "rib_front_half": 3.3, "rib_front_out": 9.6, "rib_front_round": 0.9, "rib_tip_r": 1.4, "rib_root_r": 1.1,
    "groove_from_r": 8.0, "groove_front_out": 9.7, "groove_front_floor_r": 0.8, "groove_end_r": 1.9,
    # thumb pad
    "pad_r": 4.3, "pad_len": 2.0, "pad_in": 10.5, "pad_out": 14.0, "window_r": 5.0, "scoop_r": 15.0, "scoop_at_r": 58.0, "scoop_bottom": 11.0,
    # screws that clamp bone, core, bone: M5x20, head on the left bone
    "screws_uv": ((-2.0, 25.0), (56.0, 18.0), (99.0, 17.5)), "screw_d": 5.0, "screw_head_d": 8.5, "screw_head_h": 3.5,
    "top_z": -24.0, "wood_top_z": -24.5, "butt_u": 121.0,
    # grip along its axis: u down the grip, back and front edge (v), half width (y), squareness of the oval
    "grip": ((-26, 3.0, 41.0, 23.5, 2.2), (-13, 1.5, 41.0, 21.5, 2.25), (0, 0.0, 40.6, 17.4, 2.8), (12, -0.5, 39.6, 14.9, 3.4), (25, -0.9, 38.6, 14.2, 3.4),
             (45, -1.3, 37.3, 14.4, 2.6), (65, -1.9, 37.2, 14.8, 2.5), (85, -2.6, 38.4, 14.6, 2.5), (105, -3.1, 40.6, 14.2, 2.5), (121, -3.2, 42.6, 14.2, 2.5)),
    "butt_round": 5.0,
}
D_ = DIM
P = np.array(I.PIVOT)
TH = math.degrees(math.atan2(I.NECK[1] - P[1], I.NECK[0] - P[0]))
A = TH - D_["bolt_deg_under_neck"]
DV = np.array([math.cos(math.radians(A)), math.sin(math.radians(A))])          # the way the bolt opens
NV = np.array([-DV[1], DV[0]])
KW = math.tan(math.radians(D_["wedge_deg"]))
big = M.biggest


def at(r, off=0.0):
    """r mm from the folding pin along the bolt, off mm above its middle."""
    return P + DV * r + NV * off


def neck(r, off=0.0):
    a = math.radians(TH)
    return P + np.array([math.cos(a), math.sin(a)]) * r + np.array([-math.sin(a), math.cos(a)]) * off


def disc(c, d, n=64):
    return Point(*c).buffer(d / 2, n)


def strip(r0, r1, h):
    return Polygon([at(r0, h), at(r1, h), at(r1, -h), at(r0, -h)])


def folded(g):
    return affinity.rotate(g, -I.FOLD, origin=tuple(P))


def lowered(g):
    return affinity.rotate(g, I.FOLD, origin=tuple(P))


@lru_cache(1)
def _grip():
    t = np.array(D_["grip"], float)
    return [PchipInterpolator(t[:, 0], t[:, k]) for k in (1, 2, 3, 4)]


def grip_at(u):
    """Back edge v, front edge v, half width, squareness, u mm down the grip."""
    return [float(f(u)) for f in _grip()]


def grip_side(y=0.0, u0=-26.0):
    """Side view of the grip cut at height y."""
    f, r = [], []
    for u in np.linspace(u0, D_["butt_u"], 140):
        v0, v1, b, n = grip_at(u)
        k = max(0.0, 1 - (abs(y) / b) ** n) ** (1 / n)
        c, a = (v0 + v1) / 2, (v1 - v0) / 2 * k
        r.append(I.g(u, c - a)), f.append(I.g(u, c + a))
    return Polygon(r + f[::-1]).buffer(0)


def girth(u):
    v0, v1, b, n = grip_at(u)
    th = np.linspace(0, 2 * math.pi, 721)
    x = (v1 - v0) / 2 * np.sign(np.cos(th)) * abs(np.cos(th)) ** (2 / n)
    y = b * np.sign(np.sin(th)) * abs(np.sin(th)) ** (2 / n)
    return float(np.hypot(np.diff(x), np.diff(y)).sum())


def below(z):
    return box(-420, -200, -200, z)


def near_bow(y=17):
    return I.body(y).intersection(box(-360, -40, -230, 40))


def round_corners(pts):
    """[(x, z, radius)] -> lines and tangent arcs: [(kind, start, middle, end)]. One list for the side view, the STEP and a CAD sketch."""
    n, out, ends = len(pts), [], []
    for i in range(n):
        a, c, b = (np.array(pts[k][:2], float) for k in (i - 1, i, (i + 1) % n))
        r, u, v = pts[i][2], (a - c) / np.linalg.norm(a - c), (b - c) / np.linalg.norm(b - c)
        half = math.acos(float(np.clip(u @ v, -1, 1))) / 2
        t = r / math.tan(half) if r else 0.0
        m = c + (u + v) / np.linalg.norm(u + v) * (r / math.sin(half) - r) if r else c
        ends.append((c + u * t, m, c + v * t, t))
    for i in range(n):
        (p, m, q, t), nxt = ends[i], ends[(i + 1) % n]
        room = np.linalg.norm(np.array(pts[i][:2]) - np.array(pts[(i + 1) % n][:2])) - t - nxt[3]
        assert room > -1e-6, ("corner radii do not fit", i, round(float(room), 2))
        if t:
            out.append(("arc", p, m, q))
        if room > 1e-4:
            out.append(("line", q, None, nxt[0]))
    return out


def as_polygon(segs, step=1.0):
    pts = []
    for k, a, m, b in segs:
        if k == "line":
            pts.append(a)
            continue
        d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
        sq = [q @ q for q in (a, m, b)]
        c = np.array([sq[0] * (m[1] - b[1]) + sq[1] * (b[1] - a[1]) + sq[2] * (a[1] - m[1]), sq[0] * (b[0] - m[0]) + sq[1] * (a[0] - b[0]) + sq[2] * (m[0] - a[0])]) / d
        w = [math.atan2(*(q - c)[::-1]) for q in (a, m, b)]
        w1 = w[0] + 2 * ((w[1] - w[0] + math.pi) % (2 * math.pi) - math.pi)
        R = np.linalg.norm(a - c)
        pts += [c + R * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(w[0], w1, max(4, int(math.degrees(abs(w1 - w[0])) / step)), endpoint=False)]
    return Polygon(pts)


def meet(p, d, q, e):
    """Where the line through p along d meets the one through q along e."""
    t = np.linalg.solve(np.array([d, -np.array(e)]).T, np.array(q) - np.array(p))
    return np.array(p) + np.array(d) * t[0]


@lru_cache(1)
def neck_segments():
    """Neck, round and tail of a bone as a polygon with named corner radii, closed off somewhere inside the grip."""
    R, x0, z1 = D_["bone_round_r"], P[0] - D_["bone_round_r"], P[1] + D_["bone_round_r"]
    e1, e2, e3 = (np.array(q) for q in D_["bow_edge"])
    ang = math.radians(14.0)                                        # touches the round 14 deg above the pin, then runs down to the bow's corner
    t0, td = P + R * np.array([math.cos(ang), math.sin(ang)]), np.array([math.sin(ang), -math.cos(ang)])
    top = meet(t0, td, (0, z1), (1, 0))
    c3 = meet(t0, td, e1, e2 - e1)
    o = lowered(Point(*(P - M.N * (float(M.N @ P) - (I.FACE_D / math.hypot(*I.FACE_N) + D_["base_t"]))))).coords[0]
    a = math.radians(I.FOLD)
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    s, n = rot @ M.S, rot @ M.N                                     # along the stop face, and out of it
    foot = meet(o, s, (x0, 0), (0, 1))
    tip1, tip2 = np.array(o) + s * D_["tail_len"], np.array(o) + s * D_["tail_len"] + n * D_["tail_t"]
    n1, n2 = (np.array(q) for q in D_["neck_under"])
    arch = meet(tip2, s, n1, n2 - n1)
    u1, u2, sink = D_["neck_run_in"]                                 # past the web the neck sinks slowly into the grip's oval, so no step is left
    g1, g2 = np.array(I.g(u1, grip_at(u1)[0])), np.array(I.g(u2, grip_at(u1)[0] + sink))
    web = meet(n1, n2 - n1, g1, g2 - g1)
    return round_corners([(x0, z1, R), (*top, R), (*c3, D_["bow_edge_r"]), (*e2, 1.5), (*e3, D_["bow_corner_r"]), (-250.0, D_["top_z"], 0), (*I.g(60, 30), 0), (*g2, 0),
                          (*web, D_["web_r"]), (*arch, D_["arch_r"]), (*tip2, D_["tail_r"]), (*tip1, D_["tail_r"]), (*foot, D_["tail_foot_r"])])


def bone_windows():
    """Two triangles with a web between them, as in the riser; the wood covers them."""
    u0, u1, v0, v1 = D_["window_uv"]
    w, r = D_["window_web"] / 2, D_["window_corner_r"]
    web = LineString([I.g(u0 - 5, v0 - 5), I.g(u1 + 5, v1 + 5)]).buffer(w)
    q = Polygon([I.g(u0, v0), I.g(u0, v1), I.g(u1, v1), I.g(u1, v0)]).difference(web)
    return [g.buffer(-r, 64).buffer(r, 64) for g in q.geoms]


def stop_point():
    """Middle of the folded stop on the base plate's outer face (bow frame)."""
    o = P - M.N * (float(M.N @ P) - (I.FACE_D / math.hypot(*I.FACE_N) + D_["base_t"]))
    return o + M.S * D_["stop_screw_s"]


def grip_back(u0, v1):
    return Polygon([I.g(u0, -40), I.g(u0, v1), I.g(90, v1), I.g(90, -40)])


def neck_reach(u0=15, v1=20):
    """How far the neck's own outline is used: to the step, and at the back of the grip on to where it has sunk into the oval."""
    R = Point(P)
    return R.buffer(D_["step_r"], 128).union(R.buffer(D_["neck_to_r"], 128).intersection(grip_back(u0, v1)))


@lru_cache(1)
def bone_side():
    """Outline of a bone, both thicknesses together. Holes and the slot are not in it."""
    R = Point(P).buffer(D_["step_r"], 128)
    return big(unary_union([as_polygon(neck_segments()).intersection(R), grip_side(0).intersection(below(D_["top_z"])).difference(R.buffer(-0.05))]).buffer(0.01).buffer(-0.01))


def bolt_nose(tip=None, up=0.0, lo=0.0, end=22.0):
    tip = D_["nose_tip_r"] if tip is None else tip
    h = lambda r: D_["nose_half"] + KW * (r - D_["nose_tip_r"])
    return Polygon([at(tip, h(tip) + up), at(end, h(end) + up), at(end, -h(end) - lo), at(tip, -h(tip) - lo)])


def rounded_both(q, k_in, k_out):
    """Hollow corners rounded k_in, outer corners k_out."""
    return q.buffer(k_in, 64).buffer(-k_in - k_out, 64).buffer(k_out, 64)


def spring_room():
    return strip(*D_["spring_window"], D_["spring_window_half"]).buffer(-1.1, 32).buffer(1.1, 32)


@lru_cache(1)
def bolt_side():
    h, w, a, e, s, k = D_["bolt_half"], D_["bolt_wide_half"], D_["bolt_wide_from_r"], D_["bolt_end_r"], D_["slope_end_r"], D_["bolt_corner_r"]
    body = Polygon([at(s - 9, h), at(a - 1.5, h), at(a, w), at(e, w), at(e, -w), at(a, -w), at(a - 1.5, -h), at(s - 9, -h)])
    body = rounded_both(body, k, k).intersection(strip(s, e + 1, 20))
    return big(unary_union([bolt_nose(end=s + 0.01), body]).difference(spring_room()))


def rear_rib():
    """Side view of the two long shallow ribs; in front they run into the sides of the deep ones."""
    h, w, a, e, k = D_["rib_front_half"], D_["bolt_wide_half"], D_["rib_wide_from_r"], D_["bolt_end_r"], D_["bolt_corner_r"]
    q = Polygon([at(24, h - 0.1), at(a - w + h, h), at(a, w), at(e, w), at(e, -w), at(a, -w), at(a - w + h, -h), at(24, 0.1 - h)])      # 0.1 inside the deep rib at the front, or the two sides leave a hair step
    return big(rounded_both(q, D_["rib_step_r"], k).intersection(strip(33, e + 1, 20)).difference(spring_room()))


def notch(up, lo):
    rn = D_["notch_r"]
    r, w = D_["nose_tip_r"] - D_["deeper"] + rn, D_["nose_half"] + D_["notch_pocket"] - rn
    return unary_union([bolt_nose(D_["nose_tip_r"] - 0.1, up=up, lo=lo, end=24), LineString([at(r, -w), at(r, w)]).buffer(rn, 32)])


def screw_room():
    """Head and key of the middle M6, square to the base."""
    c, r = M.face_pt(I.M6_Z), D_["m6_head_d"] / 2 + 0.3
    o = D_["base_t_screws"] - 4.0
    return Polygon([c + M.S * r + M.N * o, c - M.S * r + M.N * o, c - M.S * r + M.N * 60, c + M.S * r + M.N * 60])


@lru_cache(2)
def bow_line(wide=False):
    """The bow's outline plus 0.02 mm: plate, hub and foot are all cut with this one line, so they stay flush with each other."""
    q = unary_union([near_bow(7.4), near_bow(17), near_bow(20.5)]).buffer(0.02).simplify(0.002)
    if not wide:
        return q
    k = D_["bow_corner_free_r"]                               # outside |y| 20.5 the bow stands out more above z 17.7: cut 0.1 mm free of it, corners round
    return big(q.union(near_bow(24).intersection(box(-360, 17 - I.LIFT, -230, 40)).buffer(0.02))).buffer(-k, 64).buffer(k + 0.1, 64)


def base_side(wide=False):
    z0, z1 = D_["base_z"]
    t, ts, k = D_["base_t"] - D_["stop_screw_proud"], D_["base_t_screws"], D_["base_edge_r"]
    q = as_polygon(round_corners([(*M.face_pt(*c), r) for c, r in (((z0, -2.0), 0), ((z1, -2.0), 0), ((z1, ts), 0), ((9.5 - I.LIFT if I.LIFT else 9.0, ts), 0), ((5.0 - I.LIFT if I.LIFT else 4.0, t), D_["base_ramp_r"]), ((z0, t), k))]))
    return big(q.difference(bow_line(wide)))


@lru_cache(1)
def hub_side():
    r = D_["hub_r"]
    q = unary_union([Point(P).buffer(r, 128), Polygon([M.face_pt(-9.5), M.face_pt(D_["root_top_z"]), M.face_pt(D_["root_top_z"] - 1.0, D_["base_t"]), M.polar(r - 1, 92), P, M.polar(r - 1, -40)])])
    k = D_["root_r"]
    q = q.buffer(k, 64).buffer(-k, 64).difference(bow_line()).difference(M.round_relief(17))
    q = q.difference(notch(D_["notch_free"], 0)).difference(folded(notch(0, D_["notch_free"])))
    return big(big(q.buffer(0)).difference(screw_room()))


def groove_strips():
    t, e = D_["travel"], D_["bolt_end_r"]
    k, j = D_["groove_end_r"], D_["groove_rear_r"]
    return [strip(D_["groove_from_r"], D_["rib_to_r"] + t + 0.5, D_["groove_half"][0]).buffer(-k, 64).buffer(k, 64), strip(D_["bolt_wide_from_r"] - 1.6 - D_["deeper"], e + t + 0.5, D_["groove_half"][1]).buffer(-j, 64).buffer(j, 64)]


def front_rib():
    """Side view of the two deep ribs of the bolt."""
    k = D_["rib_tip_r"]
    return strip(D_["rib_from_r"], D_["rib_to_r"], D_["rib_front_half"]).buffer(-k, 32).buffer(k, 32)


def groove_side():
    return unary_union(groove_strips())


def stud_slot(d=0.3):
    s = D_["stud_r"]
    return LineString([at(s - D_["deeper"]), at(s + D_["travel"] + 0.3)]).buffer(D_["stud_d"] / 2 + d / 2, 64)


def pad_side(d=0.0):
    s, k = D_["stud_r"], D_["pad_len"]
    return LineString([at(s - k / 2), at(s + k / 2)]).buffer(D_["pad_r"] + d, 64)


def window_side():
    """Opening in the outer wood: the pad's whole way."""
    s, k = D_["stud_r"], D_["pad_len"] / 2
    return LineString([at(s - k - D_["deeper"] - 0.4), at(s + k + D_["travel"] + 0.3)]).buffer(D_["window_r"], 64)


def bolt_room():
    """What the core leaves free for the bolt over its whole way."""
    a, e = D_["bolt_wide_from_r"], D_["bolt_end_r"]
    k = D_["room_r"]
    return unary_union([strip(10, a - 1.0 - D_["deeper"], 4.4), strip(a - 2.0 - D_["deeper"], e + D_["travel"] + 0.6, 5.9).buffer(-k, 64).buffer(k, 64)])


def core_side(whole=True):
    """Wood between the bones: the piece in the grip and the one that fills the neck under the bolt. whole=False: only what
    follows the neck's outline, with the bolt's room a hair small, because the solid is cut with the room itself."""
    q = (bone_side() if whole else unary_union([as_polygon(neck_segments()).intersection(neck_reach()), bone_side().difference(grip_back(27, 6))])).difference(bolt_room() if whole else bolt_room().buffer(-0.05)).difference(Point(P).buffer(D_["hub_r"] + 0.6, 128)).intersection(below(D_["wood_top_z"]))
    q = q.difference(near_bow(17).buffer(0.5)).buffer(-0.6, 32).buffer(0.6, 32)
    q = q if whole else q.intersection(neck_reach(26, 7))
    return unary_union([g for g in getattr(q, "geoms", [q]) if g.area > 60])


def screw_at():
    return [np.array(I.g(*q)) for q in D_["screws_uv"]]


def side_checks():
    sw, out = I.sweep(), {}
    b, bo, h = bone_side(), bolt_side(), hub_side()
    out["bone_to_arm_sweep_folded_mm"] = round(folded(b).distance(sw), 1)
    out["hub_and_base_to_arm_sweep_mm"] = round(unary_union([h, base_side()]).distance(sw), 1)
    for y in (17, 24):
        path = [folded_at(b, a).intersection(I.body(y)).area for a in np.arange(0, I.FOLD + 0.1, 2.5)]
        out[f"bone_on_bow_worst_overlap_mm2_y{y}"] = round(max(path), 2)
    out["bone_to_bow_from_3deg_mm"] = round(min(folded_at(b, a).distance(I.body(17)) for a in np.arange(3, I.FOLD, 3)), 2)
    out["hub_wall_notch_to_pin_mm"] = round(unary_union([notch(0.5, 0), folded(notch(0, 0.5))]).distance(Point(P).buffer(4)), 2)
    g = groove_side()
    out["bone_above_groove_mm"] = round(min(LineString([at(r, D_["groove_half"][0]), at(r, 30)]).intersection(b).length for r in np.arange(19, 38, 1.0)), 2)
    out["bone_below_groove_mm"] = round(min(LineString([at(r, -D_["groove_half"][0]), at(r, -30)]).intersection(b).length for r in np.arange(19, 38, 1.0)), 2)
    out["groove_leaves_the_bone_mm2"] = round(g.intersection(box(-400, -200, -200, -24)).difference(b).area, 1)
    low = [u for u in np.arange(-10, 60, 0.5) if b.intersects(LineString([I.g(u, -30), I.g(u, -5)]))]
    out["grip_for_the_hand_mm"] = round(D_["butt_u"] - max(low), 1)
    out["pad_travel_edge_to_grip_front_mm"] = round(min(grip_side(14.0).exterior.distance(Point(*c)) for c in window_side().exterior.coords), 1)
    out["screws_to_bolt_room_mm"] = [round(Point(*c).distance(groove_side()) - 2.5, 1) for c in screw_at()]
    out["girth_width_depth_mm"] = {u: [round(girth(u)), round(2 * grip_at(u)[2], 1), round(grip_at(u)[1] - grip_at(u)[0], 1)] for u in (15, 30, 45, 60, 75, 90, 105)}
    return out


def folded_at(g, deg):
    return affinity.rotate(g, -deg, origin=tuple(P))


if __name__ == "__main__":
    c = side_checks()
    print(json.dumps(c, indent=1))
    (HERE / "dims.json").write_text(json.dumps({"dims": DIM, "bolt_direction_deg": round(A, 2), "side_checks": c}, indent=1) + "\n", encoding="utf-8", newline="\n")
