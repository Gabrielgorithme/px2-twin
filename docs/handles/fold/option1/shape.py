"""HANDLE-DESIGN-1: the finished shapes as solids. Two aluminium handle halves (lock pocket, hollow grip and outside surface in one
piece each), one bracket on the bow (base plate, rib and disc in one piece), the lock of hook.py.

  python docs/handles/fold/option1/shape.py          -> model/option1_down.step, option1_folded.step, option1.glb, design.json, cutaway.json, parts.json
Every number below is a named dimension of the later CAD. Every part he makes is 7075 (Gabriel 12-24: "no custom steel parts"); steel is
only bought dowels at their stock length, screws and the spring.
"""
from __future__ import annotations

import json
import math
import sys

import gmsh
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import hook as H
import outline as O
from hook import I, M, P, Q, spin, turned

OUT = H.HERE / "model"
W = I.ROOT / "scratch" / "h1"
HALF = O.HALF
# ---- handle halves
EDGE = {"head": 4.0, "heel": 4.0, "neck": 4.0, "toe": 4.0, "top": 1.5, "horn": 4.0, "grip": 11.0}      # rounds of the outside edge
CAV = [(4.5, 7.0), (9.0, 10.6)]             # hollow, two steps: (inset from the outline, depth from the middle): walls 2 mm or more
CAV_R, CAV_WALL, BOSS_R = 4.0, 3.0, 5.0     # its corners; wall to the lock pocket; metal round the screws
SCREWS = [np.array([-259.5, -30.8]), np.array(I.g(66, 17.5)), np.array(I.g(112.5, 10.0))]     # M4x18 from the right, thread in the left half
TOE_DOWEL = np.array(I.g(112.5, 22.0))      # 4 mm
CB_D, CB_T = 7.5, 4.4                       # counterbore of the M4 heads
LEV_Y0 = 11.4                               # floor of the lever's recess: 3.25 mm of half left under it
LEV_T = 2.4                                 # lever, flush with the outside
PIN_Y = 14.0                                # folding pin, pressed in the bracket: stock 8 x 28, flush with both sides
PIN6_Y = 12.0                               # stop dowel and the bar's pin: stock 6 x 24
BLIND = 12.5                                # holes of the stop dowel and the bar's pin: 1.5 mm of metal keeps them in
POCKET_CLR, POCKET_R = 1.0, 2.5             # lock pocket: room round everything that moves; corner radius (5 mm cutter)
# ---- bracket
SHIELD = [(23.0, 26.0), (23.0, 13.0), (H.WEB, -4.0)]     # half width at the height z on the bow's face: full, start of the taper, end
BOSS_P, BOSS_FOOT = 8.0, 1.0                                 # boss round the folding pin, 14 wide: the disc joins it on a longer line than on the rib alone
FRONT_R = 5.0                               # inside round between the rib's front edge and the disc's front lobe
HORN_R = 1.5                                # inside round between the rib's rear edge and the disc's rim
RIB_FOOT = 0.6                              # round where the rib stands on the disc, drawn as four flats
PLATE_R = 3.0                               # round all along the rib's foot on the base plate, both sides and over its upper end (ball end mill)
SHIELD_R, SHIELD_EDGE = 5.0, 2.0      # its corners; round of its outer edge (the rib's edges are only broken)
EDGE_END = 0.3                              # that round runs down to this along the first arc of the taper; below, the edge is only broken


def smooth(q, r):
    return M.biggest(q.buffer(r, 32).buffer(-2 * r, 32).buffer(r, 32))


HORN = [(-335.4, -4.0), (-336.6, -1.0), (-336.6, 2.0), (-334.4, 3.4), (-332.3, 5.2), (-331.0, 5.2), (-331.0, -4.0)]     # rib behind the horn of the folded notch


