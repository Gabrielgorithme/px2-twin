"""HANDLE-EASY-MILL: the key and the bow piece in shapes that a flat end mill leaves by itself -> scratch/easy_mill/{key,bow}.brep, .step, .stl (handle's frame; the real place is 21 mm higher).
Every size is in KEY and BOW, in the CAD parts' own axes: key: u along the slide from pin B, t square to it; bow piece: x out of the bow's face, z up along it, from the middle M6.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/easy.py [key bow]"""
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "grip_a"))
import grip_a as A  # noqa: E402  first: LIFT and the new outline
import bodies as S  # noqa: E402
from grip_a import D, I, L, O2  # noqa: E402

occ = S.occ
OUT = HERE.parents[3] / "scratch/easy_mill"
KEY = {
    "mid_half": 4.05,                                              # |y| of the middle layer
    "bar1": (9.2, 15.2, -3.5, 3.5), "bar1_corner_r": 2.2, "bar1_front_r": 1.5, "wedge_tip_r": 1.0, "bar1_out": 9.4, "wedge_out": 14.4,
    "rod": (-2.0, 1.8), "rod_foot_r": 2.0,                         # hollow corner between first bar and rod, under the rod: a 4 mm cutter's (only 1.5 high, so it ends at the bar's low edge)
    "bar2": (20.0, 31.0, 13.2), "bar2_out": 7.0, "bar2_top_r": 1.5, "bar2_low_r": 1.0, "web": 27.6, "pocket_r": 2.5,
    "groove_half": 4.2, "groove_floor_r": 0.5,                     # room for the tongue between the two ends of the first bar: one straight pass from above
    "eye": (44.3, -0.1, 3.9), "eye_foot_r": 2.0,
    "floor_r": 1.0,                                                # the cutter's corner, all round the foot of both bars
}
BOW = {
    "half_w": 20.3, "z": (-16.7, 7.1), "t": 10.0, "low_edge_r": 3.0, "corner": 4.0, "foot_r": 3.0,
    "A0": (19.6, -18.06), "B0": (33.69, -15.57), "pin_d": 8.0, "ear_half": 9.2, "ear_A_r": 6.9, "ear_low": (0.73, -16.55), "ear_B_r": 7.5,
    "block_half": 3.0, "block_foot_r": 1.0, "block_front_x": 0.3, "block_low": ((0.0, -21.15), (14.0, -26.1)),
    "slot_half": 4.2, "slot_deg": 15.25, "cutter_r": 4.0, "seat": 6.7, "relief": 0.3, "relief_from": -2.1, "slot_end": 8.4, "slot_floor_r": 1.5,
    "m6_y": 15.0, "m6_d": 6.6, "bore_d": 11.0, "bore_floor_r": 0.5,
}
K, B = KEY, BOW
rnd = lambda q, r: q.buffer(-r, 48).buffer(r, 48)                  # outside corners
fill = lambda q, r: q.buffer(r, 48).buffer(-r, 48)                 # inside corners


# ---- key, outlines in (u, t)
def bar1():
    u0, u1, t0, t1 = K["bar1"]
    q = box(u0, t0, u1, t1)
    m = (u0 + u1) / 2
    return unary_union([rnd(q, K["bar1_front_r"]).intersection(box(0, -9, m, 9)), rnd(q, K["bar1_corner_r"]).intersection(box(m, -9, 60, 9))]).buffer(1e-4).buffer(-1e-4)


def bar2():
    """the same outline from side to side: wedge below (for the tongue's lip), top at 13.2"""
    u0, u1, t1 = K["bar2"]
    lip = lambda u: 7.6 + max(0.0, 25.0 - u) * math.tan(math.radians(4))
    q = Polygon([(u0, lip(u0)), (25, 7.6), (u1, 7.6), (u1, t1), (u0, t1)])
    lo, hi = rnd(q, K["bar2_low_r"]), rnd(q, K["bar2_top_r"])
    lo = unary_union([lo.intersection(box(0, 0, 26, 20)), hi.intersection(box(26, 0, 60, 20))])      # rear corners as the slot's
    return unary_union([lo.intersection(box(0, 0, 60, 10.4)), hi.intersection(box(0, 10.4, 60, 20))]).buffer(1e-4).buffer(-1e-4)


def dome(q):
    """the round along the key, R120, highest 24.0 from pin B: part of the same outline"""
    r, u = D["bar2_crown"]
    return q.intersection(Point(u, K["bar2"][2] - 0.003 - r).buffer(r, 2048))


