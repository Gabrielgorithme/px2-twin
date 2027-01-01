"""TENS-TOPO: a Fusion shape for 3-axis milling as a clean smooth solid that keeps its ribs, hollows and sweeps.

    python -m docs.tens_topo.smooth <name> [key=value ...]     -> scratch/tens_topo/smooth/<name>.step (frame B); a whole bar also as Tensioner_<name>.step in his part's frame, with keep=1 in result/
Such a shape is seen whole from above and below. So it is two height surfaces inside one outline: each a cubic spline fitted to the mesh's heights with a penalty on change of curvature, which takes out dents and facets; flat places become true planes. Outline: the mesh's from above, faired. Frame B, mm."""
from __future__ import annotations

import sys

import gmsh
import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import tip as T

OUT = B.G.REPO / "scratch/tens_topo/smooth"
# pitch: knots; grid: samples; lam: fairness; band: mm left out along the outline, where the mesh rolls over its edge; fair: outline's allowed mean distance; edge: break of the edges; flats: heights that stay planes
SET = dict(steep=2.5, rim=2.0, pitch=1.5, grid=0.3, lam=0.05, band=0.4, fair=0.08, edge=0.7, flats=(9.0, 17.9, 19.0, 23.0), snap=0.06, bore=8.4, seat=0.0, root=0.0, back=0.0, whole=0, hand=1)
STL = B.HERE / "whole/fusion"                                     # the whole-bar study's outcomes: any <name>.stl there is a shape; whole/local holds our own optimiser's
SHAPES = {p.stem: dict(stl=p.relative_to(B.HERE).as_posix(), whole=1, clear=p.parent.name == "local", **(dict(seat=11.0, lam=2.0, lam_top=0.1, edge=1.25) if p.parent.name == "local" else {})) for p in (*sorted(STL.glob("*.stl")), *sorted((B.HERE / "whole/local").glob("*.stl")))} | {"tip": dict(stl="tip/fusion/tip_02_3axis_7075_it18.stl"), "first": dict(stl="fusion/outcome_02_3axis_7075_it19.stl", whole=1, bore=9.6)}


def knots(a, b, g, axis):
    """Evenly `pitch` apart; `fine`: (pitch, ranges along x, ranges along y) where they lie closer."""
    if not g.get("fine"):
        return np.linspace(a, b, int(round((b - a) / g["pitch"])) + 1)
    h, zones = g["fine"][0], g["fine"][1 + axis]
    k = [a]
    while k[-1] < b:
        d = min([max(p - k[-1], k[-1] - q, 0) for p, q in zones])
        k.append(k[-1] + min(g["pitch"], h + 0.25 * d))
    k = np.array(k)
    return a + (k - a) * (b - a) / (k[-1] - a)


def basis(x, k):
    from scipy.interpolate import BSpline
    a, b = k[0], k[-1]
    t = np.r_[[a] * 3, k, [b] * 3]
    return BSpline.design_matrix(np.clip(x, a, b - 1e-9), t, 3).tocsr(), t


def heights(m, g):
    """Top and underside of the mesh over a grid: highest and lowest crossing of an upright ray."""
    x, y = (np.arange(m.bounds[0, i] - 3, m.bounds[1, i] + 3, g["grid"]) + 0.0137 for i in (0, 1))
    X, Y = np.meshgrid(x, y, indexing="ij")
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, m.bounds[0, 2] - 5)]
    p, r, _ = m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)))
    lo, hi, n = np.full(len(o), np.inf), np.full(len(o), -np.inf), np.bincount(r, minlength=len(o))
    np.minimum.at(lo, r, p[:, 2])
    np.maximum.at(hi, r, p[:, 2])
    return o[:, :2], lo, hi, n, X.shape


def fair_ring(q, g):
    """A closed line as one cubic periodic spline: evenly sampled, smoothed."""
    from scipy.interpolate import splev, splprep
    q = np.array(q.segmentize(0.2).coords)[:-1]
    q = np.roll(q, -int(np.argmax(q[:, 0] + 0.1 * q[:, 1])), 0)      # the seam lies at the front, away from the mount and the plane it is cut at
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([q, q[:1]]), axis=0).T))]
    e = np.linspace(0, d[-1], int(d[-1] / 0.2), endpoint=False)
    r = np.vstack([q, q[:1]])
    q = np.c_[np.interp(e, d, r[:, 0]), np.interp(e, d, r[:, 1])]
    c, _ = splprep(np.vstack([q, q[:1]]).T, s=len(q) * g["fair"] ** 2, per=True)
    return c, np.array(splev(np.linspace(0, 1, 4 * len(q)), c)).T


def outline(m, g):
    """All triangles seen from above, joined. trimesh's own projection() left a slot and folded back on itself here."""
    from shapely import buffer, polygons, union_all
    t = m.triangles[np.abs(m.face_normals[:, 2]) > 1e-3][:, :, :2]
    return buffer(union_all(buffer(polygons(t), 0.005, quad_segs=1)), -0.005)