def web2():
    bar = unary_union([turned(spin(H.cheek(), a, Q)) for a in (-4, -2, 0, 3, 6, H.OPEN)])
    w = smooth(unary_union([H.web(), Point(P).buffer(BOSS_P, 64)]), 3.0).difference(H.BOW_SIDE)
    w = M.biggest(unary_union([w, Polygon(HORN)]).difference(bar.buffer(.4)))
    return M.biggest(w.buffer(-.8, 32).buffer(2.0, 32).buffer(-1.2, 32)).difference(bar.buffer(.35)).buffer(0)


def disc2():
    """Side view of the disc as milled: hook.py's, its front lobe joined to the rib's straight front edge by one inside round."""
    d = H.disc_outline()
    u = unary_union([d, web2()])
    fill = u.buffer(FRONT_R, 32).buffer(-FRONT_R, 32).intersection(box(-327, -24, -314, -14.05)).difference(I.body(17).buffer(.4))
    d = M.biggest(unary_union([d, fill.intersection(Point(P).buffer(H.RIM, 128)).buffer(-.1).buffer(.105)]))
    u = unary_union([d, web2()]).buffer(HORN_R, 48).buffer(-HORN_R, 48)                # the rib's rear edge stood on the rim at 80 deg, sharp
    return M.biggest(unary_union([d, u.intersection(box(-339.5, 0.0, -336.3, 2.1))]))


def lock_pocket():
    """Side view of all the room the lock and the bow's bracket need inside |y| 8.15, as one pocket with R2.5 corners."""
    bar = [spin(H.cheek(), a, Q) for a in np.linspace(-H.DEEP, H.OPEN, 12)]
    rib = [turned(web2(), -a) for a in np.arange(0, I.FOLD + .1, 3)]
    need = unary_union([*bar, *rib, Point(P).buffer(H.RIM + .4, 64)]).buffer(.3)
    # open to the bow side over the bar and under the hook: no knife edges, and the hook can be seen and cleaned from below
    # and at the heel, where a skin under 1 mm would stand between pocket and stop dowel
    openings = [box(-335, -30, -289, -10), box(-339, -60, -322.5, -36), box(-360, -60, -338, -20)]
    k = M.biggest(unary_union([need.buffer(POCKET_CLR), *openings]).buffer(-POCKET_R, 32).buffer(POCKET_R, 32))
    assert need.difference(k).area < .02, need.difference(k).area
    return k


def spring_pocket():
    return unary_union([H.SPRING.buffer(1.3).convex_hull, H.LEG.buffer(3.0), box(-300, -30, -273, -10)]).buffer(-2).buffer(2)


def cavity(step, left):
    """The hollow inside one half (list of pockets), all milled from the joint face."""
    inset, _ = CAV[step]
    s = O.polygon().buffer(-inset).difference(lock_pocket().buffer(CAV_WALL)).difference(spring_pocket().buffer(CAV_WALL - 1))
    s = s.intersection(box(-321, -200, -200, 0))
    s = s.difference(unary_union([*(Point(c).buffer(BOSS_R, 48) for c in SCREWS), Point(TOE_DOWEL).buffer(4.5, 48), Point(H.PIV).buffer(5.0, 48)]))
    if step and left:
        s = s.difference(lever_room().buffer(3.0))
    c = SCREWS[1]
    s = s.difference(LineString([c - I.NRM * 30, c + I.NRM * 30]).buffer(1.6))          # rib through the middle screw
    if step:                                                       # a 0.8 mm ledge all round between the two steps
        s = s.intersection(unary_union([q.buffer(-0.8, 32) for q in cavity(0, left)]))
    s = s.buffer(-CAV_R, 32).buffer(CAV_R, 32)
    return [q for q in getattr(s, "geoms", [s]) if q.area > 60]


def lever_room():
    t0 = -H.follow(spin(H.disc(H.TAIL, 3), -H.DEEP, Q))
    return unary_union([spin(H.lever(), a, H.PIV) for a in np.linspace(H.LEVER_TURN - 1, max(t0, 0) + 1, 16)]).buffer(.3).buffer(1.2).buffer(-1.2)


