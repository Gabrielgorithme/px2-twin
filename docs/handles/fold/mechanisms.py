"""HANDLE-CONCEPT: three complete folding mechanisms on the interface of interface.py, as block models with checks.

  pin     cross pin with a tapered nose in the left ear; a button beside the neck pushes it out through a yoke on the right
  rocker  hooked bar, like the back lock of a folding knife (two 5 mm side plates round a fixed hub)
  key     press a thumb plate, pull, turn, let go: a tapered key drops into a slot of the hub (two 5 mm side plates)

seat_check() answers, for each lock: what touches first, which way it pushes, the wedge angle there, the play left.

Every part is a flat plate shape (side-view outline, y from, y to), which is also how it is milled.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mechanisms.py
-> model/<name>_down.step, _folded.step, model/<name>.glb (parts in the down position) and model/mechanisms.json
"""
from __future__ import annotations

import json
import math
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
    holes: list = field(default_factory=list)      # (x, z, d)
    release: object = None        # latch only: ("shift", (dx, dy, dz)), ("turn", (x, z), deg) about y,
    #                               or ("tilt", (x, y, z), (ax, ay, az), deg): a see-saw
    nose: object = None           # round part: (y where the taper starts, diameter at y1)
    cones: list = field(default_factory=list)      # tapered holes (x, z, d at y0, d at y1), as deep as the part
    ramp: object = None           # (corner xz, direction xz, length, y0, y1): slope the lock pin climbs
    m6: bool = False
    loft: bool = False            # the grip: oval sections instead of a plate

    def area(self):
        a = self.poly
        for x, z, d in [*self.holes, *((x, z, 8.0) for x, z, *_ in self.cones)]:
            a = a.difference(Point(x, z).buffer(d / 2, 32))
        return a.buffer(0).simplify(0.005).buffer(0)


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
    ear = biggest(ear)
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
    return biggest(h.difference(bow.buffer(0.02)).buffer(0))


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
KEY_SINK = 1.0        # the key can go this much deeper before anything else touches
CATCH = polar(15.5, -36.0)      # catch pin, 5 mm, through the left plate into the hub's face


def _key():
    d = np.array([math.cos(math.radians(KEY_DIR)), math.sin(math.radians(KEY_DIR))])
    R = 20.0
    tooth = wedge_tooth(P + d * 13.2, -d, 5.0, 7.0, 0.5)
    more = KEY_SINK + 0.2                        # same flank lines as the key, only deeper: the flanks touch first
    slot = wedge_tooth(P + d * (13.2 - more), -d, 5.0 - TAPER * more, 7.0 + more, 6.0)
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
    k1, k2 = np.array([-302.0, -32.0]), np.array([-315.0, -34.5])     # dowels that tie the key to the plates
    holes = [(*k1, 5.0), (*k2, 5.0), *GRIP_HOLES]
    c1, c2 = CATCH, polar(15.5, -36.0 - I.FOLD)
    B = np.array(BUTTON)
    mid = (c1 + B) / 2
    w = (B - c1) / np.linalg.norm(B - c1)
    half = float(np.linalg.norm(B - c1)) / 2
    deg = math.degrees(math.asin(3.5 / half))                     # nose out 3.5 mm, thumb end in 3.5 mm
    saw = ("tilt", (mid[0], 17.0, mid[1]), (float(w[1]), 0.0, float(-w[0])), deg)
    strip = tie(c1, 4.0, B, 5.0).difference(near_bow)
    post = P + d * 24.0                                           # hook for the two pull springs
    parts = [
        *base_parts(8.0),
        Part("base foot left", "fixed", foot, 13.4, 23.5),
        Part("base foot right", "fixed", foot, -23.5, -13.4),
        Part("hub", "fixed", biggest(hb), -HUB / 2, HUB / 2, holes=[(*P, PIN_D), (*c1, 6.5), (*c2, 6.5)]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -18.0, 18.0, "steel"),
        Part("plate left", "moving", pl, PY0, PY1, holes=[*holes, (*c1, 5.8)]),
        Part("plate right", "moving", pl, -PY1, -PY0, holes=holes),
        Part("key", "moving", root, -7.2, 7.2, holes=holes[:2]),
        Part("dowel 1", "moving", Point(k1).buffer(2.5, 32), -PY1, PY1, "steel"),
        Part("dowel 2", "moving", Point(k2).buffer(2.5, 32), -PY1, PY1, "steel"),
        Part("spring post", "moving", Point(post).buffer(1.5, 32), -18.0, 18.0, "steel"),
        Part("spring left", "moving", tie(P, 2.2, post, 2.2).difference(Point(P).buffer(4.3)), 13.0, 17.5, "spring"),
        Part("spring right", "moving", tie(P, 2.2, post, 2.2).difference(Point(P).buffer(4.3)), -17.5, -13.0, "spring"),
        Part("catch pin", "latch", Point(c1).buffer(2.5, 32), HUB / 2 - 3.0, 17.0, "steel", release=saw),
        Part("catch strip", "latch", strip, 17.0, 19.0, "steel", release=saw),
        Part("catch post", "moving", Point(mid).buffer(2.5, 32), PY1, 17.0, "steel"),
        Part("thumb pad", "latch", Point(B).buffer(6.0, 32), 19.0, 20.8, "steel", release=saw),
        Part("grip", "moving", grip(46), -16, 16, "maple", loft=True, holes=[(*B, 14.0)]),
    ]
    return parts, {"r_lock": 13.2 + 3.5, "pull_mm": KEY_PULL, "pull_dir_deg": KEY_DIR, "catch_xz": c1.round(1).tolist(),
                   "thumb_pad_xz": B.round(1).tolist(), "thumb_travel_mm": 3.5, "tilt_deg": round(deg, 1), "tilt_half_mm": round(half, 1)}