def surface(xy, z, g, box, w):
    """Penalised fit: third differences of the control net are kept small."""
    import scipy.sparse as sp
    from scipy.sparse.linalg import spsolve
    (a, b), (c, d) = box
    Bx, tx = basis(xy[:, 0], knots(a, b, g, 0))
    By, ty = basis(xy[:, 1], knots(c, d, g, 1))
    A = row_kron(Bx, By)
    kx, ky = len(tx) - 4, len(ty) - 4

    def D(t, k):
        """D'D of the k-th differences; over uneven knots as slopes times pitch^k, each row with its share of the length."""
        n = len(t) - 4
        if not g.get("fine"):
            return (lambda q: q.T @ q)(sp.csr_matrix(np.diff(np.eye(n), k, axis=0)))
        x, M = np.array([t[i + 1:i + 4].mean() for i in range(n)]), np.eye(n)
        for j in range(1, k + 1):
            M = np.diff(M, axis=0) * (j * g["pitch"] / (x[j:] - x[:-j]))[:, None]
        w = (x[k:] - x[:-k]) / k / g["pitch"]
        return sp.csr_matrix(M.T @ (w[:, None] * M))
    I = lambda t: sp.eye(len(t) - 4) if not g.get("fine") else sp.diags(np.maximum(np.gradient([t[i + 1:i + 4].mean() for i in range(len(t) - 4)]) / g["pitch"], 1e-3))  # noqa: E731,E741
    P = sp.kron(D(tx, 3), I(ty)) + sp.kron(I(tx), D(ty, 3)) + sp.kron(D(tx, 2), D(ty, 1)) + sp.kron(D(tx, 1), D(ty, 2))
    Q = A.multiply(w[:, None]).tocsr()
    k = 1 / (g["grid"] / g["pitch"]) ** 2
    K = A.T @ Q + g["lam"] * k * P + 1e-7 * sp.eye(kx * ky)
    C = spsolve(K.tocsc(), Q.T @ (z - z.mean())).reshape(kx, ky) + z.mean()
    res = A @ C.ravel() - z
    G = np.stack(np.meshgrid([tx[i + 1:i + 4].mean() for i in range(kx)], [ty[i + 1:i + 4].mean() for i in range(ky)], indexing="ij"), -1)
    from scipy.spatial import cKDTree
    t = cKDTree(xy)
    for c in ((B.S[0], B.S[1]), (B.S[0], 2 * B.YM - B.S[1])) if g["seat"] and z.mean() > 15 else ():
        k = (np.hypot(G[..., 0] - c[0], G[..., 1] - c[1]) < g["seat"]) & (np.abs(C - 19) < 0.5)
        C[k] = 19.0
    for f in g["flats"]:                                         # a control point whose whole neighbourhood in the mesh is flat at f lies on f: true plane there, run into smoothly
        flat = np.abs(z - f) < g["snap"]
        for i, j in np.argwhere(np.abs(C - f) < 0.4):
            k = t.query_ball_point(G[i, j], 1.0 * g["pitch"])
            if len(k) > 5 and flat[k].mean() > 0.97:
                C[i, j] = f
    return dict(C=C, tx=tx, ty=ty, G=G, rms=float(np.sqrt((res**2).mean())), worst=float(np.abs(res).max()), res=A @ C.ravel() - z)


def upright(xy, z):
    """Weight of a sample: the square of the upright part of the surface's normal, so that distances count square to the surface."""
    from scipy.spatial import cKDTree
    k = cKDTree(xy).query(xy, 9)[1]
    d = xy[k] - xy[k].mean(1, keepdims=True)
    e = z[k] - z[k].mean(1, keepdims=True)
    a, b, c = (d[..., 0] ** 2).sum(1), (d[..., 0] * d[..., 1]).sum(1), (d[..., 1] ** 2).sum(1)
    u, v = (d[..., 0] * e).sum(1), (d[..., 1] * e).sum(1)
    t = a * c - b * b
    gx, gy = (c * u - b * v) / t, (a * v - b * u) / t
    return 1 / (1 + gx**2 + gy**2)


def eased(z, shape, g, sign):
    """Metal added until no flank is steeper than `steep` (sign 1: the underside, -1: the top), 4 mm far; what is left of a flank at the outline becomes upright wall."""
    a = (sign * z).reshape(shape)
    o, n = a.copy(), int(4.0 / g["grid"])
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if 0 < (d := np.hypot(i, j)) <= n:
                q = np.full(shape, np.inf)
                q[max(i, 0):shape[0] + min(i, 0), max(j, 0):shape[1] + min(j, 0)] = a[max(-i, 0):shape[0] + min(-i, 0), max(-j, 0):shape[1] + min(-j, 0)]
                np.minimum(o, q + g["steep"] * d * g["grid"], out=o)
    return sign * np.where(np.isfinite(a), o, a).ravel()


