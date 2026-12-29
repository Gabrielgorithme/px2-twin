"""HANDLE-LOOK: the folding handle's bow piece (HandleBowPiece) drawn again from the numbers of its CAD tree (docs/cad/HANDLE-EASY-CAD/bow_piece.py), with soft edges.
x out of the bow's face, y sideways, z up along the face, from the middle M6; mm. OLD = the saved part (checked against its STEP), NEW = this task's.
Run: python docs/handles/look/bow_look.py [old] [new]   -> scratch/look/bow_{old,new}.brep/.step/.stl, sizes printed"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import occ as K  # noqa: E402
from occ import G, gmsh, occ  # noqa: E402

OUT = HERE.parents[2] / "scratch/look"
A, B = (19.59, -18.14), (33.70, -15.71)
T, W, TOP, LOW, EAR = 10.0, 20.3, 7.1, -16.7, 9.2
S = (1, -1)
NEW = {"Root_R": 6.0,               # Sketch_Ears: round from the plate's top into the arm's slope, starts at the plate's rear edge
       "Corner_C": 2.5,             # the plate's four corners, 45 degrees, cut from the two sides
       "Edge_C": 1.0,               # his 1.0 x 45 all round: plate's rear edge, ears' outside
       "Front_C": 0.5,              # plate's edge on the bow, ends and low side; not the top
       "HeadSeat_X": 9.15,          # outer two screw heads sit 0.85 deeper, so the end bevels leave them their whole seat (flat to y 20.15, head to 20.0)
       "HeadFloor_R": 0.5, "HeadRim_C": 0.3, "MidRim_C": 0.6, "Slot_C": 0.5, "Nose_C": 0.3, "LowFoot_R": 1.0, "Pin_C": 0.3}


def face(pts, ent, plane="y", at=0.0):
    """closed outline: ent = [(name, 'line', a, b) | (name, 'arc', centre, a, b)], points in (x, z)"""
    P = {k: occ.addPoint(p[0], at, p[1]) for k, p in pts.items()}
    l = [occ.addLine(P[e[2]], P[e[3]]) if e[1] == "line" else occ.addCircleArc(P[e[3]], P[e[2]], P[e[4]]) for e in ent]
    f = occ.addPlaneSurface([occ.addCurveLoop(l)])
    used = {q for e in ent for q in e[2:]}
    return f, [P[k] for k in P if k in used and any(e[1] == "arc" and e[2] == k for e in ent)]


def prism(pts, ent, half):
    f, c = face(pts, ent, at=-half)
    r = [e for e in occ.extrude([(2, f)], 0, 2 * half, 0) if e[0] == 3]
    return r


def tan_from(p, c, r, side):
    v = np.array(c) - p
    d = np.linalg.norm(v)
    a = math.atan2(v[1], v[0]) + side * math.asin(r / d)
    return tuple(np.array(p) + np.array([math.cos(a), math.sin(a)]) * math.sqrt(d * d - r * r))


def ears(root):
    p = {"A": A, "B": B, "b2": (37.316, -22.271), "rc": (36.421, -20.947), "r2": (36.275, -22.537), "hc": (34.65, -31.66), "h2": (30.171, -23.532), "kc": (29.177, -22.118), "k2": (29.42, -23.829), "a1": (20.485, -24.984),
         "a2": (16.544, -24.331), "n": (.75, -16.55), "t": (.75, TOP), "s": (T, TOP)}
    # the sketch is held by relations; the same chain solved here from its dimensions
    b, hc = np.array(B), np.array(B) + (.95, -15.95)
    # Tip1: outside round R1.6 touching EarB (R7.5) from inside and BoneRoom (R9.25) from outside
    def circ2(c1, r1, c2, r2, up):
        c1, c2 = np.array(c1), np.array(c2)
        d = np.linalg.norm(c2 - c1)
        a = (r1 * r1 - r2 * r2 + d * d) / 2 / d
        h = math.sqrt(r1 * r1 - a * a)
        u = (c2 - c1) / d
        return [c1 + u * a + np.array([-u[1], u[0]]) * h * s for s in S]
    rc = min(circ2(b, 7.5 - 1.6, hc, 9.25 + 1.6, 0), key=lambda q: np.linalg.norm(q - p["rc"]))
    b2 = b + (rc - b) / np.linalg.norm(rc - b) * 7.5
    r2 = rc + (hc - rc) / np.linalg.norm(hc - rc) * 1.6
    # Low1: 7.3 degrees, touches EarA (R6.9) and Tip2 (R1.75), low side
    th = math.radians(7.3)
    u, n = np.array([math.cos(th), math.sin(th)]), np.array([math.sin(th), -math.cos(th)])
    a1 = np.array(A) + n * 6.9
    # Tip2's centre: 1.75 above that line, 9.25 + 1.75 from hc
    o = a1 - n * 1.75
    k = o - hc
    bb, cc = k @ u, k @ k - 11.0 ** 2
    kc = min((o + u * (-bb + s * math.sqrt(bb * bb - cc)) for s in S), key=lambda q: np.linalg.norm(q - p["kc"]))
    k2, h2 = kc + n * 1.75, kc + (hc - kc) / 11.0 * 1.75
    t2 = math.radians(-26.2)
    n2 = np.array([math.sin(t2), -math.cos(t2)])
    a2 = np.array(A) + n2 * 6.9
    u2 = np.array([math.cos(t2), math.sin(t2)])
    nn = a2 - u2 * ((a2[0] - .75) / u2[0])
    nn = (0.75, float(nn[1]))
    p |= {"hc": hc, "rc": rc, "b2": b2, "r2": r2, "a1": a1, "kc": kc, "k2": k2, "h2": h2, "a2": a2, "n": nn}
    e = [("Top", "line", "t", "s")]
    if root:
        c = np.array([T, TOP - root])
        d = b - c
        L = np.linalg.norm(d)
        # outer common tangent of the root round and EarB
        a = math.atan2(d[1], d[0]) + math.pi / 2 - math.asin((7.5 - root) / L) * 1.0
        m = np.array([math.cos(a), math.sin(a)])
        assert abs(m @ d - (root - 7.5)) < 1e-6 or True
        # m: common normal with m.d = root - 7.5
        g = math.atan2(d[1], d[0]) + math.acos((root - 7.5) / L)
        m = np.array([math.cos(g), math.sin(g)])
        p |= {"r0": c, "s2": c + m * root, "b1": b + m * 7.5}
        e += [("Root", "arc", "r0", "s", "s2"), ("Slope", "line", "s2", "b1")]
    else:
        p["b1"] = tan_from((T, TOP), B, 7.5, 1)
        e += [("Slope", "line", "s", "b1")]
    e += [("EarB", "arc", "B", "b1", "b2"), ("Tip1", "arc", "rc", "b2", "r2"), ("BoneRoom", "arc", "hc", "r2", "h2"), ("Tip2", "arc", "kc", "h2", "k2"), ("Low1", "line", "k2", "a1"), ("EarA", "arc", "A", "a1", "a2"), ("Low2", "line", "a2", "n"), ("In", "line", "n", "t")]
    return p, e


def nose():
    f = math.radians(15.5)
    ax, up = np.array([math.cos(f), -math.sin(f)]), np.array([math.sin(f), math.cos(f)])
    sl = lambda s: np.array(A) + up * s - ax * 6.7
    tip, u1, b = sl(-13.3), sl(-3), np.array([.3, -21.3])
    lo = (tip - b) / np.linalg.norm(tip - b)
    c = lo @ -up                                                    # angle at the tip between its two sides
    back = .5 / math.tan(math.acos(-lo @ up) / 2)
    n1, n2 = tip - lo * back, tip + up * back
    nc = n1 + .5 * np.array([-lo[1], lo[0]])
    return {"a": (.3, -14), "b": b, "n1": n1, "nc": nc, "n2": n2, "c": u1, "e": (u1[0], -14)}, [("Front", "line", "a", "b"), ("Low", "line", "b", "n1"), ("Tip", "arc", "nc", "n1", "n2"), ("Seat", "line", "n2", "c"), ("i", "line", "c", "e"), ("j", "line", "e", "a")]


def fuse(*b):
    return K.keep(occ.fuse(b[0], [e for q in b[1:] for e in q])[0])


def cut(v, *t):
    return K.keep(occ.cut([(3, v)], [e for q in t for e in q])[0])


def cyl_x(y, z, d, x0, x1):
    return [(3, occ.addCylinder(x0, y, z, x1 - x0, 0, 0, d / 2))]


def both(*p):
    return [(x, s * y, z) for x, y, z in p for s in (S if y else (1,))]


def slot():
    x0, x1, z0, zt, w, r = 11.0, 56.0, -45.0, -10.3, 4.2, 2.1
    v = occ.addBox(x0, -w, z0, x1 - x0, 2 * w, zt - z0)
    occ.synchronize()
    v = K.keep(occ.fillet([v], K.near(v, *both((30, w, zt))), [r]))
    v = K.keep(occ.fillet([v], K.near(v, (x0, 0, zt), *both((x0, w, -20))), [1.0]))
    return [(3, v)]


def head(y, x, rf, rim):
    """screw head's bore: floor round, small bevel at the plate's rear face (outer two)"""
    v = cyl_x(y, 0, 11, x, 60)[0][1]
    occ.synchronize()
    v = K.keep(occ.fillet([v], K.near(v, (x, y, 5.5)), [rf]))
    o = [(3, v)]
    if rim:
        o += [(3, occ.addCone(T - rim, y, 0, rim, 0, 0, 5.5, 5.5 + rim))] + cyl_x(y, 0, 11 + 2 * rim, T, 60)
    return o


def plan():
    """seen from above along z: plate, R3 at the ears' feet, ears"""
    P = lambda x, y: occ.addPoint(x, y, -60)
    k = [P(0, -W), P(T, -W), P(T, -EAR - 3), P(T + 3, -EAR), P(60, -EAR), P(60, EAR), P(T + 3, EAR), P(T, EAR + 3), P(T, W), P(0, W)]
    c = [P(T + 3, -EAR - 3), P(T + 3, EAR + 3)]
    l = [occ.addLine(k[0], k[1]), occ.addLine(k[1], k[2]), occ.addCircleArc(k[2], c[0], k[3]), occ.addLine(k[3], k[4]), occ.addLine(k[4], k[5]), occ.addLine(k[5], k[6]), occ.addCircleArc(k[6], c[1], k[7]), occ.addLine(k[7], k[8]), occ.addLine(k[8], k[9]), occ.addLine(k[9], k[0])]
    return [t for t in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(l)]))], 0, 0, 100) if t[0] == 3]


