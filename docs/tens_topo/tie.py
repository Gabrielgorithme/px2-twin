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
U = np.array([0.75328863, 0.65769008]) / np.hypot(0.75328863, 0.65769008)                            # the cable's pull from above (knob_look/model.py D), 41 degrees: almost along the arm
W = np.array([-U[1], U[0]])
# The arm's end, not round: corners (along the pull, across it: + is the rear edge's side, rounding radius) from the knob's axis; "rear" / "front": on that edge's own line.
# tie's contact solve: round the bore the force runs in the two shoulders on the arm's side, the seat presses on the front half, the flanks carry least: wide where it joins the arm, drawn in beside the knob.
ENDS = {"drop": dict(s1=5.0, t1=11.5, t2=9.0, end=[(3.0, "rear", 12.0), (22.0, 0.0, 4.5), (1.5, -13.6, 12.0), (-16.0, "front", 30.0)]),
        "facet": dict(s1=5.0, t1=11.5, t2=9.0, end=[(0.0, "rear", 5.0), (13.5, 7.8, 3.0), (13.5, -7.8, 3.0), (0.5, -13.2, 5.0), (-16.0, "front", 30.0)]),
        "horn": dict(s1=5.0, step=18.0, tip=-208.1, t1=11.3, t2=11.3, rf=7.0, end=[(7.0, "rear", 13.0), (22.0, "front", 3.5)])}
BLADE = dict(s1=5.0, t1=12.5, t2=12.5, root=(-209.5, 5.6), rr=1.6, tie=3.2, rf=5.0, step=16.0, ch=1.6, wch=0.6, lean=33.0, r1=6.0, r2=6.0)
ENDS |= {"blade": dict(BLADE, cuts=[("mount", 13.5, 5.0), ("bridge", 15.5, 4.0)], last=5.0),
         "chisel": dict(BLADE, cuts=[("other arm", 14.0, 5.0)], last=5.0)}
# Gabriel's pick of Fusion's tips (tip/fusion/tip_02), drawn with one cubic curve: control points (along the pull, across it) from the knob's axis, between the arm's two straight edges, so that the curvature is continuous.
# `low`: the same at z 9; between them, up to z `flank`, one straight-ruled flank: the underside is a slim keel and the swell flares out of it. tilt: how far the flank goes in along the straight arm.
ENDS["swell"] = dict(up=0.0, soft=3.0, s1=8.0, s2=4.0, s_lean=46.0, step=15.5, t1=13.0, t2=9.0, root=(-209.5, 5.6), rr=1.6, xf=-201.4, tie=3.0, rf=5.0, ch=1.0, wch=0.6, flank=15.0, tilt=2.2, join=(-20.0, -17.5, -15.0),
                     curve=[(-8, 13.9), (0, 12.9), (7.8, 8.0), (12.9, 2.5), (12.9, -2.5), (7.8, -8.0), (0, -13.2), (-8, -14.3)],
                     low=[(-8, 9.6), (0, 9.9), (6.4, 6.9), (10.9, 2.1), (10.9, -2.1), (6.4, -6.9), (0, -10.1), (-8, -10.4)])
NAMES = {"tie": {}, "open": dict(nose=13.5, root=(-216.5, 4.0), rr=2.2, tip=-209.5, tr=1.2, t2=6.5, tie_h=4.95, tu=1.2), **ENDS}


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
    if "curve" in g:
        return swell(g, start, c2, a, d)
    if "end" in g or "cuts" in g:
        return pointed(g, start, c2, a, d)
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


def rear(g):
    start = np.array([XS, C1[1] - np.sqrt(R1**2 - (XS - C1[0]) ** 2)])
    a, q = L.touch(start + (C1 - start) * g["R2"] / R1, g["R2"], S, g["t1"], side=-1)
    return a, unit(q - a)


def controls(g, k=0.0):
    """The tip's control points; k 0: the outline, 1: at z 9."""
    a, d = rear(g)
    p, d2, n2 = front(g)
    n1 = np.array([-d[1], d[0]])
    on = lambda q, v, u: q + v * (u - (q - S) @ U) / (v @ U)  # noqa: E731
    mid = (1 - k) * np.array(g["curve"], float) + k * np.array(g["low"], float)
    return [on(a, d, u) - k * g["tilt"] * n1 for u in g["join"]] + [S + u * U + w * W for u, w in mid] + [on(p, d2, u) - k * g["tilt"] * n2 for u in g["join"][::-1]]


