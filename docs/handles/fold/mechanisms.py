"""HANDLE-CONCEPT: three complete folding mechanisms on the interface of interface.py, as block models with checks.

  pin     cross pin with a tapered nose in the left ear; a button beside the neck pushes it out through a yoke on the right
  rocker  hooked bar, like the back lock of a folding knife (two 5 mm side plates round a fixed hub)
  key     press a thumb pad, pull, turn, let go: a tapered key drops into a slot of the hub (two side plates, 6.5 mm at
          the neck, 5 mm inside the wood)

path_check() moves the parts as 3D bodies (tilting ones too, wood included) and lists every overlap.
solids() refuses to write a part whose volume is not the volume of its drawn sections.
seat_check() answers, for each lock: what touches first, which way it pushes, the wedge angle there, the play left.

Every part is a flat plate shape (side-view outline, y from, y to), which is also how it is milled.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mechanisms.py
-> model/<name>_down.step, _folded.step, model/<name>.glb (parts in the down position) and model/mechanisms.json
"""
from __future__ import annotations

import functools
import json
import math
import sys
from dataclasses import dataclass, field

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import interface as I

OUT = I.HERE / "model"
P = np.array(I.PIVOT)
WEDGE = 4.0           # deg per loaded flank: below the friction angle even when greasy (mu 0.08 = 4.6 deg)
PIN_D = 8.0           # folding pin
CORE, PLATE, HUB = 12.0, 5.0, 15.0     # bone thickness; side plate thickness; hub thickness (|y| <= 7.5)
PY0, PY1 = 7.7, 12.7  # side plates, 0.2 beside the hub (0.2 mm bronze or PTFE washer)
EAR0, EAR1 = 6.2, 13.2                 # ears of the pin mechanism, 7 mm
BASE_T, SCREW_T = 9.0, 12.0             # base plate; the same across its three screws
CHEEK_Z = I.CHEEK_CUT_Z
RHO = {"7075": 2.81e-3, "steel": 7.85e-3, "spring": 2.5e-3, "maple": 0.706e-3}


@dataclass
class Part:
    name: str
    group: str                    # fixed | moving | latch
    poly: object
    y0: float
    y1: float
    mat: str = "7075"
    holes: list = field(default_factory=list)      # (x, z, d) right through, or (x, z, d, y from, y to): blind
    release: object = None        # latch only: ("shift", (dx, dy, dz)), ("turn", (x, z), deg) about y,
    #                               ("tilt", (x, y, z), (ax, ay, az), deg): a see-saw, or ("lift", mm, fn): fn(s) mm along y
    nose: object = None           # round part: (y where the taper starts, diameter at y1)
    cones: list = field(default_factory=list)      # tapered holes (x, z, d at y0, d at y1), as deep as the part
    ramp: object = None           # (corner xz, direction xz, length, y0, y1): slope the lock pin climbs
    m6: bool = False
    loft: bool = False            # the grip: oval sections instead of a plate
    cuts: list = field(default_factory=list)       # pockets (outline, y from, y to)
    whole: object = None          # hub and ears: the outline with the base plate it is one piece with (for the stress solve)

    def through(self):
        return [h for h in self.holes if len(h) == 3]

    def pockets(self):
        return [*self.cuts, *((Point(h[0], h[1]).buffer(h[2] / 2, 32), h[3], h[4]) for h in self.holes if len(h) == 5)]

    def area(self):
        """Side view with the through holes (blind ones and pockets are not in it)."""
        a = self.poly
        for x, z, d in [*self.through(), *((x, z, 8.0) for x, z, *_ in self.cones)]:
            a = a.difference(Point(x, z).buffer(d / 2, 32))
        return a.buffer(0).simplify(0.005).buffer(0)

    def section(self, y):
        """The part cut at height y: everything drawn except the slanted M6 holes."""
        a = self.poly
        if self.nose and y > self.nose[0]:
            r0 = (a.bounds[2] - a.bounds[0]) / 2
            a = Point(a.centroid).buffer(r0 + (self.nose[1] / 2 - r0) * (y - self.nose[0]) / (self.y1 - self.nose[0]), 32)
        k = (y - self.y0) / (self.y1 - self.y0)
        off = [Point(x, z).buffer(d / 2, 32) for x, z, d in self.through()]
        off += [Point(x, z).buffer((d0 + (d1 - d0) * k) / 2, 32) for x, z, d0, d1 in self.cones]
        off += [q for q, a0, a1 in self.pockets() if a0 < y < a1]
        if self.ramp:
            o, v, n, h0, h1 = self.ramp
            if h0 < y < h1:
                off.append(ramp_strip(o, v, n * (y - h0) / (h1 - h0), n + 6))
        return a.difference(unary_union(off)).buffer(0) if off else a

    def volume(self):
        """mm3 from the drawn sections: exactly area() x thickness for a plain plate."""
        ys = {self.y0, self.y1, *(y for _, a, b in self.pockets() for y in (a, b))}
        if self.nose:
            ys.add(self.nose[0])
        if self.ramp:
            ys |= set(self.ramp[3:])
        ys = sorted(y for y in ys if self.y0 <= y <= self.y1)
        fine = bool(self.cones or self.nose or self.ramp)
        v = 0.0
        for a, b in zip(ys, ys[1:]):
            n = 24 if fine else 1
            v += sum(self.section(a + (b - a) * (i + 0.5) / n).area for i in range(n)) * (b - a) / n
        if self.m6:                                  # 6.6 mm holes, 11 mm heads 4 mm deep, square to the inclined face
            v -= 3 * math.pi * (3.3 ** 2 * (SCREW_T - 4.0) + 5.5 ** 2 * 4.0)
        return v


def ramp_strip(o, v, a, b):
    side = np.array([-v[1], v[0]]) * 20
    return Polygon([o + v * a - side, o + v * a + side, o + v * b + side, o + v * b - side])


def polar(r, deg, c=P):
    return np.array([c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))])


def tie(a, ra, b, rb):
    return unary_union([Point(a).buffer(ra, 32), Point(b).buffer(rb, 32)]).convex_hull


def biggest(q):
    return max(getattr(q, "geoms", [q]), key=lambda k: k.area)


def smooth(q, r=1.5):
    return biggest(q.buffer(-r, 64).buffer(2 * r, 64).buffer(-r, 64))


# ---- shared shapes
N = np.array(I.FACE_N) / np.linalg.norm(I.FACE_N)
S = np.array([-N[1], N[0]]) * -1.0             # up along the inclined face


def face_pt(z, out=0.0):
    x = (I.FACE_D - I.FACE_N[1] * z) / I.FACE_N[0]
    return np.array([x, z]) + N * out




def base(z0=-7.0, y=I.PLATE_Y):
    """The base plate: 9 mm, and 12 mm across the screws, where it bends. Up to |y| 20.5 it reaches the top of the bow's
    face; the outer 3 mm lose a corner under the riser."""
    z1, zs = I.PLATE_TOP_Z, 9.0
    q = Polygon([face_pt(z0), face_pt(z1), face_pt(z1, SCREW_T), face_pt(zs, SCREW_T), face_pt(zs, BASE_T), face_pt(z0, BASE_T)]
                if z0 < zs else [face_pt(z0), face_pt(z1), face_pt(z1, SCREW_T), face_pt(z0, SCREW_T)])
    return biggest(q.difference(I.body(y).buffer(0.02)))


def base_parts(z0=-7.0):
    return [Part("base", "fixed", base(z0), -I.PLATE_Y, I.PLATE_Y, m6=True),
            Part("base edge left", "fixed", base(z0, 24), I.PLATE_Y, 23.5), Part("base edge right", "fixed", base(z0, 24), -23.5, -I.PLATE_Y)]


