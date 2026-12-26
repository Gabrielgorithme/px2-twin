"""Grip "A", his own line: the two bones come up through the wood as one polished band that sweeps from the bow body into the toe; two bold ball-mill
knurl fields in wood on either side. Everything is made as closed meshes (manifold3d) from today's solids (scratch/handle_6_solids, read only) and the shapes below.
u = mm down the grip, v = mm forward from its back, y = sideways. The grip is one implicit surface: squared oval, cut by the slanted butt, edges rounded.

Run: python grip_a.py [draft]   -> scratch/handle_fold/opt6/<part>.stl (smooth and knurled), result/handle.json, page/parts.json
"""
import json
import math
import os
import sys
import time

import manifold3d as mf
import numpy as np
import shapely
import trimesh
from scipy.interpolate import PchipInterpolator, make_interp_spline
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("LIFT", "21")                                # the raised handle; everything is drawn in the handle's frame, frame B = this + (0, 0, 21)
sys.path[:0] = [str(HERE.parent / "option6"), str(HERE.parents[3])]
import links as L  # noqa: E402
from links import D, I, O2

ROOT = "C:/PX2work/scratch/grip/A/"
OLD, OUT = "C:/PX2work/scratch/handle_6_solids/", (HERE.parents[3] / "scratch/handle_grip/a").as_posix() + "/"      # ROOT and OLD are read only
YI, YO, HC = D["plate_in"], D["plate_out"], D["core_half"]
ZT = O2.D_["wood_top_z"]

# ---------------------------------------------------------------- the shape
SCREWS = ((30.0, 19.0), (56.0, 18.0), (90.0, 18.0))                # only the third moved: 99 -> 90
FRONT = ((3, 39.7), (12, 39.3), (30, 36.4), (48, 34.7), (66, 34.6), (84, 36.4), (100, 40.4), (114, 46.8), (126, 54.6), (140, 65.5))
BACK = ((3, -1.0), (12, -0.6), (28, -1.0), (40, -2.1), (54, -3.6), (70, -4.4), (88, -3.6), (106, -1.4), (120, 0.8), (140, 4.5))
HALF = ((3, 17.0), (12, 15.0), (25, 14.1), (45, 14.5), (65, 14.8), (85, 14.3), (105, 13.9), (120, 14.3), (140, 15.0))
SQUARE = ((3, 2.6), (12, 3.2), (25, 3.2), (45, 2.85), (65, 2.7), (85, 2.6), (105, 2.6), (120, 2.8), (140, 2.8))
BUTT = ((113.0, 0.0), (127.5, 55.0))                               # the butt's line, back to front
BUTT_R = 7.0
# borders of the band (u, v), from the bow body to the toe
FB = ((13, 47), (18.5, 38.6), (27, 31.0), (39, 26.2), (55, 24.0), (72, 24.0), (89, 27.0), (104, 34.0), (114, 42.5), (122, 53.0))
BB = ((-50, -38), (-32, -14), (-14, 3.0), (4, 9.6), (28, 12.4), (54, 11.7), (78, 11.0), (92, 11.4), (102, 9.6), (108.5, 3.5), (110, -8))
GROOVE_R, GROOVE_H = 1.0, 0.7                                      # the machined line along the borders: 2 mm ball, 0.7 deep
KN = {"ball_r": 1.5, "pitch": 3.9, "depth": 0.95, "deg": 38.0, "inset": 1.6, "wood_left": 0.9}
OFFS = tuple(-0.5 + i / 16 for i in range(16))
WINDOWS = ((37.0, 48.5, 6.0, 28.0), (65.0, 82.0, 6.0, 28.0))       # pockets from the inside, 5 deep; a third one in the toe
DEEPER = 2.0                                                       # under the band and in the toe they go this much deeper
LEVER_RIM = 3.5                                                    # no wood closer than this to the thumb lever's opening


def curve(p, n=500):
    p = np.array(p, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.5)]
    return make_interp_spline(d, p, k=3)(np.linspace(0, d[-1], n))


def blend(pts, col, u0=8.0, u1=24.0):
    """today's line down to u0, from there into the new one (u1)"""
    p = np.array(pts, float)
    new, old = make_interp_spline(p[:, 0], p[:, 1], k=3), O2._grip()[col]
    lo = np.array(OLD_GRIP)[:, 0].max()

    def f(u):
        u = np.asarray(u, float)
        w = np.clip((u - u0) / (u1 - u0), 0, 1)
        w = w * w * (3 - 2 * w)
        return old(np.minimum(u, lo)) * (1 - w) + np.where(u > 3, new(np.maximum(u, 3)), 0) * w
    return f


