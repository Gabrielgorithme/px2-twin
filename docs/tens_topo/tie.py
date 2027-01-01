"""TENS-TOPO: Fusion's shape B (fusion/outcome_02) drawn again so that it can be milled: slim arms, the thin tie across the front, the small nose free in the window, and the arm's root in one smooth curve.

    python -m docs.tens_topo.tie [name]      -> result/Tensioner_<name>.step
His mount and his top face (z 23) stay. Same tools as slim.py. Frame B, mm; +y half, mirrored about y -0.05."""
from __future__ import annotations

import sys

import gmsh
import numpy as np

from docs.tens_topo import slim as L

B, S, YM, XS, YS, C1, R1, Z_MID = L.B, L.S, L.YM, L.XS, L.YS, L.C1, L.R1, L.Z_MID
XF, TOP, XN = -202.6, 23.0, -208.0                               # the tie's front; the top face; ahead of XN his middle is not used
BASE = dict(L.BASE, turn=42.0, rx=-214.5, ryt=12.6, soft=4.0, R2=11.0, nose=14.0, under=9.0, s1=6.0, s_lean=40.0, t1=10.0, t2=8.0, blend=12.0, root=(-213.5, 2.6), rr=1.6, rf=4.0, tie=2.5, tie_h=4.5, tip=-208.5, tr=0.9, tu=1.5, wch=0.6, up=0.7, up_lean=14.0, up_r=10.0, y_up=10.1, s2=2.0, least=10.0, from_y=16.0)
NAMES = {"tie": {}, "open": dict(nose=13.5, root=(-216.5, 4.0), rr=2.2, tip=-209.5, tr=1.2, t2=6.5, tie_h=4.95, tu=1.2)}


def unit(v):
    return v / np.hypot(*v)


def front(g):
    """The arm's front edge, one straight line from the window's root to the boss: a point on it, its direction, the normal away from the arm."""
    p = np.array(g["root"])
    q = L.touch(S, g["t2"], p, side=1)[0]
    d = unit(q - p)
    n = np.array([d[1], -d[0]])
    return p, d, n


def blend(p, d, n, r, rb):
    """Hollow arc rb between the line (p, d), n pointing away from the metal, and the boss of radius r: end on the line, centre, end on the boss."""
    h = rb - (S - p) @ n                                           # how far the centre lies beyond S along n
    c = S + h * n - np.sqrt((r + rb) ** 2 - h**2) * d
    return c - rb * n, c, S + r * unit(c - S)


def outline(g):
    """From the mount's side along the rear edge, round the boss, back along the front edge, down the tie's front to the middle."""
    start = np.array([XS, C1[1] - np.sqrt(R1**2 - (XS - C1[0]) ** 2)])
    c2 = start + (C1 - start) * g["R2"] / R1
    a, q = L.touch(c2, g["R2"], S, g["t1"], side=-1)
    d = unit(q - a)
    e1, k1, b1 = blend(a, d, np.array([-d[1], d[0]]), g["nose"], g["blend"])
    p, d2, n2 = front(g)
    e2, k2, b2 = blend(p, d2, n2, g["nose"], g["blend"])
    far = 2 * S - S - g["nose"] * unit(unit(b1 - S) + unit(b2 - S))
    F = p + d2 * (XF - p[0]) / d2[0]                               # where the front edge meets the tie's front
    u, v = d2, np.array([0.0, -1.0])
    h = np.arccos(u @ v) / 2
    k, c = g["rf"] / np.tan(h), F + unit(u + v) * g["rf"] / np.sin(h)
    return [("arc", start, c2, a), ("line", a, e1), ("arc", e1, k1, b1), ("arc", b1, S, far), ("arc", far, S, b2), ("arc", b2, k2, e2), ("line", e2, F + k * u), ("arc", F + k * u, c, F + k * v),
            ("line", F + k * v, np.array([XF, YM])), ("line", np.array([XF, YM]), np.array([XN, YM])), ("line", np.array([XN, YM]), np.array([XN, YS])), ("line", np.array([XN, YS]), np.array([XS, YS])), ("line", np.array([XS, YS]), start)], F + k * u


def grown(pts, by):
    """A closed outline of rounded corners, every side moved outwards by `by` (r 0 corners stay on y YM's side: they lie outside the half)."""
    P = np.array([q[:2] for q in pts], float)
    x, y = P.T
    turn = np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
    out = []
    for i, (_, _, r) in enumerate(pts):
        a, b = unit(P[i] - P[i - 1]), unit(P[(i + 1) % len(P)] - P[i])
        na, nb = (turn * np.array([v[1], -v[0]]) for v in (a, b))
        m = np.linalg.solve(np.array([na, nb]), [P[i] @ na + by, P[i] @ nb + by])
        hollow = turn * (a[0] * b[1] - a[1] * b[0]) < 0            # a corner of metal standing into the window
        out.append((*m, r and (r - by if hollow else r + by)))
    return out