def clear(lo, hi, xy, shape, g, gap=0.3):
    """The underside kept over the parts in the middle of the bow: metal beside them is taken away down a slope of `steep`, or the easing would fill their room. Their own gaps are in the body already."""
    from docs.tens_topo import check as C
    old, B.STEP = B.STEP, B.HERE / "whole/step"
    try:
        m = C.surface("nogo_bow_body")
    finally:
        B.STEP = old
    k = np.flatnonzero(np.isfinite(lo) & (xy[:, 0] > B.CUT))
    p, i, _ = m.ray.intersects_location(np.c_[xy[k], np.zeros(len(k))], np.tile([0, 0, 1.0], (len(k), 1)))
    ok = p[:, 2] < hi[k][i] - 1.5                                # what lies under the metal, not beside it
    top = np.full(len(xy), -np.inf)
    np.maximum.at(top, k[i[ok]], p[ok, 2] + gap)
    a = top.reshape(shape)
    o, n = a.copy(), int(4.0 / g["grid"])
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if 0 < (d := np.hypot(i, j)) <= n:
                q = np.full(shape, -np.inf)
                q[max(i, 0):shape[0] + min(i, 0), max(j, 0):shape[1] + min(j, 0)] = a[max(-i, 0):shape[0] + min(-i, 0), max(-j, 0):shape[1] + min(-j, 0)]
                np.maximum(o, q - g["steep"] * max(0.0, d * g["grid"] - 0.6), out=o)
    o = o.ravel()
    return np.where(np.isfinite(lo), np.maximum(lo, o), lo), np.isfinite(lo) & (o > lo - 0.3) & (o > 9.5)


def beside(extra=0.6, root=0.0):
    """Outline, both hands, of what stands beside the metal: the handles, and the plates and trigger parts that come up through its height. `extra`: its corners become rounds the cutter can leave, and the fairing of the outline stays out. `root`: the arm leaves the mount this much further forward of the handle, room for a round of that radius."""
    from shapely.affinity import scale, translate
    from shapely.ops import unary_union

    from docs.tens_topo import check as C
    from docs.tens_topo import room as R
    old, zs, v = B.STEP, R.ZS, []
    B.STEP = B.HERE / "whole/step"
    try:
        for n, z in (("nogo_bow_body", [20.03, 21.53, 22.53]), ("nogo_rear_left", [9.53, 12.03, 13.53, 15.03, 17.03, 19.03, 21.53, 22.53])):
            R.ZS = np.array(z)
            m = C.surface(n)
            v.append(unary_union(list(R.level(m.vertices, m.faces).values())).buffer(extra))
            if "rear" in n:                                      # the mount's side, y 10.5, is not shaved: the handle lies against it
                from shapely.geometry import box as shbox
                v[-1] = v[-1].intersection(shbox(-300, 10.5, 0, 100))
            if "rear" in n and root:
                v.append(unary_union([translate(v[-1].simplify(0.02), q) for q in np.arange(0, root + 0.1, 0.2)]).intersection(shbox(-300, B.YM + 10.55, 0, 100)))
    finally:
        B.STEP, R.ZS = old, zs
    v = unary_union(v)
    return v.union(scale(v, 1, -1, origin=(0, B.YM)))


def row_kron(a, b):
    import scipy.sparse as sp
    a, b = a.tocsr(), b.tocsr()
    i = np.repeat(np.arange(a.shape[0]), 16)
    ja, jb = a.indices.reshape(-1, 4), b.indices.reshape(-1, 4)
    va, vb = a.data.reshape(-1, 4), b.data.reshape(-1, 4)
    j = (ja[:, :, None] * b.shape[1] + jb[:, None, :]).reshape(-1)
    return sp.csr_matrix(((va[:, :, None] * vb[:, None, :]).reshape(-1), (i, j)), shape=(a.shape[0], a.shape[1] * b.shape[1]))


def value(s, xy):
    from scipy.interpolate import BSpline
    a = BSpline.design_matrix(xy[:, 0], s["tx"], 3).tocsr()
    b = BSpline.design_matrix(xy[:, 1], s["ty"], 3).tocsr()
    return np.asarray(row_kron(a, b) @ s["C"].ravel())


def sheet(occ, s):
    kx, mx = np.unique(s["tx"], return_counts=True)
    ky, my = np.unique(s["ty"], return_counts=True)
    n, m = s["C"].shape
    P = [occ.addPoint(*s["G"][i, j], s["C"][i, j]) for j in range(m) for i in range(n)]
    return occ.addBSplineSurface(P, n, degreeU=3, degreeV=3, knotsU=kx.tolist(), knotsV=ky.tolist(), multiplicitiesU=mx.tolist(), multiplicitiesV=my.tolist())


def ocp():
    """OpenCascade's own Python, if this PC has it: the faces are made one by one and sewn. In scratch/ocp (HANDLE-REAR-LOOK put it there: nanocct, with build123d)."""
    p = str(B.G.REPO / "scratch/ocp")
    if p not in sys.path:
        sys.path.append(p)


def bspline(tx, ty, C):
    """Geom surface from knots with repeats and a control net (n, m, 3)."""
    from nanocct.Geom import Geom_BSplineSurface
    from nanocct.gp import gp_Pnt
    from nanocct.NCollection import NCollection_Array1, NCollection_Array2
    P = NCollection_Array2[gp_Pnt](1, C.shape[0], 1, C.shape[1])
    for i in range(C.shape[0]):
        for j in range(C.shape[1]):
            P.SetValue(i + 1, j + 1, gp_Pnt(*map(float, C[i, j])))
    a = []
    for t in (tx, ty):
        k, m = np.unique(t, return_counts=True)
        K, M = NCollection_Array1[float](1, len(k)), NCollection_Array1[int](1, len(k))
        for i in range(len(k)):
            K.SetValue(i + 1, float(k[i])), M.SetValue(i + 1, int(m[i]))
        a.append((K, M))
    return Geom_BSplineSurface(P, a[0][0], a[1][0], a[0][1], a[1][1], len(tx) - C.shape[0] - 1, len(ty) - C.shape[1] - 1)