def spur():
    """Folded stop: a shoulder on the bone that lands on the outer face of the base plate."""
    c = face_pt(3.0, BASE_T)                    # contact point on the base, folded
    tip = Polygon([c + S * -4.5, c + S * 4.5, c + S * 4.5 + N * 9, c + S * -4.5 + N * 9])
    s = unary_union([tip, Point(P).buffer(9)]).convex_hull.difference(
        Polygon([face_pt(-60, BASE_T), face_pt(60, BASE_T), face_pt(60, -60), face_pt(-60, -60)]))
    return affinity.rotate(biggest(s), I.FOLD, origin=tuple(P))


def bone(u_end):
    """Neck, folded stop and the tongue that runs down inside the grip."""
    t = Polygon([I.g(8, 7), I.g(u_end, 11), I.g(u_end, 31), I.g(8, 35)]).buffer(-2).buffer(2)
    b = unary_union([I.neck_outline(), t])
    b = biggest(b.difference(Point(P).buffer(17).intersection(box(-400, -100, P[0], 100))).union(Point(P).buffer(11, 32)))
    b = unary_union([b, spur()]).difference(corner_relief())
    return smooth(I.clear_of_bow(b), 1.2)


def corner_relief():
    """The bow's lower rear corner as the neck sees it: a 5 mm radius that keeps 0.5 mm off the sharp edge, running out
    gently to the flat at x -299. Without it the inside corner of the neck is sharp, right above the lock pin."""
    b = I.body(17).intersection(box(-360, -40, -230, 40)).buffer(-5, 64).buffer(6.4, 64)
    b = b.intersection(Polygon([(-330, -40), (-309, -40), (-298.9, CHEEK_Z), (-290, CHEEK_Z + 3), (-290, 10), (-330, 10)]))
    return biggest(b.buffer(-5, 64).buffer(5, 64))


# The bow's outline has a sharp corner here (all of |y| <= 24). Whatever wraps round it gets a round relief, or its own
# inside corner is sharp: R4, one 8 mm end mill (12-24, second audit).
BOW_CORNER, RELIEF_R = np.array([-320.06, -13.97]), 4.0


def round_relief(ymax):
    b = I.body(ymax).intersection(box(-360, -40, -230, 40))
    assert b.distance(Point(BOW_CORNER)) < 0.05, "the bow's corner has moved"
    q = Point(BOW_CORNER + np.array([0.889, 0.458]) * 3.0).buffer(RELIEF_R, 64)
    assert q.contains(Point(BOW_CORNER).buffer(0.8))
    return q


GRIP_HOLES = [(*I.g(33, 21), PIN_D), (*I.g(84, 21), PIN_D)]


def grip(cut):
    """Outline of the grip body, 41 mm away from the pivot so that ears and hub pass."""
    return biggest(I.grip_outline().difference(Point(P).buffer(cut, 64)))


TAPER = math.tan(math.radians(WEDGE))
ENGAGED, RESERVE = 3.0, 1.6           # lock pin in the ear; how much deeper it can sink
PRESS = ENGAGED + 0.6                 # button travel that frees the handle
BUTTON = I.g(6, 17)                   # beside the neck, above the hand (the hand starts at u 13)


def _pin():
    """Bone 12 mm; the lock pin sits in the neck at r 30 and enters the left ear by 3 mm from inside. A yoke on the
    right side ties it to a push rod whose button stands 4.4 mm proud of the left side, clear of the ears."""
    r, ax = 30.0, math.degrees(math.atan2(I.NECK[1] - P[1], I.NECK[0] - P[0]))
    c1, c2 = polar(r, ax - 4.0), polar(r, ax - 4.0 - I.FOLD)
    a2 = ax - 4.0 - I.FOLD
    tongue = LineString([polar(r, a2 + k) for k in range(0, 33, 2)]).buffer(4.5, cap_style="flat")     # ramp, folded side only
    ear = unary_union([tie(P, 12, c1, 8.5), tie(P, 12, c2, 8.5), Point(P).buffer(14), tongue,
                       Polygon([face_pt(-7), face_pt(22), face_pt(12, 14), polar(12, 175), P, polar(12, -60)])])
    bow = I.body(24).intersection(box(-360, -40, -230, 40))
    ear = smooth(ear.difference(bow.buffer(0.3)), 1.5).difference(bow.buffer(0.05))
    ear = biggest(ear.difference(round_relief(24)))
    small = biggest(ear.intersection(unary_union([Point(P).buffer(18), box(-346, P[1] + 4, -100, 60)])))
    B = np.array(BUTTON)
    # the neck is 2 mm deeper round the lock pin (downwards) and wide enough for the push rod
    neck = biggest(I.clear_of_bow(LineString([polar(22, ax - 4), polar(40, ax - 4)]).buffer(9.3, 32)).difference(corner_relief()))
    b = unary_union([bone(90), I.clear_of_bow(Point(B).buffer(7.5)), neck])
    b = smooth(biggest(b.buffer(4, 64).buffer(-4, 64).difference(I.body(17).buffer(0.001)).difference(corner_relief())), 1.2)
    b = biggest(I.clear_of_bow(b))
    d_face = 8.0 - 2 * RESERVE * TAPER          # pin diameter at the ear's inner face when home
    e2 = polar(1.0, a2 + 90, (0, 0))            # from the folded hole towards where the pin comes from
    yk0 = -CORE / 2 - RESERVE - 0.3
    return [
        *base_parts(),
        Part("ear left", "fixed", ear, EAR0, EAR1, holes=[(*P, PIN_D)],
             cones=[(*c, d_face, d_face - 2 * (EAR1 - EAR0) * TAPER) for c in (c1, c2)],
             ramp=(polar(r, a2 + 17.5), e2, 6.0, EAR0, EAR0 + ENGAGED + RESERVE + 0.2)),
        Part("ear right", "fixed", small, -EAR1, -EAR0, holes=[(*P, PIN_D)]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -EAR1, EAR1, "steel"),
        Part("bone", "moving", b, -CORE / 2, CORE / 2, holes=[(*P, PIN_D), (*c1, 8.0), (*B, 6.0), *GRIP_HOLES]),
        Part("tapered pin", "latch", Point(c1).buffer(4.0, 32), yk0, EAR0 + ENGAGED, "steel",
             release=("shift", (0.0, -PRESS, 0.0)), nose=(EAR0 - RESERVE, 8.0 - 2 * (ENGAGED + RESERVE) * TAPER)),
        Part("yoke", "latch", tie(c1, 5.0, B, 5.0), yk0 - 3.0, yk0, "steel", release=("shift", (0.0, -PRESS, 0.0))),
        Part("push rod", "latch", Point(B).buffer(3.0, 32), yk0, 17.0, "steel", release=("shift", (0.0, -PRESS, 0.0))),
        Part("button", "latch", Point(B).buffer(6.0, 32), 17.0, 20.4, "steel", release=("shift", (0.0, -PRESS, 0.0))),
        Part("grip left", "moving", grip(41), 0.2, 16, "maple", loft=True, holes=[(*B, 13.0)]),
        Part("grip right", "moving", grip(41), -16, -0.2, "maple", loft=True),
    ], {"r_lock": r, "lock_xz_down": c1.round(1).tolist(), "lock_xz_folded": c2.round(1).tolist(), "button_xz": B.round(1).tolist(),
        "engaged_mm": ENGAGED, "press_mm": PRESS, "button_proud_mm": 4.4, "spring_room_locked_pressed_mm": [11.0, round(11.0 - PRESS, 1)]}