def rest():
    """the middle layer without the bars: rod, eye for the crank, web up to the second bar, with the cutter's rounds in every hollow corner"""
    (a, b), u1, c, (_, u3, _) = K["rod"], K["bar1"][1], K["eye"], K["bar2"]
    w, r, k, e = K["web"], K["pocket_r"], K["rod_foot_r"], K["eye_foot_r"]
    hollow = lambda u, t, r, su, st: box(min(u, u + su * r), min(t, t + st * r), max(u, u + su * r), max(t, t + st * r)).difference(Point(u + su * r, t + st * r).buffer(r, 96))
    rod = box(u1 - 3, a, c[0], b)
    eye = fill(unary_union([rod, Point(c[0], c[1]).buffer(c[2], 96)]), e).intersection(box(36, -9, 60, 9))
    low = box(u1 - 2, K["bar1"][2], u1 + k, a).difference(Point(u1 + k, a - k).buffer(k, 96))
    top = hollow(w, 7.6, r, -1, -1).union(box(w - r, 7.6, u3, 10))
    return unary_union([rod, eye, low, box(w, b, u3, 10), hollow(w, b, r, -1, 1), hollow(u3, b, e, 1, 1), top])


def middle():
    return unary_union([bar1().intersection(box(0, -9, 60, K["rod"][1])), rest(), bar2()])


def wedge():
    """the ends that drop into the long links' notches: today's flanks (4 degrees, half height 3.35 at u 13.8); the tip rounder, so that nothing hangs over the bar's front corner"""
    (u0, u1, _, _), e = K["bar1"], D["key_step"]
    h = lambda u: 3.35 - L.TW * max(0.0, 13.8 - u)
    q = Polygon([(u0, -h(u0)), (13.8, -3.35), (u1 - e, -3.35), (u1 - e, 3.35), (13.8, 3.35), (u0, h(u0))])
    m = (u0 + u1) / 2
    return unary_union([rnd(q, K["wedge_tip_r"]).intersection(box(0, -9, m, 9)), rnd(q, 2.05).intersection(box(m, -9, 60, 9))]).buffer(1e-4).buffer(-1e-4)


to_key = lambda q: shapely.transform(q, lambda p: L.B + p[:, :1] * L.U + p[:, 1:] * L.V)
kp = lambda q, y0, y1, tidy=0.004: S.plate(to_key(q), y0, y1, tidy)


def say(n, b):
    occ.synchronize()
    print(n, len(b), round(sum(occ.getMass(3, e[1]) for e in b), 1), flush=True)
    return b


def clean(b):
    """alone in the model, read back"""
    occ.synchronize()
    f = str(OUT / "_clean.brep")
    occ.remove([e for e in occ.getEntities(3) if e not in b], recursive=True)
    occ.synchronize()
    gmsh.write(f)
    occ.remove(occ.getEntities(3), recursive=True)
    occ.synchronize()
    b = [e for e in occ.importShapes(f) if e[0] == 3]
    occ.synchronize()
    return b


def feet(s):
    """the cutter's corner radius where the two bars stand on the rod's side: straight rounds, cut off by the rod's own outline"""
    h, r = K["mid_half"], K["floor_r"]
    u1, t0 = K["bar1"][1], 7.6
    m = middle()
    one = S.cut(kp(box(u1 - 0.6, K["rod"][0] - 1, u1 + r, K["rod"][1]), h - 0.5, h + r), rod_cyl((u1 + r, -9), (u1 + r, 9), h + r, r))
    bar = bar2()                                                   # the second bar's low edge, round its rear corner too
    g = S.fuse(kp(box(15, 2, 40, 16), h - 2, h), kp(bar, h - 1, h + 3))
    occ.synchronize()
    low, pick = to_key(bar).exterior, []
    for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(g, oriented=False), combined=False, oriented=False):
        bb = gmsh.model.getBoundingBox(1, t)
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        p = gmsh.model.getValue(1, t, [(lo[0] + hi[0]) / 2])
        if bb[4] - bb[1] < 1e-3 and abs(p[1] - h) < 1e-3 and low.distance(Point(p[0], p[2])) < 0.02:
            pick.append(t)
    g = [n for n in occ.fillet([g[0][1]], sorted(set(pick)), [r], removeVolume=True) if n[0] == 3]
    two = S.both(g, kp(box(K["web"] - 2.5, t0 - r - 0.1, 32, 10), h - 0.5, h + r))
    return [S.mirror(S.both(q, kp(m, h - 1, h + r + 1)), s) for q in (one, two)]


