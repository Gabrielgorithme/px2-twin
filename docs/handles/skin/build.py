"""The master surface cut into the parts -> OUT/Handle*.step (frame B, handle down). build.py MASTER.json OUT [part ...]
Master: one polynomial patch (Bezier, degree 6 along the handle x 4 across), height over a plane tilted 57 degrees. Its meeting with the flat side is the crease; a soft turn of half width SOFT, curvature-continuous to both, runs all the way along it.
Right parts are mirrors about y -0.05. Starts from the exports in scratch/rear/step (today) and scratch/skin/a (HANDLE-REAR-CAD, bow piece). Needs build123d (PYTHONPATH=scratch/ocp). Simulated geometry."""
import json
import sys
from pathlib import Path
sys.path.insert(0, "docs/handles/rear")
ARG = sys.argv[1:]
sys.argv = ["x"]
import build123d as b
import numpy as np
from nanocct.BRepPrimAPI import BRepPrimAPI_MakePrism
import nanocct.TopoDS as TopoDS
from nanocct.gp import gp_Vec
from scipy.interpolate import CubicSpline, make_interp_spline
from scipy.special import comb
import shapes as S

A = np.radians(57)
W, Q = np.array([0, np.cos(A), -np.sin(A)]), np.array([0, np.sin(A), np.cos(A)])
XA, XB = -325.5, -263.5                                              # the cut skin, longer than the parts
LOW = CubicSpline([-326, -318, -311, -305, -300, -296, -290, -280, -270, -262], [10.0, 9.6, 8.9, 7.9, 6.9, 6.3, 9.6, 13.2, 14.6, 15.2])      # lower end of the cut skin, along Q


class Master:
    def __init__(s, f):
        d = json.load(open(f, encoding="utf-8"))
        s.c, s.x, s.q, s.soft = np.array(d["height mm"]), d["x from, to"], d["q from, to"], d["soft half width mm"]
        s.p, s.r = s.c.shape[0] - 1, s.c.shape[1] - 1

    def row(s, x):
        """Bezier heights across, at x"""
        t = (x - s.x[0]) / (s.x[1] - s.x[0])
        return np.array([comb(s.p, i) * t ** i * (1 - t) ** (s.p - i) for i in range(s.p + 1)]) @ s.c

    def sec(s, x, q, n=0):
        from numpy.polynomial import Polynomial
        k, L = s.row(x), s.q[1] - s.q[0]
        t = Polynomial([-s.q[0] / L, 1 / L])
        f = sum(comb(s.r, i) * k[i] * t ** i * (1 - t) ** (s.r - i) for i in range(s.r + 1))
        return [f.deriv(j)(q) if j else f(q) for j in range(n + 1)]

    def at(s, x, q):
        return np.array([x, 0, 0]) + q * Q + s.sec(x, q)[0] * W

    def crease(s, x, y):
        q = y * Q[1] + np.interp(x, [-324, -300, -284, -264], [8.4, 6.3, 2.9, -4.7]) * Q[2]
        for _ in range(60):
            h, d = s.sec(x, q, 1)
            q -= np.clip((q * Q[1] + h * W[1] - y) / max(Q[1] + d * W[1], .05), -1, 1)
        return q

    def soft_turn(s, x, y, w):
        """six points of the turn between the flat side (first) and the master (last), all in the plane at x"""
        qc = s.crease(x, y)
        pc = s.at(x, qc)
        q = qc - w / np.hypot(1, s.sec(x, qc, 1)[1])
        for _ in range(20):                                          # w measured straight
            q += (np.linalg.norm(s.at(x, q) - pc) - w) / np.hypot(1, s.sec(x, q, 1)[1])
        h, d, dd = s.sec(x, q, 2)
        p5, T = s.at(x, q), Q + d * W
        n = np.hypot(1, d)
        T = T / n
        k = dd * (W - (W @ T) * T) / n ** 2
        p0, a = pc + [0, 0, w], .40 * w
        up = np.array([0, 0, -1.0])
        p4 = p5 + a * T
        return [p0, p0 + a * up, p0 + 2 * a * up, 2 * p4 - p5 + 1.25 * a * a * k, p4, p5], q

    def below(s, x, q5):
        """the master from its low end up to the turn, as its own Bezier points"""
        ql, L = float(LOW(x)), s.q[1] - s.q[0]
        u, v = (ql - s.q[0]) / L, (q5 - s.q[0]) / L
        c, o = s.row(x), []
        for i in range(s.r + 1):
            k = c.copy()
            for j in range(s.r):
                t = v if j < i else u
                k = (1 - t) * k[:-1] + t * k[1:]
            o.append(np.array([x, 0, 0]) + (ql + (q5 - ql) * i / s.r) * Q + k[0] * W)
        return o[::-1]


