"""HANDLE-DESIGN-1: side outline of the new handle in the DOWN position, from named points and round radii (frame B, x z, mm).
The curve is a chain of arcs, straight lines and tangent splines; draw() gives it to OpenCASCADE, polygon() to shapely."""
import math

import numpy as np
from shapely.geometry import Polygon

import hook as H
from hook import I, P

g = lambda u, v: np.array(I.g(u, v))
AX, NRM = I.AX, I.NRM
HALF = 14.0            # half width: the grip is 28 mm wide, flat-sided
R_HEAD, R_HEEL = 11.0, 7.5      # round the folding pin; heel, round the stop dowel
HEEL = H.DOWEL + np.array([1.5, 1.5])
Z_TOP = I.CHEEK_CUT_Z - 0.35 # top face, 0.35 under the bow: the V locates the grip, this face backs it up in a hard knock
Z_NECK = float(HEEL[1]) - R_HEEL          # underside of the neck, -43.4
# grip: (u down the grip, v forward from the back) and the direction of the curve there
BACK = [((25, 0.6), (1, -.07)), ((52, -2.0), (1, -.06)), ((78, -3.0), (1, 0.0)), ((93, -2.8), (1, 0.03))]
FRONT = [((97, 37.6), (-1, -.05)), ((78, 36.4), (-1, -.05)), ((56, 35.2), (-1, .0)), ((36, 37.8), (-1, .22)), ((19, 42.6), (-1, .18))]
TOE = [(121.5, -1.0), (121.5, 26.5), (106.0, 38.6)]        # bottom edge as today: flat, then the cut-off front corner
SCALLOP, PITCH, U_S = 0.7, 20.0, (42.0, 102.0)            # three shallow finger waves on the front


def _d(t):
    v = AX * t[0] + NRM * t[1]
    return v / np.linalg.norm(v)


def tangent(c1, r1, c2, r2):
    """Outer tangent line of two circles, both on its left when walking from 1 to 2 (material left): returns its two points."""
    d = np.asarray(c2) - c1
    L = np.linalg.norm(d)
    a = math.atan2(d[1], d[0]) - math.pi / 2 + math.asin((r1 - r2) / L)
    n = np.array([math.cos(a), math.sin(a)])
    return c1 + n * r1, c2 + n * r2


def spline_pts(p0, t0, p1, t1, n=24, k=1.0):
    """Cubic Hermite as points (tangent length = chord)."""
    s = np.linspace(0, 1, n)[:, None]
    m = np.linalg.norm(np.subtract(p1, p0)) * k
    return (2 * s**3 - 3 * s**2 + 1) * p0 + (s**3 - 2 * s**2 + s) * m * np.asarray(t0) + (-2 * s**3 + 3 * s**2) * p1 + (s**3 - s**2) * m * np.asarray(t1)


def corner(a, b, c, r):
    """Round corner b: (start, middle, end) of the arc."""
    u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
    h = math.acos(np.clip(u @ w, -1, 1)) / 2
    m = (u + w) / np.linalg.norm(u + w)
    o = b + m * r / math.sin(h)
    return b + u * r / math.tan(h), o - m * r, b + w * r / math.tan(h)