def wedge_tooth(tip, line, half, depth, back):
    """Tooth pointing along `line` (unit) from its root to `tip`; both flanks open WEDGE deg."""
    n = np.array([-line[1], line[0]])
    k = math.tan(math.radians(WEDGE))
    a, b = np.array(tip), np.array(tip) - line * (depth + back)
    return Polygon([a + n * half, a - n * half, b - n * (half + k * (depth + back)), b + n * (half + k * (depth + back))])


def hub(r, z0=-7.0):
    bow = I.body(17).intersection(box(-360, -40, -230, 40))
    h = unary_union([Point(P).buffer(r, 64),
                     Polygon([face_pt(-9.5), face_pt(22), face_pt(17, BASE_T), polar(r, 88), P, polar(r, -40)])])
    return biggest(h.difference(bow.buffer(0.02)).difference(round_relief(17)).buffer(0))


HOOK_TURN = 10.0
HOOK = {"pin": np.array([-296.0, -36.0]), "arm": 15.0, "rim": 16.5, "tip": 2.7, "half": 3.0, "sink": 1.5, "free": 0.45}


def arc_flank(k, q, sign, back, ahead):
    """Flank through k as an arc whose centre is moved off the rocker pin q, so that the surface makes WEDGE deg with the
    tooth's own swing everywhere on it. back / ahead: how far it runs before and after k, mm."""
    v = k - q
    rho = np.linalg.norm(v)
    w = math.radians(WEDGE) * sign
    n = np.array([v[0] * math.cos(w) - v[1] * math.sin(w), v[0] * math.sin(w) + v[1] * math.cos(w)]) / rho
    c = k - n * rho
    a0 = math.atan2(n[1], n[0])
    return c, rho, a0, [c + rho * np.array([math.cos(a0 + t / rho), math.sin(a0 + t / rho)]) for t in np.linspace(back, ahead, 25)]


def hook_geometry():
    q, arm = HOOK["pin"], HOOK["arm"]
    d = np.linalg.norm(q - P)
    ang = math.degrees(math.atan2(*(q - P)[::-1])) - math.degrees(math.acos(arm / d))
    t = polar(arm, ang)                          # middle of the tooth
    e = (q - t) / np.linalg.norm(q - t)          # tooth to rocker pin
    up = np.array([-e[1], e[0]])                 # into the hub
    h = (HOOK["tip"] - (HOOK["rim"] - arm)) / 2  # middle of the engaged flank
    # far flank: holds the lowered grip against folding. near flank (rocker pin side): holds the folded one against unfolding
    out = {}
    for name, side in (("far", -1.0), ("near", 1.0)):
        k = t + up * h + e * HOOK["half"] * side
        # moving into the hub the angle about q falls (up is -90 deg from t - q): arcs run from + (root) to - (tip)
        out[name] = dict(k=k, **dict(zip(("c", "rho", "a0", "pts"), arc_flank(k, q, side, 7.5, -(HOOK["tip"] - h) - 0.0))))
        out[name]["long"] = arc_flank(k, q, side, 9.0, -(HOOK["tip"] - h) - HOOK["sink"] - 1.3)[3]
        n = (k - out[name]["c"]) / out[name]["rho"]
        out[name]["arm_mm"] = abs(float((k - P)[0] * n[1] - (k - P)[1] * n[0]))
    return q, t, e, up, out


def _rocker():
    q, t, e, up, fl = hook_geometry()
    far, near = fl["far"], fl["near"]
    tooth = Polygon([*far["pts"], *near["pts"][::-1]])
    away = lambda pts, s: [p + e * s for p in pts]
    # each notch touches one flank only; the other side stands off, and the bottom is deep enough to sink further
    n_down = Polygon([*far["long"], *away(near["long"], HOOK["free"])[::-1]])
    n_fold = Polygon([*away(far["long"], -HOOK["free"]), *near["long"][::-1]])
    n_down, n_fold = (n.buffer(-1.5, 64).buffer(1.5, 64) for n in (n_down, n_fold))      # 1.5 mm radius at the foot
    hb = hub(HOOK["rim"]).difference(n_down).difference(affinity.rotate(n_fold, -I.FOLD, origin=tuple(P)))
    low = HOOK["rim"] - HOOK["arm"] + HOOK["sink"] + 0.4 + 4.5    # bar stays 0.4 mm off the rim even after sinking
    bar = unary_union([tooth, LineString([t - up * low, q - up * 1.5]).buffer(4.5, 32), Point(q).buffer(6.5, 32)])
    bar = unary_union([bar.buffer(0.6).buffer(-0.6), tie(q, 5, q + e * 21 - up * 0.5, 4)])
    rim = Point(P).buffer(HOOK["rim"] + HOOK["sink"] + 0.4, 64)    # nothing but the tooth may come near the hub
    bar = biggest(unary_union([bar.difference(rim), tooth]))
    turn_away = HOOK_TURN
    pl = unary_union([bone(90), tie(q, 8, I.g(24, 14), 8)])
    pl = biggest(pl.buffer(3, 64).buffer(-3, 64).difference(I.body(17).buffer(0.001)).difference(corner_relief()))   # 3 mm inside corners
    pl = smooth(I.clear_of_bow(pl), 1.2)
    spacer = Polygon([I.g(24, 8), I.g(90, 11), I.g(90, 31), I.g(24, 34)]).buffer(-2).buffer(2)
    tab = q + e * 19
    sweep_tab = Point(tab).buffer(3.2)
    for a in range(-4, int(turn_away) + 1, 2):           # room below too, or the tab would stop the tooth from sinking
        sweep_tab = sweep_tab.union(affinity.rotate(Point(tab).buffer(3.2), a, origin=tuple(q)))
    parts = [
        *base_parts(),
        Part("hub", "fixed", biggest(hb), -HUB / 2, HUB / 2, holes=[(*P, PIN_D)]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -PY1, PY1, "steel"),
        Part("plate left", "moving", biggest(pl.difference(sweep_tab.convex_hull)), PY0, PY1,
             holes=[(*P, PIN_D), (*q, 6), *GRIP_HOLES]),
        Part("plate right", "moving", pl, -PY1, -PY0, holes=[(*P, PIN_D), (*q, 6), *GRIP_HOLES]),
        Part("spacer", "moving", spacer, -PY0, PY0, "maple", holes=GRIP_HOLES),
        Part("rocker", "latch", bar, -7.2, 7.2, holes=[(*q, 6)], release=("turn", tuple(q), turn_away)),
        Part("thumb tab", "latch", Point(tab).buffer(2.5, 32), 7.2, 19.0, "steel", release=("turn", tuple(q), turn_away)),
        Part("rocker pin", "moving", Point(q).buffer(3, 32), -PY1, PY1, "steel"),
        Part("grip left", "moving", grip(52), 0.2, 16, "maple", loft=True,
             holes=[(*np.array(sweep_tab.convex_hull.centroid.coords[0]), 11.0)]),
        Part("grip right", "moving", grip(52), -16, -0.2, "maple", loft=True),
    ]
    return parts, {"r_lock": round(min(far["arm_mm"], near["arm_mm"]), 2), "arm_down_folded_mm": [round(far["arm_mm"], 2), round(near["arm_mm"], 2)],
                   "tooth_xz_down": t.round(1).tolist(), "rocker_pin_xz": q.tolist(), "bar_off_load_line_mm": round(low - 0.6, 1)}