BUILD = {"pin": _pin, "rocker": _rocker, "key": _key}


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


def clashes(name, parts, deg, pull=0.0, s=0.0, tol=0.6):
    sh, bad = shapes(name, parts, deg, pull, s), {}
    bows = {8: I.body(7.4), 17: I.body(17), 21: I.body(I.PLATE_Y), 24: I.body(24)}
    for i, (p, a, y0, y1) in enumerate(sh):
        w = max(abs(y0), abs(y1))
        k = 8 if w <= 7.4 else 17 if w <= 17 else 21 if w <= I.PLATE_Y else 24
        v = a.intersection(bows[k]).area
        if v > tol:
            bad[f"{p.name} / bow"] = round(v, 2)
        for q, b, z0, z1 in sh[i + 1:]:
            if p.group == q.group == "fixed" or p.group == q.group == "moving" or (q.loft and p.group != "fixed"):
                continue
            if s and p.release and p.release == q.release or {p.name, q.name} == {"catch strip", "catch post"}:
                continue
            if min(y1, z1) - max(y0, z0) > 0.05:
                v = a.intersection(b)
                see = [k for k in (p, q) if s and k.release and k.release[0] == "tilt"]
                if see and v.area > tol:                       # a see-saw: its height just where the two overlap
                    o, T = (q if see[0] is p else p), latch_pose(see[0], s)
                    back = move2d(v, np.linalg.inv(pose(name, deg, pull)))
                    pts = [c for g_ in getattr(back, "geoms", [back]) if g_.geom_type == "Polygon" for c in g_.exterior.coords]
                    h = [(T @ np.array([x, y, z, 1.0]))[1] for x, z in pts for y in (see[0].y0, see[0].y1)]
                    if min(max(h), o.y1) - max(min(h), o.y0) <= 0.05:
                        continue
                v = v.area
                if v > tol:
                    bad[f"{p.name} / {q.name}"] = round(v, 2)
    return bad


def path_check(name, parts):
    res = {"down": clashes(name, parts, 0), "folded": clashes(name, parts, I.FOLD)}
    pull, mid = (1.0 if name == "key" else 0.0), {}
    for a in np.arange(0, I.FOLD + 0.1, 5):
        for k, v in clashes(name, parts, a, pull, 1.0).items():
            mid[k] = max(mid.get(k, 0), v)
    res["moving, latch released"] = mid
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
        ang, where = [], []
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
    m = trimesh.creation.extrude_polygon(q, y1 - y0)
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


def round_wood(p, parts, oval):
    m = trimesh.boolean.intersection([oval, prism(p.poly, p.y0, p.y1)])
    cut = [prism(biggest(pocket(k).buffer(0.1)), k.y0 - 0.01, k.y1 + 0.01) for k in inside(p, parts)]
    cut += [prism(Point(x, z).buffer(d / 2, 32), p.y0 - 1, p.y1 + 1) for x, z, d in p.holes]
    return trimesh.boolean.difference([m, *cut])


def inside(p, parts):
    return [k for k in parts if not k.loft and k.group != "fixed" and k.poly.intersection(p.poly).area > 20
            and min(k.y1, p.y1) > max(k.y0, p.y0)]


def pocket(k):
    if k.release and k.release[0] == "turn":
        return unary_union([affinity.rotate(k.poly, a, origin=k.release[1]) for a in (0, 3, 6, k.release[2])])
    return k.poly


