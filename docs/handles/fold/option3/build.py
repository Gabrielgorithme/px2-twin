"""HANDLE-DESIGN-3: the redrawn rear end, as real solids (frame B, mm, drawn in the DOWN position).

Two handle halves milled from the inside and the outside, one rear cover with the hinge's hub, one steel lock bar pulled by an
arm that runs hidden between the halves to a ledge under the thumb, two wood scales.
The lock is the catalogue's Thumb ledge (cards/knife_thumb-ledge), with the arm moved into the middle plane.
Every outline is a list of (x, z, round): the numbers below are the ones to type in SolidWorks.

Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option3/build.py
(--no-step: shapes and GLB only; --steps [names]: only the STEP files of the last build)
-> model/<part>.step, model/option3.glb, design.json, cutaway.json, model/numbers.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402
import mechanisms as M  # noqa: E402

OUT = HERE / "model"
TMP = I.ROOT / "scratch" / "o3"
P = np.array(I.PIVOT)

# ---- named dimensions ------------------------------------------------------------------------------------------------
HUB_T, HUB_R, HUB_EDGE = 12.0, 21.0, 2.0     # hub thickness, radius, round of its free edges
ROOM_R = 3.0                         # floor round of the round pocket the wheel turns in (6 mm ball end mill); the wheel's edge (2.0) clears it
GAP = 0.2                            # each side of the hub (0.2 mm bronze or PTFE washer)
NECK_Y = 12.8                        # half width of the neck: each wall 12.8 - 6.2 = 6.6 mm beside the hub
NECK_ROUND, NECK_UNDER = 3.0, 7.0    # outer edges of the neck; its underside where the web of the hand lies
PIN_D = 8.0
TANG_Y = 7.5                         # half thickness of the metal between the wood scales
# neck, knuckle and tail (side view). The knuckle is a circle about the folding pin.
KNUCKLE_R = 12.4
_t = lambda z, out: tuple(affinity.rotate(Point(M.face_pt(z, out)), I.FOLD, origin=tuple(P)).coords[0])     # a place on the cover, as the lowered handle sees it
NECK = [(-349.8, P[1] + KNUCKLE_R, KNUCKLE_R - 0.05), (-323.6, P[1] + KNUCKLE_R, KNUCKLE_R - 0.05), (-321.5, -15.4, 4.0), (-310.5, -24.0, 5.0),
        (-280.0, -24.0, 0.0), (-280.0, -51.0, 0.0), (-294.6, -48.2, 14.0), (-333.0, -32.8, 30.0), (*_t(8.0, 18.0), 5.0), (*_t(6.0, 9.0), 3.4),
        (*_t(-8.2, 9.0), 2.5)]
# body: sections from the back point to the front point, half width, squareness (2 = ellipse, 4 = rounded rectangle), and how
# much narrower the back is than the middle: at the top the sides run into the neck's sides, so the two meet almost flush
BODY = [((-311.0, -24.0), (-252.6, -24.0), 21.8, 4.2, 0.46),
        ((-308.0, -31.0), (-251.6, -34.0), 19.2, 3.8, 0.37),
        ((-299.5, -41.5), (-253.0, -48.0), 16.0, 3.0, 0.16),
        (I.g(24, -0.6), I.g(24, 41.2), 14.1, 2.6, 0.0),
        (I.g(46, -0.9), I.g(46, 38.6), 14.0, 2.6, 0.0),
        (I.g(72, -1.6), I.g(72, 38.0), 14.0, 2.6, 0.0),
        (I.g(98, -1.6), I.g(98, 40.6), 13.6, 2.6, 0.0),
        (I.g(112, -0.8), I.g(112, 43.4), 13.5, 2.6, 0.0),
        (I.g(126, 0.2), I.g(126, 47.4), 13.4, 2.6, 0.0)]
TOE = [I.g(121.5, -6), I.g(121.5, 26), I.g(108.5, 52)]      # the two facets of the toe (as today's grip)
TOE_ROUND = 2.0
WOOD = [(*I.g(47, -12), 0), (*I.g(19.5, 14), 24.0), (*I.g(30, 62), 0), (*I.g(150, 80), 0), (*I.g(150, -40), 0)]     # below this swept joint: wood
GRIP_SCREWS = [I.g(42, 19), I.g(92, 19)]                 # M4 through scales and halves
SCREW3 = (-288.0, -29.2)                                  # M4 that ties the halves at the top
TANG_RIM = 4.6                       # rim left round the hollow of the halves, under the wood
BELLY = [(-289.0, -32.6, 4.0), (-263.0, -32.6, 5.0), (-258.4, -45.0, 6.0), (-262.6, -57.5, 4.0), (-291.0, -53.0, 4.0)]      # pocket round the arm, from the split plane
BELLY_Y = 9.6
# lock
LOCK_A, RC, BAR_W, TRAVEL, WEDGE = -38.0, 18.5, 6.0, 6.5, 6.0
SLOT_Y = 11.0                        # the bar reaches 0.2 less: 1.8 mm of wall hides it
SPR_S = 36.5                         # end of the two spring pockets along the slot
ARM_T = 5.0
PAD = np.array([-270.0, -38.5])      # middle of the thumb ledge
PAD_FLOOR = 13.6
PAD_TOP = 20.6

D = np.array([math.cos(math.radians(LOCK_A)), math.sin(math.radians(LOCK_A))])      # the way the bar is pulled
Q = np.array([-D[1], D[0]])
MOVE = D * TRAVEL
K = math.tan(math.radians(WEDGE))
st = lambda s, t=0.0: tuple(P + D * s + Q * t)
turned = lambda g, a=I.FOLD: affinity.rotate(g, -a, origin=tuple(P))


# ---- outlines --------------------------------------------------------------------------------------------------------
def segments(pts):
    """Closed outline from (x, z, round): [("line", a, b) | ("arc", a, b, centre)]"""
    n, T = len(pts), []
    for i, (x, z, r) in enumerate(pts):
        p, a, b = np.array([x, z]), np.array(pts[i - 1][:2]), np.array(pts[(i + 1) % n][:2])
        u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        if r <= 0:
            T.append((p, p, None))
            continue
        h = math.acos(np.clip(u @ v, -1, 1)) / 2
        t = r / math.tan(h)
        T.append((p + u * t, p + v * t, p + (u + v) / np.linalg.norm(u + v) * r / math.sin(h)))
    out = []
    for i in range(n):
        a, b, c = T[i]
        if c is not None:
            out.append(("arc", a, b, c))
        e = T[(i + 1) % n][0]
        assert (e - b) @ (np.array(pts[(i + 1) % n][:2]) - np.array(pts[i][:2])) > -1e-6, ("rounds overlap", pts[i], pts[(i + 1) % n])
        if np.linalg.norm(e - b) > 1e-6:
            out.append(("line", b, e))
    return out


def flat(pts, n=24):
    q = []
    for s in segments(pts):
        if s[0] == "line":
            q += [s[1], s[2]]
        else:
            _, a, b, c = s
            a0, a1 = math.atan2(*(a - c)[::-1]), math.atan2(*(b - c)[::-1])
            da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            r = np.linalg.norm(a - c)
            q += [c + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)]) for k in range(n + 1)]
    return Polygon(q).buffer(0)


def quad(r0, r1, m0, p0, m1, p1, r=0.0):
    """Strip along the slot from r0 to r1, -m..+p across."""
    return [(*st(r0, p0), r), (*st(r0, -m0), r), (*st(r1, -m1), r), (*st(r1, p1), r)]


def notch(loaded):
    """V-sided notch of the hub, loaded -1: the flank that holds the lowered grip; +1: the folded one (turned afterwards)."""
    r0, r1, c = RC - 5.2, HUB_R + 6.0, 0.45
    h = lambda r: BAR_W / 2 - K * (RC + 3 - r)
    on, off = (lambda r: h(r) + 0.005), (lambda r: h(r) + c)
    m, p = (on, off) if loaded < 0 else (off, on)
    q = quad(r0, r1, m(r0), p(r0), m(r1), p(r1))
    return [(*q[0][:2], 2.0), (*q[1][:2], 2.0), q[2], q[3]]


def turn_pts(pts, a=I.FOLD):
    c, s = math.cos(math.radians(-a)), math.sin(math.radians(-a))
    return [(P[0] + c * (x - P[0]) - s * (z - P[1]), P[1] + s * (x - P[0]) + c * (z - P[1]), r) for x, z, r in pts]


def bar_pts(taper=True):
    """6 x 6 key steel seen end-on. Inner edges broken 1.5 mm at 45 deg (the lead-in); the corner behind it stays sharp."""
    h1 = BAR_W / 2
    h0 = h1 - K * 6 if taper else h1
    hi = h0 + (h1 - h0) * 1.5 / 6
    a, b = RC - 3, RC + 3
    e = 1.4                                         # the outer edges are broken too: they clear the slot's R2 end
    hb = h1 - (h1 - h0) * e / 6                     # on the flank: the wedge keeps its 6 deg
    outer = [(*st(b - e, -hb), 0), (*st(b, e - h1), 0), (*st(b, h1 - e), 0), (*st(b - e, hb), 0)]
    return [(*st(a, hi - 1.5), 0), (*st(a, -(hi - 1.5)), 0), (*st(a + 1.5, -hi), 0), *outer, (*st(a + 1.5, hi), 0)]


SLOT = quad(RC - 5.2, RC + 3 + TRAVEL + 0.6, 3.03, 3.03, 3.03, 3.03, 2.0)
SPRING = quad(RC + 3 + TRAVEL - 3, SPR_S, 2.6, 2.6, 2.6, 2.6, 2.0)
ARM = [(*st(RC + 3, 2.5), 0), (*st(RC + 3, -2.5), 0), (*st(29.0, -2.5), 6.0), (-279.0, -41.4, 8.0), (-267.5, -44.6, 4.0), (-263.5, -38.6, 4.0),
       (-267.5, -33.0, 4.0), (-279.0, -35.6, 8.0), (*st(26.0, 2.5), 6.0)]


def slide(pts, a, b, grow):
    """Outline of what a plate passes through between a and b (fractions of the travel), grown by the clearance."""
    q = flat(pts)
    z = unary_union([affinity.translate(q, *(MOVE * k)) for k in np.linspace(a, b, 40)]).buffer(grow, 32)
    return z.buffer(-2, 32).buffer(2, 32).simplify(0.04)


def stadium(a, b, r):
    return LineString([tuple(a), tuple(b)]).buffer(r, 48)


# ---- gmsh helpers ----------------------------------------------------------------------------------------------------
class Occ:
    def __init__(self):
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Verbosity", 0)
        gmsh.option.setNumber("Geometry.OCCParallel", 1)
        self.o = gmsh.model.occ

    def wire(self, segs, y):
        o, pts = self.o, {}

        def pt(p):
            k = (round(float(p[0]), 5), round(float(p[1]), 5))
            if k not in pts:
                pts[k] = o.addPoint(float(p[0]), y, float(p[1]))
            return pts[k]
        es = []
        for s in segs:
            if s[0] == "line":
                es.append(o.addLine(pt(s[1]), pt(s[2])))
            else:
                es.append(o.addCircleArc(pt(s[1]), o.addPoint(float(s[3][0]), y, float(s[3][1])), pt(s[2])))
        return o.addCurveLoop(es)

    def prism(self, shape, y0, y1):
        segs = segments(shape) if isinstance(shape, list) else [("line", np.array(a), np.array(b)) for a, b in zip(shape.exterior.coords, shape.exterior.coords[1:])]
        f = self.o.addPlaneSurface([self.wire(segs, y0)])
        return [e for e in self.o.extrude([(2, f)], 0, y1 - y0, 0) if e[0] == 3]

    def rod(self, c, d, y0, y1):
        return [(3, self.o.addCylinder(c[0], y0, c[1], 0, y1 - y0, 0, d / 2))]

    def fuse(self, *a):
        return self.o.fuse(a[0], [e for q in a[1:] for e in q])[0]

    def cut(self, a, *b):
        return self.o.cut(a, [e for q in b for e in q])[0]

    def common(self, a, *b):
        for q in b:
            a = self.o.intersect(a, q)[0]
        return a

    def copy(self, a):
        return self.o.copy(a)

    def edges(self, v, want):
        """Curves of the solid whose bounding box passes `want(lo, hi)`."""
        self.o.synchronize()
        out = []
        for d, c in gmsh.model.getBoundary(gmsh.model.getBoundary(v, combined=False, oriented=False), combined=False, oriented=False):
            b = gmsh.model.occ.getBoundingBox(d, c)
            if c not in out and want(np.array(b[:3]), np.array(b[3:])):
                out.append(c)
        return out

    def fillet(self, v, want, r):
        e = self.edges(v, want)
        assert e, "no edges"
        return self.o.fillet([t for _, t in v], e, [r])


def body_loft(o):
    """The outer skin of the grip and its flare: one loft through BODY."""
    wires = []
    for a, b, w, n, egg in BODY:
        a, b = np.array(a), np.array(b)
        c, h = (a + b) / 2, (b - a) / 2
        n_, pts = 24, []
        for k in range(n_):
            t = 2 * math.pi * k / n_
            ct, s = math.cos(t), math.sin(t)
            x, y = math.copysign(abs(ct) ** (2 / n), ct), math.copysign(abs(s) ** (2 / n), s)
            q = c + h * x
            g = (1 - x) / 2
            y *= 1 - egg * g * g * (3 - 2 * g)
            pts.append([q[0], w * y, q[1]])
        # control points of the even periodic cubic through these points: the same knots in every section keep the loft light
        A = sum(np.roll(np.eye(n_), j, 1) * g for j, g in ((-1, 1 / 6), (0, 4 / 6), (1, 1 / 6)))
        ps = [o.o.addPoint(*map(float, c)) for c in np.linalg.solve(A, np.array(pts))]
        wires.append(o.o.addWire([o.o.addBSpline([*ps, ps[0]])]))
    v = [e for e in o.o.addThruSections(wires, makeSolid=True, makeRuled=False) if e[0] == 3]
    t = [np.array(q) for q in TOE]
    keep = Polygon([(-420, -23.9), (-200, -23.9), tuple(t[2] + (t[2] - t[1])), tuple(t[1]), tuple(t[0] - I.NRM * 40)])
    v = o.common(v, o.prism(keep, -40, 40))
    return o.fillet(v, lambda lo, hi: hi[2] < -140, TOE_ROUND)


def hollow():
    """Windows through the metal under the wood: rim TANG_RIM, bosses round the two screws."""
    sec = [(np.array(a), np.array(b)) for a, b, *_ in BODY[3:]]
    skin = Polygon([*[a for a, _ in sec], *[b for _, b in sec][::-1]])
    t = [np.array(q) for q in TOE]
    skin = skin.intersection(Polygon([I.g(0, -40), I.g(0, 90), tuple(t[2] + (t[2] - t[1])), tuple(t[1]), tuple(t[0] - I.NRM * 40)]))
    z = skin.buffer(-TANG_RIM).intersection(flat(WOOD).buffer(-7.0))
    z = z.difference(unary_union([Point(s).buffer(7.0) for s in GRIP_SCREWS]))
    a, b = np.array(GRIP_SCREWS[1]), I.NRM
    z = z.difference(LineString([a - b * 40, a + b * 40]).buffer(2.5))
    z = z.buffer(-3, 32).buffer(3, 32)
    return [q.simplify(0.02) for q in getattr(z, "geoms", [z]) if q.area > 40]


def make(o):
    """name -> solids"""
    parts = {}
    # --- halves
    Y0 = HUB_T / 2 + GAP
    knuckle = o.rod(P, 2 * KNUCKLE_R, -NECK_Y, NECK_Y)
    neck = o.fuse(o.prism(NECK, -NECK_Y, NECK_Y), knuckle)
    cs, rs = [], []
    for c in o.edges(neck, lambda lo, hi: hi[1] - lo[1] < 0.01 and abs(abs(lo[1]) - NECK_Y) < 0.02 and hi[0] < -281.0):
        lo, hi = np.split(np.array(o.o.getBoundingBox(1, c)), 2)
        cs.append(c)
        for t in np.ravel(gmsh.model.getParametrizationBounds(1, c)):          # the underside opens to NECK_UNDER where the hand's web lies
            x = gmsh.model.getValue(1, c, [t])[0]
            rs.append(float(np.interp(x, [-323, -318, -306], [NECK_ROUND, NECK_ROUND, NECK_UNDER])) if hi[2] < -34.3 and lo[0] > -344 else NECK_ROUND)
    neck = o.o.fillet([t for _, t in neck], cs, rs)
    skin = body_loft(o)
    wz = WOOD
    scale_l = o.common(o.copy(skin), o.prism(wz, TANG_Y, 40))
    scale_r = o.common(o.copy(skin), o.prism(wz, -40, -TANG_Y))
    metal = o.cut(skin, o.prism(wz, TANG_Y, 40), o.prism(wz, -40, -TANG_Y))
    metal = o.fuse(metal, neck)
    behind = Polygon([(-400, -60), (-338, -60), (-338, 20), (-400, 20)])
    room = o.fillet(o.rod(P, 2 * (HUB_R + 1.2), -Y0, Y0), lambda lo, hi: hi[1] - lo[1] < 1e-3 and hi[0] - lo[0] > 30, ROOM_R)
    metal = o.cut(metal, o.prism(behind, -Y0, Y0), room, o.rod(P, PIN_D + 0.02, -50, 50), *[o.rod(s, 4.3, -50, 50) for s in (*GRIP_SCREWS, SCREW3)],
                  *[o.prism(h, -TANG_Y - 1, TANG_Y + 1) for h in hollow()],
                  o.prism(SLOT, -SLOT_Y, SLOT_Y), o.prism(SPRING, -7.6, 7.6), o.prism(slide(ARM, -0.35, 1.08, 0.3), -ARM_T / 2 - 0.1, ARM_T / 2 + 0.1),
                  o.prism(BELLY, -BELLY_Y, BELLY_Y), o.rod(SCREW3, 7.4, 15.0, 50), o.rod(SCREW3, 7.4, -50, -15.0))
    pad0, pad1 = PAD - MOVE * 0.1, PAD + MOVE * 1.08
    metal = o.cut(metal, o.prism(stadium(pad0 - D * 2.0, pad1 + D * 2.0, 6.6), PAD_FLOOR, 50),
                  o.prism(stadium(PAD - MOVE * 0.35, pad1, 2.8), 0, 50))
    left = o.common(o.copy(metal), o.prism(Polygon([(-420, -200), (-200, -200), (-200, 60), (-420, 60)]), 0, 60))
    right = o.common(metal, o.prism(Polygon([(-420, -200), (-200, -200), (-200, 60), (-420, 60)]), -60, 0))
    parts["half_left"], parts["half_right"] = left, right
    for n, s, y0, y1 in (("wood_left", scale_l, 0, 50), ("wood_right", scale_r, -50, 0)):
        f = 1 if y0 == 0 else -1
        parts[n] = o.cut(s, *[o.rod(q, 4.3, y0, y1) for q in GRIP_SCREWS],
                         *[o.rod(q, 7.6, *sorted((f * 11.2, f * 50))) for q in GRIP_SCREWS])
    # --- lock
    bar = o.fuse(o.prism(bar_pts(), -HUB_T / 2 + 0.1, HUB_T / 2 - 0.1), o.prism(bar_pts(False), HUB_T / 2 - 0.1, SLOT_Y - 0.2),
                 o.prism(bar_pts(False), -SLOT_Y + 0.2, -HUB_T / 2 + 0.1))
    parts["bar"] = bar
    parts["arm"] = o.prism(ARM, -ARM_T / 2, ARM_T / 2)
    ledge = o.fuse(o.prism(stadium(PAD - D * 1.6, PAD + D * 1.6, 5.6), PAD_FLOOR + 0.2, PAD_TOP - 2.2),
                   o.common(o.prism(stadium(PAD - D * 1.6, PAD + D * 1.6, 5.6), PAD_TOP - 2.3, PAD_TOP), o.prism(quad(np.dot(PAD - P, D) + 3.4, np.dot(PAD - P, D) + 9, 60, 60, 60, 60), 0, 40)),
                   o.rod(PAD, 5.0, ARM_T / 2, PAD_FLOOR + 0.3))
    parts["ledge"] = ledge
    parts["mark"] = o.prism(stadium(PAD - D * 3.4, PAD - D * 3.4 + Q * 0.01, 2.0), PAD_FLOOR, PAD_FLOOR + 0.1)
    # --- rear cover with the hub
    parts["cover"] = cover(o)
    parts["folding_pin"] = o.rod(P, PIN_D, -NECK_Y, NECK_Y)
    parts["pin_caps"] = [*screw(o, P, 12.0, 4.0, NECK_Y, 2.4, 1), *screw(o, P, 12.0, 4.0, -NECK_Y, 2.4, -1)]
    parts["screws"] = [*sum((screw(o, q, 7.0, 3.0, 11.2, 3.4, 1) + screw(o, q, 7.0, 3.0, -11.2, 3.4, -1) for q in GRIP_SCREWS), []),
                       *screw(o, SCREW3, 7.0, 3.0, 15.0, 3.6, 1), *screw(o, SCREW3, 7.0, 3.0, -15.0, 3.6, -1)]
    parts["m6"] = m6(o)
    return parts


def screw(o, c, d, key, y, h, side):
    """Round head with a hexagon socket, as the bow's other screws."""
    y0, y1 = sorted((y, y + side * h))
    b = o.rod(c, d, y0, y1)
    b = o.fillet(b, lambda lo, hi: abs((lo[1] if side < 0 else hi[1]) - (y0 if side < 0 else y1)) < 1e-3 and hi[1] - lo[1] < 1e-3, 0.5)
    hexa = Polygon([(c[0] + key / math.sqrt(3) * math.cos(k * math.pi / 3), c[1] + key / math.sqrt(3) * math.sin(k * math.pi / 3)) for k in range(6)])
    a, e = sorted((y + side * h * 0.4, y + side * (h + 1)))
    return o.cut(b, o.prism(hexa, a, e))