def swell(g, start, c2, a, d):
    """The outline with the swelling tip."""
    c, (p, d2, _) = controls(g), front(g)
    F = p + d2 * (XF - p[0]) / d2[0]
    u, v = d2 * -1, np.array([0.0, -1.0])
    h = np.arccos(-u @ v) / 2                                      # the corner between the arm's front edge and the tie's front, hollow side ahead
    k, m = g["rf"] / np.tan(h), F + unit(-u + v) * g["rf"] / np.sin(h)
    e0, e1 = F - k * u, F + k * v
    return [("arc", start, c2, a), ("line", a, c[0]), ("spline", c[0], c, c[-1]), ("line", c[-1], e0), ("arc", e0, m, e1), ("line", e1, np.array([XF, YM])), ("line", np.array([XF, YM]), np.array([XN, YM])),
            ("line", np.array([XN, YM]), np.array([XN, YS])), ("line", np.array([XN, YS]), np.array([XS, YS])), ("line", np.array([XS, YS]), start)], e0


def flank(occ, g):
    """What is milled away from below beside the keel: all that lies outside the ruled body through the outline at z `flank` and the keel's at z 9."""
    d, d2 = rear(g)[1], front(g)[1]
    wires = []
    for z in (7.0, g["flank"] + 2.0):
        c = controls(g, (g["flank"] - z) / (g["flank"] - 9.0))
        q = [c[0] - 30 * d, *c, c[-1] - 30 * d2]
        t = [occ.addPoint(*x, z) for x in q]
        wires.append(occ.addCurveLoop([occ.addLine(t[0], t[1]), occ.addBSpline(t[1:-1], degree=3), occ.addLine(t[-2], t[-1]), occ.addLine(t[-1], t[0])]))
    keel = [v for v in occ.addThruSections(wires, makeSolid=True, makeRuled=True) if v[0] == 3]
    return occ.cut([(3, occ.addBox(-221.0, 9.0, 8.0, 56.0, 55.0, g["flank"] - 8.0 + 1e-3))], keel)[0]


def pointed(g, start, c2, a, d):
    """The outline with the arm's end drawn by its corners (ENDS)."""
    p, d2, _ = front(g)
    F = p + d2 * (XF - p[0]) / d2[0]
    on = lambda q, v, u: q + v * (u - (q - S) @ U) / (v @ U)  # noqa: E731
    if "cuts" in g:                                                # the two arm edges run straight on; the end is the lines (direction, distance from the axis) that cut them
        ang = lambda t: np.array([np.cos(np.radians(t)), np.sin(np.radians(t))])  # noqa: E731
        side = {"other arm": 180.0 - np.degrees(np.arctan2(d2[1], d2[0])), "mount": 0.0, "bridge": 90.0}
        lines = [(a, d)]
        for t, far, _ in g["cuts"]:
            v = ang(side[t])
            m = np.array([-v[1], v[0]])
            lines.append((S + far * m * np.sign(m @ U), v))
        lines.append((p, d2))
        P = []
        for (q0, v0), (q1, v1), r in zip(lines, lines[1:], [c[2] for c in g["cuts"]] + [g["last"]]):
            k = np.linalg.solve(np.array([v0, -v1]).T, q1 - q0)
            P.append((*(q0 + k[0] * v0), r))
    else:
        P = [(*(on(a, d, u) if w == "rear" else on(p, d2, u) if w == "front" else S + u * U + w * W), r) for u, w, r in g["end"]]
    seg = L.rounded([(*a, 0.0), *P, (*F, g["rf"]), (XF, YM, 0.0), (XN, YM, 0.0), (XN, YS, 0.0), (XS, YS, 0.0), (*start, 0.0)])
    seg = [s for s in seg if not (np.allclose(s[1], start) and np.allclose(s[-1], a))]
    end = next(s[1] for s in seg if s[0] == "arc" and abs(s[3][0] - XF) < 1e-6)
    near = min(np.hypot(*(q - S)) for q in points(seg) if q[1] > 20)
    print("nearest the knob's axis", round(near, 2), flush=True)
    return [("arc", start, c2, a), *seg], end