OLD_GRIP = O2.DIM["grip"]
V0, V1, HB, SQ = blend(BACK, 0, 27, 44), blend(FRONT, 1, 6, 28), blend(HALF, 2, 27, 44), blend(SQUARE, 3, 27, 44)
_b0, _b1 = np.array(BUTT)
_bt = (_b1 - _b0) / np.linalg.norm(_b1 - _b0)
_bn = np.array([_bt[1], -_bt[0]]) if _bt[1] > 0 else -np.array([_bt[1], -_bt[0]])    # out of the butt, down the grip


def oval(u, v, y):
    a, c = (V1(u) - V0(u)) / 2, (V1(u) + V0(u)) / 2
    n = SQ(u)
    return ((np.abs(v - c) / a) ** n + (np.abs(y) / HB(u)) ** n + 1e-12) ** (1 / n) - 1


def field(p):
    """Signed, about in mm: under 0 inside the grip."""
    u, v, y = np.asarray(p, float).T
    e = 0.05
    g = oval(u, v, y)
    gr = np.stack([oval(u + e, v, y) - oval(u - e, v, y), oval(u, v + e, y) - oval(u, v - e, y), oval(u, v, y + e) - oval(u, v, y - e)]) / (2 * e)
    d1 = g / np.maximum(np.linalg.norm(gr, axis=0), 0.02)
    d2 = (u - _b0[0]) * _bn[0] + (v - _b0[1]) * _bn[1]
    r = BUTT_R
    return np.minimum(np.maximum(d1 + r, d2 + r), 0) + np.hypot(np.maximum(d1 + r, 0), np.maximum(d2 + r, 0)) - r


def height(uv):
    """y of the smooth grip over (u, v)"""
    lo, hi = np.zeros(len(uv)), np.full(len(uv), 25.0)
    for _ in range(22):
        m = (lo + hi) / 2
        i = field(np.c_[uv, m]) < 0
        lo, hi = np.where(i, m, lo), np.where(i, hi, m)
    return (lo + hi) / 2


def girth(u):
    t = np.linspace(0, 2 * math.pi, 1441)
    n, a, b = float(SQ(u)), float(V1(u) - V0(u)) / 2, float(HB(u))
    k = (abs(np.cos(t)) ** n + abs(np.sin(t)) ** n) ** (-1 / n)
    return float(np.hypot(np.diff(a * k * np.cos(t)), np.diff(b * k * np.sin(t))).sum())


def side_at(y, u0=-26.0):
    """Side view of the grip cut at height y, frame B."""
    us = np.linspace(u0, 136, 330)
    n, a, c = SQ(us), (V1(us) - V0(us)) / 2, (V1(us) + V0(us)) / 2
    k = np.maximum(0, 1 - (abs(y) / HB(us)) ** n) ** (1 / n)
    q = Polygon([*zip(us, c - a * k), *zip(us[::-1], (c + a * k)[::-1])]).buffer(0)
    far = Polygon([*(_b0 - _bt * 80), *(_b0 - _bt * 80)][:0] or [tuple(_b0 - _bt * 80), tuple(_b1 + _bt * 80), tuple(_b1 + _bt * 80 - _bn * 300), tuple(_b0 - _bt * 80 - _bn * 300)])
    q = q.intersection(far)
    return shapely.transform(q, xz)


def xz(p):
    p = np.asarray(p, float)
    return np.asarray(I.W0) + p[:, :1] * I.AX + p[:, 1:2] * I.NRM


UVI = np.linalg.inv(np.array([I.AX, I.NRM]).T)
uv = lambda p: (np.asarray(p, float) - np.asarray(I.W0)) @ UVI.T
O2.grip_side = side_at                                             # bone and core of links.py follow the new outline
D["screws_uv"] = SCREWS
for f in (L.bone, L.front_corner, L.core, L.neck):
    f.cache_clear()


def windows():
    toe = shapely.transform(side_at(6.7), uv).buffer(-6.5).intersection(box(98.5, -10, 140, 80))
    r = D["bone_window_r"]
    return [shapely.transform(q.buffer(-r, 32).buffer(r, 32), xz) for q in [box(a, c, b, d) for a, b, c, d in WINDOWS] + [toe]]