def through(P):
    """Cubic spline through closed rows of points: knots and control points, same direction at the seam."""
    from scipy.interpolate import make_interp_spline
    P = P.copy()
    P[-1] = P[0]
    n = len(P) - 1
    d = (P[1] - P[-2]) / 2 * n
    c = make_interp_spline(np.linspace(0, 1, n + 1), P, 3, bc_type=([(1, d)], [(1, d)]))
    return c.t, c.c


def natural(P):
    """A strip along the outline (first index) by its own section (second index: Bezier control points)."""
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    t, c = through(P)
    m = P.shape[1]
    return BRepBuilderAPI_MakeFace(bspline(t, np.r_[[0.0] * m, [1.0] * m], c), 1e-6).Face()


def trimmed(s, rings):
    """A height surface cut off along rings in x, y, which are its own parameters."""
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire
    from nanocct.BRepLib import BRepLib
    from nanocct.Geom2d import Geom2d_BSplineCurve
    from nanocct.gp import gp_Pnt2d
    from nanocct.ShapeFix import ShapeFix_Face
    from nanocct.NCollection import NCollection_Array1
    S = bspline(s["tx"], s["ty"], np.dstack([s["G"], s["C"]]))
    W = []
    for q in rings:
        t, c = through(q)
        P = NCollection_Array1[gp_Pnt2d](1, len(c))
        for i, x in enumerate(c):
            P.SetValue(i + 1, gp_Pnt2d(*map(float, x)))
        k, m = np.unique(t, return_counts=True)
        K, M = NCollection_Array1[float](1, len(k)), NCollection_Array1[int](1, len(k))
        for i in range(len(k)):
            K.SetValue(i + 1, float(k[i])), M.SetValue(i + 1, int(m[i]))
        W.append(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(Geom2d_BSplineCurve(P, K, M, 3), S).Edge()).Wire())
    f = BRepBuilderAPI_MakeFace(S, W[0], True)
    for w in W[1:]:
        f.Add(w)
    f = f.Face()
    BRepLib.BuildCurves3d_s(f)
    x = ShapeFix_Face(f)
    x.FixOrientation()
    x.Perform()
    return x.Face()


def grad(s, xy, h=0.02):
    return np.stack([(value(s, xy + d) - value(s, xy - d)) / (2 * h) for d in (np.array([h, 0]), np.array([0, h]))], -1)


def hollows(r, k, xy, h=0.1):
    """Radius of the tightest hollow at each place of a height surface, for the ball end mill: 1 / the larger principal curvature towards the tool."""
    s = {"hi": 1, "lo": -1}[k]
    f = lambda a, b: s * value(r[k], xy + [a * h, b * h])  # noqa: E731
    z = f(0, 0)
    p, q = (f(1, 0) - f(-1, 0)) / (2 * h), (f(0, 1) - f(0, -1)) / (2 * h)
    a, c, b = (f(1, 0) - 2 * z + f(-1, 0)) / h**2, (f(0, 1) - 2 * z + f(0, -1)) / h**2, (f(1, 1) - f(1, -1) - f(-1, 1) + f(-1, -1)) / (4 * h**2)
    w = np.sqrt(1 + p * p + q * q)
    H, K = ((1 + q * q) * a - 2 * p * q * b + (1 + p * p) * c) / (2 * w**3), (a * c - b * b) / w**4
    return 1 / np.maximum(H + np.sqrt(np.maximum(H * H - K, 0)), 1e-6)


def strips(r, g):
    """Per ring of the outline: points along it, the way in, the edge's rounds as cubic sections that leave the height surface and the wall in their own direction."""
    from scipy.interpolate import splev
    out = []
    for i, c in enumerate(r["rings"]):
        n = max(60, int(ring_length(c) / 0.5))
        t = np.linspace(0, 1, n + 1)
        t[-1] = 0.0
        p, d = np.array(splev(t, c)).T, np.array(splev(t, c, der=1)).T
        d /= np.hypot(*d.T)[:, None]
        area = 0.5 * np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])
        inward = np.stack([-d[:, 1], d[:, 0]], -1) * np.sign(area) * (1 if i == 0 else -1)
        e = np.full(n + 1, g["edge"])
        for _ in range(12):                                      # a thin rim takes a smaller round
            q, out_ = p + inward * e[:, None], lambda k: np.clip(-(grad(r[k], q) * inward).sum(1), -1.2, 1.2)
            h = value(r["hi"], q) - value(r["lo"], q) + 0.55 * e * (out_("hi") - out_("lo")) - 2 * e
            e = np.where(h < 0.5, 0.85 * e, e)
        e = np.min([np.roll(e[:-1], k) for k in range(-10, 11)], 0)[np.r_[0:n, 0]]
        e = np.convolve(np.r_[e[-31:-1], e, e[1:31]], np.ones(21) / 21, "same")[30:-30]
        s_ = np.clip((B.CUT + 5.5 - p[:, 0]) / 5.0, 0, 1) if g.get("bevel") else np.zeros(n + 1)      # out of the mount the edge starts as the mount's own bevel and turns round over 5 mm: a step between the two read 480 MPa
        s_ = s_ * s_ * (3 - 2 * s_)
        e = e + s_ * ((g.get("bevel") or 0) - e)
        q = p + inward * e[:, None]
        rim = {}
        for k, up in (("hi", -1), ("lo", 1)):
            z = value(r[k], q)
            s = np.clip(-(grad(r[k], q) * inward).sum(1), -1.2, 1.2)     # slope of the surface on the way out
            zw = z + s * e * 0.55 + up * e                        # where the wall begins
            f = 0.55
            v = lambda xy, z: np.c_[xy, z]  # noqa: E731
            zw = zw + s_ * (z + up * e - zw)
            a = np.stack([v(q, z), v(q - inward * (f * e)[:, None], z + s * f * e), v(p, zw - up * f * e), v(p, zw)], 1)
            b = a[:, :1] + np.linspace(0, 1, 4)[None, :, None] * (a[:, 3:] - a[:, :1])
            rim[k] = a + s_[:, None, None] * (b - a)
        out.append(dict(rim=rim, inner=q, e=e, wall=rim["hi"][:, 3, 2] - rim["lo"][:, 3, 2], turn=p))
    return out


