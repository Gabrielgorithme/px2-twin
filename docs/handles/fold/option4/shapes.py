"""HANDLE-DESIGN-4: every outline of option 4 ("Bolster"), built from named dimensions. Frame B, mm, handle down.

Two 7075 plates run in one piece from the folding pin to the end of the grip. At the top they are the bare metal
shoulder (bolster) that the hand touches, lower down they carry wood. A flat bolt between them locks into the hub:
the lock is the catalogue's Thumb bolt (C:/PX2work/scratch/handle_catalogue/cards/pins_thumb-bolt, version of
12-24 05:50, square nose), same nose, hub, notches, travel and springs; changes after the stress solve: the whole bolt
is turned 4 deg down, fits its grooves 5 mm longer and 0.5 mm deeper, and the plates are 7 mm instead of 6.
"""
from __future__ import annotations

import functools
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely import affinity, wkt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402
import mechanisms as M  # noqa: E402

P = np.array(I.PIVOT)
CUT = I.CHEEK_CUT_Z                          # -24, the cut face of the cheeks

# ---- the lock (copied from the card, do not change one number alone)
AXIS = math.degrees(math.atan2(I.NECK[1] - P[1], I.NECK[0] - P[0])) - 11.0     # bolt direction, 11 deg under the neck line (card: 7): 4.6 mm of metal over the groove, not 3
WEDGE = 4.0                                  # deg, both sides of the nose
R_HUB, TIP, HALF_TIP = 19.0, 13.5, 3.4       # hub radius; nose tip: distance from the pin, half height there
ROOT = 21.0                                  # the slopes end here
TRAVEL, REST, DEEP = 6.0, 5.7, 2.0           # bolt stroke; out while it rides on the hub; free way deeper, for wear
FREE, POCKET, R_NOTCH = 0.5, 0.8, 1.9        # other side of the notch; wider pocket behind the slopes; its corner radius
HUB_Y, PLATE_IN, PLATE_OUT, RIB_Y = 6.0, 6.2, 13.2, 8.6     # half thicknesses: hub and bolt, plates in/out (7 mm), bolt in its grooves (card: 8.1)
EYE_Y = 12.2                                 # floor of the recess round the pivot screw and of the thumb scoop
TIGHT = 45.0                                 # the bolt fits its grooves up to here (card: 40)
STUD_R, STUD_D, DOWEL_R, DOWEL_D, WINDOW = 74.5, 6.0, 64.0, 5.0, (45.0, 69.5)
TAIL = 79.5                                  # end of the bolt
SPRING = (15.0, 27.0)                        # N, locked and open (two springs)

# ---- the grip, in (u down the grip, v from its back), see interface.g
U = [-30.0, 0.0, 6.0, 12.0, 17.0, 22.0, 28.0, 36.0, 45.0, 62.0, 80.0, 98.0, 110.0, 118.0, 126.0]
BACK = [3.0, 3.0, 2.9, 2.8, 2.5, 2.0, 1.3, 0.5, -0.5, -1.5, -1.0, 0.5, -0.5, -3.0, -4.0]     # slight palm swell, small flare at the end
FRONT = [41.0, 42.5, 45.0, 47.0, 45.8, 42.6, 39.8, 38.9, 39.2, 40.5, 40.0, 39.0, 40.5, 43.5, 44.5]    # shelf at the top (stops the hand when folded), no finger grooves
U_END = 126.0
R_TOP = 9.0                                  # front top corner
HALF_W = 15.0                                # 30 mm wide
JOINT = (28.5, 0.355)                        # metal above, wood below: u = 28.5 + 0.355 v, parallel to the bolt
SCALE_Y = 9.2                                # the plates are milled down to 3 mm under the wood
SCREWS = ((54.0, 20.0), (103.0, 19.5))       # two M5 through screws, (u, v)
NECK_LOW = 10.0                              # lower edge of the neck, under the bolt's axis
PAD = (65.0, 75.0, 5.5)                      # thumb pad: from r, to r, half height
PAD_Y = (12.4, 14.0)                         # 1 mm under the rim
ROOT_FREE = 15.0
RELIEF = Point(-308.0, CUT + 5.0).buffer(5.0, 64)          # R5 where the bow's corner enters the neck


_SRC = hashlib.sha256(Path(__file__).read_bytes() + (HERE.parent / "interface.py").read_bytes()).hexdigest()[:12]


def kept(fn):
    """Remember an outline on disk (scratch) as long as this file does not change: clear_of_bow is slow."""
    @functools.wraps(fn)
    def g(*a):
        f = I.ROOT / "scratch" / "opt4" / "cache" / f"{_SRC}_{fn.__name__}_{'_'.join(map(str, a))}.wkt"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(fn(*a).wkt)
        return wkt.loads(f.read_text())
    return g


def at(r, off=0.0, a=AXIS):
    d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    return P + d * r + np.array([-d[1], d[0]]) * off


D = at(1) - P
K = math.tan(math.radians(WEDGE))
biggest = M.biggest


def turned(g, deg):
    return affinity.rotate(g, -deg, origin=tuple(P))