def tail_slot():
    return unary_union([spin(H.disc(H.TAIL, 3), a, Q) for a in np.linspace(-H.DEEP, H.OPEN, 9)]).buffer(.4)


def mark():
    """Red paint on the floor of the recess: only the lever's home position hides it."""
    out = 2.0 / math.radians(1) / float(np.linalg.norm(H.T - Q))              # the hook 2 mm out of its seat
    t = -H.follow(spin(H.disc(H.TAIL, 3), out, Q))
    up = Polygon([(-272, -30), (-250, -30), (-250, -44), (-268, -42)])
    return M.biggest(H.lever().buffer(-.3).difference(spin(H.lever(), t, H.PIV)).intersection(up))


# ---------------------------------------------------------------- OpenCASCADE
occ = gmsh.model.occ


def start():
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.option.setNumber("General.Terminal", 0)


def plate(q, y0, y1, tidy=0.003):
    return M.occ_plate(occ, q.buffer(0), y0, y1, tidy)[0]


def cyl(c, d, y0, y1):
    return [(3, occ.addCylinder(float(c[0]), y0, float(c[1]), 0, y1 - y0, 0, d / 2))]


def cut(a, *tools):
    for t in tools:
        a, _ = occ.cut(a, t)
    return a


def outer_half(edge=EDGE):
    """Extruded outline with its outside edge rounded: R11 along the grip, running out to 3 at neck, horn and toe."""
    ch = O.chain()
    n = len(ch)
    pt = lambda q: occ.addPoint(float(q[0]), 0.0, float(q[1]))
    st = [pt(q[0]) for _, q, _ in ch]
    ln = []
    for i, (k, q, _) in enumerate(ch):
        a, b, q = st[i], st[(i + 1) % n], np.asarray(q)
        assert np.linalg.norm(q[-1] - np.asarray(ch[(i + 1) % n][1][0])) < 1e-6
        ln.append(occ.addLine(a, b) if k == "line" else occ.addCircleArc(a, pt(q[1]), b, center=False) if k == "arc"
                  else occ.addSpline([a, *(pt(x) for x in q[2:-2:3]), b]))
    v = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))], 0, HALF, 0) if e[0] == 3]
    occ.synchronize()
    poly = [LineString(O._arc_pts(*map(np.asarray, q)) if k == "arc" else np.asarray(q)) for k, q, _ in ch]
    cur = {}
    for d, t in occ.getEntities(1):
        if occ.getBoundingBox(1, t)[1] > HALF - .1:
            m = gmsh.model.getValue(1, t, [float(np.mean(gmsh.model.getParametrizationBounds(1, t)))])
            cur[min(range(n), key=lambda i: poly[i].distance(Point(m[0], m[2])))] = t
    assert len(cur) == n
    G = edge["grip"]
    val = lambda s: edge.get(s, G if s.startswith(("back", "front")) else None)

    def r(i, end):
        k, _, s = ch[i]
        o = ch[(i + 1) % n if end else i - 1][2]
        if s == "web" or (s in ("back3", "front0") and o == "toe"):
            return val(o)
        if s == "horn":
            return G if k == "spline" and not end else edge["top"] if k == "line" and end else edge["horn"]
        return val(s)
    return occ.fillet([v[0][1]], [cur[i] for i in range(n)], [r(i, e) for i in range(n) for e in (0, 1)], True)