KEY_DIR, KEY_PULL = -80.0, 8.0
KEY_R = 1.5           # inside corner at the foot of the key's slot
KEY_SINK = 1.0        # the key can go this much deeper before anything else touches
CATCH = polar(14.5, -36.0)      # catch pin, 5 mm, through the left plate into the hub's face
KPLATE = 6.5                    # side plates at the neck; 5 mm from KSTEP_R outwards (one step milled in the outer face)
KY1, KSTEP_R = PY0 + KPLATE, 44.0
CATCH_IN, CATCH_HOLE = 2.5, 7.2 # catch pin in the hub; its hole: 1.1 mm of room all round, so the key can sink first
SAW_Y, SAW_T, SAW_GAP, SAW_RIM, SAW_UP = 17.3, 2.0, 2.8, 2.75, 3.5   # strip: underside, thickness; pin: shoulder to clip, clip radius; stroke


def key_hole_wall():
    """Metal between the catch pin's hole and the rim (or the slot) of the hub, along the way a straight pull drives the pin."""
    d = np.array([math.cos(math.radians(KEY_DIR)), math.sin(math.radians(KEY_DIR))])
    hb = next(p for p in _key()[0] if p.name == "hub").poly
    return min(LineString([CATCH + o + d * math.sqrt((CATCH_HOLE / 2) ** 2 - o @ o), CATCH + o + d * 40]).intersection(hb).length
               for o in (np.array([d[1], -d[0]]) * k for k in np.linspace(-2.5, 2.5, 11)))


def catch_lift(s, half):
    """The see-saw's end is loose on the catch pin: the pin stays square in its hole and rises when the strip's highest
    point under the clip has taken up the gap."""
    a = math.asin(SAW_UP / half) * s
    return max(0.0, half * math.sin(a) + SAW_T / math.cos(a) + SAW_RIM * math.sin(a) - SAW_GAP)


def _key():
    d = np.array([math.cos(math.radians(KEY_DIR)), math.sin(math.radians(KEY_DIR))])
    R = 20.0
    tooth = wedge_tooth(P + d * 13.2, -d, 5.0, 7.0, 0.5)
    more = KEY_SINK + 0.2                        # same flank lines as the key, only deeper: the flanks touch first
    slot = wedge_tooth(P + d * (13.2 - more), -d, 5.0 - TAPER * more, 7.0 + more, 6.0)
    slot = slot.buffer(-KEY_R, 64).buffer(KEY_R, 64)               # round foot of the slot, and the key's tip to match
    tooth = biggest(unary_union([tooth.buffer(-KEY_R, 64).buffer(KEY_R, 64), tooth.difference(Point(P).buffer(17.0, 64))]))
    hb = hub(R).difference(slot).difference(affinity.rotate(slot, -I.FOLD, origin=tuple(P)))
    root = unary_union([tooth, Point(P + d * 23.5).buffer(3.2), Point(I.NECK).buffer(5.5), Point(polar(23.5, -62)).buffer(3.2)])
    root = unary_union([root.convex_hull.difference(Point(P).buffer(R + KEY_SINK + 0.2, 64)), tooth])
    near_bow = I.body(24).intersection(box(-360, -40, -230, 40)).buffer(KEY_SINK + 0.1)      # no flat stop here
    root = biggest(I.clear_of_bow(biggest(root), 0.5).difference(near_bow))
    pl = unary_union([bone(90).difference(spur().difference(Point(P).buffer(11))), root,
                      LineString([P, P - d * KEY_PULL]).buffer(8.5, 32)])
    pl = biggest(pl.difference(near_bow))
    slot_p = LineString([P + d * (KEY_SINK + 0.1), P - d * KEY_PULL]).buffer(PIN_D / 2 + 0.02, 32)
    pl = biggest(pl.buffer(4, 64).buffer(-4, 64).difference(near_bow).difference(corner_relief()))        # 4 mm inside corners
    pl = biggest(pl.buffer(-0.8, 64).buffer(0.8, 64).difference(slot_p).buffer(0))
    b_out = base(y=24)                                # full plate in the middle and outside; cut back beside the hub
    b_in = base(8.0, 24)
    foot = biggest(b_out.difference(b_in))
    step = box(-360, -170, -200, 30).difference(Point(P).buffer(KSTEP_R, 128))      # thinner inside the wood
    k1, k2 = np.array([-302.0, -32.0]), np.array([-315.0, -34.5])     # dowels that tie the key to the plates
    post = P + d * 24.0                                           # hook for the two pull springs
    holes = [(*k1, 5.0), (*k2, 5.0), (*post, 3.0), *GRIP_HOLES]
    c1, c2 = CATCH, polar(14.5, -36.0 - I.FOLD)
    B = np.array(BUTTON)
    mid = (c1 + B) / 2
    w = (B - c1) / np.linalg.norm(B - c1)
    half = float(np.linalg.norm(B - c1)) / 2
    deg = math.degrees(math.asin(SAW_UP / half))                  # nose up 3.5 mm, thumb end in 3.5 mm
    saw = ("tilt", (mid[0], SAW_Y, mid[1]), (float(w[1]), 0.0, float(-w[0])), deg)
    lift = ("lift", catch_lift(1.0, half), lambda s: catch_lift(s, half))
    strip = tie(c1, 4.0, B, 5.0).difference(near_bow)
    top, h2 = SAW_Y + SAW_T, HUB / 2
    blind = [(*c, CATCH_HOLE, h2 - CATCH_IN - 0.4, h2) for c in (c1, c2)]
    spring = tie(P, 2.2, post, 2.2).difference(Point(P).buffer(4.3)).difference(Point(post).buffer(1.55))
    parts = [
        *base_parts(8.0),
        Part("base foot left", "fixed", foot, KY1 + 0.2, 23.5),
        Part("base foot right", "fixed", foot, -23.5, -KY1 - 0.2),
        Part("hub", "fixed", biggest(hb), -h2, h2, holes=[(*P, PIN_D), *blind]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -19.4, 19.4, "steel"),
        Part("plate left", "moving", pl, PY0, KY1, holes=[*holes, (*c1, 5.2)], cuts=[(step, PY1, KY1)]),
        Part("plate right", "moving", pl, -KY1, -PY0, holes=holes, cuts=[(step, -KY1, -PY1)]),
        Part("key", "moving", root, -7.2, 7.2, holes=holes[:3]),
        Part("dowel 1", "moving", Point(k1).buffer(2.5, 32), -KY1, KY1, "steel"),
        Part("dowel 2", "moving", Point(k2).buffer(2.5, 32), -KY1, KY1, "steel"),
        Part("spring post", "moving", Point(post).buffer(1.5, 32), -19.4, 19.4, "steel"),
        Part("spring left", "moving", spring, KY1 + 0.2, KY1 + 4.7, "spring"),
        Part("spring right", "moving", spring, -KY1 - 4.7, -KY1 - 0.2, "spring"),
        Part("catch pin", "latch", Point(c1).buffer(2.5, 32), h2 - CATCH_IN, SAW_Y, "steel", release=lift),
        Part("catch pin neck", "latch", Point(c1).buffer(1.5, 32), SAW_Y, SAW_Y + SAW_GAP, "steel", release=lift),
        Part("catch pin clip", "latch", Point(c1).buffer(SAW_RIM, 32), SAW_Y + SAW_GAP, SAW_Y + SAW_GAP + 0.8, "steel", release=lift),
        Part("catch strip", "latch", strip, SAW_Y, top, "steel", release=saw, holes=[(*c1, 4.4)]),
        Part("catch post", "moving", Point(mid).buffer(2.5, 32), KY1, SAW_Y, "steel"),
        Part("thumb pad", "latch", Point(B).buffer(6.0, 32), top, top + 1.8, "steel", release=saw),
        Part("grip", "moving", grip(46), -16, 16, "maple", loft=True, holes=[(*B, 14.0, 12.0, 16.0)]),
    ]
    return parts, {"r_lock": 13.2 + 3.5, "pull_mm": KEY_PULL, "pull_dir_deg": KEY_DIR, "catch_xz": c1.round(1).tolist(),
                   "thumb_pad_xz": B.round(1).tolist(), "thumb_travel_mm": SAW_UP, "tilt_deg": round(deg, 1), "tilt_half_mm": round(half, 1),
                   "catch_pin_lift_mm": round(lift[1], 2), "catch_pin_clear_of_hub_mm": round(lift[1] - CATCH_IN, 2)}