def strip(r0, r1, h):
    return Polygon([at(r0, h), at(r1, h), at(r1, -h), at(r0, -h)])


# ---- lock
def nose(tip=TIP, up=0.0, lo=0.0, end=22.0):
    h = lambda r: HALF_TIP + K * (r - TIP)
    return Polygon([at(tip, h(tip) + up), at(end, h(end) + up), at(end, -h(end) - lo), at(tip, -h(tip) - lo)])


def bolt():
    b = Polygon([at(ROOT, 4), at(TIGHT - 2, 4), at(TIGHT - .5, 5.5), at(TAIL - 1.5, 5.5), at(TAIL, 4), at(TAIL, -4), at(TAIL - 1.5, -5.5), at(TIGHT - .5, -5.5), at(TIGHT - 2, -4), at(ROOT, -4)])
    return biggest(unary_union([nose(end=ROOT + .01), b]).difference(strip(*WINDOW, 3.1).buffer(-1.1).buffer(1.1)))


def notch(up, lo):
    r, w = TIP - DEEP + R_NOTCH, HALF_TIP + POCKET - R_NOTCH
    return unary_union([nose(TIP - .1, up=up, lo=lo, end=24), LineString([at(r, -w), at(r, w)]).buffer(R_NOTCH, 32)])


@kept
def hub():
    bow = I.body(17).intersection(box(-360, -40, -230, 40))
    pol = lambda r, a: P + r * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    h = unary_union([Point(P).buffer(R_HUB, 96), Polygon([M.face_pt(-9.5), M.face_pt(22), M.face_pt(17, 9), pol(18, 88), P, pol(18, -40)])])
    h = biggest(h.buffer(3, 32).buffer(-3, 32).difference(bow.buffer(.02)).buffer(0)).difference(M.round_relief(17))
    return biggest(h.difference(notch(FREE, 0)).difference(turned(notch(0, FREE), I.FOLD)))


def cutter(q, r=1.5):
    """A pocket as an end mill leaves it: inside corners r."""
    return biggest(q.buffer(-r, 32).buffer(r, 32))


def groove():
    """2.5 mm deep in the inner face of both plates; tight only up to r 41, so the bolt's solid front carries the load."""
    return cutter(unary_union([strip(15, TIGHT + TRAVEL, 4.05), strip(TIGHT - 2.1 - DEEP, TAIL + TRAVEL + .5, 6.0)]))


def slot():
    return LineString([at(STUD_R - DEEP), at(STUD_R + TRAVEL + .3)]).buffer(STUD_D / 2 + .15, 32)


def pad(grow=0.0):
    return LineString([at(PAD[0]), at(PAD[1])]).buffer(PAD[2] + grow, 32)


def scoop():
    """Recess round the pad, with a rim all round; 11 mm longer towards the hinge for the tip of the thumb."""
    return LineString([at(PAD[0] - 11), at(PAD[1] + TRAVEL + .4)]).buffer(PAD[2] + .5, 32)


# ---- grip
fb, ff = PchipInterpolator(U, BACK), PchipInterpolator(U, FRONT)


def exponent(u):
    """Squareness of the oval: 4.5 at the metal shoulder, 2.4 from the middle down (2 = ellipse)."""
    return float(np.interp(u, [24, 60], [4.5, 2.4]))


def half_width(u):
    return float(np.interp(u, [-30, 100, 126], [HALF_W, HALF_W, HALF_W + 1.0]))


def grip_outline(y=0.0):
    """Side view of the grip's rounded body at height y."""
    us = np.linspace(-30, U_END, 160)
    k = [max(0.0, 1 - (abs(y) / half_width(u)) ** exponent(u)) ** (1 / exponent(u)) for u in us]
    m, a = (fb(us) + ff(us)) / 2, (ff(us) - fb(us)) / 2
    q = Polygon([I.g(u, c - h * s) for u, c, h, s in zip(us, m, a, k)] + [I.g(u, c + h * s) for u, c, h, s in zip(us[::-1], m[::-1], a[::-1], k[::-1])])
    q = q.intersection(box(-400, -300, -100, CUT - .5)).buffer(0)
    return biggest(q.buffer(-R_TOP, 64).buffer(R_TOP, 64).union(q.difference(top_corner())))


def top_corner():
    """Where the front top corner is rounded R_TOP (the lever hits here if it is yanked with the grip down)."""
    return box(-262, -52, -200, 0)


def girth(u):
    n, a, b = exponent(u), float(ff(u) - fb(u)) / 2, half_width(u)
    t = np.linspace(0, 2 * math.pi, 2000)
    c, s = np.cos(t), np.sin(t)
    q = np.c_[a * np.sign(c) * abs(c) ** (2 / n), b * np.sign(s) * abs(s) ** (2 / n)]
    return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())