def rod_cyl(p, q, y, r):
    p, q = (L.B + L.U * k[0] + L.V * k[1] for k in (p, q))
    return [(3, occ.addCylinder(p[0], y, p[1], q[0] - p[0], 0, q[1] - p[1], r))]


def key():
    """as it is cut: the first bar from side to side, the groove for the tongue across it, the second bar, the rod between them"""
    h, g = K["mid_half"], K["groove_half"]
    a = S.fuse(kp(bar1(), -K["bar1_out"], K["bar1_out"]), kp(rest(), -h, h), kp(dome(bar2()), -K["bar2_out"], K["bar2_out"]))
    for s in (1, -1):
        a = S.fuse(a, S.mirror(kp(wedge(), K["bar1_out"] - 0.5, K["wedge_out"]), s), *feet(s))
    say("bars", a)
    # one straight pass from above between the ends of the first bar, open to the front, floor corner as the cutter's
    t = kp(box(6, K["rod"][1], K["bar1"][1] + 0.6, 6), -g, g)
    occ.synchronize()
    edges = [q for _, q in gmsh.model.getBoundary(gmsh.model.getBoundary(t, oriented=False), combined=False, oriented=False)]
    low = []
    for q in sorted(set(edges)):
        bb = gmsh.model.getBoundingBox(1, q)
        m = np.array([(bb[0] + bb[3]) / 2, (bb[2] + bb[5]) / 2])
        if bb[4] - bb[1] < 1e-3 and abs((m - L.B) @ L.V - K["rod"][1]) < 1e-3:
            low.append(q)
    t = [n for n in occ.fillet([t[0][1]], low, [K["groove_floor_r"]], removeVolume=True) if n[0] == 3]
    a = say("groove", S.cut(a, t))
    # the rounds of the second bar's top: R120 along, R30 sideways, as solved (grip_a)
    u0, u1, t1 = K["bar2"]
    (r, u), y = D["bar2_crown"], K["bar2_out"] + 1
    c = L.loc(u, t1 - 0.003 - r)
    a = S.cut(a, S.cut(S.plate(L.rect(u0 - 1, u1 + 1, t1 - 2.0, t1 + 1.0), -y, y), S.barrel(c, r, y + 1)))
    a = say("crown", a)
    return S.cut(a, S.plate(L.crank_slot(), -h - 1, h + 1))


# ---- bow piece, outlines in (x, z)
C0, FN, FS = np.array(O2.M.face_pt(I.M6_Z)), np.array(O2.M.N), np.array(O2.M.S)
to_bow = lambda q: shapely.transform(q, lambda p: C0 + p[:, :1] * FN + p[:, 1:] * FS)
bp = lambda q, y0, y1, tidy=0.004: S.plate(to_bow(q), y0, y1, tidy)
pB = lambda x, z: tuple(C0 + FN * x + FS * z)
_f = math.radians(B["slot_deg"])
AX, UP = np.array([math.cos(_f), -math.sin(_f)]), np.array([math.sin(_f), math.cos(_f)])      # the slot's cutter: its axis, and up along the seat
sl = lambda s, d: tuple(np.array(B["A0"]) + UP * s + AX * d)       # s up along the seat from pin A0, d out along the cutter


def tangent(p, c, r, side):
    """touching point of the line from p to the circle"""
    v = np.array(c) - p
    d = np.linalg.norm(v)
    a = math.atan2(v[1], v[0]) + side * math.asin(r / d)
    return np.array(p) + np.array([math.cos(a), math.sin(a)]) * math.sqrt(d * d - r * r)


def arc(c, p, q, n=40, cw=True):
    a0, a1 = (math.atan2(k[1] - c[1], k[0] - c[0]) for k in (p, q))
    r = math.hypot(p[0] - c[0], p[1] - c[1])
    if cw and a1 > a0:
        a1 -= 2 * math.pi
    if not cw and a1 < a0:
        a1 += 2 * math.pi
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a0, a1, n)]