SKIN = 2.5            # less wood than this over a pocket is cut right through


def heights(k):
    """Lowest and highest y a part reaches while the latch opens."""
    c = np.array(k.poly.exterior.coords)
    T = [latch_pose(k, s) for s in np.linspace(0, 1, 9)] if k.release else [np.eye(4)]
    hs = [(t @ np.array([x, h, z, 1.0]))[1] for t in T for x, z in c for h in (k.y0, k.y1)]
    return min(hs), max(hs)


def pocket_wood(parts):
    """Room in the wood for every metal part inside it, over that part's whole travel."""
    opened = []
    for w in parts:
        if not w.loft:
            continue
        for k in inside(w, parts):
            a, b = heights(k)
            q = k.poly.buffer(0.6) if k.release and k.release[0] == "tilt" else pocket(k).buffer(0.1)
            gap = 0.3 if k.release else 0.01
            a, b = a - gap, b + gap
            if k.group == "latch" and w.y1 - b < SKIN and w.y1 > 1:
                b = w.y1 + 1
            if k.group == "latch" and a - w.y0 < SKIN and w.y0 < -1:
                a = w.y0 - 1
                opened.append(f"{w.name}: open on the right over the {k.name}")
            w.cuts.append((biggest(q), max(a, w.y0 - 1), min(b, w.y1 + 1)))
    return opened


def build(name):
    parts, info = {"pin": _pin, "rocker": _rocker, "key": _key}[name]()
    plate = next(p for p in parts if p.name == "base").poly
    for p in parts:                                  # hub and ears are one piece with the base plate: drawn up to it
        if p.name in ("hub", "ear left", "ear right"):
            p.whole, p.poly = p.poly, biggest(p.poly.difference(plate))
    info["wood_pockets"] = pocket_wood(parts)
    return parts, info


BUILD = {n: functools.partial(build, n) for n in ("pin", "rocker", "key")}


# ---- motion: t 0 down .. 1 folded, as a list of 4x4 for the moving group; s = latch release 0..1
def turn(deg, c):
    a = math.radians(deg)
    T = np.eye(4)                                 # +deg = rearward and up (about +y)
    T[0, 0] = T[2, 2] = math.cos(a)
    T[0, 2], T[2, 0] = math.sin(a), -math.sin(a)
    o = np.array([c[0], 0, c[1]])
    T[:3, 3] = o - T[:3, :3] @ o
    return T


def shift(v):
    T = np.eye(4)
    T[:3, 3] = v
    return T


def pose(name, deg, pull=0.0):
    T = turn(deg, P)
    if name == "key" and pull:
        d = np.array([math.cos(math.radians(KEY_DIR)), 0, math.sin(math.radians(KEY_DIR))])
        T = T @ shift(d * KEY_PULL * pull)
    return T


def latch_pose(p, s):
    if p.release is None or s == 0:
        return np.eye(4)
    if p.release[0] == "shift":
        return shift(np.array(p.release[1]) * s)
    if p.release[0] == "lift":
        return shift((0.0, p.release[2](s), 0.0))
    if p.release[0] == "tilt":
        return trimesh.transformations.rotation_matrix(math.radians(p.release[3] * s), p.release[2], p.release[1])
    return turn(-p.release[2] * s, p.release[1])   # tooth away from the hub


def move2d(q, T):
    return affinity.affine_transform(q, [T[0, 0], T[0, 2], T[2, 0], T[2, 2], T[0, 3], T[2, 3]]).buffer(0)


def shapes(name, parts, deg, pull=0.0, s=0.0):
    M, out = pose(name, deg, pull), []
    for p in parts:
        T = np.eye(4) if p.group == "fixed" else M @ latch_pose(p, s)
        a, y0, y1 = p.area(), p.y0, p.y1
        if p.release and p.release[0] == "tilt" and s:        # side view kept, heights over the whole part
            c = np.array(a.exterior.coords)
            y = [(latch_pose(p, s) @ np.array([x, h, z, 1.0]))[1] for x, z in c for h in (y0, y1)]
            out.append((p, move2d(a, M), min(y), max(y)))
            continue
        out.append((p, move2d(a, T), y0 + T[1, 3], y1 + T[1, 3]))
    return out


MESH = {}


def body3(p):
    """The part as a closed 3D body from the same drawing as area() and section()."""
    key = (p.name, p.poly.wkb, p.y0, p.y1, repr(p.holes), len(p.cuts), p.cuts[-1][1:] if p.cuts else None)
    if key in MESH:
        return MESH[key]
    dif, uni = trimesh.boolean.difference, trimesh.boolean.union
    a = p.poly
    for x, z, d in ([] if p.loft else p.through()):
        a = a.difference(Point(x, z).buffer(d / 2, 32))
    if p.nose:
        c, r0 = p.poly.centroid, (p.poly.bounds[2] - p.poly.bounds[0]) / 2
        m = uni([prism(p.poly, p.y0, p.nose[0] + 1e-4), frustum(c.x, c.y, p.nose[0], p.y1, r0, p.nose[1] / 2)])
    else:
        m = uni([prism(q, p.y0, p.y1) for q in getattr(a, "geoms", [a]) if q.area > 0.01])
    off = [prism(biggest(q), a0, a1 + (0.01 if a1 >= p.y1 else 0)) for q, a0, a1 in p.pockets()]
    t = p.y1 - p.y0
    off += [frustum(x, z, p.y0 - 0.01, p.y1 + 0.01, d / 2, d / 2) for x, z, d in (p.through() if p.loft else [])]
    off += [frustum(x, z, p.y0 - 0.01, p.y1 + 0.01, d0 / 2 + (d0 - d1) / 2 * 0.01 / t, d1 / 2 - (d0 - d1) / 2 * 0.01 / t) for x, z, d0, d1 in p.cones]
    if p.ramp:
        o, v, n, h0, h1 = p.ramp
        c = [np.array([*(o + v * k + np.array([-v[1], v[0]]) * w), h]) for w in (-20, 20) for k, h in ((0, h0), (n, h1), (n + 6, h1), (n + 6, h0))]
        off.append(trimesh.convex.convex_hull(np.array(c)[:, [0, 2, 1]]))
    if p.m6:
        c = np.array(Point(0, 0).buffer(1.0, 32).exterior.coords)[:-1]
        for y in I.M6_Y:
            for out, r in ((-1.0, 3.3), (SCREW_T - 4.0, 5.5)):
                o = [face_pt(I.M6_Z, h) for h in (out, out + 30)]
                off.append(trimesh.convex.convex_hull(np.vstack([np.c_[e[0] + S[0] * r * c[:, 0], y + r * c[:, 1], e[1] + S[1] * r * c[:, 0]] for e in o])))
    if off:
        m = dif([m, *off])
    assert m.is_volume, p.name
    want = p.volume()
    assert abs(m.volume - want) < max(2.0, 0.004 * want), (p.name, m.volume, want)
    MESH[key] = m
    return m