@kept
def neck():
    """Folding stop, eye round the pin, neck round the bolt. The top follows the bow with 0.5 mm of air."""
    eye = Point(P).buffer(13.0, 64)
    beam = Polygon([at(0, 13), at(60, 17), at(60, -NECK_LOW), at(8, -NECK_LOW - .5), at(0, -13)])
    flat = box(-311, CUT - 14, -262, CUT)
    n = I.clear_of_bow(unary_union([eye, beam, flat]))
    n = unary_union([n, M.spur()]).difference(RELIEF).difference(Point(P).buffer(17).intersection(box(-400, -100, P[0], 100)).difference(unary_union([eye, M.spur()])))
    return biggest(n)


@kept
def plate(y=None):
    """Side view of a plate: neck and grip in one, grip as wide as the oval is at height y (None: the full outline)."""
    q = unary_union([neck(), grip_outline(y or 0.0)])
    q = biggest(q.buffer(5, 48).buffer(-5, 48).difference(I.body(17).buffer(.001)).difference(RELIEF))      # inside corners R5
    n = np.array(affinity.rotate(Point(*M.N), I.FOLD, origin=(0, 0)).coords[0])        # root of the folded stop: R5 towards the base, up to R15 on its free side
    a = np.array([n[1], -n[0]]) * (-1 if n[1] > 0 else 1)
    free = unary_union([Polygon([P, P + a * 32, P + a * 32 + n * 22, P + n * 22]), Point(P).buffer(24)]).intersection(box(-360, -45, -312, P[1] - 2)).difference(
        Polygon([P, P + a * 32, P + a * 32 - n * 22, P - n * 22]))
    q = biggest(unary_union([q, q.buffer(ROOT_FREE, 64).buffer(-ROOT_FREE, 64).intersection(free)]).buffer(.01).buffer(-.01))
    low = M.base().intersection(box(-400, -60, -200, 0)).buffer(1.0, 32)
    low = low.buffer(-1.5, 32).buffer(1.5, 32)          # lower edge of the base plate, folded: 0.8 mm of air, corner R1.5
    q = biggest(I.clear_of_bow(q).difference(affinity.rotate(low, I.FOLD, origin=tuple(P))))
    return biggest(q.buffer(-1.2, 48).buffer(1.2, 48))


def joint(side):
    """Half plane under (+1) or above (-1) the line between metal and wood."""
    a, b = JOINT
    o = 200 * side
    return Polygon([I.g(a - 60 * b, -60), I.g(a + 100 * b, 100), I.g(a + 100 * b + o, 100), I.g(a - 60 * b + o, -60)])


@kept
def core():
    """Wood between the plates: everything the bolt and the hub do not need."""
    way = cutter(unary_union([strip(10, TAIL + TRAVEL + .8, 6.4), Point(P).buffer(R_HUB + 2.5, 64)]))
    q = plate().difference(way).difference(M.spur().buffer(1)).difference(box(-400, -60, -318, 0))
    q = q.buffer(-1.5).buffer(1.5)
    return biggest(q)


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(20, 11))
    def dr(a, g, c, al=.5, ec="k"):
        for q in getattr(g, "geoms", [g]):
            if q.is_empty: continue
            a.fill(*q.exterior.xy, fc=c, alpha=al, ec=ec, lw=.8)
            for h in q.interiors: a.fill(*h.xy, fc="w", ec=ec, lw=.8)
    for a, deg in zip(ax, (0, 150)):
        dr(a, I.body(17), "#ccc"); dr(a, M.base(), "#888"); dr(a, hub(), "#999")
        T = lambda g: turned(g, deg)
        pl = plate(); dr(a, T(pl), "#48c", .35); dr(a, T(core()), "#c96", .6); dr(a, T(bolt()), "r", .8)
        dr(a, T(scoop().intersection(plate(12.2))), "none"); dr(a, T(pad()), "#a00", .5); dr(a, T(pl.intersection(joint(1))), "#c96", .25)
        dr(a, T(I.hand_zone()), "none", 1, "#b75"); dr(a, I.sweep(), "#fa0", .2)
        a.set_aspect("equal"); a.set_xlim(-460 if deg else -370, -260 if deg else -205); a.set_ylim(-70 if deg else -160, 100 if deg else 15)
    plt.tight_layout(); plt.savefig(I.ROOT / "scratch/opt4/outline.png", dpi=70)
    for r in range(18, 54, 3):
        s = plate(9).difference(groove()).intersection(LineString([at(r, -30), at(r, 25)]))
        print(r, [round(k.length, 1) for k in getattr(s, "geoms", [s])], round(plate(9).intersection(LineString([at(r, -30), at(r, 25)])).length, 1))
    print("girth", {u: round(girth(u), 1) for u in (30, 45, 62, 80, 98, 118)})
    web = next(u for u in np.arange(0, 60, .5) if not plate(9).intersects(LineString([I.g(u, -26), I.g(u, -6)])))
    print("hand room from u", web, "to", U_END - web, "area", plate().area)
    q = turned(plate(), I.FOLD).intersection(M.base())
    print("folded plate in base mm2", round(q.area, 3), [round(v, 2) for v in q.bounds], "stop at", M.face_pt(3, 9).round(2))
    print("core pieces", core().area, core().bounds)