def window(occ, g):
    """The cutters for the window: upright walls; the same with the top edge's 45 degree break at z 23."""
    p, d, _ = front(g)
    xr = XF - g["tie"]
    F = p + d * (xr - p[0]) / d[0]
    pts = [(xr, YM - 5, 0.0), (*F, g["rf"] - 1.5), (*p, g["rr"]), (g["tip"], p[1], g["tr"]), (g["tip"], YM - 5, 0.0)]
    ch = g["wch"]
    plain = L.prism(occ, L.rounded(pts), 0.0, TOP + 5)
    deep = L.prism(occ, L.rounded(pts), 0.0, TOP)
    wide = L.prism(occ, L.rounded(grown(pts, ch)), TOP - ch, TOP + 5)
    occ.synchronize()
    low = [f for f in gmsh.model.getBoundary(wide, oriented=False) if abs(gmsh.model.getBoundingBox(*f)[5] - (TOP - ch)) < 1e-4]
    e = [t for _, t in gmsh.model.getBoundary(low, oriented=False)]
    wide = occ.chamfer([wide[0][1]], e, [low[0][1]] * len(e), [ch], removeVolume=True)
    return plain, B.fuse(occ, deep + wide)


def above(occ, g):
    """What is milled away above the top: z 23 inside y y_up (the bolt holder's foot), from there one smooth rise of `up`."""
    t = np.radians(g["up_lean"])
    r, up = g["up_r"], g["up"]
    h = r * (1 - np.cos(t))
    k = (up - 2 * h) / np.tan(t)
    if k < 0:
        raise ValueError("rise: rounds too large")
    y0 = g["y_up"]
    b = (y0 + r * np.sin(t), TOP + h)
    c = (b[0] + k, TOP + up - h)
    d = (c[0] + r * np.sin(t), TOP + up)
    pt = lambda y, z: occ.addPoint(-232.0, y, z)  # noqa: E731
    q = [pt(YM - 5, TOP), pt(y0, TOP), pt(*b), pt(*c), pt(*d), pt(d[0], 30.0), pt(YM - 5, 30.0)]
    e = [occ.addLine(q[0], q[1]), occ.addCircleArc(q[1], pt(y0, TOP + r), q[2]), occ.addLine(q[2], q[3]), occ.addCircleArc(q[3], pt(d[0], TOP + up - r), q[4]), occ.addLine(q[4], q[5]), occ.addLine(q[5], q[6]), occ.addLine(q[6], q[0])]
    return [v for v in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(e)]))], 75.0, 0, 0) if v[0] == 3]


def under_tie(occ, g, end):
    """What is milled away below the tie, up to the arm's front edge, with a round tu where it meets the arm."""
    p, d, n = front(g)
    z = TOP - g["tie_h"]
    b = end
    a = p + d * (XN + 0.5 - p[0]) / d[0]
    pts = [(*a, 0.0), (*b, 0.0), (*(b + 14 * n), 0.0), (-190.0, YM - 5, 0.0), (a[0], YM - 5, 0.0)]
    t = L.prism(occ, L.rounded(pts), 0.0, z)
    occ.synchronize()
    e = [q[1] for q in gmsh.model.getBoundary(gmsh.model.getBoundary(t, oriented=False), combined=False, oriented=False)]
    for q in sorted(set(e)):
        x = np.array(gmsh.model.getValue(1, q, [np.mean(gmsh.model.getParametrizationBounds(1, q))]))
        if abs(x[2] - z) < 1e-4 and abs((x[:2] - p) @ n) < 1e-4:
            return occ.fillet([t[0][1]], [q], [g["tu"]], removeVolume=True)
    raise RuntimeError("the edge under the tie was not found")


def in_window(x, g):
    """Is this edge of the top the window's (behind the tie's front, inside the arm's front edge)?"""
    p, d, n = front(g)
    return x[0] < XF - 0.3 and (np.array(x[:2]) - p) @ n > -0.05 and x[1] < p[1] + d[1] * (XF - 0.3 - p[0]) / d[0] + 0.5