def ear():
    """today's outline (bow_piece.py, Sketch_Ears); only the top line starts at the thinner plate's edge"""
    top = (B["t"], B["z"][1])
    b1 = tuple(tangent(np.array(top), B["B0"], B["ear_B_r"], 1))
    b2, r2, h2, k2, a1, a2 = (37.34, -22.12), (36.3, -22.39), (30.2, -23.41), (29.45, -23.71), (20.52, -24.9), tuple(tangent(np.array(B["ear_low"]), B["A0"], B["ear_A_r"], -1))      # 0.1 higher than drawn at the bow: 0.35 to the bones again
    low = [B["ear_low"], (B["ear_low"][0], B["z"][0] + 1)]
    pts = [(0.73, B["z"][1]), top, *arc(B["B0"], b1, b2), *arc((36.44, -20.8), b2, r2, 12)[1:], *arc((34.69, -31.5), r2, h2, 24, False)[1:], *arc((29.2, -22.0), h2, k2, 12)[1:], *arc(B["A0"], a1, a2, 24), *[tuple(k) for k in low]]
    return Polygon(pts).buffer(0)


def plate_side():
    q = box(0, B["z"][0], B["t"], B["z"][1])
    r = B["low_edge_r"]
    c = box(B["t"] - r, B["z"][0], B["t"], B["z"][0] + r).difference(Point(B["t"] - r, B["z"][0] + r).buffer(r, 96))
    return q.difference(c)


def block():
    (x0, z0), (x1, z1) = B["block_low"]
    f = B["block_front_x"]
    return Polygon([(f, -16), (f, z0 + (z1 - z0) * f / (x1 - x0)), (x1, z1), (x1, -16)])


def slot_tool(d0, s0, s1):
    """what the D8 cutter clears: from depth d0 outwards, s0 to s1 along the seat, both walls taken; its corner radius at the floor"""
    r, w = B["cutter_r"], B["slot_half"]
    o = np.array(B["A0"]) + AX * d0
    p0 = C0 + FN * o[0] + FS * o[1]
    e_s, e_d = FN * UP[0] + FS * UP[1], FN * AX[0] + FS * AX[1]
    X = lambda y, s: occ.addPoint(p0[0] + e_s[0] * s, y, p0[1] + e_s[1] * s)
    c = w - r
    P = [X(-w, s0 + r), X(-w, s1 - r), X(-c, s1), X(c, s1), X(w, s1 - r), X(w, s0 + r), X(c, s0), X(-c, s0)]
    Q = [X(-c, s1 - r), X(c, s1 - r), X(c, s0 + r), X(-c, s0 + r)]
    ln = [occ.addLine(P[0], P[1]), occ.addCircleArc(P[1], Q[0], P[2]), occ.addLine(P[2], P[3]), occ.addCircleArc(P[3], Q[1], P[4]), occ.addLine(P[4], P[5]), occ.addCircleArc(P[5], Q[2], P[6]), occ.addLine(P[6], P[7]), occ.addCircleArc(P[7], Q[3], P[0])]
    f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
    v = [e for e in occ.extrude([(2, f)], e_d[0] * 45, 0, e_d[1] * 45) if e[0] == 3]
    occ.synchronize()
    n = np.array([e_d[0], e_d[1]])
    low = []
    for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(v, oriented=False), combined=False, oriented=False):
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        q = [gmsh.model.getValue(1, t, [k]) for k in (lo[0], (lo[0] + hi[0]) / 2, hi[0])]
        if all(abs((np.array([m[0], m[2]]) - p0) @ n) < 1e-4 for m in q):
            low.append(t)
    return [e for e in occ.fillet([v[0][1]], sorted(set(low)), [B["slot_floor_r"]], removeVolume=True) if e[0] == 3]


def bead(s):
    """round at the foot of an ear, R3: one line of a ball or round-cornered cutter round the plate's edge"""
    e, r, w = B["ear_half"], B["foot_r"], B["half_w"]
    q = plate_side()
    g = S.fuse(bp(box(0, -45, 50, B["z"][1]), e - 3, e), bp(q, e - 1, w))
    occ.synchronize()
    line, pick = to_bow(LineString([(B["t"], B["z"][1]), *[c for c in arc((B["t"] - 3, B["z"][0] + 3), (B["t"], B["z"][0] + 3), (B["t"] - 3, B["z"][0]), 30)], (0, B["z"][0])])), []
    for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(g, oriented=False), combined=False, oriented=False):
        bb = gmsh.model.getBoundingBox(1, t)
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        m = gmsh.model.getValue(1, t, [(lo[0] + hi[0]) / 2])
        if bb[4] - bb[1] < 1e-3 and abs(m[1] - e) < 1e-3 and line.distance(Point(m[0], m[2])) < 0.02:
            pick.append(t)
    g = [n for n in occ.fillet([g[0][1]], sorted(set(pick)), [r], removeVolume=True) if n[0] == 3]
    return S.mirror(S.both(g, bp(unary_union([ear(), q]).buffer(0.0), e - 0.5, e + r + 0.1)), s)


