"""HANDLE-DESIGN-6, side views: option 5 with a smaller linkage, a bow body that flows into the grip, and the worries of HANDLE-WORRIES fixed.

What changed against option 5: grip DOWN, the lock no longer sits on the long links' cam. The key's second bar hooks under a tongue of the bow body
(HandleMiddle), in the middle between the two bones. The cam only has to hold the FOLDED grip, which needs a sixth of the moment, so it, the links
and the ears shrink; the pins moved closer to the bow (scratch search over all four, folded place held).

Frame B, mm, everything drawn with the handle DOWN. |y|: 0 to 4 short link, tongue, key rod, wooden core | 4.2 to 9.2 ears and bones | 9.4 to 14.4 long links, lever.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/links.py   -> dims.json with the side-view checks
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

# Raised handle (grip_a/, I.LIFT 21): everything here stays drawn in the handle's old frame, the bow comes down by LIFT; "I.LIFT and" picks its few changed sizes.
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "option2"))
import shape as O2  # noqa: E402  the grip, the wood and the base plate of option 2

I, M, big = O2.I, O2.M, O2.big
O2.DIM["grip"] = (                                                  # the grip's ovals, from the bow's body down: above u 12 redrawn, so that body and grip are one shape
    (-26, -50.0, 30.0, 26.5, 6.0), (-16, -44.0, 34.0, 24.4, 5.0), (-11, -36.0, 36.4, 22.8, 4.0), (-6, -17.0, 38.2, 20.9, 3.0), (-2, -7.5, 39.2, 19.0, 2.6), (3, -3.0, 39.7, 17.0, 2.6),
    *[r for r in O2.DIM["grip"] if r[0] >= 12])
O2._grip.cache_clear()
DIM = {
    # pins: short link A0 (bow) - A (handle), long link B0 (bow) - B (handle)
    "A0": (-334.2, -14.3), "B0": (-346.2, -6.5), "A": (-344.8, -31.5), "B": (-328.4, -33.7), "fold_deg": 159.0, "A_folded": (-337.2, -34.4), "pin_d": 8.0,
    # layers, |y|
    "short_half": 4.0, "plate_in": 4.2, "plate_out": 9.2, "long_in": 9.4, "long_out": 14.4, "core_half": 4.15,
    "pin_short_len": 18.0, "pin_long_len": 28.0,
    # links
    "short_r": 7.0, "short_top_r": 6.7, "pocket_top_deg": 180.0, "long_top_r": 7.5, "long_low_r": 9.5, "long_corner_r": 1.5,
    # key and cam (folded lock), seen from pin B: direction of the key, radii
    "key_deg": -12.0, "cam_in": 6.8, "cam_out": 13.2, "horn_back": 0.5, "key_h": 7.0, "key_len": 6.0, "wedge_deg": 4.0, "key_tip": 9.2, "key_corner_r": 0.5, "key_foot_r": 0.75 if I.LIFT else 0.0, "key_step": 0.15, "slot_r": 2.0, "slot_gap_tip": 0.5,
    "cam_edge_r": 0.8, "hand_edge_r": 2.0, "slot_edge_r": 1.0, "horn_foot_r": 2.0, "horn_tip_r": 0.8, "free_down": 0.5, "travel": 5.4,
    # tongue on the bow and the key's second bar (down lock): u along the key, t square to it, from pin B
    "bar": (20.0, 31.0, 7.6, 13.2), "bar_corner_r": 2.2, "bar2_corner_r": 1.5 if I.LIFT else 2.2, "bar2_crown": (120.0, 24.0) if I.LIFT else None, "bar2_barrel": (30.0, 5.9) if I.LIFT else None, "bar_slot_rear_r": 1.5 if I.LIFT else 2.0, "bar_out": 9.0, "bar_nose_r": 1.3, "tongue_half": 4.0, "tongue_u": (11.5, 19.5), "lip_to_u": 24.5, "lip_t": 2.3, "lip_root_r": 1.2, "lip_tip_r": 0.4, "tongue_top_r": 2.5,
    # bones round the pins
    "bone_corner_r": 3.5, "lobe_A_r": 8.9, "lobe_B_r": 10.6, "neck": {"top": (-326.0, -292.0, -21.0), "top_front": (-284.0, -24.0), "low_front": (-311.0, -44.4), "web_r": 11.0}, "neck_edge_r": 1.5,
    # bow piece
    "ear_r": 7.5, "ear_low_r": 6.9, "ear_gap": 0.35, "slot_gap": 0.5, "seat": (2.1, 8.0), "seat_front_x": -315.5 if I.LIFT else -318.5, "ear_foot_r": 3.0, "pocket_edge_r": 1.5, "root_z": (0.0 - I.LIFT, 22.0 - I.LIFT) if I.LIFT else (-7.0, 6.2), "root_top_r": 4.0,
    # windows in the bones, hidden by the wood: u from-to, v from-to down the grip
    "bone_windows_uv": ((66.0, 89.5, 6.0, 31.5), (108.5, 115.0, 5.0, 33.0)), "bone_window_r": 3.0,
    # rod and thumb lever (left side)
    "rod_low": (-2.0, 1.8), "rod_at": 9.8, "rod_h": 3.6, "lever_pin_u": 47.0, "crank": 8.0, "lever_arm": 18.0, "lever_pin_d": 6.0, "crank_pin_d": 4.0, "rod_half": 4.05, "lever_y": (9.5, 12.5), "pad_y": 14.3, "scoop_r": 16.0, "scoop_y": 12.0,
    "wood_from_B": 16.0, "wood_to_lever": 1.0, "wood_line_r": 5.0, "spring_1": (31.0, 41.0, 5.0), "spring_2": (50.0, 64.0, 10.6), "spring_d": 5.0,
    "screws_uv": ((30.0, 19.0), (56.0, 18.0), (99.0, 17.5)), "screw_d": 5.0, "screw_head_d": 8.5, "screw_head_h": 3.5, "spacer_d": 10.0, "front_corner_r": 4.0,
    # set screws M3 in the links' edges, each on a small flat of its pin: direction from the pin, deg; length
    "grub_d": 3.0, "grub_in": 0.5, "grub_long": ((123.4, 3.0), (33.0, 5.0)), "grub_short": 3.0,
    # wood cheeks in the bow body: floor |y| behind and in front of the diagonal of the lever's pocket, upper border
    "cheek_floor": (17.2, 20.1), "cheek_step": ((-292.0, -24.0 - I.LIFT), (-272.0, -3.0 - I.LIFT)), "cheek_top": ((-330.0, -9.5), (-290.0, -4.5), (-235.0, -1.5)), "cheek_corner_r": 2.0,
}
D = DIM
if I.LIFT:
    D["fin_half"] = 4.0
    D["bore_floor_r"] = 0.5                                         # floor corner of the three M6 heads' bores in the bow piece
A0, B0, A, B = (np.array(D[k]) for k in ("A0", "B0", "A", "B"))
PHI = D["fold_deg"]
TOP_Z = D["neck"]["top"][2]                                       # bones against the bow body: the down stop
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
    q = Polygon([loc(u0, -half(u0)), loc(WEDGE_END, -w), loc(e, -w), loc(e, w), loc(WEDGE_END, w), loc(u0, half(u0))]).buffer(-r, 32).buffer(r, 32)
    return q.intersection(unary_union([key_mid().buffer(-k, 32), rect(u0 - 1, u0 + 3, -30, 30)]))      # a small step inside the block in the bones all round, so that it can't rub there


@lru_cache(1)
def long_link_path():
    """Outline of the long link as exact lines and arcs, tangent to each other: [(from, to, centre or None)], clockwise. Arm, notch for the key down, round back, notch folded."""
    ri, ro, rl, rt = D["cam_in"], D["cam_out"] + D["horn_back"], D["long_low_r"], D["long_top_r"]
    turn = R(-math.radians(REL))
    lp = lambda u, t: U * u + V * t                                # everything about B; a line is (point, direction), the metal on its right
    lines = lambda k: ((lp(ri, 0), -V), (lp(WEDGE_END, -half(99) - k), unit(U - V * TW)))
    wall, flank = lines(D["free_down"])                            # down the key only rests in the notch: the tongue holds
    m = lambda q: U * (q @ U) - V * (q @ V)                        # upside down: the notch for the folded place, where the cam holds
    wall2, flank2 = ((turn @ m(q), -(turn @ m(d))) for q, d in lines(0.0))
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
_tp = math.asin((D["short_r"] - D["short_top_r"]) / np.linalg.norm(A - A0))      # the link is a little narrower at A0: its side is not quite along the pins
_fd = R(_tp * (1 if cr(_fd, FN) > 0 else -1)) @ _fd
FN = R(_tp * (1 if cr(FN, _fd) < 0 else -1)) @ FN
SEAT = [A0 + FN * D["short_top_r"] + _fd * d for d in D["seat"]]


@lru_cache(1)
def short_link():
    """Its end at A0 is a little smaller, so that it turns free of the seat and only the flat lands."""
    return unary_union([circ(A0, D["short_top_r"], 128), circ(A, D["short_r"], 128)]).convex_hull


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
    zb, za = (z0 + 9, z0 + 12) if I.LIFT else (0, 4)
    q = unary_union([hull(a, b), hull(b, Polygon([f(z1, 0.5), f(z1, 9), f(zb, 9), f(zb, 0.5)])), hull(a, Polygon([f(z0 + 0.4, 0.5), f(z0 + 0.4, 5), f(za, 5), f(za, 0.5)]))])
    q = big(q.buffer(4, 64).buffer(-4, 64).difference(O2.bow_line()))
    r, pl = D["root_top_r"], O2.base_side(True)                    # round where the top of the ears runs into the plate, just under the middle screw's head
    c = unary_union([q, pl]).buffer(r, 64).buffer(-r, 64)
    c = Polygon() if I.LIFT else big(c.difference(unary_union([q, pl])).intersection(box(-332, 3, -300, 30)).buffer(-0.02).buffer(0.4)).intersection(c)      # runs 0.4 mm into both
    return big(unary_union([q, c]).buffer(0.01).buffer(-0.01))


def back(u, y=None):
    """The grip's back edge u mm down, at height y (the bone's middle layer)."""
    y = (D["plate_in"] + D["plate_out"]) / 2 if y is None else y
    v0, v1, b, k = O2.grip_at(u)
    return np.array(I.g(u, (v0 + v1) / 2 - (v1 - v0) / 2 * (1 - (y / b) ** k) ** (1 / k)))


@lru_cache(1)
def neck():
    """The bone from its two pins into the grip: flat top under the bow body, hollow of the web R11."""
    n = D["neck"]
    x0, x1, z = n["top"]
    lobe = unary_union([circ(A, D["lobe_A_r"]), circ(B, D["lobe_B_r"])]).convex_hull
    lf = np.array(n["low_front"])
    low = np.array([B[0], B[1] - D["lobe_B_r"]])
    p1, p2 = back(24.0), back(46.0)
    web = O2.meet(lf, lf - low, p1, p2 - p1)
    body = O2.as_polygon(O2.round_corners([(x0, z, 2.0), (x1, z, 6.0), (*n["top_front"], 4.0), (-255.0, I.CHEEK_CUT_Z, 0), (*I.g(46.0, 20), 0), (*p2, 0), (*web, n["web_r"]), (*low, 0), (*B, 0)]))
    r = D["bone_corner_r"]
    return big(unary_union([lobe, body]).buffer(r, 64).buffer(-r, 64))


@lru_cache(4)
def bone(wide=False, notch=True):
    """Outline of one bone: round the two pins, neck, grip. Without holes and slots. wide: 1 mm too large in the grip, for the oval to trim."""
    q = neck()
    if notch:                                                      # room for the ears' round end at pin A0
        k = D["bone_corner_r"]
        q = q.difference(circ(A0, D["ear_low_r"] + D["ear_gap"], 128)).buffer(-k, 64).buffer(k, 64)
    grip = O2.grip_side((D["plate_in"] + D["plate_out"]) / 2, -14.0)
    if wide:
        grip = grip.buffer(1.0).difference(neck_zone())
    grip = grip.intersection(O2.below(I.CHEEK_CUT_Z)).difference(Polygon([I.g(-40, -60), I.g(-40, 12), I.g(20, 12), I.g(20, -60)]))
    return big(unary_union([q.buffer(0.005), grip]).buffer(0.01).buffer(-0.015).difference(front_corner(1.0 if wide else 0.0)))


@lru_cache(4)
def front_corner(more=0.0):
    """Folded, the grip's top front corner points down: rounded."""
    r, g = D["front_corner_r"], O2.grip_side(6.7, -26.0).intersection(O2.below(I.CHEEK_CUT_Z))
    g = big(g.buffer(-r, 64).buffer(r, 64))
    x, z = max(O2.grip_side(6.7, -26.0).intersection(O2.below(I.CHEEK_CUT_Z)).exterior.coords, key=lambda p: p[0] + p[1])
    return box(x - 9, z - 7, x + 9, z + 2).difference(g)