def ring_length(c):
    from scipy.interpolate import splev
    q = np.array(splev(np.linspace(0, 1, 2000), c)).T
    return np.hypot(*np.diff(q, axis=0).T).sum()


def solid(r, g):
    """Top, underside, and per ring two edge rounds and a wall, sewn into one body."""
    ocp()
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from nanocct.BRepCheck import BRepCheck_Analyzer
    from nanocct.BRepGProp import BRepGProp
    from nanocct.BRepLib import BRepLib
    from nanocct.GProp import GProp_GProps
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    from nanocct import TopoDS
    S = strips(r, g)
    from shapely.geometry import LineString
    for q in S:                                                  # the line a height surface is cut along: a loop in it gives a face that is not sound, or one without triangles
        t, c = through(q["inner"])
        from scipy.interpolate import BSpline
        k = LineString(BSpline(t, c, 3)(np.linspace(0, 1, 12 * len(q["inner"]))[:-1]))
        if not k.is_simple:
            from shapely import node
            n = [x.centroid for x in node(k).geoms if x.length < 2]
            print("the cutting line crosses itself at", [(round(x.x, 1), round(x.y, 1)) for x in n][:6])
    print("edge round", [(q["e"].min().round(2), q["e"].max().round(2)) for q in S], "wall's least height", [q["wall"].min().round(2) for q in S])
    sew = BRepBuilderAPI_Sewing(0.01)
    for q in S:
        for f in (natural(q["rim"]["hi"]), natural(q["rim"]["lo"]), natural(np.stack([q["rim"]["hi"][:, 3], q["rim"]["lo"][:, 3]], 1))):
            sew.Add(f)
    for k in ("hi", "lo"):
        sew.Add(trimmed(r[k], [q["inner"] for q in S]))
    sew.Perform()
    x = TopExp_Explorer(sew.SewedShape(), TopAbs_ShapeEnum.TopAbs_SHELL)
    v = BRepBuilderAPI_MakeSolid(TopoDS.Shell(x.Current())).Solid()
    BRepLib.OrientClosedSolid_s(v)
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(v, p, 1e-3)                       # without the tolerance it is far off on these trimmed sheets
    x, y = (np.arange(*q, 0.1) for q in ((r["hi"]["G"][0, 0, 0], r["hi"]["G"][-1, 0, 0]), (r["hi"]["G"][0, 0, 1], r["hi"]["G"][0, -1, 1])))
    from scipy.interpolate import splev
    from shapely import contains_xy
    from shapely.geometry import Polygon
    xy = np.stack(np.meshgrid(x, y, indexing="ij"), -1).reshape(-1, 2)
    R = [np.array(splev(np.linspace(0, 1, 3000), c)).T for c in r["rings"]]
    xy = xy[contains_xy(Polygon(R[0], R[1:]), *xy.T)]
    print("mm3 by adding up heights", round(float((value(r["hi"], xy) - value(r["lo"], xy)).sum() * 0.01)), "(edges not yet rounded)")
    far = xy[(np.min([np.hypot(*(xy - c).T) for c in ((B.S[0], B.S[1]), (B.S[0], 2 * B.YM - B.S[1]))], 0) > 9) & (xy[:, 0] > B.CUT + 0.5)]
    far = far[contains_xy(Polygon(R[0], R[1:]).buffer(-0.7), *far.T)]
    for k in ("hi", "lo"):
        c = hollows(r, k, far)
        print(k, "tightest hollow R", c.min().round(2), "at", far[c.argmin()].round(1), "| tighter than 1.5:", round(100 * (c < 1.5).mean(), 2), "%")
    good = sew.NbFreeEdges() == 0 and BRepCheck_Analyzer(v).IsValid()
    if not good:
        x = TopExp_Explorer(v, TopAbs_ShapeEnum.TopAbs_FACE)
        while x.More():
            if not BRepCheck_Analyzer(x.Current()).IsValid():
                q = GProp_GProps()
                BRepGProp.SurfaceProperties_s(x.Current(), q)
                print("not sound: face of", round(q.Mass(), 1), "mm2 round", [round(c, 1) for c in (q.CentreOfMass().X(), q.CentreOfMass().Y(), q.CentreOfMass().Z())])
            x.Next()
    print("sewn: open edges", sew.NbFreeEdges(), "valid", good, "mm3", round(p.Mass()))
    return v, good


