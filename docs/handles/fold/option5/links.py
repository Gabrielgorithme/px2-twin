"""HANDLE-DESIGN-5, side views: the wooden grip and two bones of option 2, folding on the catalogue's "Swing links" (card move_swing-links).

What changed against the card: the layers are swapped. The SHORT link runs in the middle and the two LONG links outside. The pins of the short link
(A0, A) cross the long link in the side view, so on the card they had to be four stubs; here they are plain through pins that end under the long links.

Frame B, mm, everything drawn with the handle DOWN. |y|: 0 to 4 short link, key rod, wooden core | 4.2 to 9.2 ears and bones | 9.4 to 14.4 long links, lever.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option5/links.py   -> dims.json with the side-view checks
"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "option2"))
import shape as O2  # noqa: E402  the grip, the wood and the base plate of option 2

I, M, big = O2.I, O2.M, O2.big
DIM = {
    # pins: short link A0 (bow) - A (handle), long link B0 (bow) - B (handle); the card's places
    "A0": (-333.2, -18.5), "B0": (-351.2, 8.4), "A": (-348.6, -27.9), "B": (-333.3, -33.3), "fold_deg": 159.0, "A_folded": (-332.4, -36.4), "pin_d": 8.0,
    # layers, |y|
    "short_half": 4.0, "plate_in": 4.2, "plate_out": 9.2, "long_in": 9.4, "long_out": 14.4, "core_half": 4.15,
    "pin_short_len": 18.0, "pin_long_len": 28.0,
    # links
    "short_r": 7.0, "short_top_r": 6.7, "pocket_top_deg": 186.0, "long_top_r": 7.5, "long_low_r": 12.5, "long_corner_r": 2.0,
    # key and cam, seen from pin B: direction of the key, radii
    "key_deg": -4.0, "cam_in": 11.6, "cam_out": 20.5, "horn_back": 0.5, "key_h": 9.0, "key_len": 7.5, "wedge_deg": 4.0, "key_tip": 15.0, "key_corner_r": 0.5, "key_crown": (3.0, 60.0), "key_step": 0.15, "slot_r": 3.0, "cam_edge_r": 1.5, "slot_edge_r": 1.0, "horn_foot_r": 3.0, "horn_tip_r": 0.8,
    "travel": 7.0,
    # bones round the pins
    "bone_gap_bow": 0.4, "bone_corner_r": 3.5,
    "neck": {"flat_end": (-309.8, -24.0), "flat_r": 3.0, "top_front": (-318.0, -24.6), "dip_r": 8.0, "top_rear": (-346.0, -20.2), "tip_r": 8.9, "low_left": (-353.2, -35.65), "low_rear": (-338.5, -44.4), "low_r": 14.0, "low_front": (-312.0, -44.2), "web_r": 11.0}, "neck_edge_r": 1.5,
    # bow piece
    "ear_r": 7.5, "ear_low_r": 6.9, "ear_gap": 0.35, "slot_gap": 0.5, "seat": (1.2, 8.0), "seat_front_x": -311.5, "ear_foot_r": 3.0, "pocket_edge_r": 1.5, "root_z": (-7.0, 3.4), "root_top_r": 3.0,
    "ear_window": ((-345.0, 8.4), (-324.5, 2.0), (-333.0, -8.6)), "ear_window_r": 2.5,
    # windows in the bones, hidden by the wood: u from-to, v from-to down the grip
    "bone_windows_uv": ((66.0, 89.5, 6.0, 31.5), (108.5, 115.0, 5.0, 33.0)), "bone_window_r": 3.0,
    # rod and thumb lever (left side)
    "rod_at": 2.2, "rod_h": 3.0, "lever_pin_u": 52.0, "crank": 9.0, "lever_arm": 18.0, "lever_pin_d": 6.0, "crank_pin_d": 4.0, "rod_half": 3.0, "lever_y": (9.5, 13.0), "pad_y": 17.0,
    "wood_from_B": 28.5, "wood_to_lever": 1.0, "wood_line_r": 5.0, "spring_1": (22.5, 37.5, -1.8), "spring_2": (52.6, 67.0, 2.2), "spring_d": 5.0,
    "screws_uv": ((30.0, 19.0), (56.0, 18.0), (99.0, 17.5)), "screw_d": 5.0, "screw_head_d": 8.5, "screw_head_h": 3.5,
}
D = DIM
A0, B0, A, B = (np.array(D[k]) for k in ("A0", "B0", "A", "B"))
PHI = D["fold_deg"]
R = lambda t: np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
circ = lambda c, r, n=64: Point(*c).buffer(r, n)
parts = lambda g: [q for q in getattr(g, "geoms", [g]) if q.area > 0.01]


# ---- the motion: the handle's turn (rad, negative) and the place of pin A
@lru_cache(1)
def path(h=0.02):
    la, lb, AB = np.linalg.norm(A - A0), np.linalg.norm(B - B0), B - A
    def jac(x):
        b = x[:2] + R(x[2]) @ AB
        ub = (b - B0) / lb
        return np.array([[*(x[:2] - A0) / la, 0], [*ub, cr(b - x[:2], ub)]]) * [1, 1, 1 / 30]
    def fix(x):
        for _ in range(4):
            b = x[:2] + R(x[2]) @ AB
            e = np.array([np.linalg.norm(x[:2] - A0) - la, np.linalg.norm(b - B0) - lb])
            x = x - np.linalg.pinv(jac(x)) @ e * [1, 1, 1 / 30]
        return x
    x, out, t = np.array([*A, 0.0]), [], np.array([0, 0, -1.0])
    out.append(x)
    end = fix(np.array([*D["A_folded"], -math.radians(PHI)]))      # near the end the handle turns a little back while it goes forward: stop at the place, not at the angle
    dist = lambda q: np.linalg.norm((q - end) / [30, 30, 1])
    for _ in range(3000):
        q = np.cross(*jac(x))
        q /= np.linalg.norm(q)
        t = q if q @ t > 0 else -q
        x = fix(x + t * [30, 30, 1] * h)
        if dist(x) < h * 1.01:
            out.append(end)
            break
        out.append(x)
    else:
        raise AssertionError("the links do not reach the folded place")
    X = np.array(out)
    a = np.unwrap([math.atan2(*(x[:2] - A0)[::-1]) for x in X])
    b = np.unwrap([math.atan2(*(x[:2] + R(x[2]) @ AB - B0)[::-1]) for x in X])
    return X, a - a[0], b - b[0]


def pose(s):
    """s 0 down .. 1 folded -> (place of A, turn of the handle, of the short link, of the long link), rad, ccw +"""
    X, a, b = path()
    S = np.linspace(0, 1, len(X))
    f = lambda y: float(np.interp(s, S, y))
    return np.array([f(X[:, 0]), f(X[:, 1])]), f(X[:, 2]), f(a), f(b)


def _aff(g, r, t):
    return affinity.affine_transform(g, [r[0, 0], r[0, 1], r[1, 0], r[1, 1], t[0], t[1]])


def on_bow(g, s):
    """a shape of the handle, where it is on the bow at s"""
    x, th, _, _ = pose(s)
    return _aff(g, R(th), x - R(th) @ A)


def on_handle(g, s):
    """a shape of the bow, seen from the handle at s"""
    x, th, _, _ = pose(s)
    return _aff(g, R(th).T, A - R(th).T @ x)


def pt_on_bow(p, s):
    x, th, _, _ = pose(s)
    return x + R(th) @ (np.asarray(p, float) - A)


def short_at(g, s):
    return affinity.rotate(g, math.degrees(pose(s)[2]), origin=tuple(A0))


def long_at(g, s):
    return affinity.rotate(g, math.degrees(pose(s)[3]), origin=tuple(B0))


REL = math.degrees(pose(1)[3] - pose(1)[1])                    # the long link seen from the handle turns this much
STEPS = np.linspace(0, 1, 161)

# ---- key and cam, drawn round B in the handle's frame
U = np.array([math.cos(math.radians(D["key_deg"])), math.sin(math.radians(D["key_deg"]))])
V = np.array([-U[1], U[0]])
loc = lambda u, t: tuple(B + U * u + V * t)
rect = lambda u1, u2, t1, t2: Polygon([loc(u1, t1), loc(u2, t1), loc(u2, t2), loc(u1, t2)])
TW = math.tan(math.radians(D["wedge_deg"]))
WEDGE_END = D["cam_out"] + 0.6


def half(u):
    return D["key_h"] / 2 - D["key_step"] - TW * max(0.0, WEDGE_END - u)


def key_end():
    """The key's end outside the bones: a wedge that sits between the horn and the free side of the cam."""
    u0, e, w, r, k = D["key_tip"], D["key_tip"] + D["key_len"], half(99), D["key_corner_r"], D["key_step"]
    a, rc = D["key_crown"]                                         # the last a mm of both flanks fall away on a large radius, so that the cam does not press on the end of a flat
    tip = [(u, half(u) - (u0 + a - u) ** 2 / (2 * rc)) for u in np.linspace(u0, u0 + a, 25)] if rc else [(u0, half(u0))]
    q = Polygon([*[loc(u, -t) for u, t in tip], loc(WEDGE_END, -w), loc(e, -w), loc(e, w), loc(WEDGE_END, w), *[loc(u, t) for u, t in tip[::-1]]]).buffer(-r, 32).buffer(r, 32)
    return q.intersection(unary_union([key_mid().buffer(-k, 32), rect(u0 - 1, u0 + 3, -30, 30)]))      # a small step inside the block in the bones all round, so that it can't rub there