def neck_zone():
    """Where the bone keeps its full flat thickness: round pin B up to where the outer wood starts."""
    g = I.g
    return unary_union([circ(B, 29.0), circ(A, 24), Polygon([g(-20, -60), g(-20, 7), g(26, 7), g(26, -60)])])


# ---- key slot, rod, thumb lever
def _slot(q, r, gap):
    return q.buffer(-r, 32).buffer(r, 32)


def key_slot(gap=0.01):
    """Slot in the bones for the key's first bar (folded lock)."""
    w, g = D["key_h"] / 2 + gap, D["slot_gap_tip"]
    return _slot(rect(D["key_tip"] - g, D["key_tip"] + D["key_len"] + D["travel"] + 0.7, -w, w), D["slot_r"], gap)


def bar_slot(gap=0.01):
    """Slot in the bones for the second bar (down lock)."""
    u0, u1, t0, t1 = D["bar"]
    q = rect(u0 - D["slot_gap_tip"], u1 + D["travel"] + 0.7, t0 - gap, t1 + gap)
    a = _slot(q, D["slot_r"], gap)
    if D["bar_slot_rear_r"] == D["slot_r"]:
        return a
    return a.union(_slot(q, D["bar_slot_rear_r"], gap).intersection(rect(u0 - 5, u0 + 4, t0 - 5, t1 + 5)))      # rear corners smaller, so that the bar's flat can start farther back


