"""DRYFIRE-PARTS: the +y half of the Tensioner with a wider knob slot, larger nose, deeper wing and larger rear corner, built on
his CAD's STEP of 12-23 (docs/cad/DRYFIRE-GAINS/Tensioner_c325.step), and the knob joint with an ISO 7379 shoulder screw.
Frame B, mm. Numbers of today's sketch read off that STEP: slot centres F, C, L; radii 3.05 (slot), 10 (F, C), 10.452 (L).

p (all optional): rs slot half width; rn nose radius about F; rc, rl about C, L; drop: wing's underside lower by this;
corner: None (today's R3.25) or dict(R=..., dip=...): see rear_corner."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
STEP = REPO / "docs/cad/DRYFIRE-GAINS/Tensioner_c325.step"
AFFINE = [1, 0, 0, -247.4868, 0, 0, -1, -0.05, 0, 1, 0, 23.0]       # docs/tens_resolve/geom.py's, its top face put on z 23 exactly
F, C, L = np.array([-189.98, 38.38]), np.array([-196.955, 39.99]), np.array([-201.39, 37.69])
FRONT = np.array([[-196.85166755, 15.5], [-182.48596119, 31.75864214]])           # front edge
P0 = FRONT[0] + (FRONT[1] - FRONT[0]) * (21.6 - 15.5) / (FRONT[1][1] - 15.5)      # on today's front edge, where the new one starts
REAR = np.array([[-217.90101, 15.778256], [-211.50504, 40.322226]])            # rear edge
Y_SYM, Z_TOP, Z_BOT, SEAM = -0.05, 18.0, 10.4, 21.6


def tangent(a, ra, b, rb):
    """Outer tangent of two circles on the right of a -> b: the two contact points."""
    d = b - a
    L_ = np.hypot(*d)
    u = d / L_
    n = np.array([u[1], -u[0]])
    s = (ra - rb) / L_
    m = s * u + math.sqrt(1 - s * s) * n
    return a + ra * m, b + rb * m


def front_blend(rn, rb):
    """Concave round rb that leaves today's front edge at P0 along its own direction and runs into the line tangent to the nose rn."""
    p, q = tangent(P0, 0.0, F, 10.0)
    a0 = math.atan2(*(q - p)[::-1])
    right = lambda a: np.array([math.sin(a), -math.cos(a)])  # noqa: E731
    c = P0 + rb * right(a0)
    dist = lambda m: (F - (c - rb * right(a0 - m))) @ -right(a0 - m)  # noqa: E731
    ms = np.linspace(0, 1.2, 4001)
    ok = [m for m in ms if dist(m) >= rn]
    if not ok:
        raise RuntimeError(f"no line from a round of {rb} to a nose of {rn}: at most {max(map(dist, ms)):.2f}")
    lo, hi = ok[0] - ms[1], ok[0]
    for _ in range(50):
        m = 0.5 * (lo + hi)
        lo, hi = (lo, m) if dist(m) >= rn else (m, hi)
    n = right(a0 - lo)
    return c, c - rb * n, F + rn * n


def outline(rn=10.0, rc=10.0, rl=10.45192, blend=0.0):
    """[(kind, points)] counter-clockwise: front edge, nose, top, round about L, rear edge, closing lines inside the old wing."""
    cs = [(P0, 0.0), (F, rn), (C, rc), (L, rl)]
    seg, last = [], None
    for (a, ra), (b, rb) in zip(cs, cs[1:]):
        p, q = tangent(a, ra, b, rb)
        if last is not None:
            seg.append(("arc", (last, a, p)))
        seg.append(("line", (p, q)))
        last = q
    if blend:
        c, p, q = front_blend(rn, blend)
        t = P0 - c                                               # starts 2 mm lower along today's edge, inside the part of the wing that stays
        p00 = P0 + 2.0 * np.array([t[1], -t[0]]) / np.hypot(*t)
        if p00[1] > P0[1]:
            p00 = 2 * P0 - p00
        seg[:2] = [("line", (p00, P0)), ("arc", (P0, c, p)), ("line", (p, q)), ("arc", (q, F, seg[1][1][2]))]
    e = (REAR[1] - REAR[0]) / np.hypot(*(REAR[1] - REAR[0]))
    n = np.array([-e[1], e[0]])
    r1 = L + rl * n                                              # rear edge parallel to today's, tangent to the round
    r0 = r1 - e * ((r1[1] - 18.0) / e[1])
    seg += [("arc", (last, L, r1)), ("line", (r1, r0)), ("line", (r0, np.array([-205.0, 18.0]))), ("line", (np.array([-205.0, 18.0]), seg[0][1][0]))]
    return seg