def points(seg, n=60):
    from scipy.interpolate import BSpline
    out = []
    for s in seg:
        if s[0] == "spline":
            k = np.r_[[0] * 3, np.linspace(0, 1, len(s[2]) - 2), [1] * 3]
            out.append(BSpline(k, np.array(s[2]), 3)(np.linspace(0, 1, 5 * n)))
            continue
        t = np.linspace(0, 1, n)[:, None]
        if s[0] == "line":
            out.append(s[1] + t * (s[2] - s[1]))
        else:
            r = np.hypot(*(s[1] - s[2]))
            v = (1 - t) * (s[1] - s[2]) + t * (s[3] - s[2])
            out.append(s[2] + r * v / np.hypot(*v.T)[:, None])
    return np.vstack(out)


def step(occ, g, hi):
    """What is milled away above the arm's end: flat z 19, then one straight rise across the arm (s1, slope s_lean, s2), g["step"] behind the knob's axis."""
    t, h = np.radians(g["s_lean"]), hi - 19.0
    h1, h2 = g["s1"] * (1 - np.cos(t)), g["s2"] * (1 - np.cos(t))
    b = g["step"] + g["s1"] * np.sin(t)
    c = b + (h - h1 - h2) / np.tan(t)
    d = c + g["s2"] * np.sin(t)
    o = S + 40 * W
    pt = lambda s, z: occ.addPoint(*(o - s * U), z)  # noqa: E731
    p = [pt(-45, 19.0), pt(g["step"], 19.0), pt(b, 19.0 + h1), pt(c, hi - h2), pt(d, hi), pt(d, hi + 1), pt(-45, hi + 1)]
    e = [occ.addLine(p[0], p[1]), occ.addCircleArc(p[1], pt(g["step"], 19.0 + g["s1"]), p[2]), occ.addLine(p[2], p[3]), occ.addCircleArc(p[3], pt(d, hi - g["s2"]), p[4]), occ.addLine(p[4], p[5]), occ.addLine(p[5], p[6]), occ.addLine(p[6], p[0])]
    return [v for v in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(e)]))], *(-80 * W), 0) if v[0] == 3]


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
    if "cuts" in g or "curve" in g:                                                # a trapezoid: bridge, arm's edge, and behind it a straight edge ahead of the bolt holder's hole
        pts = [(xr, YM - 5, 0.0), (*F, g["rr"]), (*p, g["rr"]), (p[0], YM - 5, 0.0)]
    else:
        pts = [(xr, YM - 5, 0.0), (*F, min(g["rf"], 4.0) - 1.5), (*p, g["rr"]), (g["tip"], p[1], g["tr"]), (g["tip"], YM - 5, 0.0)]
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
    global XF
    XF = g.get("xf", -202.6)
    box = lambda x0, y0, z0, x1, y1, z1: (3, occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0))  # noqa: E731
    old = occ.intersect(B.bar(occ), [box(-260, YM, 0, -170, 60, 40)])[0]
    old = occ.cut(old, [box(XS, YS, 0, -165, 62, 40), box(XN, YM - 1, 0, -165, 62, 40)])[0]
    seg, end = outline(g)
    z = g["under"]
    hi = TOP + g["up"]
    full = L.prism(occ, seg, 9.0, hi)
    if g["up"]:
        full = occ.cut(full, above(occ, g))[0]
    full2 = occ.cut(occ.copy(full), step(occ, g, hi) if "end" in g or "cuts" in g or "curve" in g else L.turned(occ, g["step"], 19.0, hi, g["s1"], g["s2"], g["s_lean"], hi + 1.0))[0]
    occ.synchronize()
    print("top step", [round(occ.getMass(*v)) for v in full2], flush=True)
    full2 = [max(full2, key=lambda v: occ.getMass(*v))]
    arm = occ.intersect(full2, [box(XS - 1, YS, 0, -165, 62, 30)])[0]
    if z > 9.0:
        arm = occ.cut(arm, L.turned(occ, g["cone"], 9.0, z, 2.0, 4.0, 45.0, 0.0, 70.0))[0]
    if "flank" in g:
        arm = occ.cut(arm, flank(occ, g))[0]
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
    r = [q for q in L.rims(far[0][1], False) if abs(q[3][1] - g["from_y"]) > 1e-3 and q[3][0] != -212.0 and q[3][1] > 9.01 and (q[3][2] < 17.5 or q[3][0] < -213.0) and not (q[3][1] < g["from_y"] and q[3][0] > -214.5) and abs(q[3][2] - g.get("flank", 0.0)) > 0.01 and not ("flank" in g and q[3][0] > -212.0)]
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