def key_mid():
    """The first bar inside the bones: a plain block (its corners broken to pass the slot's)."""
    k, w = D["bar_corner_r"], D["key_h"] / 2
    return rect(D["key_tip"], D["key_tip"] + D["key_len"], -w, w).buffer(-k, 32).buffer(k, 32)


def bar_mid():
    """The second bar inside the bones."""
    k = D["bar2_corner_r"]                                          # HANDLE-GRIP: 2.2 left the flat only 1 mm behind the middle of the push: 437 MPa at its end
    return rect(*D["bar"]).buffer(-k, 32).buffer(k, 32)


_lip_top = lambda u: D["bar"][2] + (25.0 - u) * TW                  # the lip's top falls away forwards, so the springs wedge the grip up against the bow body


def bar_nose():
    """The second bar between the bones: its underside is the wedge on the lip."""
    u0, u1, _, t1 = D["bar"]
    r = D["bar_nose_r"]
    q = Polygon([loc(u0, _lip_top(u0)), loc(25.0, _lip_top(25.0)), loc(u1, _lip_top(25.0)), loc(u1, t1), loc(u0, t1)])
    return q.buffer(-r, 32).buffer(r, 32)


@lru_cache(1)
def _tongue():
    """Tongue of the bow body between the bones, with the lip the key hooks under. |y| <= tongue_half."""
    (a, b), t0, e = D["tongue_u"], D["lip_t"], D["lip_to_u"]
    up = lambda u: (loc(u, 0)[0] + 0.0, TOP_Z)
    f, r = np.array(loc(b, _lip_top(b))), D["lip_root_r"]
    k = lambda u, t, rad: (*loc(u, t), rad)
    q = O2.as_polygon(O2.round_corners([k(a, t0, 2.5), k(e, t0, 2.0), k(e, _lip_top(e), D["lip_tip_r"]), k(b, _lip_top(b), r), (*np.array(loc(b, (TOP_Z - f[1]) / V[1] + _lip_top(b))), 0), (loc(b, 0)[0] + 3.0, TOP_Z + 3.0, 0), (loc(b, 0)[0] + 3.0, TOP_Z + 9.0, 0), (loc(a, 0)[0] - 0.5, TOP_Z + 9.0, 0)]))
    m = unary_union([q, bow_mid()])
    j = D["tongue_top_r"]
    m = m.union(m.buffer(j, 64).buffer(-j, 64).intersection(box(-330, TOP_Z - 4.0, -285, -10)))
    return big(m.intersection(box(-330, -60, -285, TOP_Z)).buffer(0.0)), big(m.intersection(box(-330, -60, -285, -13.0)).buffer(0.0))