def wire_curves(occ, seg, z):
    pts, ids = [], {}

    def pt(p):
        k = (round(float(p[0]), 6), round(float(p[1]), 6))
        if k not in ids:
            ids[k] = occ.addPoint(p[0], p[1], z)
        return ids[k]
    for kind, q in seg:
        pts.append(occ.addLine(pt(q[0]), pt(q[1])) if kind == "line" else occ.addCircleArc(pt(q[0]), occ.addPoint(q[1][0], q[1][1], z), pt(q[2])))
    return pts


def wire_face(occ, seg, z):
    return occ.addPlaneSurface([occ.addCurveLoop(wire_curves(occ, seg, z))])


def slot_seg(r):
    """Outline of the whole slot F - C - L, r half wide: round about C on the far side, a point on the near side."""
    un = lambda a, b: (b - a) / np.hypot(*(b - a))  # noqa: E731
    u, v = un(F, C), un(C, L)
    nu, nv = np.array([u[1], -u[0]]), np.array([v[1], -v[0]])       # to the right of F -> C -> L
    if u[0] * v[1] - u[1] * v[0] < 0:
        raise RuntimeError("the slot turns the other way")
    # it turns left: the right side opens (arc about C), the left side closes (a point)
    t = np.linalg.solve(np.c_[u, -v], (C - r * nv) - (F - r * nu))[0]
    inner = F - r * nu + t * u
    return [("arc", (F - r * nu, F, F - r * u)), ("arc", (F - r * u, F, F + r * nu)), ("line", (F + r * nu, C + r * nu)), ("arc", (C + r * nu, C, C + r * nv)),
            ("line", (C + r * nv, L + r * nv)), ("arc", (L + r * nv, L, L + r * v)), ("arc", (L + r * v, L, L - r * nv)),
            ("line", (L - r * nv, inner)), ("line", (inner, F - r * nu))]


def slot_tools(occ, r, cham, low=0.0, zb=0.0, top=Z_TOP):
    """The slot, r half wide, with a cham x 45 deg edge at the top, and low x 45 deg at the underside zb, under the washer."""
    out = [e for e in occ.extrude([(2, wire_face(occ, slot_seg(r), 5.0))], 0, 0, 14.0) if e[0] == 3]
    w = [occ.addWire(wire_curves(occ, slot_seg(rr), z)) for z, rr in ((top - cham, r), (top + 0.5, r + cham + 0.5))]
    out += [e for e in occ.addThruSections(w, makeSolid=True, makeRuled=True) if e[0] == 3]
    if low:
        w = [occ.addWire(wire_curves(occ, slot_seg(rr), z)) for z, rr in ((zb - 0.5, r + low + 0.5), (zb + low, r))]
        out += [e for e in occ.addThruSections(w, makeSolid=True, makeRuled=True) if e[0] == 3]
    return out


def slot_round(gmsh, body, r, R):
    """Cut the slot, r half wide, and round its top edge with R."""
    occ = gmsh.model.occ
    body, _ = occ.cut(body, [e for e in occ.extrude([(2, wire_face(occ, slot_seg(r), 0.0))], 0, 0, 30.0) if e[0] == 3])
    occ.synchronize()
    ed = []
    for t in edges_at(gmsh, Z_TOP, body[0]):
        a, b = gmsh.model.getParametrizationBounds(1, t)
        q = np.array([gmsh.model.getValue(1, t, [a[0] + s * (b[0] - a[0])])[:2] for s in (0.05, 0.5, 0.95)])
        d = [min(np.hypot(*(u - (P + np.clip((u - P) @ (Q - P) / ((Q - P) @ (Q - P)), 0, 1) * (Q - P)))) for P, Q in ((F, C), (C, L))) for u in q]
        if max(d) < r + 1e-3:
            ed.append(t)
    return occ.fillet([body[0][1]], ed, [R], removeVolume=True)