def half(left):
    b = outer_half()
    yp = H.YP0
    b = cut(b, plate(lock_pocket(), -1, yp, .01), plate(M.biggest(spring_pocket()), -1, 4.6), *[plate(q, -1, CAV[k][1], .01) for k in (0, 1) for q in cavity(k, left)],
            cyl(P, 8, -1, 20), cyl(Q, 6, -1, BLIND), cyl(H.DOWEL, 6, -1, BLIND), cyl(TOE_DOWEL, 4, -1, 9))
    if left:
        b = cut(b, plate(lever_room(), LEV_Y0, 20), plate(tail_slot(), 0, 20), cyl(H.PIV, 4, 1.5, 20), *[cyl(s, 3.3, -1, 10.5) for s in SCREWS])
    else:
        b = cut(b, *[cyl(s, 4.3, -1, 20) for s in SCREWS], *[cyl(s, CB_D, HALF - CB_T, 20) for s in SCREWS])
        b = occ.mirror(b, 0, 1, 0, 0) or b
    return b


def base_side(y, over=0.0):
    """Side view of the base plate: 12 mm across the screws, 9 mm where the rib takes over, 6 at its foot."""
    f = M.face_pt
    q = Polygon([f(-7), f(I.PLATE_TOP_Z), f(I.PLATE_TOP_Z, M.SCREW_T + over), f(6 + over * 7 / (M.SCREW_T - M.BASE_T), M.SCREW_T + over), f(-1, M.BASE_T), f(-7, 6.0)])
    return M.biggest(q.difference(I.body(y).buffer(.02)).simplify(.03))


def rib_ring():
    """Outline of the rib as corner points at least 0.3 mm apart, clockwise: rib and foot are drawn from the same points."""
    q = [np.array(p) for p in web2().simplify(.03).exterior.coords[:-1]]
    while True:
        k = [float(np.linalg.norm(q[i] - q[i - 1])) for i in range(len(q))]
        i = int(np.argmin(k))
        if k[i] >= .3:
            break
        q[i] = (q[i] + q[i - 1]) / 2
        del q[i - 1]
    q = np.array(q)
    return q[::-1] if Polygon(q).exterior.is_ccw else q


def rib_foot(side):
    """The round at the foot of the rib on one side of the disc: four flats 22.5 deg apart, each touching the true R0.6 at its middle.
    It ends at the disc's edge and inside the R1 foot of the boss."""
    q = rib_ring()
    d = np.roll(q, -1, 0) - q
    n = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]                # outward, clockwise ring
    n0 = np.roll(n, 1, 0)
    mitre = (n + n0) / (1 + (n * n0).sum(1))[:, None]
    g, R, a = H.DISC / 2, RIB_FOOT, np.radians([0, 22.5, 45, 67.5, 90])
    prof = [(R, 0.0), *[(R * (1 - (math.sin(u) + math.sin(v)) / (1 + math.cos(v - u))), R * (1 - (math.cos(u) + math.cos(v)) / (1 + math.cos(v - u)))) for u, v in zip(a, a[1:])], (0.0, R)]
    ring = [[occ.addPoint(*(p := q + mitre * o)[i][:1], side * (g + h), p[i][1]) for i in range(len(q))] for o, h in prof]
    m = len(q)
    lv = [[occ.addLine(c[i], c[(i + 1) % m]) for i in range(m)] for c in ring]
    up = [[occ.addLine(c[i], e[i]) for i in range(m)] for c, e in zip(ring, ring[1:])]
    f = [occ.addPlaneSurface([occ.addCurveLoop(lv[0])]), occ.addPlaneSurface([occ.addCurveLoop(lv[-1])])]
    f += [occ.addPlaneSurface([occ.addCurveLoop([lv[k][i], up[k][(i + 1) % m], -lv[k + 1][i], -up[k][i]])]) for k in range(len(up)) for i in range(m)]
    b = [(3, occ.addVolume([occ.addSurfaceLoop(f, sewing=True)]))]
    b = cut(b, cyl(P, 2 * BOSS_P + .1, -20, 20))                     # ends buried in the R1 foot of the boss; before the next line: the other order fails in OpenCASCADE
    b, _ = occ.intersect(b, plate(disc2(), *sorted((side * (g - 1), side * (g + 1)))))
    assert len(b) == 1
    return b