def chain():
    """[(kind, points, name)] counter-clockwise (material on the left), starting at the top of the head."""
    out = []
    arc = lambda a, m, b, n: out.append(("arc", [a, m, b], n))
    line = lambda a, b, n: out.append(("line", [a, b], n)) if np.linalg.norm(b - a) > 1e-6 else None
    spl = lambda pts, n: out.append(("spline", list(pts), n))
    # head round the folding pin, down its rear side, heel round the stop dowel
    h1, h2 = tangent(P, R_HEAD, HEEL, R_HEEL)
    # bow side: diagonal and flat, R3.5 round the bow's corner, R5 inside corner of the neck
    k0, c1, c2 = np.array([-321.2, -13.9]), np.array([-309.3, Z_TOP]), np.array([-251.0, Z_TOP])
    v = k0 - P
    a_ = math.atan2(v[1], v[0]) + math.acos(R_HEAD / np.linalg.norm(v))
    h0 = P + R_HEAD * np.array([math.cos(a_), math.sin(a_)])            # the head's circle runs out into the line to k0
    a1, m1, b1 = corner(h0, k0, c1, 4.0)
    a2, m2, b2 = corner(k0, c1, c2, 5.0)
    fr = [g(*q) for q, _ in FRONT]
    ft = [_d(t) for _, t in FRONT]
    f_end = np.array([-250.6, -37.0])
    a3, m3, b3 = corner(b2, c2, f_end, 4.0)
    ang = lambda p, c: math.atan2(*(np.asarray(p) - c)[::-1])
    a_, b_ = ang(h0, P), ang(h1, P) % (2 * math.pi)
    mid = P + R_HEAD * np.array([math.cos((a_ + b_) / 2), math.sin((a_ + b_) / 2)])
    arc(h0, mid, h1, "head")
    line(h1, h2, "head")
    e2 = HEEL + np.array([0, -R_HEEL])
    a_, b_ = ang(h2, HEEL) % (2 * math.pi), 1.5 * math.pi
    arc(h2, HEEL + R_HEEL * np.array([math.cos((a_ + b_) / 2), math.sin((a_ + b_) / 2)]), e2, "heel")
    # underside of the neck, hollow for the web of the hand, back of the grip
    bk, bt = [g(*q) for q, _ in BACK], [_d(t) for _, t in BACK]
    s0 = np.array([-315.5, Z_NECK])
    line(e2, s0, "neck")
    spl(spline_pts(s0, (1, 0), bk[0], bt[0], k=1.12), "web")
    for i in range(len(bk) - 1):
        spl(spline_pts(bk[i], bt[i], bk[i + 1], bt[i + 1]), f"back{i}")
    t0, t1, t2 = (g(*q) for q in TOE)
    q = corner(bk[-1], t0, t1, 5.0)
    spl(spline_pts(bk[-1], bt[-1], q[0], (t0 - bk[-1]) / np.linalg.norm(t0 - bk[-1])), "back3")
    arc(*q, "toe")
    q1 = corner(t0, t1, t2, 5.0)
    line(q[2], q1[0], "toe")
    arc(*q1, "toe")
    q2 = corner(t1, t2, fr[0], 5.0)
    line(q1[2], q2[0], "toe")
    arc(*q2, "toe")
    # front: one smooth curve with three shallow waves
    pts = [q2[2]]
    tn = (fr[0] - q2[2]) / np.linalg.norm(fr[0] - q2[2])
    raw = [spline_pts(q2[2], tn, fr[0], ft[0])]
    raw += [spline_pts(fr[i], ft[i], fr[i + 1], ft[i + 1]) for i in range(len(fr) - 1)]
    raw = np.vstack([r[:-1] for r in raw] + [fr[-1:]])
    u = (raw - I.W0) @ AX
    lo, hi = U_S
    w = np.where((u > lo) & (u < hi), np.sin(np.pi * np.clip((u - lo) / 8, 0, .5)) * np.sin(np.pi * np.clip((hi - u) / 8, 0, .5)), 0.0)
    raw = raw - np.outer(SCALLOP * w * (0.5 - 0.5 * np.cos(2 * np.pi * (u - lo) / PITCH)), NRM)
    brk = [0] + [int(np.argmin(abs(u - k))) for k in (82.0, 62.0, 42.0, 30.0)] + [len(raw) - 1]
    for i, (a, b) in enumerate(zip(brk, brk[1:])):
        spl(raw[a:b + 1], f"front{i}")
    spl(spline_pts(fr[-1], ft[-1], f_end, (0, 1)), "horn")
    line(f_end, b3, "horn")
    arc(b3, m3, a3, "top")
    line(a3, b2, "top")
    arc(b2, m2, a2, "top")
    line(a2, b1, "top")
    arc(b1, m1, a1, "top")
    line(a1, h0, "top")
    return out


def _arc_pts(a, m, b, n=40):
    d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    s = [q @ q for q in (a, m, b)]
    o = np.array([s[0] * (m[1] - b[1]) + s[1] * (b[1] - a[1]) + s[2] * (a[1] - m[1]), s[0] * (b[0] - m[0]) + s[1] * (a[0] - b[0]) + s[2] * (m[0] - a[0])]) / d
    t = lambda p: math.atan2(p[1] - o[1], p[0] - o[0])
    ta, tm, tb = t(a), t(m), t(b)
    if (tm - ta) % (2 * math.pi) > (tb - ta) % (2 * math.pi):
        ta, tb, rev = tb, ta, True
    else:
        rev = False
    k = ta + np.linspace(0, (tb - ta) % (2 * math.pi), n)
    q = o + np.linalg.norm(a - o) * np.c_[np.cos(k), np.sin(k)]
    return q[::-1] if rev else q


def polygon():
    p = []
    for kind, q, _ in chain():
        p += list(_arc_pts(*map(np.asarray, q)) if kind == "arc" else np.asarray(q))[:-1]
    return Polygon(p).buffer(0)