def edges_at(gmsh, z, vol):
    """Edges of `vol` lying in the plane z."""
    out = []
    for d, t in gmsh.model.getBoundary(gmsh.model.getBoundary([vol], oriented=False), combined=False, oriented=False):
        b = gmsh.model.getBoundingBox(1, t)
        if abs(b[2] - z) < 1e-4 and abs(b[5] - z) < 1e-4 and t not in out:
            out.append(t)
    return out


RAMP = (-215.99, 5.9, 12.0)      # the block's underside behind x -215.99: a round of R12 about this x, z (Fillet25)


def under_void(occ, slope, Rc, rise, zt=17.85, Ra=0.0, meet=0.0, up=0.0):
    """What stays free under the new corner: today's flat underside with its R1.5 along the wing, less the metal added, whose section
    goes down along `slope` from (y 10.6, z zt at x -218) into a round Rc tangent to the wing's face y 13.9. The section is swept along
    a line that climbs `rise` per mm of x: about as the block's own underside (MidPlate2) and OutPlateV2's edge (0.49) do, so the metal
    runs out into today's underside by itself. Ra: the slope starts level at the block's side, y 10.5, with a round Ra.
    meet: from the block's own rounded underside the metal goes down along this slope first, so no step is left at the block's side."""
    th = math.atan(slope)
    y0 = 10.5 + Ra * math.tan(th / 2) if Ra else 10.6            # where level and slope would meet
    yt = 13.9 - Rc + Rc * math.sin(th)
    x = -230.0
    z0 = zt + rise * (x + 218.0)
    z = z0 - slope * (yt - y0)
    zc = z - Rc * math.cos(th)
    ya = 9.0                                                     # the sloping line is drawn on past y 10.6
    q = [occ.addPoint(x, y, h) for y, h in ((ya, z0 if Ra else z0 + slope * (y0 - ya)), (yt, z), (13.9, zc), (13.9, 0.0), (ya, 0.0))]
    if Ra:
        a, b = occ.addPoint(x, 10.5, z0), occ.addPoint(x, 10.5 + Ra * math.sin(th), z0 - Ra * (1 - math.cos(th)))
        first = [occ.addLine(q[0], a), occ.addCircleArc(a, occ.addPoint(x, 10.5, z0 - Ra), b), occ.addLine(b, q[1])]
    else:
        first = [occ.addLine(q[0], q[1])]
    c = first + [occ.addCircleArc(q[1], occ.addPoint(x, 13.9 - Rc, zc), q[2])] + [occ.addLine(q[i], q[(i + 1) % 5]) for i in (2, 3, 4)]
    new = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(c)]))], 30.0, 0, 30.0 * rise) if e[0] == 3]
    q = [occ.addPoint(-229.0, y, h) for y, h in ((9.5, 17.9), (12.4, 17.9), (13.9, 16.4), (13.9, 5.0), (9.5, 5.0))]
    c = [occ.addLine(q[0], q[1]), occ.addCircleArc(q[1], occ.addPoint(-229.0, 12.4, 16.4), q[2])] + [occ.addLine(q[i], q[(i + 1) % 5]) for i in (2, 3, 4)]
    old = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(c)]))], 28.0, 0, 0) if e[0] == 3]
    if meet:
        x1, (xc, zc_, R) = -226.0, RAMP
        zc_ += up                                                # up: a hair off the block's own surface, for the kernel
        a, b, m = occ.addPoint(x1, 10.5, zc_ + math.sqrt(R * R - (x1 - xc) ** 2)), occ.addPoint(xc, 10.5, zc_ + R), occ.addPoint(xc, 10.5, zc_)
        lo = [occ.addPoint(xc, 10.5, 0.0), occ.addPoint(x1, 10.5, 0.0)]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addCircleArc(a, m, b), occ.addLine(b, lo[0]), occ.addLine(lo[0], lo[1]), occ.addLine(lo[1], a)])])
        new, _ = occ.fuse(new, [e for e in occ.extrude([(2, f)], 0, 5.0, -5.0 * meet) if e[0] == 3])
    v, _ = occ.intersect(old, new)
    if len(v) != 1:
        raise RuntimeError(f"void {v}")
    return v