def exact(occ, v, g):
    """His own mount instead of its picture in the mesh, the knob's holes as drawn."""
    for h in (1, -1) if g["whole"] else (1,):
        keep = T.S
        T.S = np.array([B.S[0], B.S[1] if h > 0 else 2 * B.YM - B.S[1]])
        try:
            v = occ.cut(v, T.bore(occ))[0]
        finally:
            T.S = keep
    if g["whole"]:
        v = occ.cut(v, [(3, occ.addBox(-270, -60, 0, 270 + B.CUT - g["back"], 120, 50))])[0]
        for (x, y), q in (B.HOLES["m3_rear"], B.HOLES["m3_front"]):
            v = occ.cut(v, [(3, occ.addCylinder(x, y, 0, 0, 0, 50, q))])[0]
        v = occ.fuse(occ.cut(B.keep_mount(occ), [(3, occ.addBox(B.CUT - g["back"], -60, 0, 60, 120, 50))])[0], v)[0]      # only behind x -222.6: ahead of it the strip for the bolt holder is the surfaces' own planes, its holes exact
    return v


def joined(raw, d, name, back=0.0):
    """exact() by OpenCascade itself with a small tolerance: gmsh's own lost a third of the metal, or crashed, on surfaces with many knots. Volumes are added up afterwards."""
    from nanocct.Bnd import Bnd_Box
    from nanocct.BRep import BRep_Builder
    from nanocct.BRepBndLib import BRepBndLib
    from nanocct.TopAbs import TopAbs_ShapeEnum
    from nanocct.TopExp import TopExp_Explorer
    from nanocct.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from nanocct.BRepCheck import BRepCheck_Analyzer
    from nanocct.BRepGProp import BRepGProp
    from nanocct.BRepTools import BRepTools
    from nanocct.GProp import GProp_GProps
    from nanocct.NCollection import NCollection_List
    from nanocct.TopoDS import TopoDS_Shape

    def read(q):
        v = TopoDS_Shape()
        BRepTools.Read_s(v, str(q), BRep_Builder())
        return v

    def mm3(v):
        q = GProp_GProps()
        BRepGProp.VolumeProperties_s(v, q, 1e-3)
        return q.Mass()

    def op(how, a, b, near=1e-3):
        x, y, o = NCollection_List[TopoDS_Shape](), NCollection_List[TopoDS_Shape](), how()
        x.Append(a), y.Append(b)
        o.SetArguments(x), o.SetTools(y), o.SetFuzzyValue(near), o.Build()
        return o.Shape()
    occ, p = gmsh.model.occ, [d / f"{name}_{k}.brep" for k in ("tools", "mount", "whole")]
    for h in (1, -1):
        keep, T.S = T.S, np.array([B.S[0], B.S[1] if h > 0 else 2 * B.YM - B.S[1]])
        try:
            T.bore(occ)
        finally:
            T.S = keep
    for k in ("m3_rear", "m3_front"):
        (x, y), q = B.HOLES[k]
        occ.addCylinder(x, y, 0, 0, 0, 50, q)
    occ.addBox(-270, -60, 0, 270 + B.CUT - back, 120, 50)
    occ.synchronize()
    gmsh.write(str(p[0]))
    gmsh.clear()
    occ.cut(B.keep_mount(occ), [(3, occ.addBox(B.CUT - back, -60, 0, 60, 120, 50))])
    occ.synchronize()
    gmsh.write(str(p[1]))
    gmsh.clear()
    a, t, m = read(raw), read(p[0]), read(p[1])
    c = op(BRepAlgoAPI_Cut, a, t)
    for near in (1e-2, 2e-2, 1.5e-2, 3e-2, 7e-3, 4e-2):          # the surfaces meet the mount within a few hundredths: too small a tolerance leaves two edges or a double wall inside, too large an unsound face
        v = op(BRepAlgoAPI_Fuse, c, m, near)
        off = mm3(a) - mm3(op(BRepAlgoAPI_Common, a, t)) - mm3(c), mm3(c) + mm3(m) - mm3(v)
        x, inner = TopExp_Explorer(v, TopAbs_ShapeEnum.TopAbs_FACE), 0.0
        while x.More():
            q, k = GProp_GProps(), Bnd_Box()
            BRepBndLib.Add_s(x.Current(), k)
            if k.CornerMax().X() - k.CornerMin().X() < 0.1 and abs(k.CornerMin().X() - B.CUT + back) < 0.15:
                BRepGProp.SurfaceProperties_s(x.Current(), q)
                inner = max(inner, abs(q.Mass()))
            x.Next()
        sound = BRepCheck_Analyzer(v).IsValid()
        print("joined at", near, "mm3", round(mm3(v)), "g", round(mm3(v) * 2.81e-3, 1), "missing in cut and join", np.round(off, 1).tolist(), "largest wall left inside, mm2", round(inner, 1), "sound", sound, flush=True)
        if max(map(abs, off)) < 1 and inner < 10 and sound:
            break
    else:
        raise RuntimeError(f"{name}: the join with the mount is not sound")
    BRepTools.Write_s(v, str(p[2]))
    return occ.importShapes(str(p[2]))