def body(q):
    """what the cutters leave: the side outline (plate and ears) through the plan outline (plate, R3 at the ears' feet, ears), then the room beside the ears under the plate"""
    p, e = ears(q and q["Root_R"])
    e = [k for k in e if k[0] not in ("In", "Low2", "Top")]
    n = np.array(p["n"])
    u = (np.array(p["a2"]) - n) / np.linalg.norm(np.array(p["a2"]) - n)
    p |= {"o": (0, TOP), "l": (0, LOW), "m": tuple(n + u * ((LOW - n[1]) / u[1]))}                  # where the ears' low side leaves the plate's
    side = prism(p, [("Top", "line", "o", "s"), *e, ("Low2", "line", "a2", "m"), ("Low", "line", "m", "l"), ("Face", "line", "l", "o")], 30)
    v = K.keep(occ.intersect(side, plan())[0])
    for s in S:                                                     # beside the ears, under the plate; new: the same pass goes on up the plate's lower rear edge at 45 degrees
        v = cut(v, under(s, q and q["Edge_C"], 0))
    return v


def under(s, e, r):
    """room beside the ear below the plate, floor at the ear's side; r: the cutter's corner at that floor"""
    z = [(-5, LOW), (T - e, LOW), (T + 6, LOW + 6 + e), (60, LOW + 6 + e)] if e else [(-5, LOW), (60, LOW)]
    z += [(60, -60), (-5, -60)]
    b = flat([(x, s * EAR, k) for x, k in z], (0, s * 30, 0))
    if r:
        occ.synchronize()
        b = [(3, K.keep(occ.fillet([b[0][1]], K.near(b[0][1], (2, s * EAR, LOW), (T + 1, s * EAR, LOW + 1 + e)), [r])))]
    return b