def bracket():
    """Base plate, rib and disc in one piece: a shield under the three M6, drawn in to the rib by one curve each side."""
    def ribs():
        p = [occ.addPoint(x, -H.WEB, z_) for x, z_ in rib_ring()]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i - 1], p[i]) for i in range(len(p))])])
        return [e for e in occ.extrude([(2, f)], 0, 2 * H.WEB, 0) if e[0] == 3]
    base = plate(base_side(I.PLATE_Y), -I.PLATE_Y, I.PLATE_Y)
    for a, b in ((I.PLATE_Y, 24.0), (-24.0, -I.PLATE_Y)):              # beside the riser the plate loses its inner top corner
        base, _ = occ.fuse(base, plate(base_side(24.0), a, b))
    base = rib_round(occ.fuse(base, ribs())[0])
    z = lambda q: M.face_pt(q)
    s = lambda q: float((z(q) - z(0)) @ M.S)
    (w0, zt), (w1, z1), (w2, z2) = SHIELD
    dx, dv = w1 - w2, s(z1) - s(z2)
    R = (dx**2 + dv**2) / (4 * dx)                                     # the drawn-in side: two equal arcs, tangent to both straights
    h = math.atan2(dv, 2 * R - dx) / 2
    side = [(w1 - R + R * math.cos(k), s(z1) - R * math.sin(k)) for k in (0, h, 2 * h)]
    side += [(w2 + R - R * math.cos(k), s(z2) + R * math.sin(k)) for k in (h, 0)]
    o, c, r = z(0) - M.N * 5, s(zt) - SHIELD_R, SHIELD_R
    pt = lambda y, v: occ.addPoint(o[0] + M.S[0] * v, y, o[1] + M.S[1] * v)
    a, m, b = [[pt(k * (w0 - r + r * math.sin(h)), c + r * math.cos(h)) for h in (0, math.pi / 4, math.pi / 2)] for k in (1, -1)], [], []
    for k, (p0, p1, p2) in zip((1, -1), a):
        q = [pt(k * y, v) for y, v in side]
        e = pt(k * w2, s(-20))
        m.append([occ.addCircleArc(p0, p1, p2, center=False), occ.addLine(p2, q[0]), occ.addCircleArc(*q[:3], center=False), occ.addCircleArc(*q[2:], center=False), occ.addLine(q[-1], e)])
        b.append((p0, e))
    ln = [*m[0], occ.addLine(b[0][1], b[1][1]), *m[1][::-1], occ.addLine(b[1][0], b[0][0])]
    up = lambda t: [e for e in occ.extrude(occ.copy([(2, face)]), M.N[0] * (t + 5), 0, M.N[1] * (t + 5)) if e[0] == 3]
    face = occ.addPlaneSurface([occ.addCurveLoop(ln)])
    tall = up(40.0)                                                    # near the rib the outline alone trims the plate: its round stands higher than 12 mm
    v = s(I.M6_Z) - 3.5
    tall, _ = occ.intersect(tall, plate(Polygon([z(0) + M.S * a + M.N * b for a, b in ((-60, -10), (v, -10), (v, 60), (-60, 60))]), -H.WEB - PLATE_R - .5, H.WEB + PLATE_R + .5))
    sol = shield_edge(up(M.SCREW_T), s(z1), s(z1) - R * math.sin(2 * h))
    base, _ = occ.intersect(base, occ.fuse(sol, tall)[0])
    occ.remove([(2, face)], True)
    b, _ = occ.fuse(base, ribs())
    b, _ = occ.fuse(b, plate(disc2(), -H.DISC / 2, H.DISC / 2))
    g, r, e = H.DISC / 2, BOSS_P, np.array([.5, 3 ** .5 / 2])          # the boss with its R1 foot on the disc (the cutter's corner); seam inside the rib
    at = lambda u, y: occ.addPoint(P[0] + u * e[0], y, P[1] + u * e[1])
    up = [at(r + BOSS_FOOT, g), at(r, g + BOSS_FOOT), at(r, H.WEB), at(0, H.WEB)]
    dn = [at(r + BOSS_FOOT, -g), at(r, -g - BOSS_FOOT), at(r, -H.WEB), at(0, -H.WEB)]
    arc = lambda q, y: occ.addCircleArc(q[0], at(r + BOSS_FOOT, y), q[1])
    ln = [occ.addLine(dn[0], up[0]), arc(up, g + BOSS_FOOT), occ.addLine(up[1], up[2]), occ.addLine(up[2], up[3]), occ.addLine(up[3], dn[3]),
          occ.addLine(dn[3], dn[2]), occ.addLine(dn[2], dn[1]), occ.addCircleArc(dn[1], at(r + BOSS_FOOT, -g - BOSS_FOOT), dn[0])]
    sec = (2, occ.addPlaneSurface([occ.addCurveLoop(ln)]))
    boss = [e for e in occ.revolve([sec], P[0], 0, P[1], 0, 1, 0, 2 * math.pi) if e[0] == 3]
    b, _ = occ.fuse(b, boss)
    for k in (1, -1):
        b, _ = occ.fuse(b, rib_foot(k))
    # one flat face against the bow; only above z -14: further down the disc's front lobe stands beyond that plane and must stay whole
    b = cut(b, plate(H.BOW_SIDE.intersection(box(-400, -14.0, -200, 80)), -30, 30))
    occ.remove([sec], True)
    b = cut(b, cyl(P, 8, -20, 20))
    for y in I.M6_Y:
        for out, r in ((-1.0, 3.3), (M.SCREW_T - 5.0, 5.5)):
            c = M.face_pt(I.M6_Z, out)
            b = cut(b, [(3, occ.addCylinder(c[0], y, c[1], M.N[0] * 30, 0, M.N[1] * 30, r))])
    return b