def body(occ, g):
    box = lambda x0, y0, z0, x1, y1, z1: (3, occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))  # noqa: E731
    old = occ.intersect(B.bar(occ), [box(-260, YM, 0, -170, 60, 40)])[0]
    old = occ.cut(old, [box(XS, YS, 0, -165, 62, 40), box(XN, YM - 1, 0, -165, 62, 40)])[0]
    seg, end = outline(g)
    z = g["under"]
    hi = TOP + g["up"]
    full = L.prism(occ, seg, 9.0, hi)
    if g["up"]:
        full = occ.cut(full, above(occ, g))[0]
    full2 = occ.cut(occ.copy(full), L.turned(occ, g["step"], 19.0, hi, g["s1"], g["s2"], g["s_lean"], hi + 1.0))[0]
    occ.synchronize()
    print("top step", [round(occ.getMass(*v)) for v in full2], flush=True)
    full2 = [max(full2, key=lambda v: occ.getMass(*v))]
    arm = occ.intersect(full2, [box(XS - 1, YS, 0, -165, 62, 30)])[0]
    if z > 9.0:
        arm = occ.cut(arm, L.turned(occ, g["cone"], 9.0, z, 2.0, 4.0, 45.0, 0.0, 70.0))[0]
    low = L.ramp(occ, g["ry"], z, g["r1"], g["r2"], g["lean"])
    t = occ.copy(low)
    occ.translate(t, -30, 0, 0)
    occ.translate(t, 0, g["ryt"] - g["ry"], 0)
    occ.rotate(t, g["rx"], g["ryt"], 0, 0, 0, 1, np.radians(g["turn"]))
    arm = occ.cut(arm, occ.intersect(low, t)[0])[0]
    cut = occ.intersect(occ.copy(old), [box(XS, YS - 0.01, 0, XN, YS, 40)])[0]
    sec = L.face_at(occ, cut, YS)
    occ.remove(cut, recursive=True)
    mid = occ.intersect(occ.copy(full), [e for e in occ.extrude(sec, 0, 17.0 - YS, 0) if e[0] == 3])[0]
    fr = occ.intersect(full, [box(XN - 2, YM - 1, Z_MID, -190, g["ry"] + 0.5, TOP)])[0]
    new = B.fuse(occ, arm + mid + fr)
    occ.synchronize()
    if len(new) != 1:
        raise RuntimeError(f"new part in {[(round(occ.getMass(*v), 2), np.round(occ.getBoundingBox(*v), 1).tolist()) for v in new]}")
    w0, w1 = window(occ, g)
    u = under_tie(occ, g, end)
    new = occ.cut(new, w0 + occ.copy(u))[0]
    occ.synchronize()
    L.YS = YM                                                     # its edge break runs on to the middle
    r = L.rims(new[0][1], True)
    L.YS = YS
    r = [q for q in r if q[3][1] > YS + 1e-3 or q[3][0] > XN + 0.01]
    if g.get("probe"):
        for q in r:
            try:
                occ.chamfer([new[0][1]], [q[0]], [q[2]], [g["ch"]], removeVolume=False); k = "ok"
            except Exception as e:  # noqa: BLE001
                k = "NO"
            b = gmsh.model.getBoundingBox(1, q[0])
            print("edge", k, np.round(b, 2).tolist(), q[3], flush=True)
    new = occ.chamfer([new[0][1]], [q[0] for q in r], [q[2] for q in r], [g["wch"] if in_window(q[3], g) else g["ch"] for q in r], removeVolume=True)
    old = occ.cut(old, w1 + u)[0]
    old = [v for v in old if occ.getMass(*v) > 1.0]
    root = lambda: [box(-212.0, YM - 1, 0, -165, g["from_y"], 40)]  # noqa: E731
    far = occ.cut(occ.copy(new), root())[0]
    new = occ.intersect(new, root())[0]
    occ.synchronize()
    if len(far) != 1:
        raise RuntimeError(f"arm in {len(far)} pieces")
    c = L.creases(far[0][1], g["least"]) if g["soft"] else []
    if c:
        far = occ.fillet([far[0][1]], c, [g["soft"]], removeVolume=True)
        occ.synchronize()
    r = [q for q in L.rims(far[0][1], False) if abs(q[3][1] - g["from_y"]) > 1e-3 and q[3][0] != -212.0 and q[3][1] > 9.01 and (q[3][2] < 17.5 or q[3][0] < -213.0) and not (q[3][1] < g["from_y"] and q[3][0] > -214.5)]
    if g.get("probe"):
        for q in r:
            try:
                occ.chamfer([far[0][1]], [q[0]], [q[2]], [g["cw"], g["ct"]], removeVolume=False); k = "ok"
            except Exception as e:  # noqa: BLE001
                k = "NO"
            print("edge", k, np.round(gmsh.model.getBoundingBox(1, q[0]), 2).tolist(), q[3], flush=True)
    far = occ.chamfer([far[0][1]], [q[0] for q in r], [q[2] for q in r], [g["cw"], g["ct"]] * len(r), removeVolume=True)
    w = occ.fuse(old, new + far)[0]
    occ.synchronize()
    return w


def main(name):
    keep = L.BASE, L.NAMES, L.body
    L.BASE, L.NAMES, L.body = BASE, NAMES, body
    try:
        L.main(name)
    finally:
        L.BASE, L.NAMES, L.body = keep


if __name__ == "__main__":
    for q in sys.argv[1:] or ["tie"]:
        main(q)