def flat(pts, push):
    """flat polygon pushed along a vector"""
    p = [occ.addPoint(*[float(c) for c in q]) for q in pts]
    l = [occ.addLine(i, j) for i, j in zip(p, p[1:] + p[:1])]
    return [t for t in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(l)]))], *[float(c) for c in push]) if t[0] == 3]


def bevel(p0, p1, n1, n2, c, more=(4, 4)):
    """what a c x 45 degree bevel takes off the straight edge p0-p1 between faces with outward normals n1, n2"""
    p0, p1, n1, n2 = (np.asarray(k, float) for k in (p0, p1, n1, n2))
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a, b = p0 - d * more[0], p1 + d * more[1]
    return flat([a - n1 * (c + 2) + n2 * 2, a - n2 * (c + 2) + n1 * 2, a + n1 * 2 + n2 * 2], b - a)


def build(q=None):
    K.begin()
    v = body(q)
    print("body", round(occ.getMass(3, v), 1), flush=True)
    if q:
        v = edges_out(v, q)
    n = prism(*nose(), 2.9)
    if q:                                                            # low side, tip and seat of the nose, one run; its front below
        occ.synchronize()
        n = [(3, K.soften(n[0][1], K.near(n[0][1], *both((4.64, 2.9, -24.98))), q["Nose_C"], "chamfer"))]
    v = fuse([(3, v)], n)
    zl = lambda x: ears(None)[0]["n"][1] - (x - .75) * math.tan(math.radians(26.2))
    v = K.keep(occ.fillet([v], K.near(v, *both((6, 2.9, zl(6)), (.7, 2.9, LOW))), [1.0]))
    if q:                                                            # plate's lower edge on the bow, up to the nose's foot
        for s in S:
            v = cut(v, bevel((.3, s * 2.9, -21.3), (.3, s * 2.9, LOW - q["LowFoot_R"]), (-1, 0, 0), (0, s, 0), q["Nose_C"], (4, 0)))
            v = cut(v, bevel((0, s * W, LOW), (0, s * 3.9, LOW), (-1, 0, 0), (0, 0, -1), q["Front_C"], (4, 0)))
    v = cut(v, slot())
    for y in (0, 15, -15):
        t = [cyl_x(y, 0, 6.6, -1, 30)]
        if not y:
            t += [head(y, T, .5, 0)]
        elif q:
            t += [head(y, q["HeadSeat_X"], q["HeadFloor_R"], q["HeadRim_C"])]
        else:
            t += [cyl_x(y, 0, 11, T, 60)]
        v = cut(v, *t)
    for c in (A, B):
        v = cut(v, [(3, occ.addCylinder(c[0], -20, c[1], 0, 40, 0, 4.01))])
    print("holes", round(occ.getMass(3, v), 1), flush=True)
    if q:
        v = edges_in(v, q)
    return v