def tongue(whole=False):
    """whole: with its root inside the bow body."""
    return _tongue()[int(whole)]


@lru_cache(1)
def bow_mid():
    """What bones and middle layer meet of the bow body: HandleMiddle, its underside flat at the down stop. Without the tongue."""
    return big(I.body(10).difference(box(-400, -80, -150, TOP_Z)))


UP, TR = D["lever_pin_u"], D["rod_at"]
SG = 1 if I.LIFT else -1                                           # raised handle: the lever's pin sits ABOVE the crank pin, so the pad must be LIFTED to unlock; a thumb resting or pressing on it only holds it shut
if I.LIFT:
    TR = -0.1                                                     # the rod runs straight on from under the tongue's lip
    D["spring_1"], D["spring_2"], D["bar_out"] = (31.0, 41.0, 9.4), (50.0, 64.0, 0.4), 7.0
PV = np.array(loc(UP, TR + SG * D["crank"]))                    # the lever's pin
PC = np.array(loc(UP - D["travel"] / 2, TR))                   # the crank pin, locked
_phi0 = math.degrees(math.atan2(-D["travel"] / 2, D["crank"]))
lever_turn = lambda d: SG * (math.degrees(math.atan2(d - D["travel"] / 2, D["crank"])) - _phi0)      # deg ccw for the key pulled d mm