def under(s):
    """R1.0 where the low edge of ear and plate stands on the seat block's side: the corner of the cutter that mills round the ear. The block is 6 wide, so the round ends inside the ear's inner face and never meets a bone"""
    h, r = B["block_half"], B["block_foot_r"]
    e = unary_union([ear(), box(-6, B["z"][0], 2.0, 0)])
    (x0, z0), (x1, z1) = B["block_low"]
    k = (z1 - z0) / (x1 - x0)
    g = S.fuse(bp(unary_union([Polygon([(-6, 0), (-6, z0 - 6 * k), (20, z0 + 20 * k), (20, 0)]), e]).buffer(0), 0, h), bp(e, h - 1, h + 3))
    occ.synchronize()
    low, pick = to_bow(e).exterior, []
    for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(g, oriented=False), combined=False, oriented=False):
        bb = gmsh.model.getBoundingBox(1, t)
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        m = gmsh.model.getValue(1, t, [(lo[0] + hi[0]) / 2])
        x, z = (np.array([m[0], m[2]]) - C0) @ FN, (np.array([m[0], m[2]]) - C0) @ FS
        if bb[4] - bb[1] < 1e-3 and abs(m[1] - h) < 1e-3 and x < 19.9 and z < -16 and z > z0 + x * k + 0.05 and low.distance(Point(m[0], m[2])) < 0.02:
            pick.append(t)
    assert pick
    g = [n for n in occ.fillet([g[0][1]], sorted(set(pick)), [r], removeVolume=True) if n[0] == 3]
    return S.mirror(S.both(g, bp(box(B["block_front_x"], -40, 14, -16), h - 0.5, h + r + 0.1)), s)


def bow():
    w, e, h = B["half_w"], B["ear_half"], B["block_half"]
    a = S.fuse(bp(plate_side(), -w, w), bp(ear(), -e, e))
    for s in (1, -1):
        a = S.fuse(a, bead(s))
    a = say("plate and ears", S.fuse(a, bp(block(), -h, h), under(1), under(-1)))
    a = S.cut(a, slot_tool(-B["seat"], -40, B["slot_end"]), slot_tool(-B["seat"] - B["relief"], B["relief_from"], B["slot_end"]))
    say("slot", a)
    c = B["corner"]
    for s in (1, -1):                                              # the plate's two lower corners broken
        y1, z0 = w, B["z"][0]
        p = [occ.addPoint(pB(-1, z)[0], s * y, pB(-1, z)[1]) for y, z in ((y1 - c, z0), (y1, z0 + c), (y1 + 5, z0 + c), (y1 + 5, z0 - 5), (y1 - c, z0 - 5))]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i], p[(i + 1) % 5]) for i in range(5)])])
        a = S.cut(a, [q for q in occ.extrude([(2, f)], FN[0] * 14, 0, FN[1] * 14) if q[0] == 3])
    for y in (0.0, B["m6_y"], -B["m6_y"]):
        a = S.cut(a, S.S2.along_face(pB(-2, 0), y, 30, B["m6_d"] / 2))
    a = S.cut(a, S.head_bore(np.array(pB(B["t"], 0)), 0.0, B["bore_d"] / 2, B["bore_floor_r"]))
    return S.cut(a, *[S.cyl(pB(*B[n]), B["pin_d"], -e - 1, e + 1) for n in ("A0", "B0")])


def write(n):
    OUT.mkdir(parents=True, exist_ok=True)
    S.begin(n)
    b = {"key": key, "bow": bow}[n]()
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in b]
    k = b[int(np.argmax(v))]
    assert sorted(v)[-1] > 0.999 * sum(v), v
    b = clean([k])
    print(n, "mm3", round(max(v), 1), "faces", len(gmsh.model.getEntities(2)), flush=True)
    gmsh.write(str(OUT / f"{n}.brep"))
    gmsh.write(str(OUT / f"{n}.step"))
    m = S.mesh_of(b, 1.0, 40, 0)
    gmsh.finalize()
    assert m.is_volume and abs(m.volume / max(v) - 1) < 0.005, (m.is_volume, m.volume)
    m.export(OUT / f"{n}.stl")


if __name__ == "__main__":
    for n in sys.argv[1:] or ("key", "bow"):
        write(n)