def face(rows):
    """rows[i][j]: station i along x, Bezier point j across -> one B-spline face, degree 5 along"""
    R = np.array(rows)
    x = R[:, 0, 0]
    sp = make_interp_spline(x, R.reshape(len(x), -1), k=5)
    c = sp.c.reshape(len(sp.c), R.shape[1], 3)
    from nanocct.Geom import Geom_BSplineSurface
    from nanocct.NCollection import NCollection_Array1__double as Reals, NCollection_Array1__int as Ints, NCollection_Array2__gp_Pnt as Pnts
    from nanocct.gp import gp_Pnt
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    n, m = c.shape[:2]
    P = Pnts(1, n, 1, m)
    for i in range(n):
        for j in range(m):
            P.SetValue(i + 1, j + 1, gp_Pnt(*map(float, c[i, j])))
    ku, mu = np.unique(sp.t, return_counts=True)

    def arr(v, T):
        a = T(1, len(v))
        for i, q in enumerate(v):
            a.SetValue(i + 1, q)
        return a
    g = Geom_BSplineSurface(P, arr([float(q) for q in ku], Reals), arr([0.0, 1.0], Reals), arr([int(q) for q in mu], Ints), arr([m, m], Ints), 5, m - 1)
    return b.Face(BRepBuilderAPI_MakeFace(g, 1e-6).Face())


def tool(M, y, n=45):
    """everything outside the new skin, for a flat side at half-width plane y"""
    X = np.linspace(XA, XB, n)
    t = [M.soft_turn(x, y, M.soft) for x in X]
    turn = face([k for k, _ in t])
    low = face([M.below(x, q) for x, (_, q) in zip(X, t)])
    out = face([[k[0] + [0, 12.0, 0], k[0]] for k, _ in t])
    v = gp_Vec(*map(float, W * 45))
    return [b.Solid(TopoDS.Solid(BRepPrimAPI_MakePrism(f.wrapped, v).Shape())) for f in (out, turn, low)]


def cut(p, T):
    return one(p.cut(*T))