def rod():
    """Middle layer of the key piece: past the tongue under its lip, up behind the second bar, forward to the crank."""
    (a, b), h, c = D["rod_low"], D["rod_h"] / 2, UP - D["travel"] / 2
    u0, u1 = D["key_tip"], D["bar"][1]
    w = D["lip_to_u"] + D["travel"] + 0.0
    q = unary_union([rect(u0, u0 + D["key_len"], -D["key_h"] / 2, b), rect(u0, u1, a, b), rect(w - 2.0, u1, a, D["bar"][3] - 0.5), rect(u1 - 3, c, TR - h, TR + h), circ(PC, 3.9)])
    if I.LIFT:
        q = unary_union([rect(u0, u0 + D["key_len"], -D["key_h"] / 2, b), rect(u0, c, a, b), rect(w - 2.0, u1, a, D["bar"][3] - 0.5), circ(PC, 3.9)])
    q = q.buffer(1.2, 32).buffer(-1.2, 32)
    keep = tongue_swept().buffer(-1.2, 32).buffer(1.2, 32)
    return big(unary_union([q.difference(keep), bar_nose()])).buffer(1.2, 32).buffer(-1.2, 32)      # the corner between rod and bar round for his cutter


@lru_cache(1)
def tongue_swept():
    """The tongue as the key piece sees it, from home to fully pulled."""
    return unary_union([affinity.translate(tongue(), *(-U * d)) for d in np.linspace(0, D["travel"], 14)]).difference(rect(D["bar"][0] - 1, D["bar"][1], D["bar"][2], D["bar"][3] + 5)).buffer(0.3)


def crank_slot():
    """in the rod: the crank pin rises and falls a little"""
    rise = D["crank"] * (1 / math.cos(math.radians(_phi0)) - 1)
    r = D["crank_pin_d"] / 2 + 0.05
    c = np.array(loc(UP - D["travel"] / 2, TR))
    rmax = math.hypot(D["crank"], D["travel"] / 2)
    top = rmax - D["crank"]
    del rise
    return LineString([tuple(c + V * SG * 0.1), tuple(c - V * SG * (top + 0.1))]).buffer(r, 32)


def crank_window(gap=0.4):
    """in the left bone: the crank pin's whole way"""
    return unary_union([affinity.rotate(circ(PC, D["crank_pin_d"] / 2 + gap), lever_turn(d), origin=tuple(PV)) for d in np.linspace(-0.6, D["travel"] + 0.3, 24)]).buffer(1).buffer(-1)


T0 = -28.0 if I.LIFT else -lever_turn(D["travel"]) / 2
TAB = PV + D["lever_arm"] * np.array([math.cos(math.radians(T0)), math.sin(math.radians(T0))])


def lever():
    r = D["crank_pin_d"] / 2 + 1.8
    q = unary_union([unary_union([circ(PV, 5.5), circ(PC, r)]).convex_hull, unary_union([circ(PV, 5.5), circ(TAB, 4.0)]).convex_hull, pad()])
    return q.buffer(2, 32).buffer(-2, 32)