@lru_cache(1)
def long_link_path():
    """Outline of the long link as exact lines and arcs, tangent to each other: [(from, to, centre or None)], clockwise. Arm, notch for the key down, round back, notch folded."""
    ri, ro, rl, rt = D["cam_in"], D["cam_out"] + D["horn_back"], D["long_low_r"], D["long_top_r"]
    turn = R(-math.radians(REL))
    lp = lambda u, t: U * u + V * t                                # everything about B; a line is (point, direction), the metal on its right
    wall, flank = (lp(ri, 0), -V), (lp(WEDGE_END, -half(99)), unit(U - V * TW))
    m = lambda q: U * (q @ U) - V * (q @ V)                        # upside down: the same notch for the folded place
    wall2, flank2 = ((turn @ m(q), -(turn @ m(d))) for q, d in (wall, flank))
    e = B0 - B
    g, h = math.asin((rl - rt) / np.linalg.norm(e)), math.atan2(e[1], e[0])
    side = lambda k: (lambda n: (n * rl, n))(np.array([math.cos(h + k * (math.pi / 2 - g)), math.sin(h + k * (math.pi / 2 - g))]))
    (pf, nf), (pb, nb) = side(-1), side(1)
    right = lambda d: np.array([d[1], -d[0]])
    front, back = (pf, np.array([nf[1], -nf[0]])), (pb, np.array([nb[1], -nb[0]]))
    def two(l1, l2, r, inside):                                    # arc between two lines; inside: a hollow corner
        k = -r if inside else r
        a1, a2 = l1[0] + right(l1[1]) * k, l2[0] + right(l2[1]) * k
        t = np.linalg.solve(np.array([l1[1], -l2[1]]).T, a2 - a1)[0]
        c = a1 + l1[1] * t
        return c - right(l1[1]) * k, c - right(l2[1]) * k, c
    def tip(l, r, first):                                          # arc between a flank and the round back
        a = l[0] + right(l[1]) * r
        z = a @ l[1]
        t = -z + (1 if first else -1) * math.sqrt(z * z - a @ a + (ro - r) ** 2)
        c = a + l[1] * t
        q = c - right(l[1]) * r, unit(c) * ro
        return (*q, c) if first else (*q[::-1], c)
    rc, rf, rh = D["long_corner_r"], D["horn_foot_r"], D["horn_tip_r"]
    top = (e + nb * rt, e + nf * rt, e)
    arcs = [top, two(front, wall, rc, False), two(wall, flank, rf, True), tip(flank, rh, True), tip(flank2, rh, False), two(flank2, wall2, rf, True), two(wall2, back, rc, False)]
    arcs.insert(4, (arcs[3][1], arcs[4][0], np.zeros(2)))
    out = []
    for i, (p, q, c) in enumerate(arcs):
        out.append((p + B, q + B, c + B))
        n = arcs[(i + 1) % len(arcs)][0]
        if np.linalg.norm(n - q) > 1e-6:
            out.append((q + B, n + B, None))
    return out