L.bone_windows = windows


# ---------------------------------------------------------------- solids
def man(m):
    m = trimesh.Trimesh(m.vertices, m.faces, process=False)
    m.merge_vertices(digits_vertex=5)
    k = mf.Manifold(mf.Mesh64(vert_properties=np.asarray(m.vertices, float), tri_verts=np.asarray(m.faces, np.uint64)))
    assert k.status() == mf.Error.NoError, k.status()
    return k


def tri(k):
    q = k.to_mesh64()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts).astype(np.int64), process=False)


def old(n):
    return man(trimesh.load(OLD + n + ".stl"))



def plate(g, y0, y1, side=1):
    """extrusion of a side-view polygon (frame B) from |y| y0 to y1, on the side given"""
    out = mf.Manifold()
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "Polygon" or q.area < 1e-3:
            continue
        q = shapely.geometry.polygon.orient(q.simplify(0.002))
        rings = [np.array(r.coords[:-1]) for r in [q.exterior, *q.interiors]]
        k = mf.CrossSection(rings, mf.FillRule.EvenOdd).extrude(abs(y1 - y0))
        k = k.transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], float)).translate([0, abs(y1 - y0) + min(y0, y1), 0])      # (x, z, h) -> (x, -h, z)
        out = out + (k if side > 0 else k.mirror([0, 1, 0]))
    return out


def grip_solid(h=0.6):
    """the implicit grip as a mesh: contour, then every point set on the surface"""
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy
    lo, hi = np.array([-27.0, -52.0, -27.6]), np.array([134.0, 66.0, 27.6])
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    f = np.empty(n[::-1], np.float32)
    U, V = np.meshgrid(ax[0], ax[1])
    for k, y in enumerate(ax[2]):
        f[k] = field(np.c_[U.ravel(), V.ravel(), np.full(U.size, y)]).reshape(U.shape)
    f = np.maximum(f, (-26.0 - ax[0])[None, None, :])              # closed at the top, inside the bow body
    im = vtk.vtkImageData()
    im.SetDimensions(*n), im.SetSpacing(h, h, h), im.SetOrigin(*lo)
    im.GetPointData().SetScalars(numpy_to_vtk(f.ravel(), deep=True))
    c = vtk.vtkFlyingEdges3D()
    c.SetInputData(im), c.SetValue(0, 0.0), c.ComputeNormalsOff(), c.Update()
    o = c.GetOutput()
    p = vtk_to_numpy(o.GetPoints().GetData()).astype(float)
    t = vtk_to_numpy(o.GetPolys().GetConnectivityArray()).reshape(-1, 3).astype(np.int64)
    s = p[:, 0] > -25.5
    for _ in range(4):
        q = p[s]
        d = field(q)
        g = np.stack([(field(q + e) - field(q - e)) / 0.04 for e in np.eye(3) * 0.02], 1)
        p[s] = q - np.clip(d / np.maximum((g * g).sum(1), 0.05), -0.3, 0.3)[:, None] * g
    b = xz(p[:, :2])
    m = trimesh.Trimesh(np.c_[b[:, 0], p[:, 2], b[:, 1]], t, process=False)
    if m.volume < 0:
        m.invert()
    return man(m).simplify(0.0015)


def leaves(s):
    """[finger side, back] of the wood as (u, v) polygons; s side. Left, the metal of the band runs round the thumb lever."""
    f, b = curve(FB), curve(BB)
    F = Polygon([*f, (f[-1, 0], 90), (-90, 90), (-90, f[0, 1])]).buffer(0)
    B = Polygon([*b, (b[-1, 0], -90), (-90, -90), (-90, b[0, 1])]).buffer(0)
    out = []
    for q in (F, B):
        if s > 0:
            lev = shapely.transform(L.wood_window(1).intersection(L.lever_way(6.0)).union(L.circ(L.TAB + (0, -4.0), 11.0)), uv).buffer(LEVER_RIM)
            q2 = q.difference(lev).buffer(-1.5, 32).buffer(1.5, 32) if q is F else q
            q = unary_union([g for g in getattr(q2, "geoms", [q2]) if g.area > 40])
        out.append(q)
    return out