def pad():
    return LineString([tuple(TAB + (-3.5, 0)), tuple(TAB + (4.5, 0))]).buffer(4.0, 32)


def lever_way(gap):
    return unary_union([affinity.rotate(lever(), lever_turn(d), origin=tuple(PV)) for d in np.linspace(-0.6, D["travel"] + 0.3, 90 if I.LIFT else 12)]).buffer(gap).simplify(0.01 if I.LIFT else 0)


@lru_cache(1)
def lever_pocket():
    """Raised handle: the lever's pocket in the left bone and wood, one clean outline, open to the joint above the pad."""
    w = lever_way(1.0)
    up = unary_union([affinity.translate(w.intersection(box(-274.0, -60, -240, 0)), 0, k) for k in np.linspace(0, 10, 21)])
    out = box(-262.0, -31.0, -235.0, -10.0)                       # and out through the front there: else a sharp thin lip stays between pocket and front edge
    return unary_union([w, up, out]).buffer(4, 64).buffer(-4, 64).buffer(-2.5, 64).buffer(2.5, 64).simplify(0.005)


@lru_cache(1)
def core():
    """Wood between the bones."""
    q = bone().intersection(O2.below(I.CHEEK_CUT_Z - 0.3))
    for s in STEPS:
        q = q.difference(on_handle(short_at(short_link(), s), s).buffer(0.5, 8)).difference(on_handle(seat_block(), s).buffer(0.5, 8))
        q = q.difference(on_handle(tongue(), s).buffer(0.5, 8))
    q = q.difference(circ(B, 15)).difference(unary_union([tongue().buffer(0.5), circ(A, 14)]))
    t = D["travel"]
    for d in np.linspace(0, t, 8):
        q = q.difference(affinity.translate(unary_union([rod(), key_mid(), bar_mid()]), *(U * d)).buffer(0.25))
    k = D["spring_d"] / 2 + 0.2
    for u0, u1, m in (D["spring_1"], D["spring_2"]):
        q = q.difference(rect(u0, u1, m - k, m + k))
    return big(q.difference(crank_window(0.6)).difference(box(-420, -60, -303, 60)).buffer(-2.5, 32).buffer(2.5, 32))


def bone_windows():
    r = D["bone_window_r"]
    return [Polygon([I.g(u0, v0), I.g(u0, v1), I.g(u1, v1), I.g(u1, v0)]).buffer(-r, 32).buffer(r, 32) for u0, u1, v0, v1 in D["bone_windows_uv"]]


def wood_window(side):
    """Side view of what the outer wood leaves open: the links' and key's room at the back; on the left the lever's."""
    e = unary_union([affinity.translate(rect(D["key_tip"], D["key_tip"] + D["key_len"], -D["key_h"] / 2, D["key_h"] / 2), *(U * d)) for d in np.linspace(0, D["travel"], 6)]).buffer(0.8)
    q = unary_union([circ(B, D["wood_from_B"]), e, box(-420, -200, B[0], 60)])
    if side > 0:
        k = lever_way(D["wood_to_lever"])
        q = unary_union([q, k.buffer(3, 32).buffer(-3, 32)])
    return q


def screw_at():
    return [np.array(I.g(*q)) for q in D["screws_uv"]]


def pocket():
    """The short link's room in the bow piece: round pin A0, open to the rear and below; its front wall is the seat."""
    r = D["short_top_r"] + D["slot_gap"]
    c = A0 + FN * (D["short_top_r"] - r)
    t = math.radians(D["pocket_top_deg"])
    d = np.array([math.cos(t), math.sin(t)])
    n = np.array([d[1], -d[0]])                                   # up, square to the pocket's top wall
    q = circ(c, r, 128).union(circ(A0, D["short_top_r"] + 0.3, 128)).union(Polygon([tuple(c + FN * r), tuple(c + FN * r + _fd * 40), tuple(c - FN * 60 + _fd * 40), tuple(c + n * r + d * 60), tuple(c + n * r), tuple(c)]))
    return q.buffer(-1.5, 64).buffer(1.5, 64)                     # as the cutter leaves it