def mir(s, side):
    return s if side > 0 else s.mirror(b.Plane((0, S.Y0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))


def one(x, keep=.5):
    q = sorted(x.solids(), key=lambda v: -v.volume)
    if len(q) > 1:
        print("   pieces", [(round(v.volume, 3), [round(c, 1) for c in (*v.bounding_box().min, *v.bounding_box().max)]) for v in q[1:5]])
    return q[0]


SIDE_Y = 23.5                                                        # the one flat side: 23.55 from the handle's middle, as his metal sides and right wood stand today (left wood and bow piece stood 0.1 inside)
LOW_, SIDE = -7.5, 20.6                                              # bow piece: what is drawn anew, below up the face and outside sideways
ROUND = [(7.1, 19.35), (6, 20.7), (5, 21.4), (4, 22.0), (3, 22.55), (2, 23.02), (1, 23.34), (0, 23.45)]       # its top corner as approved (up the face, half-width)


def plane_face(p, y, tol=.06):
    return max((f for f in p.faces() if f.geom_type == b.GeomType.PLANE and abs(f.normal_at().Y) > .99 and abs(f.center().Y - y) < tol), key=lambda f: f.area)


def back(z):
    """the bow's face at height z"""
    return S.C0[0] + S.U[0] / S.U[1] * (z - S.C0[1])


def up(v):
    return (v.X - S.C0[0]) * S.U[0] + (v.Z - S.C0[1]) * S.U[1]


def out_(v):
    return (v.X - S.C0[0]) * S.N[0] + (v.Z - S.C0[1]) * S.N[1]


def on_skin(M, u, y):
    """height up the face where the master stands at u out of the face, half-width plane y"""
    a = -12.0
    for _ in range(40):
        p = np.array(S.P(u, a, y - S.Y0))
        h, d = M.sec(p[0], p @ Q, 1)
        g = (p @ W) - h
        t = np.array([S.U[0], 0, S.U[1]])
        a -= g / ((t @ W) - d * (t @ Q))
    return a


def bow_corner(M, T):
    """left end of the bow piece: low strip, outer side and round top corner in one piece, its rear rim bevelled 1.0 x 45"""
    f = np.array(ROUND)
    y = f[:, 1] + .1 * ((f[:, 1] - 19.35) / 4.1) ** 2 + S.Y0
    at = lambda q, h: V3(S.P(0, h, q - S.Y0))
    top = [at(q, h) for q, h in zip(y, f[:, 0])]
    k = [(SIDE_Y, -18.0), (9.15, -18.0), (9.15, LOW_), (19.35, LOW_)]
    k = [at(*q) for q in k]
    w = b.Wire([b.Edge.make_spline(top, tangents=[V3((0, 1, 0)), V3((-S.U[0], 0, -S.U[1]))]), b.Edge.make_line(top[-1], k[0])] + [b.Edge.make_line(i, j) for i, j in zip(k, k[1:] + [top[0]])])
    e = b.Solid.extrude(b.Face(w), V3((S.N[0] * 10, 0, S.N[1] * 10)))
    print("   block", e.is_valid, round(e.volume, 1))
    e = one(e - b.Solid.extrude(b.Face(b.Wire.make_polygon([at(9, LOW_), at(SIDE, LOW_), at(SIDE, 9), at(9, 9)], close=True)).moved(b.Location((-S.N[0], 0, -S.N[1]))), V3((S.N[0] * 12, 0, S.N[1] * 12))))
    e = cut(e, T)
    inner = lambda v: abs(v.Y - SIDE) < .01 or abs(v.Y - 9.15) < .01 or abs(up(v) - LOW_) < .01
    rim = [q for q in e.edges() if all(abs(out_(v) - 10) < .01 for v in (q @ 0, q @ .3, q @ .5, q @ 1)) and not (inner(q @ .3) and inner(q @ .6))]
    print("   rim", [(round(q.length, 2), [round(float(c), 1) for v in (q @ 0, q @ 1) for c in (v.Y, up(v))]) for q in rim])
    return one(e.chamfer(1.0, None, rim))


def V3(p):
    return b.Vector(*map(float, p))


def foot(M, R=2.0):
    """R2 between the underside and the ear's side, half-width 9.15 to 11.15"""
    w = []
    for u in (0.0, 1.5, 3, 4.5, 6, 7.5, 9.0, 10.0):
        c = max(0, u - 9.0)                                          # the rim's bevel
        g = [on_skin(M, u, q) + c for q in (9.15, 9.15 + R)]
        t = np.radians(np.linspace(0, 90, 9))
        arc = [(9.15 + R - R * np.cos(k), (g[0] + (g[1] - g[0]) * (1 - np.cos(k))) - R + R * np.sin(k)) for k in t]
        at = lambda q, h: V3(S.P(u, h, q - S.Y0))
        p = [at(*q) for q in arc]
        w.append(b.Wire([b.Edge.make_spline(p), b.Edge.make_line(p[-1], at(11.15, -10.5)), b.Edge.make_line(at(11.15, -10.5), at(8.9, -10.5)), b.Edge.make_line(at(8.9, -10.5), at(8.9, arc[0][1])), b.Edge.make_line(at(8.9, arc[0][1]), p[0])]))
    return b.Solid.make_loft(w, False)


def corner_round(x0, x1, R=2.7):
    """the metal corner hidden under the upper wood (half width 20.0, height 5.7), what an R2.7 round takes from it, x0 from the bow's face to x1: cut from the metal, added to the wood"""
    bar = S.prism_xz([(back(5.7) + x0, 5.7), (back(5.7 + R) + x0, 5.7 + R), (x1, 5.7 + R), (x1, 5.7)], 20 - R, 20.0)
    return bar - b.Solid.make_cylinder(R, 60, b.Plane((-330, 20 - R, 5.7 + R), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


def meet(M, q, z):
    """x near -268 where the master and today's metal stand equally far out at height z"""
    def d(x):
        h = q.find_intersection_points(b.Axis((x, 40, z), (0, -1, 0)))
        k = np.linspace(8, 25, 1701)
        p = np.array([M.at(x, v) for v in k])
        return min(np.interp(z, p[::-1, 2], p[::-1, 1]) if p[0, 2] > p[-1, 2] else np.interp(z, p[:, 2], p[:, 1]), SIDE_Y) - max(v[0].Y for v in h)
    lo, hi = -270.5, -267.3
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if d(m) < 0 else (lo, m)
    print("   meets his roll at z", round(float(z), 2), "x", round(lo, 2))
    return lo


def parts(M, want, src):
    T = tool(M, SIDE_Y)
    print("tool", [(q.is_valid, round(q.volume)) for q in T])
    o = {}
    for n in want:
        s = 1 if n.endswith("Left") else -1
        p = b.import_step(src[n]).solids()[0].moved(S.loc(n + "-1"))
        v0, q = p.volume, mir(p, s)
        if n.startswith("HandleCheek"):
            inner, side = plane_face(q, 17.15), plane_face(q, 23.45)
            d = SIDE_Y - side.center().Y
            if d > .01:
                q = one(q + b.Solid.extrude(side, b.Vector(0, d, 0)))
            fill = b.Solid.extrude(inner, b.Vector(0, SIDE_Y - inner.center().Y, 0)) + S.prism_xz([(back(-3) + .12, -3), (back(5.7) + .12, 5.7), (-292, 5.7), (-292, -3)], inner.center().Y, SIDE_Y)      # .12: his rear edge stands that far off the bow piece
            q = cut(one(q + fill), T)
            v1, k = q.volume, corner_round(.13, -299.0)              # 1 mm shorter than the metal's, which ends in the cutter's own shape
            q = one(q + k)
            print("   cove", round(k.volume, 2), round(q.volume - v1, 2))
            q = mir(q, s)
        elif n in ("HandleLeft", "HandleRight"):
            v1, k = q.volume, corner_round(-1, -298.0)
            q = one(q - k)
            print("   corner", round(q.volume - v1, 2))
            ck = mir(b.import_step(src["HandleCheek" + n[6:]]).solids()[0].moved(S.loc("HandleCheek" + n[6:] + "-1")), s)
            bed = b.Solid.extrude(plane_face(ck, 17.15), b.Vector(0, 8, 0))
            strip = S.prism_xz([(back(-3), -3), (back(5.6), 5.6), (-292, 5.6), (-292, -3)], 10.5, plane_face(ck, 17.15).center().Y)
            hole = b.Solid.make_cylinder(3.752 if s < 0 else 1.652, 20, b.Plane((-272.63, 8, 4.4), x_dir=(1, 0, 0), z_dir=(0, 1, 0)))
            z = np.linspace(-3, -1.5, 7)                              # in front the new skin ends where it meets his Cut_Roll, without a ledge
            nose = S.prism_xz([(-283.5, -3), (-283.5, 2.2), (-268.7, 2.2)] + [(meet(M, q, k), k) for k in z[::-1]], 18.0, SIDE_Y) - bed - hole
            q = one(q.cut(strip, nose))                              # flat cuts first: today's skin is so close to the new one that a direct cut fails
            for k in (strip, nose):
                c = max(k.cut(*T).solids(), key=lambda v: v.bounding_box().max.Z)          # not the leftover under the tool's low end
                v1 = q.volume
                q = one(q + c)
                print("   joined", round(c.volume, 2), round(q.volume - v1, 2))
            q = mir(q, s)
        elif n == "HandleBowPiece":
            q, corner, ft = p, bow_corner(M, T), foot(M)
            print("   corner", corner.is_valid, round(corner.volume, 1), "foot", ft.is_valid, round(ft.volume, 1))
            slab = lambda lo, hi, y0, y1, u0=-1, u1=10.005: S.prism_xz([tuple(S.P(u, z)[i] for i in (0, 2)) for u, z in ((u0, lo), (u0, hi), (u1, hi), (u1, lo))], y0, y1)
            away = [slab(-20, LOW_, 9.15, 30), slab(-20, 20, SIDE, 30)]
            for s in (1, -1):
                v1 = q.volume
                q = one(q.cut(*[mir(k, s) for k in away]))
                q = one(q.fuse(mir(corner, s), tol=.01))                   # closes the 0.005 left behind the cut
                v2 = q.volume
                q = one(q.fuse(mir(ft, s), tol=.01))
                print("   end", round(v1, 1), round(v2, 1), "foot R2 adds", round(q.volume - v2, 2), q.is_valid)
        o[n] = q
        print(n, "valid", q.is_valid, "mm3", round(v0, 1), "->", round(q.volume, 1), "faces", len(q.faces()), flush=True)
    return o


if __name__ == "__main__":
    M, out = Master(ARG[0]), Path(ARG[1])
    out.mkdir(parents=True, exist_ok=True)
    src = {n: f"scratch/rear/step/{n}.step" for n in ("HandleCheekLeft", "HandleCheekRight", "HandleLeft", "HandleRight")}
    src["HandleBowPiece"] = "scratch/skin/a/HandleBowPiece_a.step"
    want = ARG[2:] or list(src)
    for n, q in parts(M, want, src).items():
        b.export_step(q, str(out / f"{n}.step"))