def fit(name, g):
    import trimesh
    from shapely import contains_xy
    from shapely.affinity import scale
    from shapely.geometry import Polygon
    from shapely.geometry import box as shbox
    from shapely.ops import unary_union
    firm = None
    if g.get("given"):                                           # heights and outline handed over instead of a mesh (whole/tipsolid.py)
        m, xy, lo, hi, n, shape, pol, firm = g["given"](g)
    else:
        m = trimesh.load(str(B.HERE / SHAPES[name]["stl"]))
        m.merge_vertices()
        xy, lo, hi, n, shape = heights(m, g)
        pol = outline(m, g)
    pol = max(getattr(pol, "geoms", [pol]), key=lambda q: q.area)
    knobs = [(B.S[0], B.S[1]), (B.S[0], 2 * B.YM - B.S[1])]
    near = lambda q, d: min(np.hypot(q.centroid.x - a, q.centroid.y - b) for a, b in knobs) < d  # noqa: E731
    pol = Polygon(pol.exterior, [q for q in pol.interiors if Polygon(q).area > 15 and not near(Polygon(q), 3)])      # the screws' and the knobs' holes are cut exactly afterwards
    hole = np.min([np.hypot(*(xy - k).T) for k in knobs], 0) < g["bore"]      # inside the sleeve the heights are the hole's, not the shape's: flat at 9 and 19 there
    hi[hole], lo[hole] = 19.0, 9.0
    seat = np.min([np.hypot(*(xy - k).T) for k in knobs], 0) < g["seat"]      # the knob's foot stands here: a true plane, where the shape is within 0.5 of it
    hi[seat & (abs(hi - 19) < 0.5)] = 19.0
    if g.get("clear"):
        lo, tight = clear(lo, hi, xy, shape, g, g.get("gap", 0.3))
        if g.get("last"):
            lo, hi = g["last"](xy, lo, hi)
    rim = np.minimum(hi, 23.8) - g["rim"]
    lo = eased(np.where(np.isfinite(lo), np.minimum(lo, np.maximum(rim, 9.0)), lo), shape, g, 1)
    hi = eased(hi, shape, g, -1)
    ok = contains_xy(pol.buffer(-g["band"]), *xy.T) & ((n > 0) | hole)
    firm = np.ones(len(xy)) if firm is None else firm
    firm = np.stack(firm if isinstance(firm, tuple) else (firm, firm), 1)      # underside, top
    if g.get("clear"):
        firm[tight] = np.maximum(firm[tight], g.get("hold", 8.0))                          # next to the plates the smoothing may not drift
    if g["whole"]:                                               # behind x -222.6 the mount's own heights and sides, held firmly, so that the surfaces run into it without a step
        from docs.tens_topo import check as C
        mount = C.surface("keep_mount")
        back = lambda q: q.intersection(shbox(-300, -60, B.CUT, 60))  # noqa: E731
        foot = back(outline(mount, g))
        foot = Polygon(max(getattr(foot, "geoms", [foot]), key=lambda q: q.area).exterior)
        pol = pol.difference(shbox(-300, -60, B.CUT, 60)).union(foot.buffer(0.01))
        pol = max(getattr(pol, "geoms", [pol]), key=lambda q: q.area)
        k = (xy[:, 0] < B.CUT) & contains_xy(foot, *xy.T)
        y0, y1 = foot.intersection(shbox(B.CUT - 3, -60, B.CUT, 60)).bounds[1::2]
        at = np.c_[xy[k][:, 0], np.clip(xy[k][:, 1], y0 + 1.3, y1 - 1.3)]      # its broken edges are not followed: the surfaces end in their own round
        p, i, _ = mount.ray.intersects_location(np.c_[at, np.zeros(len(at))], np.tile([0, 0, 1.0], (len(at), 1)))
        a, b = np.full(len(at), np.inf), np.full(len(at), -np.inf)
        np.minimum.at(a, i, p[:, 2])
        np.maximum.at(b, i, p[:, 2])
        k = np.flatnonzero(k)
        lo[k], hi[k], n[k] = np.where(np.isfinite(a), a, lo[k]), np.where(np.isfinite(b), b, hi[k]), 2
        firm[k] = g.get("mountfirm", 30.0)
        ok = contains_xy(pol.buffer(-g["band"]), *xy.T) & ((n > 0) | hole) & np.isfinite(lo) & np.isfinite(hi)
        ok &= np.min([np.hypot(*(xy - c).T) - q for c, q in B.HOLES.values()], 0) > 0.5
        k = ok & ((xy[:, 1] > B.YM) == (g["hand"] > 0))            # one hand of the mesh, mirrored
        flip = xy[k] * [1, -1] + [0, 2 * B.YM]
        xy, firm, lo, hi, n, ok = np.vstack([xy[k], flip]), np.tile(firm[k], (2, 1)), np.tile(lo[k], 2), np.tile(hi[k], 2), np.tile(n[k], 2), np.ones(2 * k.sum(), bool)
        side = pol.intersection(shbox(-300, B.YM, 0, 100) if g["hand"] > 0 else shbox(-300, -100, 0, B.YM))
        side = max(getattr(side, "geoms", [side]), key=lambda q: q.area)
        pol = side.buffer(0.02).union(scale(side, 1, -1, origin=(0, B.YM)).buffer(0.02))
    box = [(m.bounds[0, i] - 3, m.bounds[1, i] + 3) for i in (0, 1)]
    r = dict(lo=surface(xy[ok], lo[ok], g, box, firm[ok, 0] * upright(xy[ok], lo[ok])), hi=surface(xy[ok], hi[ok], g | {"lam": g.get("lam_top", g["lam"])}, box, firm[ok, 1] * upright(xy[ok], hi[ok])))
    for _ in range(6 if g.get("least") else 0):                  # smoothing may not thin a rim: where metal is missing the underside is asked to lie lower, and fitted again
        d = g["least"] - (value(r["hi"], xy[ok]) - value(r["lo"], xy[ok]))
        if d.max() < 0.05:
            break
        lo[ok] -= 1.5 * np.maximum(d, 0)
        firm[ok, 0] = np.where(d > 0, np.maximum(firm[ok, 0], 20), firm[ok, 0])
        r["lo"] = surface(xy[ok], np.maximum(lo[ok], 9.0), g, box, firm[ok, 0] * upright(xy[ok], lo[ok]))
    if g.get("clear"):
        mount = pol.intersection(shbox(-300, -60, B.CUT, 60))
        pol = pol.difference(beside(g.get("beside", 0.6), root=g["root"])).union(mount.buffer(0.01)).buffer(-1.3, quad_segs=32).buffer(1.3, quad_segs=32)      # corners wider than the edge round
        rear = shbox(-300, -60, B.CUT - 3, 60)                   # the mount's own corners come later; here wider than its bevel, or the cutting line crosses itself
        pol = pol.difference(rear).union(pol.buffer(-3, quad_segs=32).buffer(3, quad_segs=32).intersection(rear.buffer(0.01)))
        if g["root"]:
            corner = unary_union([shbox(B.CUT - 1, q, B.CUT + 2 * g["root"] + 3, q + 12) for q in (B.YM + 8.55, B.YM - 20.55)])
            pol = pol.union(pol.buffer(g["root"], quad_segs=32).buffer(-g["root"], quad_segs=32).intersection(corner)).buffer(0.02)
        pol = max(getattr(pol, "geoms", [pol]), key=lambda q: q.area)
    R = [fair_ring(q, g) for q in (pol.exterior, *pol.interiors)]
    r["rings"] = [c for c, _ in R]
    for k in ("lo", "hi"):
        e = np.abs(r[k]["res"])
        print(k, "height off by: median", np.median(e).round(3), "95 %", np.percentile(e, 95).round(3), "most", e.max().round(2), "at", xy[ok][e.argmax()].round(1), "over 0.3:", round(100 * (e > .3).mean(), 1), "%", flush=True)
    print("upright rays with more than two crossings", round(100 * (n[ok] > 2).mean(), 1), "%; outline points", [len(c[1][0]) for c in r["rings"]])
    return m, r