# rear cover, seen square to the bow's inclined rear face: (y, height along the face above the screw row, round)
COVER = [(20.4, 7.1, 6.0), (23.5, -1.0, 5.0), (23.5, -9.0, 7.0), (13.6, -17.0, 8.0), (13.6, -24.6, 3.0)]
SN, SS = M.N, M.S                                       # out of the face, up along it
ROW = M.face_pt(I.M6_Z)


def slanted(o, pts, a, b):
    """Prism square to the inclined face, from a to b mm outside it. pts: (y, s, round)."""
    f = o.o.addPlaneSurface([o.wire(segments(pts), 0.0)])
    v = [e for e in o.o.extrude([(2, f)], 0, b - a, 0) if e[0] == 3]        # drawn in x-z, thickness along +y
    # local (x, y, z) -> B: x -> y, z -> SS, y -> SN
    o.o.affineTransform(v, [0, SN[0], SS[0], ROW[0] + SN[0] * a, 1, 0, 0, 0, 0, SN[1], SS[1], ROW[1] + SN[1] * a])
    return v


FOOT_R = 3.0                         # concave foot where the wheel's ridge runs out on the plate, beside the middle screw
FOOT_CLEAR = 30.5                    # the halves reach 29.9 from the folding pin there


def hub_foot(o, hub):
    """Two R3 fillets between the sides of the ridge and the plate's outer face (solved 497 MPa beside the screw without them)."""
    w = HUB_T / 2 + FOOT_R
    bar = slanted(o, [(-w, -12.0, 0), (w, -12.0, 0), (w, 6.0, 0), (-w, 6.0, 0)], 7.5, 12.0 + FOOT_R)
    tools = []
    for y in (-w, w):
        q = ROW + SN * (12.0 + FOOT_R) - SS * 15.0
        tools.append([(3, o.o.addCylinder(q[0], y, q[1], SS[0] * 25, 0, SS[1] * 25, FOOT_R))])
    return o.cut(o.common(bar, o.prism(hub.simplify(0.005), -w, w)), *tools, o.rod(P, 2 * FOOT_CLEAR, -20, 20))