@lru_cache(1)
def long_link():
    pts = []
    for p, q, c in long_link_path():
        pts.append(p)
        if c is not None:
            r, a0, a1 = np.linalg.norm(p - c), math.atan2(*(p - c)[::-1]), math.atan2(*(q - c)[::-1])
            da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            n = max(2, int(abs(da) / math.radians(1.5)) + 1)
            pts += [c + r * np.array([math.cos(a0 + da * i / n), math.sin(a0 + da * i / n)]) for i in range(1, n)]
    g = Polygon([tuple(p) for p in pts])
    assert g.is_valid and g.exterior.is_ccw is False
    return g


# the folded short link lands with its front side on a flat of the bow piece, in the middle layer
_fd = unit(R(pose(1)[2]) @ (A - A0))
FN = np.array([-_fd[1], _fd[0]]) * (1 if -_fd[1] > 0 else -1)      # towards the front
SEAT = [A0 + FN * D["short_r"] + _fd * d for d in D["seat"]]


@lru_cache(1)
def short_link():
    """Its end at A0 is a little smaller, so that it turns free of the seat and only the flat lands."""
    d, n = unit(A - A0), D["short_r"]
    p = np.array([-d[1], d[0]])
    c = A0 + d * D["seat"][0]
    return unary_union([circ(A0, D["short_top_r"]), circ(A, n), Polygon([tuple(q) for q in (c + p * n, A + p * n, A - p * n, c - p * n)])]).buffer(3, 64).buffer(-3, 64)