def tube(line, y, r, up):
    """a ball of radius r run along the points (x, z), its middle up above the surface height y"""
    p = np.c_[line[:, 0], y + up, line[:, 1]]
    a = np.linspace(0, 2 * math.pi, 20, endpoint=False)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.c_[-t[:, 1], np.zeros(len(t)), t[:, 0]]
    v = p[:, None] + r * (np.cos(a)[None, :, None] * n[:, None] + np.sin(a)[None, :, None] * np.array([0, 1.0, 0]))
    N, M_ = len(p), len(a)
    v = np.vstack([v.reshape(-1, 3), p[0], p[-1]])
    i, j = np.meshgrid(np.arange(N - 1), np.arange(M_), indexing="ij")
    A, B, C, E = (i * M_ + j).ravel(), (i * M_ + (j + 1) % M_).ravel(), ((i + 1) * M_ + j).ravel(), ((i + 1) * M_ + (j + 1) % M_).ravel()
    k = np.arange(M_)
    f = np.vstack([np.c_[A, B, C], np.c_[B, E, C], np.c_[np.full(M_, N * M_), (k + 1) % M_, k], np.c_[np.full(M_, N * M_ + 1), (N - 1) * M_ + k, (N - 1) * M_ + (k + 1) % M_]])
    m = trimesh.Trimesh(v, f, process=False)
    if m.volume < 0:
        m.invert()
    return man(m)


# ---------------------------------------------------------------- the knurl
def flow(k):
    """The knurl's own line, v over u: half the bend of the band's border, so that the rows run with the sweep. k 0 finger side, 1 back."""
    p = curve((FB, BB)[k])
    p = p[(p[:, 0] > -20) & (p[:, 0] < 108)]
    u = np.linspace(-20, 108, 60)
    i = np.argsort(p[:, 0])
    e = V1(u) if k == 0 else V0(u)
    w = np.interp(u, p[i, 0], p[i, 1]) * 0.5 + e * 0.5
    c = np.polynomial.Polynomial.fit(u, w, 5)
    lo, hi = c(-20.0), c(108.0)
    s0, s1 = c.deriv()(-20.0), c.deriv()(108.0)
    return lambda q: np.where(q < -20, lo + s0 * (q + 20), np.where(q > 108, hi + s1 * (q - 108), c(np.clip(q, -20, 108))))


def passes(p, k):
    """the two families' own coordinate at p (u, v), mm across the pass at its middle"""
    a = math.radians(KN["deg"])
    w = p[:, 1] - flow(k)(p[:, 0])
    return w * math.cos(a) - p[:, 0] * math.sin(a), w * math.cos(a) + p[:, 0] * math.sin(a)


def cutter(k, zone, s):
    """What the ball mill sweeps out over one field, as a solid: a net whose lines lie along both families of passes, its underside the passes' floor."""
    r, h, w, a = KN["ball_r"], KN["depth"], KN["pitch"], math.radians(KN["deg"])
    fl = flow(k)
    e = passes(np.array(zone.exterior.coords), k)
    ax = []
    for c in e:
        i = np.arange(math.floor(c.min() / w) - 1, math.ceil(c.max() / w) + 2)
        ax.append((i[:, None] * w + np.array(OFFS) * w).ravel())
    A, B = np.meshgrid(*ax, indexing="ij")
    A, B = A.ravel(), B.ravel()
    u = (B - A) / (2 * math.sin(a))
    p = np.c_[u, (A + B) / (2 * math.cos(a)) + fl(u)]
    near = shapely.dwithin(zone, shapely.points(p), 1.6)
    y = np.full(len(p), YO + 3.0)
    y[near] = np.maximum(height(p[near]), YO)
    t = np.where(shapely.contains_xy(zone, p[:, 0], p[:, 1]), 1, -1) * shapely.distance(zone.exterior, shapely.points(p))
    c = math.sqrt(r * r - (r - h) ** 2)
    deep = np.sqrt(r * r - np.clip(c - t, 0, r) ** 2) - (r - h)    # the ball stops at the border
    deep = np.minimum(deep, y - YO - KN["wood_left"])
    d = np.full(len(p), -0.6)
    for j, val in enumerate((A, B)):
        gu = -math.sin(a) * (1 if j == 0 else -1) - math.cos(a) * (fl(u + 0.05) - fl(u - 0.05)) / 0.1
        q = ((val + w / 2) % w - w / 2) / np.hypot(gu, math.cos(a))
        d = np.maximum(d, np.where(np.abs(q) < r, np.sqrt(np.maximum(r * r - q * q, 0)) - (r - deep), -0.6))
    lo, hi = y - np.maximum(d, -0.6), y + 3.0
    n, m = len(ax[0]), len(ax[1])
    b = xz(p)
    v = np.vstack([np.c_[b[:, 0], lo, b[:, 1]], np.c_[b[:, 0], hi, b[:, 1]]])
    I_, J = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    q0 = (I_ * m + J).ravel()
    q1, q2, q3 = q0 + m, q0 + m + 1, q0 + 1
    f = [np.c_[q0, q1, q2], np.c_[q0, q2, q3], np.c_[q0, q2, q1] + n * m, np.c_[q0, q3, q2] + n * m]
    rim = np.r_[np.arange(0, (n - 1) * m, m), np.arange((n - 1) * m, n * m - 1), np.arange(n * m - 1, m - 1, -m), np.arange(m - 1, 0, -1)]
    nx = np.roll(rim, -1)
    f += [np.c_[rim, rim + n * m, nx], np.c_[nx, rim + n * m, nx + n * m]]
    g = trimesh.Trimesh(v, np.vstack(f), process=False)
    if g.volume < 0:
        g.invert()
    k = mf.Manifold(mf.Mesh64(vert_properties=g.vertices, tri_verts=g.faces.astype(np.uint64)))
    assert k.status() == mf.Error.NoError, k.status()
    return (k if s > 0 else k.mirror([0, 1, 0])) ^ plate(shapely.transform(zone.buffer(0.1), xz), 0, 40, s)