def rib_round(b):
    """Rounds the whole inside corner between the rib and the outer face of the base plate."""
    occ.synchronize()
    f = M.face_pt
    line = LineString([f(I.PLATE_TOP_Z, M.SCREW_T), f(6, M.SCREW_T), f(-1, M.BASE_T), f(-7, 6.0)])
    pick = []
    for _, t in occ.getEntities(1):
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        q = np.array(gmsh.model.getValue(1, t, list(np.linspace(lo[0], hi[0], 5)))).reshape(-1, 3)
        if (abs(q[:, 1]) < H.WEB + .01).all() and all(line.distance(Point(p[0], p[2])) < .04 for p in q):
            pick.append(t)
    assert len(pick) == 7, pick
    return occ.fillet([b[0][1]], pick, [PLATE_R], True)


def shield_edge(b, v1, v2):
    """Round of the shield's outer edge: full down to the taper (v1), running out along its first arc (to v2)."""
    occ.synchronize()
    pick, rad = [], []
    for _, t in occ.getEntities(1):
        lo, hi = gmsh.model.getParametrizationBounds(1, t)
        q = np.array(gmsh.model.getValue(1, t, list(np.linspace(lo[0], hi[0], 5)))).reshape(-1, 3)[:, [0, 2]]
        if (abs(q @ M.N - I.FACE_D - M.SCREW_T) < .01).all() and (q[:, 1] > -15).any():
            v = (q - M.face_pt(0)) @ M.S
            pick.append(t)
            rad += [EDGE_END + (SHIELD_EDGE - EDGE_END) * min(1.0, max(0.0, (float(k) - v2) / (v1 - v2))) for k in (v[0], v[-1])]
    return occ.fillet([b[0][1]], pick, rad, True)