near = O2.near_bow


def bow17():
    return near(17)


@lru_cache(1)
def base():
    return O2.base_side(False)


@lru_cache(1)
def ear():
    """One ear, side view. It carries A0 and B0."""
    f, (z0, z1) = M.face_pt, D["root_z"]
    a, b = circ(A0, D["ear_low_r"]), circ(B0, D["ear_r"])
    hull = lambda *g: unary_union(g).convex_hull
    q = unary_union([hull(a, b), hull(b, Polygon([f(z1, 0.5), f(z1, 9), f(0, 9), f(0, 0.5)])), hull(circ(A0, 4.5), Polygon([f(z0 + 0.4, 0.5), f(z0 + 0.4, 5), f(4, 5), f(4, 0.5)])), Polygon([tuple(A0), tuple(B0), f(0, 5)])])
    q = big(q.buffer(4, 64).buffer(-4, 64).difference(O2.bow_line()))
    r, pl = D["root_top_r"], O2.base_side(True)                    # round where the top of the ears runs into the plate, just under the middle screw's head
    c = unary_union([q, pl]).buffer(r, 64).buffer(-r, 64)
    c = big(c.difference(unary_union([q, pl])).intersection(box(-332, 3, -300, 30)).buffer(-0.02).buffer(0.4)).intersection(c)      # runs 0.4 mm into both
    return big(unary_union([q, c]).buffer(0.01).buffer(-0.01))


@lru_cache(1)
def neck_line():
    """Neck and lobes of a bone as a polygon with named corner radii, closed off inside the grip."""
    n, u1, u2 = D["neck"], 24.0, 46.0
    y = (D["plate_in"] + D["plate_out"]) / 2
    def back(u):                                                    # the grip's back edge in the bone's middle layer
        v0, v1, b, k = O2.grip_at(u)
        return np.array(I.g(u, (v0 + v1) / 2 - (v1 - v0) / 2 * (1 - (y / b) ** k) ** (1 / k)))
    p1, p2 = back(u1), back(u2)
    web = O2.meet(n["low_front"], np.subtract(n["low_front"], n["low_rear"]), p1, p2 - p1)
    tip = O2.meet(n["top_front"], np.subtract(n["top_rear"], n["top_front"]), n["low_rear"], np.subtract(n["low_left"], n["low_rear"]))
    return O2.round_corners([(-255.0, I.CHEEK_CUT_Z, 0), (*n["flat_end"], n["flat_r"]), (*n["top_front"], n["dip_r"]), (*tip, n["tip_r"]), (*n["low_rear"], n["low_r"]), (*web, n["web_r"]), (*p2, 0), (*I.g(u2, 20), 0)])