@lru_cache(1)
def fin():
    """The block with the seat, before the pocket is cut: it fills the room up to the bow, which so takes the push of the seat."""
    f, x = M.face_pt, D["seat_front_x"]
    low = SEAT[1] + _fd * 1.2
    q = Polygon([tuple(low - FN * 3), (x, low[1] - 0.6), (x, -15.0), f(-3, -2.0), f(4, 5), f(4, 9), tuple(A0)])
    if I.LIFT:
        q = Polygon([tuple(low - FN * 3), (x, low[1] - 0.6), f(-I.LIFT + 1.5, -2.0), f(-I.LIFT + 15, -2.0), f(-I.LIFT + 15, 9), tuple(A0)])
        return big(q.buffer(-1.5, 32).buffer(1.5, 32).difference(O2.bow_line()).difference(tongue().buffer(0.3, 32)).simplify(0.02))
    return big(q.buffer(-1.5, 32).buffer(1.5, 32).difference(O2.bow_line()).simplify(0.02))


@lru_cache(1)
def ear_full():
    """The ear, widened over the block with the seat as far as the turning bones leave room, so that the ears do not end in a notch beside it."""
    q = unary_union([ear(), fin().intersection(box(-340, -20.6 if I.LIFT else -19.5, -300, D["root_z"][0] + (6 if I.LIFT else 4)))])
    for s in STEPS:
        q = q.difference(on_bow(bone(), s).buffer(D["ear_gap"], 16))
    q = big(q.buffer(-1.5, 32).buffer(1.5, 32))
    r = 3.0
    q = unary_union([q.buffer(r, 64).buffer(-r, 64), ear().intersection(box(-340, -8 if I.LIFT else 2, -300, 30))])      # the round at the ears' top is thin: the opening above takes it off
    return big(q.difference(O2.bow_line()).buffer(0.01).buffer(-0.01))


@lru_cache(1)
def seat_block():
    """Middle layer of the bow piece: solid between the ears but for the pocket, and the block with the seat."""
    return big(ear_full().union(fin()).difference(pocket()).buffer(0))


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


def low_wood():
    return O2.grip_side(9.3, -14.0).intersection(O2.below(O2.D_["wood_top_z"])).difference(wood_window(-1))


def side_checks():
    sw, o = I.sweep(), {}
    halves = I.body(14.4).intersection(box(-370, I.CHEEK_CUT_Z, -225, 45)).intersection(unary_union([O2.grip_side(10.5), O2.below(60).difference(O2.below(5))]))
    ov = lambda f: round(max(f(s) for s in STEPS), 2)
    bn, er, ll, sl, sb, mid, tg = bone(), ear_full(), long_link(), short_link(), seat_block(), bow_mid(), tongue()
    o["path"] = {"short_link_turns": round(math.degrees(pose(1)[2]), 1), "long_link_turns": round(math.degrees(pose(1)[3]), 1), "long_link_seen_from_handle": round(REL, 1), "A_folded": pose(1)[0].round(2).tolist(), "B_folded": pt_on_bow(B, 1).round(2).tolist()}
    o["bone_on_ear_mm2"] = ov(lambda s: on_bow(bn, s).intersection(er).area)
    o["bone_to_bow_mm2"] = ov(lambda s: on_bow(bn, s).intersection(mid).area)
    o["bone_to_base_mm2"] = ov(lambda s: on_bow(bn, s).intersection(base()).area)
    o["bone_least_gap_mm"] = {"ear": round(min(on_bow(bn, s).distance(er) for s in STEPS), 2), "bow_from_2_percent_on": round(min(on_bow(bn, s).distance(unary_union([mid, base()])) for s in STEPS if s > 0.02), 2)}
    o["long_link_to_base_and_bow_least_mm"] = round(min(long_at(ll, s).distance(unary_union([base(), halves])) for s in STEPS), 2)
    o["pins_A_B_to_short_link_least_mm"] = {"B": round(min(short_at(sl, s).distance(Point(*pt_on_bow(B, s))) - 4 for s in STEPS), 2), "B0": round(min(short_at(sl, s).distance(Point(*B0)) - 4 for s in STEPS), 2)}
    o["short_link_on_middle_to_go_mm"] = round(min(short_at(sl, s).distance(sb) for s in STEPS if s < 0.9), 2)
    still = unary_union([sb, tg, mid])
    kr = unary_union([key_mid().intersection(rod()), rod()])
    pulled = lambda s: D["travel"] if 0 < s < 0.06 else 0 if s in (0, 1) else lift(s)
    o["key_piece_to_middle_least_mm"] = round(min(on_bow(affinity.translate(kr, *(U * pulled(s))), s).distance(still) for s in STEPS), 2)
    o["pins_to_middle_least_mm"] = round(min(on_bow(unary_union([circ(A, 4), circ(B, 4)]), s).distance(still) for s in STEPS), 2)
    o["short_link_on_middle_mm2"] = ov(lambda s: short_at(sl, s).intersection(still).area)
    o["short_link_to_key_piece_least_mm"] = round(min(short_at(sl, s).distance(on_bow(affinity.translate(kr, *(U * pulled(s))), s)) for s in STEPS), 2)
    L_ = [lift(s) for s in np.r_[0, 0.0005, STEPS[1:-1:4], 0.9995, 1]]
    o["key_lift_max_mm"], o["key_lift_ends_mm"] = round(max(L_), 2), [round(L_[0], 3), round(L_[1], 2), round(L_[-2], 2), round(L_[-1], 3)]
    f = on_bow(bn, 1)
    o["to_arm_sweep_folded_mm"] = {"bone": round(f.distance(sw), 1), "bow_piece": round(unary_union([er, sb, base()]).distance(sw), 1), "long_link": round(long_at(ll, 1).distance(sw), 1), "tongue": round(tg.distance(sw), 1)}
    hz = on_bow(I.hand_zone(), 1)
    o["large_hand_folded_mm"] = {"to_links_and_bow_piece": round(hz.distance(unary_union([long_at(ll, 1), short_at(sl, 1), er])), 1), "to_bow": round(hz.distance(I.body(46)), 1), "to_arm_sweep": round(hz.distance(sw), 1)}
    o["large_hand_down_overlap_mm2"] = {"long_link": round(I.hand_zone().intersection(ll).area, 1)}
    o["wood_to_long_link_least_mm"] = round(min(low_wood().distance(on_handle(long_at(ll, s), s)) for s in STEPS), 2)
    o["rearmost_folded_x"] = round(f.bounds[0], 1)
    o["areas_mm2"] = {k: round(v.area) for k, v in dict(bone=bn, ear=er, middle=sb, long_link=ll, short_link=sl, core=core(), lever=lever(), tongue=tg).items()}
    return o