def frustum(x, z, y0, y1, r0, r1):
    c = np.array(Point(0, 0).buffer(1.0, 32).exterior.coords)[:-1]
    return trimesh.convex.convex_hull(np.vstack([np.c_[x + c[:, 0] * r, np.full(len(c), y), z + c[:, 1] * r] for y, r in ((y0, r0), (y1, r1))]))


# drawn into each other on purpose: the strip rocks on the rounded top of its post, which the model draws flat
ROCKS = {frozenset(("catch strip", "catch post"))}
TOL3 = 0.5            # mm3 of overlap: facets of round parts and faces that touch


def clashes(name, parts, deg, pull=0.0, s=0.0, tol=TOL3, rest=False):
    """Overlaps (mm3) of the 3D bodies in this pose, every pair that moves against each other, wood included. rest: the
    pairs that never move against each other as well. Bow: side view of each posed body against the bow's outline
    within that body's |y| (mm2), which can only read too much."""
    H, bad, B = pose(name, deg, pull), {}, []
    for p in parts:
        m = body3(p).copy()
        if p.group != "fixed":
            m.apply_transform(H @ latch_pose(p, s))
        B.append(m)
    bows = {8: 7.4, 17: 17, 21: I.PLATE_Y, 24: 24}
    for i, (p, m) in enumerate(zip(parts, B)):
        w = max(abs(m.bounds[0][1]), abs(m.bounds[1][1]))
        k = 8 if w <= 7.4 else 17 if w <= 17 else 21 if w <= I.PLATE_Y else 24
        T = np.eye(4) if p.group == "fixed" else H @ latch_pose(p, s)
        flat = I.side(m) if p.release and p.release[0] == "tilt" and s else move2d(p.area(), T)
        v = flat.intersection(I.body(bows[k])).area
        if v > 0.6:
            bad[f"{p.name} / bow, mm2"] = round(v, 2)
        for q, n in zip(parts[i + 1:], B[i + 1:]):
            still = p.group == q.group and (p.group != "latch" or p.release == q.release or p.release[0] == q.release[0] == "lift")
            if still != rest or frozenset((p.name, q.name)) in ROCKS:
                continue
            if (m.bounds[0] > n.bounds[1] - 0.01).any() or (n.bounds[0] > m.bounds[1] - 0.01).any():
                continue
            x = trimesh.boolean.intersection([m, n])
            if len(x.faces):
                with np.errstate(all="ignore"):              # two faces that only touch have no volume to divide by
                    v = abs(float(x.volume))
                if v > tol:
                    bad[f"{p.name} / {q.name}"] = round(v, 2)
    return bad


def path_check(name, parts):
    res = {"overlap_mm3_over": TOL3, "down": clashes(name, parts, 0), "folded": clashes(name, parts, I.FOLD),
           "parts_that_stay_together": clashes(name, parts, 0, rest=True)}
    pull = 1.0 if name == "key" else 0.0
    steps = {"releasing (latch 0 to 1 in tenths), down and folded": [(d, 0.0, s) for d in (0, I.FOLD) for s in np.linspace(0, 1, 11)],
             "swinging, latch released, every 5 deg": [(a, pull, 1.0) for a in np.arange(0, I.FOLD + 0.1, 5)]}
    if pull:
        steps["pulling 8 mm in 0.8 mm steps, latch released, down and folded"] = [(d, k, 1.0) for d in (0, I.FOLD) for k in np.linspace(0, 1, 11)]
    for what, poses in steps.items():
        mid = {}
        for a, k, s in poses:
            for n, v in clashes(name, parts, a, k, s).items():
                mid[n] = max(mid.get(n, 0), v)
        res[what] = mid
    sw = I.sweep()
    fix = [b.distance(sw) if max(0, y0, -y1) < I.ARM_BAND else math.hypot(b.distance(sw), min(abs(y0), abs(y1)) - I.ARM_BAND)
           for p, b, y0, y1 in shapes(name, parts, I.FOLD)]
    res["everything_folded_to_arm_sweep_mm"] = round(min(fix), 1)
    hz = I.fold(I.hand_zone())
    met = [b for p, b, *_ in shapes(name, parts, I.FOLD) if p.group == "fixed"]
    res["fixed_parts_inside_folded_hand_mm2"] = round(unary_union(met).intersection(hz).area, 1)
    low = unary_union([b for p, b, *_ in shapes(name, parts, 0) if not p.name.startswith("grip")])
    web = [((np.array(c) - I.W0) @ I.AX, (np.array(c) - I.W0) @ I.NRM) for g_ in getattr(low, "geoms", [low]) for c in g_.exterior.coords]
    res["metal_into_the_web_of_the_hand_mm"] = round(max(u for u, v in web if -I.FINGER < v < -4) - I.HAND_U0, 1)
    us = [u for u in np.arange(0, 60, 0.5) if low.intersects(LineString([I.g(u, -26), I.g(u, -6)]))]
    res["grip_length_left_for_the_hand_mm"] = round(I.U_END - max(us), 1)
    return res