@lru_cache(4)
def bone(wide=False, notch=True):
    """Outline of one bone: round the two pins, neck, grip. Without holes and slots. wide: 1 mm too large in the grip, for the oval to trim."""
    q = O2.as_polygon(neck_line())
    if notch:                                                      # room for the ears' round end at pin A0
        k = D["bone_corner_r"]
        q = q.difference(circ(A0, D["ear_low_r"] + D["ear_gap"], 128)).buffer(-k, 64).buffer(k, 64)
    grip = O2.grip_side((D["plate_in"] + D["plate_out"]) / 2)
    if wide:
        grip = grip.buffer(1.0).difference(neck_zone())
    grip = grip.intersection(O2.below(I.CHEEK_CUT_Z)).difference(Polygon([I.g(-30, -20), I.g(-30, 12), I.g(20, 12), I.g(20, -20)]))
    return big(unary_union([q.buffer(0.005), grip]).buffer(0.01).buffer(-0.015))


def neck_zone():
    """Where the bone keeps its full flat thickness: round pin B up to where the outer wood starts."""
    g = I.g
    return unary_union([circ(B, D["wood_from_B"] + 0.5), circ(A, 24), Polygon([g(-20, -40), g(-20, 7), g(26, 7), g(26, -40)])])


# ---- key slot, rod, thumb lever
def key_slot(gap=0.01):
    k, w = D["slot_r"], D["key_h"] / 2 + gap
    return rect(D["key_tip"] - 2.6, D["key_tip"] + D["key_len"] + D["travel"] + 1.6, -w, w).buffer(-k, 32).buffer(k, 32)


def key_mid():
    """The key inside the bones: a plain block (its corners broken to pass the slot's)."""
    k, w = 1.7, D["key_h"] / 2
    return rect(D["key_tip"], D["key_tip"] + D["key_len"], -w, w).buffer(-k, 32).buffer(k, 32)


UP, TR = D["lever_pin_u"], D["rod_at"]
PV = np.array(loc(UP, TR - D["crank"]))                         # the lever's pin
PC = np.array(loc(UP - D["travel"] / 2, TR))                   # the crank pin, locked
_phi0 = math.degrees(math.atan2(-D["travel"] / 2, D["crank"]))
lever_turn = lambda d: -(math.degrees(math.atan2(d - D["travel"] / 2, D["crank"])) - _phi0)      # deg ccw for the key pulled d mm


def rod():
    u0, h = D["key_tip"], D["rod_h"] / 2
    c = UP - D["travel"] / 2
    q = unary_union([rect(u0 + 2, c + 4.2, TR - h, TR + h), circ(PC, 4.2)])
    return q.buffer(1.2, 32).buffer(-1.2, 32)


def crank_slot():
    """in the rod: the crank pin rises and falls a little"""
    rise = D["crank"] * (1 / math.cos(math.radians(_phi0)) - 1)
    r = D["crank_pin_d"] / 2 + 0.05
    c = np.array(loc(UP - D["travel"] / 2, TR))
    rmax = math.hypot(D["crank"], D["travel"] / 2)
    top = rmax - D["crank"]
    del rise
    return LineString([tuple(c - V * 0.1), tuple(c + V * (top + 0.1))]).buffer(r, 32)


def crank_window(gap=0.4):
    """in the left bone: the crank pin's whole way"""
    return unary_union([affinity.rotate(circ(PC, D["crank_pin_d"] / 2 + gap), lever_turn(d), origin=tuple(PV)) for d in np.linspace(-0.6, D["travel"] + 0.3, 24)]).buffer(1).buffer(-1)


T0 = -lever_turn(D["travel"]) / 2
TAB = PV + D["lever_arm"] * np.array([math.cos(math.radians(T0)), math.sin(math.radians(T0))])


def lever():
    r = D["crank_pin_d"] / 2 + 1.8
    q = unary_union([unary_union([circ(PV, 5.5), circ(PC, r)]).convex_hull, unary_union([circ(PV, 5.5), circ(TAB, 4.0)]).convex_hull, pad()])
    return q.buffer(2, 32).buffer(-2, 32)


def pad():
    return LineString([tuple(TAB + (-3.5, 0)), tuple(TAB + (4.5, 0))]).buffer(4.0, 32)


def lever_way(gap):
    return unary_union([affinity.rotate(lever(), lever_turn(d), origin=tuple(PV)) for d in np.linspace(-0.6, D["travel"] + 0.3, 12)]).buffer(gap)