def cheek_side():
    """Side view of the wood cheek in the bow body: everything below its upper border."""
    a, b, c = (np.array(q) for q in D["cheek_top"])
    top = [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * (2 * b - (a + c) / 2) + t * t * c) for t in np.linspace(0, 1, 40)]
    return Polygon([(-330, -40), *top, (-235, -40)])


def cheek_deep():
    """Where the cheek goes deeper: behind the lever's pocket."""
    (x0, z0), (x1, z1) = D["cheek_step"]
    d = np.array([x1 - x0, z1 - z0])
    p, q = np.array([x0, z0]) - d, np.array([x1, z1]) + d
    return cheek_side().intersection(Polygon([tuple(p), tuple(q), (-340, q[1]), (-340, p[1])]))


def seen(L_=None):
    """What stands behind the bow and the grip in the side view, grip down: area, how far back, how high and low. The same yardstick for option 5."""
    k = L_ or sys.modules[__name__]
    cover = unary_union([k.I.body(17), k.O2.grip_side(0).intersection(k.O2.below(-24))])
    links_ = unary_union([k.long_link(), k.ear_full(), k.short_link(), k.seat_block()])
    q, ll = unary_union([links_, k.bone(), k.base()]).difference(cover), k.long_link()
    b = links_.bounds
    return {"everything_behind_mm2": round(q.area), "long_link_mm2": round(ll.area), "behind_the_bow_face_mm": round(-320 - b[0], 1), "links_height_mm": round(b[3] - b[1], 1), "links_length_mm": round(b[2] - b[0], 1), "cam_across_mm": round(2 * (k.D["cam_out"] + k.D["horn_back"]), 1), "links_highest_z": round(b[3], 1), "below_the_neck_mm": round(k.bone().intersection(box(-360, -100, -320, 0)).bounds[1] - ll.bounds[1], 1)}


if __name__ == "__main__":
    c = side_checks()
    c["seen_down"] = seen()
    print(json.dumps(c, indent=1))
    (HERE / "dims.json").write_text(json.dumps({"dims": DIM, "grip_ovals_u_v0_v1_halfwidth_squareness": O2.DIM["grip"], "side_checks": c}, indent=1) + "\n", encoding="utf-8", newline="\n")
