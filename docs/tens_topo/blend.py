"""TENS-TOPO, route 1 (Gabriel, 1 January 2027: "Keeping B Fusion but smoothen the sharp red bits, blend it with the existing body"): Fusion's tip B and the arm drawn as one body.

    python -m docs.tens_topo.blend [name]      -> result/Tensioner_<name>.step
Nothing is copied from the mesh: one cubic outline from the mount round the knob and back to the bridge, one turned sweep on top, one spline surface for the whole underside. Mount, window, bridge as in tie.py. Frame B, mm; +y half, mirrored about y -0.05."""
from __future__ import annotations

import sys

import gmsh
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from docs.tens_topo import build as B
from docs.tens_topo import slim as L
from docs.tens_topo import tie as T

S, U, W, YM, XS, YS, XN, TOP = T.S, T.U, T.W, T.YM, T.XS, T.YS, T.XN, T.TOP
# curve: the outline's control points (along the pull, across it) from the knob's axis, B's own outline (fit_curve), then 1.8 further out beside the knob and 0.6 at the nose: drawn on B's outline the ring beside the hole read 488 MPa in contact, over yield. step, s1, s2, s_lean: the top, turned about the knob: flat z 19 to 15.1, hollow s1, slope, round s2, flat z 23.
# keel: the flat round the screw's seat, its radius; tongue: how far the deep middle reaches to the rear edge's side and to the other one, over the way back to the mount; rim: height of the wing's underside over z 9.
BLEND = dict(up=0.7, pw=3, r1=9.5, r2=8.0, ry=12.8, ryt=12.6, lean=48.0, step=15.1, s1=5.0, s2=9.0, s_lean=44.0, t1=14.2, t2=9.0, root=(-209.8, 5.6), rr=1.8, xf=-202.6, tie=3.2, rf=5.0, ch=1.0, wch=0.6, edge=(0.73, 0.05, 55.2), grow=1.0, join=(-22.0, -19.5, -17.0), tilt=0.0,
             keel=9.0, rim=5.0, f1=3.5, f2=4.5, f_lean=50.0, melt=5.0, tongue=[(-34, 16.0, 20.0), (-27, 9.5, 12.0), (-20, 5.2, 7.5), (-13, 4.2, 5.2), (-7, 4.5, 5.0)], corner=6.0, pitch=0.6,
             curve=[(-13.3, 12.7), (-4.5, 14.6), (4.8, 9.8), (11.2, 2.7), (11.2, -2.5), (4.7, -10.4), (-4.5, -14.5), (-12.8, -13.2)])
BLEND["low"] = BLEND["curve"]                                      # upright walls: tie.controls asks for an outline at z 9 too
NAMES: dict[str, dict] = {"blend": {}}

MIDDLE = [13.595, 13.753, 14.064, 14.571, 14.998, 15.354, 15.647, 15.978, 16.285, 16.558, 16.803, 17.019, 17.208, 17.374, 17.515, 17.634, 17.729, 17.804, 17.857, 17.889, 17.9]      # z of his middle's underside at y 8.9, every 0.5 from x -226 to -216, read off his bar


def rise(s, h, r1, r2, lean):
    """0 for s < 0, then round r1, a slope of `lean` degrees, round r2, h from there on."""
    t = np.radians(lean)
    h1, h2 = r1 * (1 - np.cos(t)), r2 * (1 - np.cos(t))
    if np.ndim(r1) == 0 and h1 + h2 > h:
        t = np.arccos(1 - h / (r1 + r2))
        h1, h2 = r1 * (1 - np.cos(t)), r2 * (1 - np.cos(t))
    a = r1 * np.sin(t)
    b = a + (h - h1 - h2) / np.tan(t)
    c = b + r2 * np.sin(t)
    s = np.asarray(s, float)
    return np.select([s <= 0, s < a, s < b, s < c], [0 * s, r1 - np.sqrt(np.maximum(r1**2 - s**2, 0)), h1 + (s - a) * np.tan(t), h - r2 + np.sqrt(np.maximum(r2**2 - (c - s) ** 2, 0))], h)


def least(a, b, k):
    """The smaller of two, run into each other over k."""
    q = np.maximum(k - abs(a - b), 0) / k
    return np.minimum(a, b) - q**3 * k / 6