def cover(o):
    lift = lambda z, out: tuple(M.face_pt(z, out))
    pts = COVER + [(-y, s, r) for y, s, r in COVER[::-1]]
    slab = slanted(o, pts, 0.01, 12.0)
    side = [(*lift(-9, 0), 0), (*lift(24, 0), 0), (*lift(24, 12), 0), (*lift(11.5, 12), 5.0), (*lift(8.0, 9), 5.0), (*lift(-9, 9), 0)]
    slab = o.common(slab, o.prism(side, -40, 40))
    bow = I.body(24).intersection(Polygon([(-360, -40), (-230, -40), (-230, 40), (-360, 40)]))
    r = M.round_relief(17)
    try:                                               # outer rim of the slab, all round
        def rim(lo, hi):
            m = (lo + hi) / 2
            out = SN[0] * m[0] + SN[1] * m[2] - I.FACE_D / np.linalg.norm(I.FACE_N)
            return out > 8.9 and (abs(lo[1]) > 13.0 or abs(hi[1]) > 13.0) and hi[1] - lo[1] < 47.5 and not (hi[1] > 13 and lo[1] < -13 and out < 11.9)
        slab = o.fillet(slab, rim, 1.6)
    except Exception as e:
        print("cover round failed:", str(e)[:100])
    hub = Polygon([M.face_pt(-9.5), M.face_pt(22), M.face_pt(17, I_BASE), M.polar(HUB_R, 88), P, M.polar(HUB_R, -40)])
    hub = M.biggest(unary_union([Point(P).buffer(HUB_R, 96), hub]).difference(bow.buffer(0.05)).difference(r).buffer(0))
    c = o.fuse(slab, hub_foot(o, hub), o.prism(hub.simplify(0.005), -HUB_T / 2, HUB_T / 2))
    ring = o.cut(o.rod(P, 2 * HUB_R + 12, -20, 20), o.fillet(o.rod(P, 2 * HUB_R, -HUB_T / 2, HUB_T / 2), lambda lo, hi: hi[1] - lo[1] < 1e-3 and hi[0] - lo[0] > 30, HUB_EDGE))
    wedge = Polygon([tuple(P), tuple(M.polar(60, 104)), tuple(M.polar(80, 180)), tuple(M.polar(80, 250)), tuple(M.polar(60, 346))])
    c = o.cut(c, o.common(ring, o.prism(wedge, -20, 20)))          # broken edge of the wheel where it is free
    top = I.body(20.5).intersection(Polygon([(-330, 0), (-290, 0), (-290, 40), (-330, 40)]))
    c = o.cut(c, o.prism(M.biggest(top.buffer(0.05).simplify(0.01)), -50, 50), o.prism(notch(-1), -20, 20), o.prism(turn_pts(notch(+1)), -20, 20), o.rod(P, PIN_D + 0.02, -20, 20))
    for y in I.M6_Y:
        for d, a, b in ((6.6, -1.0, 20.0), (11.0, 8.0, 20.0)):
            q = ROW + SN * a
            c = o.cut(c, [(3, o.o.addCylinder(q[0], y, q[1], SN[0] * (b - a), 0, SN[1] * (b - a), d / 2))])
    return c