def knurled(m, s, zones):
    for k, z in enumerate(zones):
        for q in getattr(z, "geoms", [z]):
            if q.area > 20:
                m = m - cutter(k, q, s)
    return m


# ---------------------------------------------------------------- the parts
def build(rough=False):
    t0 = time.time()
    say = lambda *a: print(round(time.time() - t0, 1), "s", *a, flush=True)
    G = grip_solid(0.8 if rough else 0.5)
    say("grip", G.num_tri(), round(G.volume()))
    under = plate(box(-420, -200, -200, ZT), 0, 40)
    under = under + under.mirror([0, 1, 0])
    out, zones = {}, {}
    cb = [plate(L.circ(c, D["screw_head_d"] / 2 + 0.3), YO, 40) for c in L.screw_at()]
    new_side = L.bone().intersection(shapely.transform(Polygon([(11.9, -60), (11.9, 80), (150, 80), (150, -60)]), xz))
    for s, n in ((1, "left"), (-1, "right")):
        lv = [shapely.transform(q, xz) for q in leaves(s)]
        outer = G ^ under ^ plate(box(-420, -200, -200, 100), YO, 40, s)
        for g in (L.wood_window(s), L.front_corner(0.0)):
            outer = outer - plate(g, YO - 1, 40, s)
        if s > 0:
            c = L.TAB
            outer = outer - mf.Manifold.sphere(D["scoop_r"], 160).translate([c[0], D["scoop_y"] + D["scoop_r"], c[1] - 4.0])
            for q in cb:
                outer = outer - q
        # the machined line between metal and wood
        tubes = []
        area = unary_union(lv).intersection(shapely.transform(Polygon([(-60, -60), (-60, 90), (150, 90), (150, -60)]), xz))
        for g in getattr(area, "geoms", [area]):
            e = np.array(g.exterior.coords)
            foot = side_at(5.5).intersection(O2.below(ZT - 0.2)).difference(L.front_corner(0.0))
            on = LineString(e).intersection(foot).intersection(shapely.transform(box(-60, -60, 114.5, 90), xz))      # it runs out before the toe
            for ln in getattr(on, "geoms", [on]):
                if ln.length < 8:
                    continue
                d = np.linspace(0, ln.length, int(ln.length / 0.8))
                q = np.array([ln.interpolate(k).coords[0] for k in d])
                e0, e1 = q[0] - q[1], q[-1] - q[-2]
                y = height(uv(q))
                y0, y1 = y[0] - y[1], y[-1] - y[-2]
                q = np.vstack([q[0] + e0 * 3, q[0] + e0 * 1.5, q, q[-1] + e1 * 1.5, q[-1] + e1 * 3])
                y = np.r_[y[0] + 3 * y0, y[0] + 1.5 * y0, y, y[-1] + 1.5 * y1, y[-1] + 3 * y1]
                tubes.append(tube(q, y * s, GROOVE_R, s * (GROOVE_R - GROOVE_H)))
                outer = outer - tubes[-1]
        W = plate(unary_union(lv), YO - 1, 40, s)
        wood = outer ^ W
        band = outer - W
        # bone: today's above u 12, new below
        keep = shapely.transform(Polygon([(-200, -300), (-200, 300), (12.0, 300), (12.0, 7), (27, 7), (27, -300)]), xz)
        b0 = old(f"bone {n}") ^ plate(keep, 0, 40, s)
        b1 = G ^ plate(new_side.buffer(1.0), YI, YO, s) ^ plate(shapely.transform(Polygon([(11.95, 6.9), (11.95, 90), (150, 90), (150, -60), (26.95, -60), (26.95, 6.9)]), xz), 0, 40, s)
        b1 = b1 - plate(L.front_corner(1.0), 0, 40, s)
        bone = b0 + b1 + (band + mf.Manifold())
        for t in tubes:
            bone = bone - t
        bone = bone - plate(unary_union([L.key_slot(), L.bar_slot()] + ([L.crank_window()] if s > 0 else [])), YI - 1, YO, s)
        for w in L.bone_windows():
            bone = bone - plate(w, YI - 1, YO, s)
            deep = w.buffer(-0.01).difference(unary_union(lv).buffer(2.0)).intersection(side_at(YO + 5.0).buffer(1.0)).buffer(-2.0, 32).buffer(2.0, 32)
            bone = bone - plate(deep, YI - 1, YO + DEEPER, s)
        for c in L.screw_at():
            bone = bone - plate(L.circ(c, D["screw_d"] / 2), YI - 1, 11.2 if s < 0 else 40, s)
        bone = bone - plate(L.circ(L.PV, D["lever_pin_d"] / 2), YI - 1, YO + 0.01, s)
        say(n, "bone", round(bone.volume()), "wood", round(wood.volume()), [round(p.volume()) for p in wood.decompose()])
        out[f"bone {n}"], out[f"wood {n}"] = big(bone), clean(wood)
        zones[n] = [Z.buffer(-KN["inset"] - 1.2, 32).buffer(1.2, 32) for Z in leaves(s)]
        arch = curve(((20, -20), (12.5, -4), (12, 3.5), (15.5, 9.5), (24, 14), (40, 18)))
        zones[n][1] = zones[n][1].intersection(Polygon([*arch, (140, 18), (140, -20)])).buffer(-1.5, 32).buffer(1.5, 32)
        # bow body and cheeks: the band goes on in the metal
        full, (f0, f1) = man(trimesh.load(ROOT + f"look/full_{n}.stl")), D["cheek_floor"]
        back = shapely.transform(leaves(-1)[1], xz)
        whole = tri(full)
        border = back.intersection(L.cheek_side())
        border = unary_union([border.buffer(-2, 32).buffer(2, 32), border.intersection(O2.below(-19))])      # his cutter's corner
        P = plate(border, f1, 60, s) + plate(border.intersection(L.cheek_deep()), f0, 60, s)
        c1, b2 = full ^ P, full - P
        ln = LineString(np.array(border.exterior.coords)).intersection(box(-330, -23.6, -236, 20))
        ln = shapely.line_merge(ln) if ln.geom_type != "LineString" else ln
        for g in getattr(ln, "geoms", [ln]):
            q = np.array([g.interpolate(k).coords[0] for k in np.arange(0, g.length, 0.8)])
            y = outside(whole, q, s)
            q, y = q[y > 12], y[y > 12]
            if len(q) > 6:
                t = tube(q, y * s, GROOVE_R, s * (GROOVE_R - GROOVE_H))
                c1, b2 = c1 - t, b2 - t
        c1, b2 = clean(c1, 60), big(b2)
        out[f"cheek {n}"], out[f"body {n}"] = c1, b2
        say(n, "cheek", round(c1.volume()), "body", round(b2.volume()), "of", round(full.volume()))
    core = G ^ (plate(L.core(), 0, HC) + plate(L.core(), 0, HC, -1))
    for c in L.screw_at():
        core = core - (lambda q: q + q.mirror([0, 1, 0]))(plate(L.circ(c, D["spacer_d"] / 2 + 0.15), 0, HC + 1))
    q = plate(L.circ(L.PV, D["lever_pin_d"] / 2 + 0.2), 0, HC + 1)
    out["core"] = big(core - (q + q.mirror([0, 1, 0])))
    # third screw and spacer moved along the grip
    d = np.array(I.g(*SCREWS[2])) - np.array(I.g(99.0, 17.5))
    for n in ("clamp screw 3", "spacer 3"):
        out[n] = old(n).translate([d[0], 0, d[1]])
    say("done")
    return out, zones