def m6(y):
    a, h, k = M.face_pt(I.M6_Z, -13.0), M.face_pt(I.M6_Z, M.SCREW_T - 5.0), M.face_pt(I.M6_Z, M.SCREW_T - 2)
    ax = M.N
    b, _ = occ.fuse([(3, occ.addCylinder(a[0], y, a[1], *(np.array([ax[0], 0, ax[1]]) * 20.0), 3.0))],
                    [(3, occ.addCylinder(h[0], y, h[1], *(np.array([ax[0], 0, ax[1]]) * 6.0), 5.0))])
    return cut(b, [(3, occ.addCylinder(k[0], y, k[1], ax[0] * 9, 0, ax[1] * 9, 2.9))])


def m4(s):
    b, _ = occ.fuse(cyl(s, 4, -HALF + CB_T, 8.5 - .1), cyl(s, 7, -HALF + CB_T - 4, -HALF + CB_T))
    return cut(b, cyl(s, 3.4, -HALF + CB_T - 5, -HALF + CB_T - 2))


def lever_solid():
    """Thumb lever in one piece, milled from 6 mm 7075: the flat lever and its pad, 1.6 mm proud, with a 1.2 mm ledge on the side
    the thumb pushes from."""
    a, _ = occ.fuse(plate(H.lever(), LEV_Y0 + .1, LEV_Y0 + .1 + LEV_T), plate(H.pad(), LEV_Y0 + .1, HALF + 1.6))
    a, _ = occ.fuse(a, plate(H.pad(0.5), HALF + 1.5, HALF + 2.8))
    return cut(a, cyl(H.PIV, 4, 0, 20))


OPEN_T = {"turn": [float(Q[0]), float(Q[1])], "deg": H.OPEN}
LEV_R = {"turn": [float(H.PIV[0]), float(H.PIV[1])], "deg": H.LEVER_TURN}


def spec():
    """name -> (group, look, density, builder, release)"""
    al, st = 2.81e-3, 7.85e-3
    y1 = H.YC1
    s = {
        "bracket": ("fixed", "al7075", al, bracket, None),
        "folding pin": ("fixed", "dowel", st, lambda: cyl(P, 8, -PIN_Y, PIN_Y), None),
        "half left": ("moving", "al7075", al, lambda: half(True), None),
        "half right": ("moving", "al7075", al, lambda: half(False), None),
        "stop dowel": ("moving", "dowel", st, lambda: cyl(H.DOWEL, 6, -PIN6_Y, PIN6_Y), None),
        "bar pin": ("moving", "dowel", st, lambda: cyl(Q, 6, -PIN6_Y, PIN6_Y), None),
        "bar cheek left": ("latch", "al7075", al, lambda: cut(plate(H.cheek(), H.YC0, y1), cyl(Q, 6, 0, 20), cyl(H.TD, 4, 0, 20), cyl(H.NOSE, 3, 0, 20), cyl(H.TAIL, 3, 0, 20)), OPEN_T),
        "bar cheek right": ("latch", "al7075", al, lambda: cut(plate(H.cheek(), -y1, -H.YC0), cyl(Q, 6, -20, 0), cyl(H.TD, 4, -20, 0), cyl(H.NOSE, 3, -20, 0), cyl(H.TAIL, 3, -20, 0)), OPEN_T),
        "tooth plate": ("latch", "al7075", al, lambda: cut(plate(H.tooth_plate(), -H.YC0, H.YC0), cyl(H.TD, 4, -20, 20), cyl(H.NOSE, 3, -20, 20)), OPEN_T),
        "tooth dowel": ("latch", "dowel", st, lambda: cyl(H.TD, 4, -y1, y1), OPEN_T),
        "tail dowel": ("latch", "dowel", st, lambda: cyl(H.NOSE, 3, -y1, y1), OPEN_T),
        "tail pin": ("latch", "dowel", st, lambda: cyl(H.TAIL, 3, LEV_Y0 + LEV_T - 20.0, LEV_Y0 + LEV_T), OPEN_T),
        "spring": ("moving", "spring", st * .5, lambda: plate(M.biggest(H.SPRING), -3.8, 3.8), None),
        "spring leg": ("latch", "spring", st * .3, lambda: plate(H.LEG, -3.8, -2.3), OPEN_T),
        "pad lever": ("latch", "al7075", al, lever_solid, LEV_R),
        "lever pin": ("moving", "dowel", st, lambda: cyl(H.PIV, 4, 1.6, 13.6), None),
        "lock mark": ("moving", "mark", 0.0, lambda: plate(mark(), LEV_Y0 - .02, LEV_Y0 + .04), None),
        "toe dowel": ("moving", "dowel", st, lambda: cyl(TOE_DOWEL, 4, -8.0, 8.0), None),
    }
    s |= {f"M6x20 {i + 1}": ("fixed", "screw", st, lambda y=y: m6(y), None) for i, y in enumerate(I.M6_Y)}
    s |= {f"M4x18 {i + 1}": ("moving", "screw", st, lambda c=c: m4(c), None) for i, c in enumerate(SCREWS)}
    return s