# ---- does the lock really seat? what touches first, what it pushes against, what play is left
def seat_check(name, parts):
    """2D kinematics of the drawn shapes (hook, key); the button's cone is worked out from its dimensions."""
    end = float(np.linalg.norm(np.array(I.g(I.U_END, 21)) - P))
    out = {}
    if name == "pin":
        by = {p.name: p for p in parts}
        ear, pin, yoke, bn, btn = (by[k] for k in ("ear left", "tapered pin", "yoke", "bone", "button"))
        shank = pin.poly.bounds[2] - pin.poly.bounds[0]
        d_pin = lambda y: shank + (pin.nose[1] - shank) * max(0.0, y - pin.nose[0]) / (pin.y1 - pin.nose[0])
        press = -pin.release[1][1]
        for pos, (_, _, d0, d1) in zip(("down", "folded"), ear.cones):
            d_hole = lambda y: d0 + (d1 - d0) * (y - ear.y0) / (ear.y1 - ear.y0)
            gaps = [d_hole(y) - d_pin(y) for y in np.linspace(ear.y0, pin.y1, 9)]
            sink = min(bn.y0 - yoke.y1, ear.y1 - pin.y1)          # until the yoke meets the bone, or the pin comes through
            out[pos] = {"first_contact": "taper of the pin on the ear's hole, over its whole depth" if max(map(abs, gaps)) < 0.01 else "edge",
                        "gap_along_the_taper_mm": [round(abs(min(gaps)), 3), round(abs(max(gaps)), 3)],
                        "wedge_deg": [round(math.degrees(math.atan((d0 - d1) / 2 / (ear.y1 - ear.y0))), 1)] * 2,
                        "play_at_grip_end_mm": {"fold": 0.0, "unfold": 0.0}, "sinks_before_anything_else_mm": round(min(sink, RESERVE), 2),
                        "pin_end_inside_the_bone_when_pressed_mm": round(bn.y1 - (pin.y1 - press), 1),
                        "button_above_wood_locked_pressed_mm": [round(btn.y1 - 16, 1), round(btn.y1 - 16 - press, 1)]}
        return out
    by = {p.name: p for p in parts}
    lk = by["rocker" if name == "rocker" else "key"].area()
    hb = by["hub"].area()
    pin = by["folding pin"].area()
    pl = by["plate right"].area()

    def at(deg, s):
        """Lock shape and plates with the handle at deg; s 1 = released, 0 = home, negative = deeper."""
        if name == "rocker":
            L = affinity.rotate(lk, HOOK_TURN * s, origin=tuple(HOOK["pin"]))      # same sense as latch_pose
            H = pl
        else:
            d = np.array([math.cos(math.radians(KEY_DIR)), math.sin(math.radians(KEY_DIR))]) * KEY_PULL * s
            L, H = affinity.translate(lk, *d), affinity.translate(pl, *d)
        r = lambda q: affinity.rotate(q, -deg, origin=tuple(P))
        return r(L), r(H)

    def touch(deg, s):
        L, H = at(deg, s)
        t = {"lock on hub": L.intersection(hb).area, "lock on folding pin": L.intersection(pin).area}
        if name == "key":
            t["plates on folding pin"] = H.intersection(pin).area
            t["plates on bow"] = H.intersection(I.body(17)).area if deg < 1 else 0.0
        return {k: v for k, v in t.items() if v > 2e-3}

    for pos, deg, blocks in (("down", 0.0, 1.0), ("folded", I.FOLD, -1.0)):
        s, first = 1.0, None
        lift = HOOK_TURN * math.radians(1) * 40 if name == "rocker" else KEY_PULL       # mm at the lock for s = 1
        for s in np.arange(1.0, -0.4, -0.02 / lift):
            if touch(deg, s):
                first = s
                break
        L, _ = at(deg, 0.0)
        ring = np.array(L.exterior.coords)
        q = np.array(HOOK["pin"]) if name == "rocker" else None
        if q is not None:
            q = np.array(affinity.rotate(Point(q), -deg, origin=tuple(P)).coords[0])
        ang, where, size = [], [], []
        for a, b in zip(ring[:-1], ring[1:]):            # edges of the lock that lie on the hub, and their angle to its travel
            m, e = (a + b) / 2, b - a
            le = np.linalg.norm(e)
            if le < 1e-6 or Point(m).distance(hb) > 0.01:
                continue
            tr = np.array([-(m - q)[1], (m - q)[0]]) if q is not None else np.array(
                [math.cos(math.radians(KEY_DIR - deg)), math.sin(math.radians(KEY_DIR - deg))])
            c = abs(float(np.dot(e / le, tr / np.linalg.norm(tr))))
            ang.append(math.degrees(math.acos(min(c, 1.0))))
            where.append(m)
            size.append(le)
        # where the flank runs into its round tip a hair of the arc lies within 0.01 mm too: leave out the steepest 5 % of length
        o = np.argsort(ang)
        ang = [ang[i] for i in o[np.cumsum(np.array(size)[o]) <= 0.95 * sum(size) + 1e-9]] or [ang[o[0]]]
        way = {}
        for sign in (1, -1):                             # + folds, - unfolds, the lock held home
            for t in np.arange(0.0, 4.0, 0.01):
                L, _ = at(deg + sign * t, 0.0)
                stop = name == "rocker" and ((deg < 1 and sign < 0) or (deg > 1 and sign > 0))     # solid stop
                if stop or L.intersection(hb).area > 5e-3:
                    break
            way["fold" if sign > 0 else "unfold"] = round(math.radians(t) * end, 2)
        deep = HOOK["sink"] / lift if name == "rocker" else KEY_SINK / lift
        L, H = at(deg, -deep)
        hit = L.intersection(hb)
        near = unary_union([Point(m).buffer(3.2) for m in where])
        other = hit.difference(near).area + L.intersection(pin).area + (H.intersection(pin).area if name == "key" else 0)
        if name == "key" and deg < 1:
            other += unary_union([L, H]).intersection(I.body(24)).area
        if name == "key":                                # the plates' slot is 0.04 mm wider than the pin
            way = {"fold or unfold, key rocking in its slot": round(0.04 * end / 16.7, 2)}
        out[pos] = {"first_contact": touch(deg, first) and list(touch(deg, first))[0], "distance_from_home_mm": round(first * lift, 2),
                    "contact_xz": np.mean(where, axis=0).round(1).tolist(), "wedge_deg": [round(min(ang), 1), round(max(ang), 1)],
                    "play_at_grip_end_mm": way, "other_contact_when_sunk_mm2": round(other, 2),
                    "sinks_before_anything_else_mm": HOOK["sink"] if name == "rocker" else KEY_SINK}
    return out


# ---- solids
def loft_sections():
    out, gr = [], I.grip_outline()
    for u in [-8, 0, 10, 25, 45, 65, 85, 100, 110, 116, I.U_END - 1]:
        s = gr.intersection(LineString([I.g(u, -60), I.g(u, 110)]))
        if s.is_empty:
            continue
        v = [(np.array(c) - I.W0) @ I.NRM for g_ in getattr(s, "geoms", [s]) for c in g_.coords]
        out.append((u, min(v), max(v)))
    return out


def prism(q, y0, y1):
    for tidy in (0, 1e-4, 1e-3):                     # nearly coincident points make an open mesh
        m = trimesh.creation.extrude_polygon(q.simplify(tidy) if tidy else q, y1 - y0)
        if m.is_volume:
            break
    v = np.asarray(m.vertices)
    m = trimesh.Trimesh(np.c_[v[:, 0], y0 + v[:, 2], v[:, 1]], np.asarray(m.faces)[:, ::-1])
    if m.volume < 0:
        m.invert()
    return m


def oval_grip(n=64):
    """The rounded grip as a mesh (the STEP keeps the square block): ovals 32 wide along the grip outline."""
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rings = []
    for u, v0, v1 in loft_sections():
        c, a = I.W0 + I.AX * u + I.NRM * (v0 + v1) / 2, (v1 - v0) / 2
        xz = c + np.outer(a * np.cos(th), I.NRM)
        rings.append(np.c_[xz[:, 0], I.WIDTH / 2 * np.sin(th), xz[:, 1]])
    k, F = len(rings), []
    V = np.vstack(rings + [rings[0].mean(0), rings[-1].mean(0)])
    for i in range(k - 1):
        for j in range(n):
            a0, a1 = i * n + j, i * n + (j + 1) % n
            F += [[a0, a0 + n, a1], [a1, a0 + n, a1 + n]]
    for j in range(n):
        F += [[k * n, j, (j + 1) % n], [k * n + 1, (k - 1) * n + (j + 1) % n, (k - 1) * n + j]]
    m = trimesh.Trimesh(V, F)
    if m.volume < 0:
        m.invert()
    return m


def round_wood(p, oval):
    """The wood as the hand sees it: the oval instead of the block, same pockets and holes."""
    m = trimesh.boolean.intersection([oval, body3(p)])
    assert m.is_volume and len(m.split()) == 1, f"{p.name}: the wood falls apart"
    return m


def inside(p, parts):
    return [k for k in parts if not k.loft and k.group != "fixed" and k.poly.intersection(p.poly).area > 0.5
            and min(heights(k)[1], p.y1) > max(heights(k)[0], p.y0)]


def pocket(k):
    """Side view of everything a part passes through while the latch opens (and sinks 4 deg deeper, for a turning one)."""
    if k.release and k.release[0] == "turn":
        return unary_union([affinity.rotate(k.poly, a, origin=k.release[1]) for a in np.arange(-4, k.release[2] + 0.1, 1.0)])
    return k.poly