def rear_corner(gmsh, w, R, dip=0.0, r_edge=1.5, ramp=True, rcove=1.5, low=0.0, under=None, last=False):
    """Plate's rear inside corner (between the block's side y 10.5 and the wing's rear edge) with radius R in place of R3.25. dip: the
    round cuts this deep into the block's side, so that it need not reach under the handle's nose. Edge under it rounded r_edge.
    ramp: the block's rounded underside carries on under the new corner, so no step is left at the block's side (low: this much lower).
    rcove: round between the plate's underside and the wing under it (R1.5 today).
    last: the lower edge is rounded once the corner is in place, so its round runs on where the corner dips into the block.
    under: arguments of under_void, in place of ramp, rcove and low."""
    occ = gmsh.model.occ
    e = (REAR[1] - REAR[0]) / np.hypot(*(REAR[1] - REAR[0]))
    n = np.array([-e[1], e[0]])                                  # out of the metal
    cy = 10.5 - dip + R
    a0 = REAR[0] + R * n
    c = a0 + e * ((cy - a0[1]) / e[1])                           # centre of the round
    t1 = c - R * n                                               # on the rear edge
    x2 = c[0] + math.sqrt(R * R - (cy - 10.5) ** 2) if dip else c[0]
    t2 = np.array([x2, 10.5])
    o = 0.3                                                      # the new piece overlaps the rest by this much, inside the metal
    up, inn = REAR[0] + e * ((16.1 + o - REAR[0][1]) / e[1]), -210.0 if under and (last or not r_edge) else -212.0
    # keep y >= 10.5 for the refill; the dip is cut afterwards
    q0, q1, q2 = np.array([t2[0], 10.5 - o]), np.array([inn + o, 10.5 - o]), np.array([inn + o, 16.1 + o])
    prof = [("line", (t2, q0)), ("line", (q0, q1)), ("line", (q1, q2)), ("line", (q2, up)), ("line", (up, t1)), ("arc", (t1, c, t2))]
    f = wire_face(occ, prof, 13.45)
    pr = [q for q in occ.extrude([(2, f)], 0, 0, 23.0 - 13.45) if q[0] == 3]
    # below the plate (z 17.9) only the wing behind y 13.9, joined by a round of rcove (R1.5 today)
    void = occ.addBox(-230, 0, 5, 30, 13.9, 12.9)
    cove = occ.addBox(-230, 13.9 - rcove, 17.9 - rcove, 30, rcove, rcove)
    cyl = occ.addCylinder(-230, 13.9 - rcove, 17.9 - rcove, 30, 0, 0, rcove)
    if ramp and not under:
        void = [(3, void)]
        tail = occ.addBox(-240, -1, 0, 240 + RAMP[0], 30, 30)
        rnd = occ.addCylinder(RAMP[0], -1, RAMP[1] - low, 0, 30, 0, RAMP[2])
        tail, _ = occ.cut([(3, tail)], [(3, rnd)])
        void, _ = occ.cut(void, tail)
        void = void[0][1]
    if under:
        void = under_void(occ, **under)
    else:
        cv, _ = occ.cut([(3, cove)], [(3, cyl)])
        void, _ = occ.cut([(3, void)], cv)
    late = under and (last or not r_edge)                                  # sharp lower edge: the space under it is cut once the corner is in place
    if not late:
        pr, _ = occ.cut(pr, void)
    else:                                                        # the 0.3 mm of overlap must not show under the block's rounded underside
        tail = [(3, occ.addBox(-240, -1, 0, 240 + RAMP[0], 30, 30))]
        tail, _ = occ.cut(tail, [(3, occ.addCylinder(RAMP[0], -1, RAMP[1], 0, 30, 0, RAMP[2]))])
        strip, _ = occ.cut([(3, occ.addBox(-230, 9.0, 5, 30, 1.5, 12.9))], tail)
        pr, _ = occ.cut(pr, strip)
    occ.synchronize()
    def round_edge(v):
        """The chain of edges under and behind the round: on the rear profile, facing down or in."""
        chain = []
        for d, t in gmsh.model.getBoundary(gmsh.model.getBoundary(v, oriented=False), combined=False, oriented=False):
            lo, hi = gmsh.model.getParametrizationBounds(1, t)
            q = np.array([gmsh.model.getValue(1, t, [lo[0] + s * (hi[0] - lo[0])]) for s in (0.1, 0.5, 0.9)])
            on_arc = np.abs(np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]) - R) < 1e-3
            on_line = np.abs((q[:, :2] - REAR[0]) @ n) < 1e-3
            under = (q[:, 2] < 17.901) & (q[:, 1] < 13.95) & (q[:, 2] > 13.46)
            if (on_arc | on_line).all() and under.all() and t not in chain and np.ptp(q[:, :2], axis=0).max() > 1e-3:
                chain.append(t)
        return occ.fillet([v[0][1]], chain, [r_edge], removeVolume=True)
    if r_edge and not last:
        pr = round_edge(pr)
    # take the old corner out and put the new one in
    box = [("line", (np.array([-225.5, 10.5]), np.array([inn, 10.5]))), ("line", (np.array([inn, 10.5]), np.array([inn, 16.1]))),
           ("line", (np.array([inn, 16.1]), np.array([-225.5, 16.1]))), ("line", (np.array([-225.5, 16.1]), np.array([-225.5, 10.5])))]
    b = [q for q in occ.extrude([(2, wire_face(occ, box, 13.6))], 0, 0, 9.4) if q[0] == 3]
    w, _ = occ.cut(w, b)
    w = sorted(w, key=lambda q: -occ.getMass(*q))[:1]            # the old corner itself can come back as a loose piece
    w, _ = occ.fuse(w, pr)
    if late:                                                     # beside the block only: its own underside (y < 10.5) stays
        void, _ = occ.intersect(void, [(3, occ.addBox(-240, 10.5, 0, 60, 20, 30))])
        w, _ = occ.cut(w, void)
    if dip:
        w, _ = occ.cut(w, [(3, occ.addCylinder(c[0], c[1], 5.0, 0, 0, 25.0, R))])
    occ.synchronize()
    if r_edge and last:
        w = round_edge(w)
        occ.synchronize()
    return w


