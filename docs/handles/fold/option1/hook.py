"""HANDLE-DESIGN-1, the lock: Hook 3 of the handle catalogue (V tooth in V notches, nothing to set, pad opens away from the hinge),
redrawn so that its tooth is a plate of its own. Side-view outlines, frame B (x, z), handle parts in the DOWN position, mm.

What changed against Hook 3 (scratch/handle_catalogue/cards/fix_hook3, copied 2026-12-24):
  - bar = two flat 3 mm cheeks + a separate 10 mm tooth plate between them, on a 4 mm dowel in the line of force and a 3 mm one.
    Hook 3 milled the tooth between the cheeks with a 2 mm cutter, 9 mm deep, and had to break the disc's edges 1 mm for it.
  - disc 9.7 mm instead of 8, edges broken 0.2 instead of 1 mm; notch floor 0.5 mm deeper (spare depth 2.4 instead of 1.9 mm).
  - everything outside |y| 8 belongs to the two handle halves (shape.py).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import interface as I  # noqa: E402
import mechanisms as M  # noqa: E402

P = np.array(I.PIVOT)
FOLD = I.FOLD
# ---- named dimensions
BETA = 3.0                          # deg, wedge angle at the true contact, constant along the flank (log spiral about the bar's pin)
Q = np.array([-301.0, -31.0])       # pin of the bar, 6 mm
RC = 15.0                           # locking radius: the line of force passes 15 mm from the folding pin
T = P + np.array([0.0, -RC])
W = 3.3                             # half width of the tooth at T
RIM, FLOOR, TIP = 17.2, 9.85, 13.2  # disc; its floor under each notch; tip of the tooth, home
DISC, TOOTH_T, CHEEK, GAP = 9.7, 10.0, 3.0, 0.15
YC0 = TOOTH_T / 2                   # cheeks from 5 to 8
YC1 = YC0 + CHEEK
YP0 = YC1 + GAP                     # inner face of the handle halves, 8.15
WEB = 7.0                           # half width of the rib between disc and base plate
OPEN, DEEP = 8.8, 5.4               # deg: full release; how far the bar may sink past home before its tail pin meets its slot
FOOT, BREAK = 2.5, 0.2              # corner at the foot of a notch; broken edges of disc and tooth
DOWEL = M.polar(24.0, -117.0)       # 6 mm stop dowel between the halves: the folded stop
TAIL = np.array([-281.0, -37.0])    # 3 mm tail pin of the bar
PIV = np.array([-272.5, -39.6])     # pad lever: its pin, 4 mm
PAD = np.array([-262.3, -42.6])     # thumb pad
TD, NOSE = np.array([-334.0, -32.2]), np.array([-314.6, -31.0])     # 4 mm dowel through the tooth; 3 mm dowel through its tail
REND = float(np.linalg.norm(np.array(I.g(I.U_END, I.DEPTH / 2)) - P))


def spin(g, deg, c):
    return affinity.rotate(g, deg, origin=(float(c[0]), float(c[1])))


def rotp(p, deg, c):
    a = math.radians(deg)
    v = np.asarray(p, float) - c
    return np.asarray(c) + np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def turned(g, deg=FOLD):
    return spin(g, -deg, P)


big = M.biggest
disc = lambda c, d, n=48: Point(*c).buffer(d / 2, n)
pol = M.polar


def spiral(rho, sign, psi):
    psi = np.asarray(psi, float)
    r = rho * np.exp(sign * math.tan(math.radians(BETA)) * np.radians(180.0 - psi))
    return np.c_[Q[0] + r * np.cos(np.radians(psi)), Q[1] + r * np.sin(np.radians(psi))]


PSI = np.arange(160.0, 196.0, 0.5)
RIGHT = spiral(Q[0] - T[0] - W, +1, PSI)       # flank near the bar's pin: holds the folded handle against the cocking pull
LEFT = spiral(Q[0] - T[0] + W, -1, PSI)        # far flank: holds the lowered handle against folding


def tooth():
    t = Polygon(np.vstack([RIGHT, LEFT[::-1]])).buffer(0).intersection(box(-360, -38.4, -300, P[1] - TIP))
    return big(t.buffer(-0.4).buffer(0.4))


def disc_outline():
    """Disc with its two V notches: 1 used when down, 2 (turned by the fold angle) when folded."""
    v = Polygon(np.vstack([LEFT, RIGHT[::-1]])).buffer(0)
    low1 = v.intersection(Polygon([P, pol(60, -118), pol(80, -60), pol(60, -5)]))
    low2 = turned(v.intersection(Polygon([P, pol(60, -178), pol(80, -118), pol(60, -62)])))
    front = Polygon([P, pol(60, -20), pol(80, 45), pol(60, 70 - (FOLD - 150))])
    d = Point(P).buffer(RIM, 128).difference(unary_union([low1, low2, front]).difference(Point(P).buffer(FLOOR, 96)))
    d = big(d.buffer(0).buffer(FOOT, 32).buffer(-FOOT, 32))
    return unary_union([d, Point(P).buffer(9.0, 48)])


def cheek():
    """One of the two flat side plates of the bar, 3 mm."""
    c = unary_union([Polygon([(-339.2, -28.0), (-337.8, -26.6), (-300, -26.2), (-296, -36.2), (-306, -35.6), (-318, -34.8), (-327.5, -38.7),
                              (-338.6, -38.7), (-339.2, -37.9)]), Point(Q).buffer(6.0, 48)])
    c = big(c.union(LineString([Q, TAIL]).buffer(3.6, 32)).buffer(1.5).buffer(-1.5))
    return big(c.buffer(-1.0, 32).buffer(1.0, 32))


def tooth_plate():
    """Tooth, its root under the rim and the tail that the spring lifts."""
    under = box(-339.2, -38.7, -326.6, -33.0)
    tail = Polygon([(-329, -38.7), (-329, -29), (-311.4, -27.6), (-311.4, -33.9), (-316.5, -34.4)])
    r = unary_union([tooth(), unary_union([under, tail]).intersection(cheek()).difference(Point(P).buffer(RIM + 3.3, 96))])
    r = big(r.buffer(0.01).buffer(1.2, 32).buffer(-1.2, 32))                    # inside corners R1.2
    return big(unary_union([r.difference(tooth().buffer(1.3)), r.difference(Point(P).buffer(RIM + 1.2, 96)), tooth()]).buffer(0.01).buffer(-0.01))


SPRING = unary_union([Point(Q).buffer(4.9, 32).difference(Point(Q).buffer(3.3, 32)), LineString([Q + (0, 4.1), Q + (13, 3.6), (-270.8, -29.8)]).buffer(.75)])
LEG = LineString([Q + (0, -4.1), (-316.5, -35.1), (-321.5, -37.05)]).buffer(.75)


def dowel_stop():
    """Pad of the rib on which the stop dowel lands when folded (0.35 mm later than the notch: the V centres first)."""
    dc = rotp(DOWEL, -FOLD, P)
    v = dc - P
    t = np.array([v[1], -v[0]]) / np.linalg.norm(v)
    n = np.array([-t[1], t[0]])
    a = dc + t * (3.0 + 0.35)
    return Polygon([a + n * 2.4, a + n * 3 + t * .6, a + n * 3 + t * 11, a - n * 3 + t * 11, a - n * 3 + t * .6, a - n * 2.4])


FACE_CLR = 0.03                      # base plate and rib end on one flat face, this far off the bow in the drawing (they touch it)
BOW_SIDE = Polygon([M.face_pt(-60, FACE_CLR), M.face_pt(60, FACE_CLR), M.face_pt(60, -60), M.face_pt(-60, -60)])


def web():
    """Rib. Its front edge is the bow's inclined face, carried on straight below the bow's lower corner (z -10) down to the disc:
    no step where the base plate stops."""
    w = Polygon([M.face_pt(-13, -1), M.face_pt(11.5, -1), M.face_pt(11.5, 9), (-331.5, 12.6), (-331.5, 4.0), pol(9, 120), P, pol(9, -30)])
    w = unary_union([w, dowel_stop().intersection(box(-400, -50, -320.9, 50))])
    ck = cheek().buffer(.4)
    w = w.difference(unary_union([turned(spin(ck, a, Q)) for a in (0, 3, 6, OPEN)]))
    return big(w.difference(BOW_SIDE).buffer(0))


def lever(part="all"):
    """Pad lever, 2.4 mm of 7075 with the pad in one piece, sunk in the left half: pushing the pad down the grip lifts the bar's tail pin."""
    v = (TAIL - PIV) / np.linalg.norm(TAIL - PIV)
    n = np.array([-v[1], v[0]])
    n = n if n[1] < 0 else -n
    o = PIV + n * 1.5
    arm = Polygon([o, TAIL + v * 2.4 + n * 1.52, TAIL + v * 2.4 + n * 4.4, PIV + n * 4.4 - v * 1.0])
    g = unary_union([arm, Point(PIV).buffer(4.2, 32), LineString([PIV, PAD]).buffer(3.4, 32), pad()])
    return big(g.buffer(1).buffer(-1).difference(LineString([TAIL, TAIL + v * 6]).buffer(1.51, 32)))


def pad(front=3.8):
    return spin(box(PAD[0] - 5.5, PAD[1] - 4, PAD[0] + front, PAD[1] + 4).buffer(-2).buffer(2), -18, PAD)


def follow(pin):
    """Smallest turn of the pad lever (deg) that brings its arm up to the tail pin."""
    a, c = -8.0, 45.0
    lv = lever()
    for _ in range(18):
        m = (a + c) / 2
        if spin(lv, -m, PIV).intersection(pin).area > 1e-3:
            c = m
        else:
            a = m
    return a


LEVER_TURN = -follow(spin(disc(TAIL, 3), OPEN, Q))          # deg (negative: clockwise in the side view) for full release