def as_arcs(ring, tol=0.004, tidy=0.0005):
    """The outline as lines and true arcs: the shapes are drawn as fine polygons, whose kinks would read as stress peaks.
    Returns [(i, mid or None, j)] over the ring's points."""
    p = np.asarray(ring.simplify(tidy).coords)[:-1]
    k = int(np.argmax(np.linalg.norm(p - np.roll(p, 1, 0), axis=1)))       # start after the longest straight
    p = np.roll(p, -k, 0)
    p = np.vstack([p, p[:1]])

    def circle(a, b, c):
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-9:
            return None
        s = [q @ q for q in (a, b, c)]
        o = np.array([s[0] * (b[1] - c[1]) + s[1] * (c[1] - a[1]) + s[2] * (a[1] - b[1]),
                      s[0] * (c[0] - b[0]) + s[1] * (a[0] - c[0]) + s[2] * (b[0] - a[0])]) / d
        return o, np.linalg.norm(a - o)

    out, i = [], 0
    while i < len(p) - 1:
        best = (i, None, i + 1)
        for j in range(i + 3, len(p)):
            q = p[i:j + 1]
            m = (i + j) // 2
            c = circle(p[i], p[m], p[j])
            if c is None or c[1] > 80:
                break
            mids = (q[1:] + q[:-1]) / 2
            turn = np.degrees(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / c[1])
            if turn > 170 or np.abs(np.linalg.norm(q - c[0], axis=1) - c[1]).max() > tol or np.abs(np.linalg.norm(mids - c[0], axis=1) - c[1]).max() > 4 * tol:
                break
            best = (i, m, j)
        out.append(best)
        i = best[2]
    return p, out

def occ_plate(occ, q, y0, y1, tidy=0.0005):
    """Plate with outline q as an OpenCASCADE solid; inner rings are cut one at a time. Returns (solid, edges drawn)."""
    n = 0

    def one(ring, a, b):
        nonlocal n
        p, segs = as_arcs(ring, max(0.004, tidy), tidy)
        n += len(segs)
        pt = {i: occ.addPoint(p[i][0], a, p[i][1]) for i, *_ in segs}
        pt[len(p) - 1] = pt[0]
        ln = [occ.addLine(pt[i], pt[j]) if m is None else
              occ.addCircleArc(pt[i], occ.addPoint(p[m][0], a, p[m][1]), pt[j], center=False) for i, m, j in segs]
        f = occ.addPlaneSurface([occ.addCurveLoop(ln)])
        return [e for e in occ.extrude([(2, f)], 0, b - a, 0) if e[0] == 3]

    body = one(q.exterior, y0, y1)
    for r_ in q.interiors:
        body, _ = occ.cut(body, one(r_, y0 - 0.5, y1 + 0.5))
    return body, n


def occ_part(occ, p):
    """One part with all its features. Every cut is made on its own: many at once is what silently failed before 12-24."""
    tidy = 0.02 if p.loft else 0.0005
    if p.nose:                                   # straight shank and tapered end
        c, ro = p.poly.centroid, (p.poly.bounds[2] - p.poly.bounds[0]) / 2
        body, _ = occ.fuse([(3, occ.addCylinder(c.x, p.y0, c.y, 0, p.nose[0] - p.y0, 0, ro))],
                           [(3, occ.addCone(c.x, p.nose[0], c.y, 0, p.y1 - p.nose[0], 0, ro, p.nose[1] / 2))])
    elif abs(p.poly.area - math.pi * (p.poly.bounds[2] - p.poly.bounds[0]) ** 2 / 4) < 2e-3 * p.poly.area and not p.poly.interiors:
        c = p.poly.centroid
        body = [(3, occ.addCylinder(c.x, p.y0, c.y, 0, p.y1 - p.y0, 0, (p.poly.bounds[2] - p.poly.bounds[0]) / 2))]
    else:
        body, _ = occ_plate(occ, p.poly, p.y0, p.y1, tidy)
    off = [occ_plate(occ, q, a, b + (0.5 if b >= p.y1 else 0), tidy)[0] for q, a, b in p.cuts]
    off += [[(3, occ.addCylinder(h[0], h[3], h[1], 0, h[4] - h[3] + (0.5 if h[4] >= p.y1 else 0), 0, h[2] / 2))] for h in p.holes if len(h) == 5]
    off += [[(3, occ.addCone(x, p.y0, z, 0, p.y1 - p.y0, 0, d0 / 2, d1 / 2))] for x, z, d0, d1 in p.cones]
    if p.ramp:
        o, v, n, h0, h1 = p.ramp
        q3 = [occ.addPoint(o[0] + v[0] * a - v[1] * -20, y, o[1] + v[1] * a + v[0] * -20) for a, y in ((0, h0), (n, h1), (n + 6, h1), (n + 6, h0))]
        f3 = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(i, j) for i, j in zip(q3, q3[1:] + q3[:1])])])
        off.append([k for k in occ.extrude([(2, f3)], -v[1] * 40, 0, v[0] * 40) if k[0] == 3])
    off += [[(3, occ.addCylinder(x, p.y0 - 1, z, 0, p.y1 - p.y0 + 2, 0, d / 2))] for x, z, d in p.through()]
    if p.m6:
        for y in I.M6_Y:
            for out, r_ in ((-1.0, 3.3), (SCREW_T - 4.0, 5.5)):           # 8 mm under the head
                o = face_pt(I.M6_Z, out)
                off.append([(3, occ.addCylinder(o[0], y, o[1], N[0] * 30, 0, N[1] * 30, r_))])
    for k in off:
        body, _ = occ.cut(body, k)
    return body


def solids(parts, name, deg, step):
    """All parts as OpenCASCADE solids through gmsh; writes the STEP and returns {part: mm3}. Every
    solid's volume must equal the volume of its drawn sections (area() x thickness for a plain plate) within 0.5 %."""
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.model.add(name)
    occ, tags, vol, wrong = gmsh.model.occ, {}, {}, []
    for p in parts:
        body = occ_part(occ, p)
        vol[p.name], want = sum(occ.getMass(3, e[1]) for e in body), p.volume()
        if len(body) != 1 or abs(vol[p.name] - want) > max(1.0, 0.005 * want):
            wrong.append((p.name, len(body), round(vol[p.name], 1), round(want, 1)))
        if deg and p.group != "fixed":
            occ.rotate(body, P[0], 0, P[1], 0, 1, 0, math.radians(deg))
        tags[p.name] = body
    if wrong:
        gmsh.finalize()
        raise RuntimeError(f"{name}: solids that are not what is drawn (name, bodies, mm3, drawn mm3): {wrong}")
    occ.synchronize()
    for n, b in tags.items():
        for e in b:
            gmsh.model.setEntityName(3, e[1], n)
    gmsh.write(str(step))
    gmsh.finalize()
    return vol


def main():
    OUT.mkdir(exist_ok=True)
    f = OUT / "mechanisms.json"
    rep = json.loads(f.read_text(encoding="utf-8")) if len(sys.argv) > 1 else {}          # names given: only those
    for name, fn in BUILD.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        parts, info = fn()
        chk = path_check(name, parts)
        chk["seat"] = seat_check(name, parts)
        print(name, info, json.dumps(chk, indent=1), flush=True)
        mesh, vol = {p.name: body3(p) for p in parts}, solids(parts, name, 0, OUT / f"{name}_down.step")
        vol2 = solids(parts, name, I.FOLD, OUT / f"{name}_folded.step")
        chk["solids_vs_drawing_worst_pct"] = round(max(abs(v[p.name] / p.volume() - 1) * 100 for p in parts for v in (vol, vol2)), 2)
        for p in parts:
            if p.loft:
                mesh[p.name] = round_wood(p, oval_grip())
                vol[p.name] = mesh[p.name].volume
        sc = trimesh.Scene()
        for p in parts:
            sc.add_geometry(mesh[p.name], node_name=p.name, geom_name=p.name)
        sc.export(OUT / f"{name}.glb")
        mass = {p.name: round(vol[p.name] * RHO[p.mat], 1) for p in parts}
        rep[name] = {"info": info, "checks": chk, "mass_g": mass, "mass_total_g": round(sum(mass.values()), 0),
                     "mass_moving_g": round(sum(mass[p.name] for p in parts if p.group != "fixed"), 0)}
        print(rep[name]["mass_g"], rep[name]["mass_total_g"], flush=True)
    f.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