I_BASE = 9.0


def m6(o):
    out = []
    for y in I.M6_Y:
        q = ROW + SN * 8.0
        b = [(3, o.o.addCylinder(q[0], y, q[1], SN[0] * 6, 0, SN[1] * 6, 5.0))]
        q2 = q + SN * 3.0
        h = [(k, None) for k in range(6)]
        hexa = [(y + 5 / math.sqrt(3) * math.cos(k * math.pi / 3), 5 / math.sqrt(3) * math.sin(k * math.pi / 3), 0) for k, _ in h]
        out += o.cut(b, slanted(o, hexa, 11.0, 16.0))
    return out


# ---- meshes, files ---------------------------------------------------------------------------------------------------
LOOK = {"half_left": ("moving", "al7075"), "half_right": ("moving", "al7075"), "wood_left": ("moving", "wood"), "wood_right": ("moving", "wood"),
        "bar": ("latch", "steel"), "arm": ("latch", "steel"), "ledge": ("latch", "screw"), "mark": ("moving", "red"), "cover": ("fixed", "al7075"),
        "folding_pin": ("fixed", "steel"), "pin_caps": ("moving", "screw"), "screws": ("moving", "screw"), "m6": ("fixed", "screw")}


def mesh(o, name, dimtags, size=5.0):
    o.o.synchronize()
    everything = gmsh.model.getEntities(3)
    gmsh.model.removeEntities([e for e in everything if e not in dimtags], recursive=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    o = Occ()
    parts = make(o)
    o.o.synchronize()
    num = {}
    for n, v in parts.items():
        num[n] = {"volume_mm3": round(sum(o.o.getMass(3, t) for _, t in v), 1), "solids": len(v)}
    keep = {n: [t for _, t in v] for n, v in parts.items()}
    used = sorted(t for v in keep.values() for t in v)
    o.o.remove([e for e in o.o.getEntities(3) if e[1] not in used], True)
    for k in (2, 1, 0):
        o.o.remove(o.o.getEntities(k), False)
    o.o.synchronize()
    tmp = TMP / "all.brep"
    gmsh.write(str(tmp))
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 36)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 2.6)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.15)
    gmsh.model.mesh.generate(2)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    at = np.zeros(int(nt.max()) + 1, int)
    at[nt.astype(int)] = np.arange(len(nt))
    xyz = xyz.reshape(-1, 3)
    scene = trimesh.Scene()
    for n, v in keep.items():
        fs = [e for t in v for e in gmsh.model.getBoundary([(3, t)], oriented=False)]
        tri = np.vstack([gmsh.model.mesh.getElementsByType(2, t)[1].reshape(-1, 3).astype(int) for _, t in fs])
        m = trimesh.Trimesh(xyz, at[tri], process=False)
        m.remove_unreferenced_vertices()
        m.merge_vertices()
        trimesh.repair.fix_normals(m, multibody=True)
        num[n]["mesh_volume_mm3"], num[n]["closed"] = round(abs(float(m.volume)), 1), bool(m.is_watertight)
        scene.add_geometry(m, node_name=n, geom_name=n)
        print(n, num[n], flush=True)
    gmsh.finalize()
    scene.export(OUT / "option3.glb")
    rho = {"al7075": 2.81e-3, "wood": 0.706e-3, "steel": 7.85e-3, "screw": 7.85e-3, "red": 0}
    for n in num:
        num[n]["mass_g"] = round(num[n]["volume_mm3"] * (2.81e-3 if n in ("arm", "ledge") else rho[LOOK[n][1]]), 1)
    num["total_g"] = round(sum(v["mass_g"] for v in num.values()), 1)
    print("total", num["total_g"])
    (OUT / "numbers.json").write_text(json.dumps(num, indent=1) + "\n", encoding="utf-8", newline="\n")
    ps = []
    for n, (g, m) in LOOK.items():
        q = {"mesh": "model/option3.glb", "node": n, "group": g, "material": m}
        if g == "latch":
            q["release"] = {"shift": [round(float(MOVE[0]), 4), 0, round(float(MOVE[1]), 4)]}
        ps.append(q)
    head = {"title": "Option 3", "pivot": list(I.PIVOT), "fold_deg": I.FOLD}
    for f, skip in (("design.json", ()), ("cutaway.json", ("half_left", "wood_left"))):
        (HERE / f).write_text(json.dumps({**head, "parts": [p for p in ps if p["node"] not in skip]}, indent=1) + "\n", encoding="utf-8", newline="\n")


    (TMP / "keep.json").write_text(json.dumps({"used": used, "keep": keep}))
    if "--no-step" not in sys.argv:
        steps()


def steps(only=None):
    """One STEP per part from the last build; the solids keep their order in the brep."""
    k, num = json.loads((TMP / "keep.json").read_text()), json.loads((OUT / "numbers.json").read_text(encoding="utf-8"))
    used, keep = k["used"], k["keep"]
    for n in only or keep:
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Verbosity", 0)
        occ = gmsh.model.occ
        got = sorted(t for _, t in occ.importShapes(str(TMP / "all.brep"), highestDimOnly=True))
        good = [(3, g) for g, u in zip(got, used) if u in keep[n]]
        assert len(got) == len(used) and abs(sum(occ.getMass(*g) for g in good) - num[n]["volume_mm3"]) < 1e-3 * num[n]["volume_mm3"] + 0.1, n
        occ.remove([(3, t) for t in got if (3, t) not in good], True)
        for d in (2, 1, 0):
            occ.remove(occ.getEntities(d), False)
        occ.synchronize()
        gmsh.write(str(OUT / f"{n}.step"))
        gmsh.finalize()


if __name__ == "__main__":
    if "--steps" in sys.argv:
        steps(sys.argv[sys.argv.index("--steps") + 1:])
    else:
        main()