def root_round(occ, R, seg=None, top=Z_TOP):
    """Metal that makes the R1.5 inside round between the wing's top (z 18) and the plate's rounded edge (R3 about y 16.5, z 20) an R
    one, tangent to both, between today's rear and front edges, side faces flush with them (the 1 x 45 deg edges are filled there).
    seg: the new wing's outline, which its side faces follow from SEAM on: no step where the wing's front edge turns away.
    top: the wing's top face, 18 today."""
    h = top + R - 20.0                                           # the round's centre above the plate edge's
    yc = 16.5 + math.sqrt((R + 3) ** 2 - h**2)
    t = np.array([16.5, 20.0]) + 3 * np.array([yc - 16.5, h]) / (R + 3)
    p = [occ.addPoint(-222.0, y, z) for y, z in ((15.6, 21.0), t, (yc, top + R), (yc, top), (yc, 16.2), (17.5, 16.2), (17.5, 18.2), (15.6, 18.2))]
    c = [occ.addLine(p[0], p[1]), occ.addCircleArc(p[1], p[2], p[3]), *[occ.addLine(p[i], p[(i + 1) % 8]) for i in range(3, 8)]]
    s = [e for e in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(c)]))], 40.0, 0, 0) if e[0] == 3]
    at = lambda q, d, y: q + d * ((y - q[1]) / d[1])  # noqa: E731
    e, f = REAR[1] - REAR[0], FRONT[1] - FRONT[0]
    k = [at(REAR[0], e, 14.0), at(FRONT[0], f, 14.0), at(FRONT[0], f, 26.0), at(REAR[0], e, 26.0)]
    box = occ.extrude([(2, wire_face(occ, [("line", (k[i], k[(i + 1) % 4])) for i in range(4)], 14.0))], 0, 0, 12.0)
    box = [q for q in box if q[0] == 3]
    if seg:
        far, _ = occ.intersect([q for q in occ.extrude([(2, wire_face(occ, seg, 14.0))], 0, 0, 12.0) if q[0] == 3], [(3, occ.addBox(-230, SEAM, 10, 60, 40, 20))])
        near, _ = occ.intersect(box, [(3, occ.addBox(-230, 0, 10, 60, SEAM, 20))])
        box, _ = occ.fuse(near, far)
    s, _ = occ.intersect(s, box)
    return s