@lru_cache(1)
def core():
    """Wood between the bones."""
    q = bone().intersection(O2.below(I.CHEEK_CUT_Z - 0.3))
    for s in STEPS:
        q = q.difference(on_handle(short_at(short_link(), s), s).buffer(0.5, 8)).difference(on_handle(seat_block(), s).buffer(0.5, 8))
    q = q.difference(circ(B, 24))
    t = D["travel"]
    for d in np.linspace(0, t, 8):
        q = q.difference(affinity.translate(unary_union([rod(), key_mid()]), *(U * d)).buffer(0.25))
    k = D["spring_d"] / 2 + 0.2
    for u0, u1, m in (D["spring_1"], D["spring_2"]):
        q = q.difference(rect(u0, u1, m - k, m + k))
    return big(q.difference(crank_window(0.6)).buffer(-1.5, 32).buffer(1.5, 32))


def bone_windows():
    r = D["bone_window_r"]
    return [Polygon([I.g(u0, v0), I.g(u0, v1), I.g(u1, v1), I.g(u1, v0)]).buffer(-r, 32).buffer(r, 32) for u0, u1, v0, v1 in D["bone_windows_uv"]]


def ear_window():
    """Triangle through the bow piece between its two pins and the foot, as in the riser."""
    r = D["ear_window_r"]
    return Polygon(D["ear_window"]).buffer(-r, 32).buffer(r, 32)


def wood_line():
    """Left side: the wood starts under the thumb lever, along one line from the back of the grip to the front."""
    k = lever_way(D["wood_to_lever"])
    k = unary_union([k, affinity.translate(k, 0, 60), affinity.translate(k, -60, 40), affinity.translate(k, 60, 25)]).convex_hull
    k = k.buffer(-D["wood_line_r"], 64).buffer(D["wood_line_r"], 64)
    w = O2.grip_side(D["plate_out"]).difference(k)                 # no pointed corner of wood at the back
    r = D["wood_line_r"]
    tip = w.difference(w.buffer(-r, 64).buffer(r, 64)).intersection(circ(I.g(28, 0), 18))
    return big(unary_union([k, tip.buffer(0.03)]).buffer(0.05).buffer(-0.05).simplify(0.01))


def screw_at():
    return [np.array(I.g(*q)) for q in D["screws_uv"]]


def pocket():
    """The short link's room in the bow piece: round pin A0, open to the rear and below; its front wall is the seat."""
    r = D["short_top_r"] + D["slot_gap"]
    c = A0 + FN * (D["short_r"] - r)
    t = math.radians(D["pocket_top_deg"])
    d = np.array([math.cos(t), math.sin(t)])
    n = np.array([d[1], -d[0]])                                   # up, square to the pocket's top wall
    return circ(c, r, 128).union(Polygon([tuple(c + FN * r), tuple(c + FN * r + _fd * 40), tuple(c - FN * 60 + _fd * 40), tuple(c + n * r + d * 60), tuple(c + n * r), tuple(c)]))


@lru_cache(1)
def fin():
    """The block with the seat, before the pocket is cut: it fills the room up to the bow, which so takes the push of the seat."""
    f, x = M.face_pt, D["seat_front_x"]
    low = SEAT[1] + _fd * 1.2
    q = Polygon([tuple(low - FN * 3), (x, low[1] - 0.6), (x, -19.0), f(-3, -2.0), f(4, 5), f(4, 9), tuple(A0)])
    return big(q.buffer(-1.5, 32).buffer(1.5, 32).difference(O2.bow_line()).simplify(0.02))


@lru_cache(1)
def ear_full():
    """The ear, widened over the block with the seat as far as the turning bones leave room, so that the ears do not end in a notch beside it."""
    q = fin().intersection(box(-340, -60, -300, D["root_z"][0] + 4))
    for s in STEPS:
        q = q.difference(on_bow(bone(), s).buffer(D["ear_gap"] + 0.15, 16))
    q = big(q.buffer(-1.5, 32).buffer(1.5, 32))
    r = 3.0
    return big(unary_union([ear(), q]).buffer(r, 64).buffer(-r, 64).difference(O2.bow_line()).buffer(0.01).buffer(-0.01))


@lru_cache(1)
def seat_block():
    """Middle layer of the bow piece: solid between the ears but for the pocket, and the block with the seat."""
    return big(ear_full().union(fin()).difference(pocket()).difference(ear_window()))


