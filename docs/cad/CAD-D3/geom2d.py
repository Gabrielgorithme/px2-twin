"""2D primitive chain utilities: lines and arcs (true), 3-point arcs, intersections, tangent fillets."""
import math, numpy as np
from scipy.optimize import fsolve

def cr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(a[0]*b[1]-a[1]*b[0])


def circ3(a, m, b):
    a, m, b = map(np.asarray, (a, m, b))
    A = np.array([[2*(m-a)[0], 2*(m-a)[1]], [2*(b-a)[0], 2*(b-a)[1]]])
    r = np.array([m@m - a@a, b@b - a@a])
    c = np.linalg.solve(A, r)
    return c, float(np.linalg.norm(a-c))

class Seg:
    def __init__(s, kind, p0, p1, c=None, ccw=None, tag='', R=None):
        s.kind, s.p0, s.p1, s.c, s.ccw, s.tag = kind, np.asarray(p0, float), np.asarray(p1, float), (None if c is None else np.asarray(c, float)), ccw, tag
        s._R = R
    @property
    def R(s):
        if s.kind != 'arc': return None
        return s._R if s._R is not None else float(np.linalg.norm(s.p0 - s.c))
    def tangent(s, at_end):
        if s.kind == 'line':
            d = s.p1 - s.p0; return d/np.linalg.norm(d)
        p = s.p1 if at_end else s.p0
        r = p - s.c; t = np.array([-r[1], r[0]]) if s.ccw else np.array([r[1], -r[0]])
        return t/np.linalg.norm(t)
    def sweep(s):
        a0 = math.atan2(*(s.p0-s.c)[::-1]); a1 = math.atan2(*(s.p1-s.c)[::-1])
        d = (a1-a0) % (2*math.pi)
        return d if s.ccw else d - 2*math.pi
    def pts(s, n=60):
        if s.kind == 'line': return [s.p0 + (s.p1-s.p0)*t for t in np.linspace(0, 1, n)]
        a0 = math.atan2(*(s.p0-s.c)[::-1]); sw = s.sweep(); R = s.R
        return [s.c + R*np.array([math.cos(a0+sw*t), math.sin(a0+sw*t)]) for t in np.linspace(0, 1, n)]
    def mid(s):
        return s.pts(3)[1]
    def dist(s, q):
        q = np.asarray(q)
        if s.kind == 'line':
            d = s.p1-s.p0; return abs(cr(d, q-s.p0))/np.linalg.norm(d)
        return abs(np.linalg.norm(q-s.c) - s.R)
    def proj(s, q):
        q = np.asarray(q)
        if s.kind == 'line':
            d = s.p1-s.p0; t = (q-s.p0)@d/(d@d); return s.p0 + d*t
        v = q - s.c; return s.c + v/np.linalg.norm(v)*s.R
    def __repr__(s):
        if s.kind == 'line': return f"line {np.round(s.p0,4)} -> {np.round(s.p1,4)} {s.tag}"
        return f"arc  {np.round(s.p0,4)} -> {np.round(s.p1,4)} c {np.round(s.c,4)} R {s.R:.4f} {'ccw' if s.ccw else 'cw'} {s.tag}"

def arc3(p0, m, p1, tag=''):
    c, R = circ3(p0, m, p1)
    # orientation: an arc from p0 through m to p1 is ccw if (m-p0)x(p1-m) > 0
    ccw = bool(cr(np.asarray(m)-np.asarray(p0), np.asarray(p1)-np.asarray(m)) > 0)
    return Seg('arc', p0, p1, c, ccw, tag)

def intersect(a, b, near):
    """Intersection of the full line/circle of seg a and seg b nearest to `near`."""
    near = np.asarray(near, float)
    def f(x):
        p = np.asarray(x)
        def g(s):
            if s.kind == 'line':
                d = s.p1-s.p0; return cr(d, p-s.p0)/np.linalg.norm(d)
            return np.linalg.norm(p-s.c) - s.R
        return [g(a), g(b)]
    sol, info, ier, msg = fsolve(f, near, full_output=True, xtol=1e-14)
    assert np.max(np.abs(f(sol))) < 1e-9, (msg, a, b, f(sol))
    return sol

def turn(a, b):
    """signed turn angle (deg) at the junction a.end -> b.start (+ = left/ccw)."""
    t0, t1 = a.tangent(True), b.tangent(False)
    return math.degrees(math.atan2(cr(t0, t1), t0@t1))

def fillet(a, b, r):
    """Tangent fillet of radius r between a (ending at the corner) and b (starting there). Returns (a', f, b')."""
    P = a.p1
    t0, t1 = a.tangent(True), b.tangent(False)
    left = cr(t0, t1) > 0                     # turning left: centre on the left of both
    def side_n(s, q, at_end):
        t = s.tangent(at_end)
        return np.array([-t[1], t[0]]) if left else np.array([t[1], -t[0]])
    bis = side_n(a, P, True) + side_n(b, P, False); bis /= np.linalg.norm(bis)
    half = math.radians(abs(turn(a, b)))/2
    guess = P + bis * r/max(math.cos(half), 0.2)
    def off(s, q):
        # signed distance of q from s, positive on the fillet side
        if s.kind == 'line':
            d = (s.p1-s.p0)/np.linalg.norm(s.p1-s.p0); n = np.array([-d[1], d[0]]) if left else np.array([d[1], -d[0]])
            return (q-s.p0)@n
        # arc: side relative to the travel direction
        inside = np.linalg.norm(q-s.c) < s.R
        centre_on_left = s.ccw
        sd = s.R - np.linalg.norm(q-s.c)          # >0 inside
        return sd if (centre_on_left == left) else -sd
    c, info, ier, msg = fsolve(lambda x: [off(a, np.asarray(x)) - r, off(b, np.asarray(x)) - r], guess, full_output=True, xtol=1e-14)
    assert max(abs(off(a, c) - r), abs(off(b, c) - r)) < 1e-9, (msg, a, b)
    ta, tb = a.proj(c), b.proj(c)
    fa = Seg(a.kind, a.p0, ta, a.c, a.ccw, a.tag, a._R); fb = Seg(b.kind, tb, b.p1, b.c, b.ccw, b.tag, b._R)
    f = Seg('arc', ta, tb, c, bool(left), f'fillet R{r}')
    return fa, f, fb

def chain_check(segs, closed=True):
    n = len(segs); bad = []
    for i in range(n if closed else n-1):
        a, b = segs[i], segs[(i+1) % n]
        if np.linalg.norm(a.p1-b.p0) > 1e-9: bad.append((i, float(np.linalg.norm(a.p1-b.p0))))
        if a.kind == 'arc' and max(abs(np.linalg.norm(a.p1-a.c)-a.R),abs(np.linalg.norm(a.p0-a.c)-a.R)) > 1e-9: bad.append((i, 'arc end off radius', a.tag))
    return bad

def to_poly(segs, n=60):
    from shapely.geometry import Polygon
    pts = []
    for s in segs: pts += [tuple(p) for p in s.pts(n)[:-1]]
    return Polygon(pts)