def pocket_round(gmsh, w, r):
    """Metal in the floor corner of the pocket under the plate's middle (floor z 18.9, R4 about x -205.487, open to the front)."""
    occ = gmsh.model.occ
    cx, o, z = -205.4868, 0.2, 18.9 - r
    bar = lambda q, z0, h: [(3, occ.addCylinder(cx, Y_SYM, z0, 0, 0, h, q)), (3, occ.addBox(cx, Y_SYM - q, z0, 10.0, 2 * q, h))]  # noqa: E731
    fill, _ = occ.fuse(*[[q] for q in bar(4.0 + o, z, r + o)])
    tool = bar(4.0 - r, z - 1, 1 + r) + [(3, occ.addTorus(cx, Y_SYM, z, 4.0 - r, r)), (3, occ.addCylinder(cx, Y_SYM + 4.0 - r, z, 10.0, 0, 0, r)), (3, occ.addCylinder(cx, Y_SYM - 4.0 + r, z, 10.0, 0, 0, r))]
    fill, _ = occ.cut(fill, tool)
    slab, _ = occ.intersect(w, [(3, occ.addBox(-215.0, Y_SYM, 19.0, 20.0, 5.0, r + o))], removeObject=False)       # the plate's own front edge bounds it
    occ.translate(slab, 0, 0, z - 19.0)
    fill, _ = occ.intersect(fill, slab)
    w, _ = occ.fuse(w, fill)
    occ.synchronize()
    return w


def tidy(gmsh, keep):
    """Drop construction leftovers: only `keep` and what bounds it stays."""
    occ = gmsh.model.occ
    for d in (3, 2, 1, 0):
        occ.synchronize()
        use = set(keep)
        for q in keep:
            f = gmsh.model.getBoundary([q], oriented=False)
            e = gmsh.model.getBoundary(f, combined=False, oriented=False)
            use |= set(f) | set(e) | set(gmsh.model.getBoundary(e, combined=False, oriented=False))
        occ.remove([q for q in gmsh.model.getEntities(d) if q not in use], recursive=False)
    occ.synchronize()


