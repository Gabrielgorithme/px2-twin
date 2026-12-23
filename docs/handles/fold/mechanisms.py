"""HANDLE-CONCEPT: three complete folding mechanisms on the interface of interface.py, as block models with checks.

  pin     cross pin with a tapered nose, pressed out of its hole with the thumb (one 12 mm bone between two ears)
  rocker  hooked bar, like the back lock of a folding knife (two 5 mm side plates round a fixed hub)
  key     pull, turn, let go: a tapered key drops into a slot of the hub (two 5 mm side plates, wooden grip)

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
BASE_T = 9.0
RHO = {"7075": 2.81e-3, "steel": 7.85e-3, "maple": 0.706e-3}


@dataclass
class Part:
    name: str
    group: str                    # fixed | moving | latch
    poly: object
    y0: float
    y1: float
    mat: str = "7075"
    holes: list = field(default_factory=list)      # (x, z, d)
    release: object = None        # latch only: ("shift", (dx, dy, dz)) or ("turn", (x, z), deg)
    m6: bool = False
    loft: bool = False            # the grip: oval sections instead of a plate

    def area(self):
        a = self.poly
        for x, z, d in self.holes:
            a = a.difference(Point(x, z).buffer(d / 2, 32))
        return a.buffer(0).simplify(0.005).buffer(0)


def polar(r, deg, c=P):
    return np.array([c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))])


def tie(a, ra, b, rb):
    return unary_union([Point(a).buffer(ra, 32), Point(b).buffer(rb, 32)]).convex_hull


def biggest(q):
    return max(getattr(q, "geoms", [q]), key=lambda k: k.area)


def smooth(q, r=1.5):
    return biggest(q.buffer(-r).buffer(2 * r).buffer(-r))


# ---- shared shapes
N = np.array(I.FACE_N) / np.linalg.norm(I.FACE_N)
S = np.array([-N[1], N[0]]) * -1.0             # up along the inclined face


def face_pt(z, out=0.0):
    x = (I.FACE_D - I.FACE_N[1] * z) / I.FACE_N[0]
    return np.array([x, z]) + N * out


M6_Z = 16.9                                     # where the three M6 meet the face


def base(z0=-7.0):
    q = Polygon([face_pt(z0), face_pt(22.5), face_pt(22.5, BASE_T), face_pt(z0, BASE_T)])
    return biggest(q.difference(I.body(24).buffer(0.2)))      # a corner off the top, under the riser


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
    b = unary_union([b, spur()])
    return smooth(I.clear_of_bow(b), 1.2)


GRIP_HOLES = [(*I.g(33, 21), PIN_D), (*I.g(84, 21), PIN_D)]


def grip(cut):
    """Outline of the grip body, 41 mm away from the pivot so that ears and hub pass."""
    return biggest(I.grip_outline().difference(Point(P).buffer(cut, 64)))


def _pin():
    """Bone 12 mm; the tapered pin sits in the neck at r 30 and shows as a button on the left ear."""
    r, ax = 30.0, math.degrees(math.atan2(I.NECK[1] - P[1], I.NECK[0] - P[0]))
    c1, c2 = polar(r, ax - 4.0), polar(r, ax - 4.0 - I.FOLD)
    ear = unary_union([tie(P, 12, c1, 8.5), tie(P, 12, c2, 8.5), Point(P).buffer(14),
                       Polygon([face_pt(-7), face_pt(22), face_pt(12, 14), polar(12, 175), P, polar(12, -60)])])
    bow = I.body(24).intersection(box(-360, -40, -230, 40))
    ear = smooth(ear.difference(bow.buffer(0.3)), 1.5).difference(bow.buffer(0.05))
    ear = biggest(ear)
    small = biggest(ear.intersection(unary_union([Point(P).buffer(18), box(-346, P[1] + 4, -100, 60)])))
    b = bone(90)
    return [
        Part("base", "fixed", base(), -23.5, 23.5, m6=True),
        Part("ear left", "fixed", ear, EAR0, EAR1, holes=[(*P, PIN_D), (*c1, 8.0), (*c2, 8.0)]),
        Part("ear right", "fixed", small, -EAR1, -EAR0, holes=[(*P, PIN_D)]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -EAR1, EAR1, "steel"),
        Part("bone", "moving", b, -CORE / 2, CORE / 2, holes=[(*P, PIN_D), (*c1, 8.0), *GRIP_HOLES]),
        Part("tapered pin", "latch", Point(c1).buffer(4.0, 32), -5.5, EAR1 + 2.0, "steel",
             release=("shift", (0.0, -(EAR1 + 2.0 - EAR0 + 0.3), 0.0))),
        Part("spring cap", "moving", Point(c1).buffer(6.0, 32), -17.0, -CORE / 2, holes=[(*c1, 8.2)]),
        Part("grip left", "moving", grip(41), 0.2, 16, "maple", loft=True),
        Part("grip right", "moving", grip(41), -16, -0.2, "maple", loft=True),
    ], {"r_lock": r, "lock_xz_down": c1.round(1).tolist(), "lock_xz_folded": c2.round(1).tolist()}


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


def _rocker():
    q = np.array([-296.0, -36.0])                # rocker pin
    arm = 15.0                                   # line of force passes 15 mm from the folding pin
    d = np.linalg.norm(q - P)
    ang = math.degrees(math.atan2(*(q - P)[::-1])) - math.degrees(math.acos(arm / d))
    t = polar(arm, ang)                          # middle of the tooth
    e = (q - t) / np.linalg.norm(q - t)          # line of force: tooth to rocker pin
    up = np.array([-e[1], e[0]])                 # into the hub
    tooth = wedge_tooth(t + up * 2.7, up, 3.0, 5.5, 2.5)
    slot = wedge_tooth(t + up * 3.2, up, 3.12, 5.5, 8.0)
    hb = hub(18.0).difference(slot).difference(affinity.rotate(slot, -I.FOLD, origin=tuple(P)))
    bar = unary_union([tooth, LineString([t - up * 6.3, q - up * 1.0]).buffer(3.6, 32), Point(q).buffer(6.5, 32)])
    bar = unary_union([bar.buffer(1).buffer(-1), tie(q, 5, q + e * 21 - up * 0.5, 4)])
    turn_away = 9.0
    bar = biggest(bar)
    pl = unary_union([bone(90), tie(q, 8, I.g(24, 14), 8)])
    pl = smooth(I.clear_of_bow(pl), 1.2)
    spacer = Polygon([I.g(24, 8), I.g(90, 11), I.g(90, 31), I.g(24, 34)]).buffer(-2).buffer(2)
    tab = q + e * 19
    sweep_tab = Point(tab).buffer(3.2)
    for a in range(0, int(turn_away) + 1, 2):
        sweep_tab = sweep_tab.union(affinity.rotate(Point(tab).buffer(3.2), a, origin=tuple(q)))
    parts = [
        Part("base", "fixed", base(), -23.5, 23.5, m6=True),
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
    return parts, {"r_lock": arm, "tooth_xz_down": t.round(1).tolist(), "rocker_pin_xz": q.tolist()}


KEY_DIR, KEY_PULL = -80.0, 8.0


def _key():
    d = np.array([math.cos(math.radians(KEY_DIR)), math.sin(math.radians(KEY_DIR))])
    R = 20.0
    tooth = wedge_tooth(P + d * 13.2, -d, 5.0, 7.0, 0.5)
    slot = wedge_tooth(P + d * 12.6, -d, 5.02, 7.0, 6.0)
    hb = hub(R).difference(slot).difference(affinity.rotate(slot, -I.FOLD, origin=tuple(P)))
    root = unary_union([tooth, Point(P + d * 23.5).buffer(3.2), Point(I.NECK).buffer(5.5), Point(polar(23.5, -62)).buffer(3.2)])
    root = unary_union([root.convex_hull.difference(Point(P).buffer(R + 0.4, 64)), tooth])
    root = I.clear_of_bow(biggest(root), 0.5)
    pl = unary_union([bone(90).difference(spur().difference(Point(P).buffer(11))), root,
                      LineString([P, P - d * KEY_PULL]).buffer(8.5, 32)])
    bow = I.body(17).intersection(box(-360, -40, -230, 40))
    pl = biggest(pl.difference(bow.buffer(0.3).intersection(box(-400, I.CHEEK_CUT_Z + 0.01, -100, 100))))
    slot_p = LineString([P, P - d * KEY_PULL]).buffer(PIN_D / 2, 32)
    pl = biggest(pl.buffer(-0.8).buffer(0.8).difference(slot_p).buffer(0))
    b_out = base()                                # full plate in the middle and outside; cut back beside the hub
    b_in = base(8.0)
    foot = biggest(b_out.difference(b_in))
    k1, k2 = np.array([-302.0, -32.0]), np.array([-315.0, -34.5])     # dowels that tie the key to the plates
    holes = [(*k1, 5.0), (*k2, 5.0), *GRIP_HOLES]
    c = P - d * KEY_PULL
    catch = slot_p.buffer(-0.1).intersection(box(c[0] - 6, c[1] - 1.0, c[0] + 6, c[1] + 6))
    parts = [
        Part("base", "fixed", b_in, -23.5, 23.5, m6=True),
        Part("base foot left", "fixed", foot, 13.4, 23.5),
        Part("base foot right", "fixed", foot, -23.5, -13.4),
        Part("hub", "fixed", biggest(hb), -HUB / 2, HUB / 2, holes=[(*P, PIN_D)]),
        Part("folding pin", "fixed", Point(P).buffer(PIN_D / 2, 32), -PY1, PY1, "steel"),
        Part("plate left", "moving", pl, PY0, PY1, holes=holes),
        Part("plate right", "moving", pl, -PY1, -PY0, holes=holes),
        Part("key", "moving", root, -7.2, 7.2, holes=holes[:2]),
        Part("dowel 1", "moving", Point(k1).buffer(2.5, 32), -PY1, PY1, "steel"),
        Part("dowel 2", "moving", Point(k2).buffer(2.5, 32), -PY1, PY1, "steel"),
        Part("catch", "latch", catch, PY0, PY1 + 3.0, "steel",
             release=("shift", (0.0, 5.5, 0.0))),
        Part("grip", "moving", grip(46), -16, 16, "maple", loft=True),
    ]
    return parts, {"r_lock": 13.2 + 3.5, "pull_mm": KEY_PULL, "pull_dir_deg": KEY_DIR}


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
    return turn(-p.release[2] * s, p.release[1])   # tooth away from the hub


def move2d(q, T):
    return affinity.affine_transform(q, [T[0, 0], T[0, 2], T[2, 0], T[2, 2], T[0, 3], T[2, 3]]).buffer(0)


def shapes(name, parts, deg, pull=0.0, s=0.0):
    M, out = pose(name, deg, pull), []
    for p in parts:
        T = np.eye(4) if p.group == "fixed" else M @ latch_pose(p, s)
        out.append((p, move2d(p.area(), T), p.y0 + T[1, 3], p.y1 + T[1, 3]))
    return out


def clashes(name, parts, deg, pull=0.0, s=0.0, tol=0.6):
    sh, bad = shapes(name, parts, deg, pull, s), {}
    bows = {8: I.body(7.4), 17: I.body(17), 24: I.body(24)}
    for i, (p, a, y0, y1) in enumerate(sh):
        w = max(abs(y0), abs(y1))
        k = 8 if w <= 7.4 else 17 if w <= 17 else 24
        v = a.intersection(bows[k]).area
        if v > tol:
            bad[f"{p.name} / bow"] = round(v, 2)
        for q, b, z0, z1 in sh[i + 1:]:
            if p.group == q.group == "fixed" or p.group == q.group == "moving" or (q.loft and p.group != "fixed"):
                continue
            if min(y1, z1) - max(y0, z0) > 0.05:
                v = a.intersection(b).area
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
    us = [u for u in np.arange(0, 60, 0.5) if low.intersects(LineString([I.g(u, -26), I.g(u, -6)]))]
    res["grip_length_left_for_the_hand_mm"] = round(I.U_END - max(us), 1)
    return res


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
        cyl = [(3, occ.addCylinder(x, p.y0 - 1, z, 0, p.y1 - p.y0 + 2, 0, d / 2)) for x, z, d in p.holes]
        if p.m6:
            for y in I.M6_Y:
                o = face_pt(M6_Z, -1.0)
                cyl.append((3, occ.addCylinder(o[0], y, o[1], N[0] * 30, 0, N[1] * 30, 3.3)))
                o = face_pt(M6_Z, 5.0)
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