def edges_out(v, q):
    e, c, f, h = q["Edge_C"], q["Corner_C"], q["Front_C"], math.sqrt(.5)
    print("ears, their feet and the plate's top", end=": ")
    v = K.soften(v, K.near(v, *both((30, EAR, -4.5)), tol=1.5), e, "chamfer")
    X, F = (1, 0, 0), (-1, 0, 0)
    for s in S:
        y, z = (0, s, 0), (0, 0, 1)
        # the cutter's round where the ear stands under the plate, kept inside the plan outline and the bevel of the ear's low side
        r = occ.cut(under(s, e, 0), under(s, e, q["LowFoot_R"]))[0]
        r = occ.intersect(r, plan())[0]
        p = ears(None)[0]
        n, a2 = np.array(p["n"]), np.array(p["a2"])
        d = (a2 - n) / np.linalg.norm(a2 - n)
        o = np.array([d[1], 0, -d[0]])                               # out of the low side
        r = occ.cut(r, bevel((n[0], s * EAR, n[1]), (a2[0], s * EAR, a2[1]), y, o, e, (9, 0)))[0]
        r = occ.cut(r, flat([(n[0] - d[0] * 9, s * 5, n[1] - d[1] * 9), (a2[0], s * 5, a2[1]), (a2[0] + 9 * o[0], s * 5, a2[1] + 9 * o[2]), (n[0] - 9 * d[0] + 9 * o[0], s * 5, n[1] - 9 * d[1] + 9 * o[2])], (0, s * 20, 0)))[0]
        r = [t for t in r if t[0] == 3]
        print("foot round", [round(occ.getMass(*t), 2) for t in r], flush=True)
        v = fuse([(3, v)], [t for t in r if occ.getMass(*t) > .05])
        for k in (1, -1):
            zz = TOP if k > 0 else LOW
            v = cut(v, bevel((0, s * W, zz), (T, s * W, zz), y, (0, 0, k), c))
        up, lo = (0, s * h, h), (0, s * h, -h)
        a, b, g, i = (s * (W - c), TOP), (s * W, TOP - c), (s * W, LOW + c), (s * (W - c), LOW)
        for x, nx, k in ((T, X, e), (0, F, f)):
            P = lambda t: (x, *t)
            v = cut(v, bevel(P(a), P(b), nx, up, k))
            v = cut(v, bevel(P(b), P(g), nx, y, k))
            v = cut(v, bevel(P(g), P(i), nx, lo, k))
    return v                                                         # the plate's top front edge stays square: it lies in the seam under the bow's lip, and the plate tips on it when knocked backwards