def wing(gmsh, rs=3.05, rn=10.0, rc=10.0, rl=10.45192, drop=0.0, corner=None, cham=0.5, blend=0.0, relief=0.0, relief_y=18.5, top_r=0.0, plain=False, rtop=0.0, chamb=0.0, topc=True, mid_r=0.0, nohole=False, rise=0.0, bevel=1.0):
    """dimtags of the half part. relief: pocket this deep in the underside over the SafetyBolt's end, up to y relief_y. top_r: see root_round.
    rtop: round on the slot's top edge, in place of the cham x 45 deg one. plain: his CAD's shape untouched. chamb: 45 deg edge at the slot's lower end.
    topc: False leaves out the 1 x 45 deg edge round the wing's top, whose end at the root is a notch.
    mid_r: round in the floor corner of the 1 mm deep pocket under the plate's middle (sharp in his CAD).
    nohole: the 1.6 mm hole through the plate's middle, empty in the CAD, left out.
    rise: the wing's top face this much higher than today's z 18. bevel: 45 deg edge round the wing's underside."""
    occ = gmsh.model.occ
    w = occ.importShapes(str(STEP))
    occ.affineTransform(w, AFFINE)
    w, _ = occ.intersect(w, [(3, occ.addBox(-260, Y_SYM, 0, 90, 60, 40))])
    if nohole:
        plug, _ = occ.intersect([(3, occ.addCylinder(-205.4868, Y_SYM, 18.9, 0, 0, 4.1, 0.9))], [(3, occ.addBox(-210, Y_SYM, 18, 10, 5, 6))])
        w, _ = occ.fuse(w, plug)
        occ.synchronize()
    if mid_r:
        w = pocket_round(gmsh, w, mid_r)
    if not plain:
        w, _ = occ.cut(w, [(3, occ.addBox(-225, SEAM, 0, 60, 40, 40))])                       # today's wing off, the new one on
        zb, zt = Z_BOT - drop, Z_TOP + rise
        if drop:                                                 # the root's underside, with its R3, goes down as a whole
            zc = 13.45
            low, _ = occ.intersect(w, [(3, occ.addBox(-225, 12.0, 0, 60, 20, zc))], removeObject=False)
            w, _ = occ.cut(w, [(3, occ.addBox(-225, 12.0, 0, 60, 20, zc))])
            occ.synchronize()
            face = [q for q in gmsh.model.getBoundary(low, oriented=False) if abs(gmsh.model.getBoundingBox(*q)[2] - zc) < 1e-4]
            if len(low) != 1 or len(face) != 1:
                raise RuntimeError(f"root slab {low} {face}")
            mid = [q for q in occ.extrude(occ.copy(face), 0, 0, -drop) if q[0] == 3]
            occ.translate(low, 0, 0, -drop)
            w, _ = occ.fuse(w, low + mid)
        body = [e for e in occ.extrude([(2, wire_face(occ, outline(rn, rc, rl, blend), zb))], 0, 0, zt - zb) if e[0] == 3]
        occ.synchronize()
        ed = edges_at(gmsh, zt, body[0]) + edges_at(gmsh, zb, body[0])
        inner = []
        for t in ed:                                             # no chamfer on the closing lines inside the wing's root
            b = gmsh.model.getBoundingBox(1, t)
            if b[4] < 18.01 and not (drop and abs(b[2] - zb) < 1e-4):
                inner.append(t)
        ed = [t for t in ed if t not in inner and (topc or gmsh.model.getBoundingBox(1, t)[2] < 17.0)]
        fc = [t for _, t in gmsh.model.getBoundary(body, oriented=False)]
        flat = {round(gmsh.model.getBoundingBox(2, t)[2], 3): t for t in fc if abs(gmsh.model.getBoundingBox(2, t)[2] - gmsh.model.getBoundingBox(2, t)[5]) < 1e-4}
        surf = [flat[min(flat, key=lambda z: abs(z - gmsh.model.getBoundingBox(1, t)[2]))] for t in ed]
        body = occ.chamfer([body[0][1]], ed, surf, [bevel], removeVolume=True)
        body, _ = occ.cut(body, [(3, occ.addBox(-225, 0, 0, 60, SEAM, 40))])                   # they meet on one plane
        if rtop:
            body = slot_round(gmsh, body, rs, rtop)
        w, _ = occ.fuse(w, body)
        if top_r:
            w, _ = occ.fuse(w, root_round(occ, top_r, None if topc else outline(rn, rc, rl, blend), zt))
        if not rtop:
            w, _ = occ.cut(w, slot_tools(occ, rs, cham, chamb, zb, zt))
        if relief:                                               # SafetyBolt: x -211.5 to -207.5, y up to 17.5, top z 6.5; round-ended pocket
            t = [(3, occ.addBox(-213.0, 0, zb - 5, 7.0, relief_y - 3.5, 5.0 + relief)), (3, occ.addCylinder(-209.5, relief_y - 3.5, zb - 5, 0, 0, 5.0 + relief, 3.5))]
            w, _ = occ.cut(w, t)
        occ.synchronize()
    if corner:
        w = rear_corner(gmsh, w, **corner)
    occ.synchronize()
    tidy(gmsh, w)
    if len(w) != 1:
        raise RuntimeError(f"the part came out in {len(w)} pieces")
    return w


if __name__ == "__main__":
    import json
    import sys

    import gmsh
    for a in sys.argv[2:]:
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        p = json.loads(a)
        v = wing(gmsh, **p)
        print(a, "volume of the half", round(gmsh.model.occ.getMass(3, v[0][1]), 1), len(gmsh.model.getEntities(2)), "faces", flush=True)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.8)
        gmsh.model.mesh.generate(2)
        gmsh.write(sys.argv[1])
        gmsh.finalize()