def main(name, **kw):
    g = SET | SHAPES[name] | kw
    d = OUT / g.get("out", "")
    d.mkdir(parents=True, exist_ok=True)
    m, r = fit(name, g)
    for e in (1.0, 0.93, 1.07, 0.86, 1.15):                      # now and then two strips of an edge round touch: a slightly other round then
        body, good = solid(r, g | {"edge": g["edge"] * e})
        if good:
            break
    else:
        raise RuntimeError(f"{name}: no valid solid with any of the edge rounds tried")
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        from nanocct.BRepTools import BRepTools
        raw = str(d / f"{name}_raw.brep")
        BRepTools.Write_s(body, raw)
        if g.get("raw"):                                         # to look at: before the exact mount and holes, which take 18 s
            return
        v = joined(raw, d, name, g["back"]) if g.get("given") else exact(occ, occ.importShapes(raw), g)
        occ.synchronize()
        occ.remove([e for e in gmsh.model.getEntities(3) if e not in v], recursive=True)
        occ.synchronize()
        gmsh.write(str(d / f"{name}.step"))
        gmsh.write(str(d / f"{name}.brep"))
        print(name, "solids", len(gmsh.model.getEntities(3)), "faces", len(gmsh.model.getEntities(2)), "mm3", round(occ.getMass(*gmsh.model.getEntities(3)[0])), "kB", (d / f"{name}.step").stat().st_size // 1024)
        if g["whole"]:                                           # the same in his Tensioner part's own frame, as the other results
            occ.affineTransform(gmsh.model.getEntities(3), np.linalg.inv(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4)).ravel().tolist())
            occ.synchronize()
            p = (B.HERE / "result" if g.get("keep") else d) / f"Tensioner_{name}.step"
            gmsh.write(str(p))
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main(sys.argv[1], **{k: v if k == "out" else float(v) for k, v in (q.split("=") for q in sys.argv[2:])})