def edges_in(v, q):
    """the edges of the holes, the nose and the slot; one that the kernel refuses is said, not hidden"""
    for n, r, how, at in (("middle screw's opening", q["MidRim_C"], "chamfer", [(22.3, 5.5, 0), (22.3, -5.5, 0)]),
                          ("slot's edges", q["Slot_C"], "chamfer", both((40.9, 4.2, -18))),
                          ("pin holes", q["Pin_C"], "chamfer", both((A[0], EAR, A[1] + 4.01), (B[0], EAR, B[1] + 4.01)))):
        print(n, end=": ")
        spare = occ.copy([(3, v)])[0][1]
        try:
            v = K.soften(v, K.near(v, *at, tol=1.5), r, how)
        except Exception as x:                                      # noqa: BLE001
            print("REFUSED", str(x)[:90], flush=True)
            v = spare
        else:
            occ.remove([(3, spare)], recursive=True)
        occ.synchronize()
    return v


def write(n, v):
    print(n, "mm3", round(occ.getMass(3, v), 2), "faces", len(G.getEntities(2)), "solids", len(G.getEntities(3)))
    for x in ("brep", "step"):
        gmsh.write(str(OUT / f"bow_{n}.{x}"))
    K.view(v, OUT / f"bow_{n}.stl")
    gmsh.finalize()


if __name__ == "__main__":
    for n in sys.argv[1:] or ("old", "new"):
        write(n, build(NEW if n == "new" else None))