def mesh(size=6.0, curve=28):
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curve)
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(max(tags)) + 1, int)
    ix[np.asarray(tags, int)] = np.arange(len(tags))
    tri = np.asarray(gmsh.model.mesh.getElementsByType(2)[1], int).reshape(-1, 3)
    m = trimesh.Trimesh(np.asarray(xyz).reshape(-1, 3), ix[tri], process=True)
    trimesh.repair.fix_normals(m)
    return m


def main(only=()):
    OUT.mkdir(exist_ok=True)
    W.mkdir(parents=True, exist_ok=True)
    s, info = spec(), {}
    sc = trimesh.Scene()
    old = trimesh.load(OUT / "option1.glb") if only else None
    prev = json.loads((OUT / "parts.json").read_text(encoding="utf-8")) if only else {}
    for n, (grp, look, rho, fn, rel) in s.items():
        if only and n not in only:
            T_, g_ = old.graph[n]
            sc.add_geometry(old.geometry[g_], node_name=n, geom_name=n)
            info[n] = prev[n]
            continue
        start()
        b = fn()
        occ.remove([e for e in occ.getEntities(0)], False)
        occ.synchronize()
        v = sum(occ.getMass(3, e[1]) for e in b)
        gmsh.write(str(W / f"{n.replace(' ', '_')}.step"))
        m = mesh()
        gmsh.finalize()
        dv = m.volume / v - 1
        info[n] = {"group": grp, "volume_mm3": round(v, 1), "mass_g": round(v * rho, 1), "bodies": len(b), "mesh_vs_solid_pct": round(float(100 * dv), 2)}
        print(n, info[n], "watertight", m.is_watertight, flush=True)
        assert len(b) == 1 and m.is_watertight and abs(dv) < .02, n
        sc.add_geometry(m, node_name=n, geom_name=n)
    sc.export(OUT / "option1.glb")
    for name, deg in (("down", 0.0), ("folded", I.FOLD)):
        start()
        for n, (grp, *_) in s.items():
            if n == "lock mark":
                continue
            e = [k for k in occ.importShapes(str(W / f"{n.replace(' ', '_')}.step")) if k[0] == 3]
            if deg and grp != "fixed":
                occ.rotate(e, P[0], 0, P[1], 0, 1, 0, math.radians(deg))
            occ.synchronize()
            for k in e:
                gmsh.model.setEntityName(3, k[1], n)
        gmsh.write(str(OUT / f"option1_{name}.step"))
        gmsh.finalize()
    dump = lambda f, d: (OUT / f).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    dump("parts.json", info)
    part = lambda n: {"mesh": "option1.glb", "node": n, "material": s[n][1], "group": s[n][0], **({"release": s[n][4]} if s[n][4] else {})}
    dump("design.json", {"title": "Option 1", "pivot": list(I.PIVOT), "fold_deg": I.FOLD, "parts": [part(n) for n in s]})
    print("mass of the new parts, g:", round(sum(v["mass_g"] for v in info.values()), 0))


if __name__ == "__main__":
    main(sys.argv[1:])