def solids(parts, name, deg, step):
    """All parts as OpenCASCADE solids through gmsh; returns {part: trimesh} and writes the STEP."""
    import gmsh
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.model.add(name)
    occ, tags = gmsh.model.occ, {}

    def plate(q, y0, y1):
        ring = lambda r: occ.addCurveLoop([occ.addLine(a, b) for a, b in zip(ps, ps[1:] + ps[:1])]) if (
            ps := [occ.addPoint(x, y0, z) for x, z in list(r.coords)[:-1]]) else None
        q = q.simplify(0.1)
        s = occ.addPlaneSurface([ring(q.exterior)] + [ring(i) for i in q.interiors])
        return [e for e in occ.extrude([(2, s)], 0, y1 - y0, 0) if e[0] == 3]

    for p in parts:
        body = plate(p.poly, p.y0, p.y1)
        if p.loft:
            for k in inside(p, parts):           # pockets in the wood for the metal inside it
                body, _ = occ.cut(body, plate(biggest(pocket(k).buffer(0.1)), k.y0 - 0.01, k.y1 + 0.01))
        if p.nose:                               # straight shank and tapered end
            c = p.poly.centroid
            ro = (p.poly.bounds[2] - p.poly.bounds[0]) / 2
            occ.remove(body, True)
            body = [(3, occ.addCylinder(c.x, p.y0, c.y, 0, p.nose[0] - p.y0, 0, ro)),
                    (3, occ.addCone(c.x, p.nose[0], c.y, 0, p.y1 - p.nose[0], 0, ro, p.nose[1] / 2))]
            body, _ = occ.fuse(body[:1], body[1:])
        cyl = [(3, occ.addCone(x, p.y0, z, 0, p.y1 - p.y0, 0, d0 / 2, d1 / 2)) for x, z, d0, d1 in p.cones]
        if p.ramp:
            o, v, n, h0, h1 = p.ramp
            q3 = [occ.addPoint(o[0] + v[0] * a - v[1] * -20, y, o[1] + v[1] * a + v[0] * -20)
                  for a, y in ((0, h0), (n, h1), (n + 6, h1), (n + 6, h0))]
            f3 = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(i, j) for i, j in zip(q3, q3[1:] + q3[:1])])])
            cyl += [k for k in occ.extrude([(2, f3)], -v[1] * 40, 0, v[0] * 40) if k[0] == 3]
        cyl += [(3, occ.addCylinder(x, p.y0 - 1, z, 0, p.y1 - p.y0 + 2, 0, d / 2)) for x, z, d in p.holes]
        if p.m6:
            for y in I.M6_Y:
                o = face_pt(I.M6_Z, -1.0)
                cyl.append((3, occ.addCylinder(o[0], y, o[1], N[0] * 30, 0, N[1] * 30, 3.3)))
                o = face_pt(I.M6_Z, SCREW_T - 4.0)       # 8 mm under the head
                cyl.append((3, occ.addCylinder(o[0], y, o[1], N[0] * 30, 0, N[1] * 30, 5.5)))
        if cyl:
            body, _ = occ.cut(body, cyl)
        if deg and p.group != "fixed":
            occ.rotate(body, P[0], 0, P[1], 0, 1, 0, math.radians(deg))
        tags[p.name] = body
    occ.synchronize()
    for n, b in tags.items():
        for e in b:
            gmsh.model.setEntityName(3, e[1], n)
    gmsh.write(str(step))
    gmsh.option.setNumber("Mesh.MeshSizeMax", 6)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
    gmsh.model.mesh.generate(2)
    out, vol = {}, {}
    idx, xyz, _ = gmsh.model.mesh.getNodes()
    lut = np.zeros(int(idx.max()) + 1, int)
    lut[idx.astype(int)] = np.arange(len(idx))
    xyz = xyz.reshape(-1, 3)
    for n, b in tags.items():
        b = [e for e in b if e[0] == 3]
        f = []
        for d, s in gmsh.model.getBoundary(b, combined=False, oriented=False):
            for et, _, nn in zip(*gmsh.model.mesh.getElements(2, s)):
                if et == 2:
                    f.append(lut[nn.astype(int)].reshape(-1, 3))
        if not f:
            raise RuntimeError(f"{name}: no mesh for {n}, volumes {[round(occ.getMass(3, e[1])) for e in b]}")
        m = trimesh.Trimesh(xyz, np.vstack(f), process=True)
        m.fix_normals()
        out[n], vol[n] = m, sum(occ.getMass(3, e[1]) for e in b)
    gmsh.finalize()
    return out, vol


def main():
    OUT.mkdir(exist_ok=True)
    rep = {}
    for name, fn in BUILD.items():
        parts, info = fn()
        chk = path_check(name, parts)
        chk["seat"] = seat_check(name, parts)
        print(name, info, json.dumps(chk, indent=1), flush=True)
        mesh, vol = solids(parts, name, 0, OUT / f"{name}_down.step")
        solids(parts, name, I.FOLD, OUT / f"{name}_folded.step")
        for p in parts:
            if p.loft:
                mesh[p.name] = round_wood(p, parts, oval_grip())
                vol[p.name] = mesh[p.name].volume
        sc = trimesh.Scene()
        for p in parts:
            sc.add_geometry(mesh[p.name], node_name=p.name, geom_name=p.name)
        sc.export(OUT / f"{name}.glb")
        mass = {p.name: round(vol[p.name] * RHO[p.mat], 1) for p in parts}
        rep[name] = {"info": info, "checks": chk, "mass_g": mass, "mass_total_g": round(sum(mass.values()), 0),
                     "mass_moving_g": round(sum(mass[p.name] for p in parts if p.group != "fixed"), 0)}
        print(rep[name]["mass_g"], rep[name]["mass_total_g"], flush=True)
    (OUT / "mechanisms.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