def underside(g, u, w):
    """Height of the bar's underside: his middle's plane, the ramp down to z 9 in two directions, the hollows beside the keel, run into each other."""
    q = S + np.stack([u, w], -1)[..., :1] * U + np.stack([u, w], -1)[..., 1:] * W
    t = np.radians(g["turn"])
    s = -least(-(q[..., 1] - g["ry"]), -((q - np.array([g["rx"], g["ryt"]])) @ np.array([-np.sin(t), np.cos(t)])), g["corner"])
    full = L.Z_MID + 0.06 - 9.0
    x = np.linspace(-226.0, -216.0, len(MIDDLE))
    middle = np.maximum(L.Z_MID - np.where(q[..., 0] > -216.0, L.Z_MID, PchipInterpolator(x, MIDDLE)(np.clip(q[..., 0], x[0], x[-1]))), 0)      # his own underside, curved down towards the mount: carried into the arm, no crease
    down = (rise(s, full, g["r1"], g["r2"], g["lean"]) ** g["pw"] + middle ** g["pw"]) ** (1 / g["pw"])
    ramp = full - np.minimum(down, full)
    k = np.array(g["tongue"], float)
    hw = [CubicSpline(k[:, 0], k[:, i], bc_type="natural")(np.clip(u, k[0, 0], k[-1, 0])) for i in (1, 2)]
    side = np.maximum(w - hw[0], -w - hw[1]) + 3.0 * np.maximum(u - k[-1, 0], 0) ** 2 / 10
    d = least(np.hypot(u, w) - g["keel"], side, g["melt"])
    wing = rise(d, g["rim"], g["f1"], g["f2"], g["f_lean"])
    return 9.0 + (ramp**4 + wing**4) ** 0.25 + edge_break(g, q)


def edge_break(g, q):
    """The lower edge's break, part of the same surface: his own 0.73 x 1.05 at the mount, twice as broad and rounder by the knob."""
    from scipy.spatial import cKDTree
    from shapely import contains_xy
    from shapely.geometry import Polygon
    seg, _ = T.outline(g)
    i = next(i for i, e in enumerate(seg) if e[0] == "spline")
    p, d, _ = T.front(g)
    ahead = seg[i][3] if len(seg[i]) > 3 else seg[i][2][-1]
    line = np.vstack([T.points(seg[:i + 1], 3000), ahead + np.linspace(0, 1, 6000)[:, None] * (p - 12 * d - ahead)])
    far = cKDTree(line).query(q)[0]
    far = np.where(contains_xy(Polygon([*line, (-240.0, YM - 20), (-240.0, line[0][1])]), q[..., 0], q[..., 1]), far, -far)
    t = np.clip(((q - S) @ U + 34.0) / 20.0, 0, 1)
    t = t * t * (3 - 2 * t) * g["grow"]
    w, r, lean = g["edge"]
    w, r = w + 0.8 * t, r + 0.75 * t
    v = np.clip(((q - p) @ d - np.hypot(*(seg[i + 1][2] - p)) - 0.5) / 7.0, 0, 1)      # fades out towards the bridge, where the front edge ends in a corner
    v = np.where((q - S) @ W < 0, v * v * (3 - 2 * v), 1.0)
    return v * rise(w - far, 4.0, r, 2.0, lean)


def field(occ, g):
    """Everything below the underside, as one cubic spline surface pushed down: its control points are the function's own values, which cannot overshoot."""
    def knots(a, b):
        n = int(round((b - a) / g["pitch"]))
        k = np.linspace(a, b, n + 1)
        full = np.r_[[a] * 3, k, [b] * 3]
        return k, [4] + [1] * (n - 1) + [4], np.array([full[i + 1:i + 4].mean() for i in range(n + 3)])
    (ku, mu, gu), (kw, mw, gw) = knots(-50.0, 18.0), knots(-28.0, 20.0)
    A, C = np.meshgrid(gu, gw, indexing="ij")
    Z = underside(g, A, C)
    Z = Z - 0.03 * np.clip((11.0 - Z) / 2.0, 0, 1)      # a touch under z 9 where it is flat: there the bar keeps a true plane, for the screw's seat
    P = [occ.addPoint(*(S + A[i, j] * U + C[i, j] * W), Z[i, j]) for j in range(len(gw)) for i in range(len(gu))]
    f = occ.addBSplineSurface(P, len(gu), degreeU=3, degreeV=3, knotsU=ku.tolist(), knotsV=kw.tolist(), multiplicitiesU=mu, multiplicitiesV=mw)
    return [v for v in occ.extrude([(2, f)], 0, 0, -16.0) if v[0] == 3]