def outside(m, q, s):
    """|y| of a mesh's outer face over the points q (x, z)"""
    t = m.triangles[m.face_normals[:, 1] * s > 0.05]
    A, B, C = (t[:, i][:, [0, 2]] for i in range(3))
    d = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])
    out = np.zeros(len(q))
    for i, p in enumerate(q):
        b = ((p[0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (p[1] - A[:, 1]) * (C[:, 0] - A[:, 0])) / d
        c = ((B[:, 0] - A[:, 0]) * (p[1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (p[0] - A[:, 0])) / d
        k = (b >= -1e-9) & (c >= -1e-9) & (b + c <= 1 + 1e-9)
        out[i] = (s * (t[k, 0, 1] * (1 - b[k] - c[k]) + t[k, 1, 1] * b[k] + t[k, 2, 1] * c[k])).max() if k.any() else 0
    return out


def big(k):
    return max(k.decompose(), key=lambda q: q.volume())


def clean(k, least=30.0):
    p = [q for q in k.decompose() if q.volume() > least]
    return mf.Manifold.compose(p)


def main(rough):
    import bodies as S
    import knurl  # noqa: F401  this folder's, before bake.py looks for option 5's
    sys.path.insert(0, "C:/PX2work/scratch/handle_3d/build")
    import bake as B
    out, zones = build(rough)
    shade = B.shade

    def smooth(v, f, **k):
        """the grip's own normals where a point lies on its surface, so that the polished metal shows no facets"""
        P, N, I_ = shade(v, f, **k)
        q = np.c_[uv(P[:, [0, 2]]), P[:, 1]]
        i = np.flatnonzero((q[:, 0] > -20) & (np.abs(q[:, 1]) < 70))
        i = i[np.abs(field(q[i])) < 0.02]
        g = np.stack([field(q[i] + e) - field(q[i] - e) for e in np.eye(3) * 0.02], 1)
        w = g[:, :1] * I.AX + g[:, 1:2] * I.NRM
        g = trimesh.unitize(np.c_[w[:, 0], g[:, 2], w[:, 1]] + 1e-12)
        o = (g * N[i]).sum(1) > 0.88
        N[i[o]] = g[o]
        return P, N, I_
    label = {"body": "bow body", "cheek": "wood cheek", "bone": "metal bone", "core": "middle wood", "wood": "wood grip", "spacer": "spacer", "clamp": "black screw"}
    ap = {**B.APART, "wood left": 86, "wood right": -78, "body left": 60, "body right": -60, "cheek left": 84, "cheek right": -84}
    rec, vol = [], {}
    for n, k in out.items():
        vol[n] = k.volume()
        tri(k.simplify(0.002)).export(OUT + f"{n}.stl")
        k2 = clean(knurled(k, 1 if n.endswith("left") else -1, zones[n.split()[1]]), 5) if n.startswith("wood") else k
        v, f = B.arrays(k2.simplify(0.005 if n.startswith("wood") else 0.005))
        m, g = S.PARTS[n]
        B.shade = smooth if n.startswith(("bone", "wood", "core")) else shade
        rec.append(B.record(label[n.split()[0]], {"al7075": "al", "screw": "screw", "wood": "wood"}[m], g, v, f, id=n, apart=ap.get(n, 0), set="A", **({"body": 1} if n.startswith(("body", "cheek")) else {})))
        print(f"{n:14s} {vol[n]:9.0f} mm3 {vol[n] * S.RHO[m]:6.1f} g  {len(f)} triangles", flush=True)
    json.dump({n: v for n, v in vol.items()}, open(ROOT + "look/volumes.json", "w"))
    json.dump(rec, open(ROOT + "result/handle.json", "w"))
    base = json.load(open("C:/PX2work/scratch/handle_3d/page_v2/parts.json"))
    mine = {r["id"]: {**r, "set": "new"} for r in rec}
    allr = [mine.get(r["id"], r) if r.get("set") == "new" else r for r in base if r.get("set") != "before"]
    open(ROOT + "page/parts.json", "w").write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in allr) + "\n]\n")


if __name__ == "__main__":
    main("draft" in sys.argv)