def lift(s):
    """How far the cam holds the key out at s."""
    cam = affinity.rotate(long_link(), math.degrees(pose(s)[3] - pose(s)[1]), origin=tuple(B))
    lo, hi = 0.0, 9.0
    if key_end().intersection(cam).area < 2e-3:
        return 0.0
    for _ in range(16):
        m = (lo + hi) / 2
        if affinity.translate(key_end(), *(U * m)).intersection(cam).area > 2e-3:
            lo = m
        else:
            hi = m
    return hi


def side_checks():
    sw, o = I.sweep(), {}
    bow24 = I.body(24).intersection(box(-370, -45, -225, 45))
    ov = lambda f: round(max(f(s) for s in STEPS), 2)
    bn, er, ll, sl, sb, kb = bone(), ear_full(), long_link(), short_link(), seat_block(), key_mid()
    o["path"] = {"short_link_turns": round(math.degrees(pose(1)[2]), 1), "long_link_turns": round(math.degrees(pose(1)[3]), 1), "long_link_seen_from_handle": round(REL, 1), "A_folded": pose(1)[0].round(2).tolist(), "B_folded": pt_on_bow(B, 1).round(2).tolist()}
    o["bone_on_ear_mm2"] = ov(lambda s: on_bow(bn, s).intersection(er).area)
    o["bone_to_bow_mm2"] = ov(lambda s: on_bow(bn, s).intersection(bow17()).area)
    o["bone_to_base_mm2"] = ov(lambda s: on_bow(bn, s).intersection(base()).area)
    o["bone_least_gap_mm"] = {"ear": round(min(on_bow(bn, s).distance(er) for s in STEPS), 2), "bow_from_2_percent_on": round(min(on_bow(bn, s).distance(unary_union([bow17(), base()])) for s in STEPS if s > 0.02), 2)}
    o["long_link_to_base_least_mm"] = round(min(long_at(ll, s).distance(unary_union([base(), bow24])) for s in STEPS), 2)
    o["pins_A_B_to_short_link_least_mm"] = {"B": round(min(short_at(sl, s).distance(Point(*pt_on_bow(B, s))) - 4 for s in STEPS), 2), "B0": round(min(short_at(sl, s).distance(Point(*B0)) - 4 for s in STEPS), 2)}
    o["short_link_on_middle_to_go_mm"] = round(min(short_at(sl, s).distance(sb) for s in STEPS if s < 0.9), 2)
    kr = unary_union([key_mid(), rod()])
    o["key_and_pins_to_middle_least_mm"] = round(min(on_bow(unary_union([affinity.translate(kr, *(U * (0 if s in (0, 1) else lift(s)))), circ(A, 4), circ(B, 4)]), s).distance(sb) for s in STEPS[::4]), 2)
    o["short_link_on_middle_mm2"] = ov(lambda s: short_at(sl, s).intersection(sb).area)
    L = [lift(s) for s in np.r_[0, 0.0005, STEPS[1:-1:4], 0.9995, 1]]
    o["key_lift_max_mm"], o["key_lift_ends_mm"] = round(max(L), 2), [round(L[0], 3), round(L[1], 2), round(L[-2], 2), round(L[-1], 3)]
    f = on_bow(bn, 1)
    o["to_arm_sweep_folded_mm"] = {"bone": round(f.distance(sw), 1), "bow_piece": round(unary_union([er, sb, base()]).distance(sw), 1), "long_link": round(long_at(ll, 1).distance(sw), 1)}
    hz = on_bow(I.hand_zone(), 1)
    o["large_hand_folded_mm"] = {"to_links_and_bow_piece": round(hz.distance(unary_union([long_at(ll, 1), short_at(sl, 1), er])), 1), "to_bow": round(hz.distance(I.body(46)), 1), "to_arm_sweep": round(hz.distance(sw), 1)}
    o["large_hand_down_overlap_mm2"] = {"long_link": round(I.hand_zone().intersection(ll).area, 1)}
    o["rearmost_folded_x"] = round(f.bounds[0], 1)
    o["areas_mm2"] = {k: round(v.area) for k, v in dict(bone=bn, ear=er, middle=sb, long_link=ll, short_link=sl, core=core(), lever=lever()).items()}
    return o


if __name__ == "__main__":
    c = side_checks()
    print(json.dumps(c, indent=1))
    (HERE / "dims.json").write_text(json.dumps({"dims": DIM, "side_checks": c}, indent=1) + "\n", encoding="utf-8", newline="\n")