def body(occ, g):
    T.XF = g["xf"]
    box = lambda x0, y0, z0, x1, y1, z1: (3, occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))  # noqa: E731
    say = lambda what, v: print(what, [round(occ.getMass(*e), 1) for e in v if e[0] == 3], flush=True)  # noqa: E731
    old = occ.intersect(B.bar(occ), [box(-260, YM, 0, -170, 60, 40)])[0]
    old = occ.cut(old, [box(XS, YS, 0, -165, 62, 40), box(XN, YM - 1, 0, -165, 62, 40)])[0]
    seg, end = T.outline(g)
    hi = TOP + g["up"]
    full = L.prism(occ, seg, 9.0, hi)
    if g["up"]:
        full = occ.cut(full, T.above(occ, g))[0]
    topped = occ.cut(occ.copy(full), L.turned(occ, g["step"], 19.0, hi, g["s1"], g["s2"], g["s_lean"], hi + 1.0))[0]
    topped = [max(topped, key=lambda v: occ.getMass(*v))]
    arm = occ.intersect(topped, [box(XS - 1, YS, 0, -165, 62, 30)])[0]
    arm = occ.cut(arm, field(occ, g))[0]
    occ.synchronize()
    say("arm", arm)
    arm = [max(arm, key=lambda v: occ.getMass(*v))]
    cut = occ.intersect(occ.copy(old), [box(XS, YS - 0.01, 0, XN, YS, 40)])[0]
    sec = L.face_at(occ, cut, YS)
    occ.remove(cut, recursive=True)
    mid = occ.intersect(occ.copy(full), [e for e in occ.extrude(sec, 0, 17.0 - YS, 0) if e[0] == 3])[0]
    occ.synchronize()                                            # his own section carried outwards, his own bevel carried on along it: the new surface dips out of it further along the arm, and nothing has to match at the mount
    r = [q for q in L.rims(mid[0][1], False) if q[3][1] < 16.99 and q[3][0] < XN - 0.01]
    print("his bevel carried on", [q[3] for q in r], [round(occ.getMass(1, q[0]), 2) for q in r], flush=True)
    mid = occ.chamfer([mid[0][1]], [q[0] for q in r], [q[2] for q in r], [g["cw"], g["ct"]] * len(r), removeVolume=True)
    fr = occ.intersect(full, [box(XN - 2, YM - 1, L.Z_MID, -190, g["ry"] + 0.5, TOP)])[0]
    new = B.fuse(occ, arm + mid + fr)
    occ.synchronize()
    say("joined", new)
    w0, w1 = T.window(occ, g)
    u = T.under_tie(occ, g, end)
    new = occ.cut(new, w0 + occ.copy(u))[0]
    occ.synchronize()
    L.YS = YM
    r = L.rims(new[0][1], True)
    L.YS = YS
    r = [q for q in r if q[3][1] > YS + 1e-3 or q[3][0] > XN + 0.01]
    try:
        new = occ.chamfer([new[0][1]], [q[0] for q in r], [q[2] for q in r], [g["wch"] if T.in_window(q[3], g) else g["ch"] for q in r], removeVolume=True)
    except Exception as e:
        for q in r:
            print("top edge", q[3], np.round(gmsh.model.getBoundingBox(1, q[0]), 2).tolist(), gmsh.model.getType(1, q[0]), flush=True)
        raise RuntimeError("top bevel") from e
    old = occ.cut(old, w1 + u)[0]
    old = [v for v in old if occ.getMass(*v) > 1.0]
    w = occ.fuse(old, new)[0]
    occ.synchronize()
    say("bar, one hand", w)
    return w


def fit_curve(g):
    """Control points for an outline that follows B's own (mesh only measured, not copied): widths of tip_02 from above."""
    import trimesh
    from scipy.optimize import least_squares
    from scipy.spatial import cKDTree
    m = trimesh.load(str(B.HERE / "tip/fusion/tip_02_3axis_7075_it18.stl"))
    from shapely.geometry import Polygon
    q = trimesh.path.polygons.projected(m, [0, 0, 1]) if hasattr(trimesh.path, "polygons") else Polygon()
    e = np.array(q.exterior.segmentize(0.2).coords)
    # projected() gives its own plane frame: for a normal along z that is x, y
    uw = np.c_[(e - S) @ U, (e - S) @ W]
    uw = uw[uw[:, 0] > -15]
    x0 = np.array(g["curve"], float)

    def far(p):
        c = T.points(T.outline(dict(g, curve=p.reshape(-1, 2), low=p.reshape(-1, 2)))[0], 200)
        d = cKDTree(np.c_[(c - S) @ U, (c - S) @ W]).query(uw)[0]
        return np.r_[d, 0.25 * np.diff(p.reshape(-1, 2), 2, axis=0).ravel()]
    r = least_squares(far, x0.ravel(), diff_step=1e-3)
    d = far(r.x)[:len(uw)]
    print("outline to B's: mean", d.mean().round(2), "most", d.max().round(2))
    print([tuple(v) for v in r.x.reshape(-1, 2).round(1).tolist()])


def main(name):
    keep = L.BASE, L.NAMES, L.body
    L.BASE, L.NAMES, L.body = T.BASE | BLEND, NAMES, body
    try:
        L.main(name)
    finally:
        L.BASE, L.NAMES, L.body = keep


if __name__ == "__main__":
    if sys.argv[1:] == ["fit"]:
        fit_curve(T.BASE | BLEND)
    else:
        for q in sys.argv[1:] or ["blend"]:
            main(q)
