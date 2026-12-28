"""TENSIONER-CHAMFER: Gabriel's edges back on the +y half of his Tensioner (docs/cad/MOUNT-TAKEUP/Tensioner_hole.step). Frame B, mm.

1. `chain`: his 1.0 x 45 deg edge, one unbroken run on top: the middle's front edge, up the root, round the arm, the rear corner, the block's side.
2. `wide_t`, `wide_b`: out on the arm the edge widens (top, underside). Its inner line is lines and tangent arcs, the cut's wall leans 45 deg:
   nose round (14 - wide), one straight line to the front blend (8 + chain), the top line, the rear round, and a slow S of two `S_R` rounds
   along the rear edge back to the chain's 1.0. Where the cut is as wide as the chain it lies in the same plane, so nothing ends.
3. `filled`: without the 1 mm deep pocket under the plate's middle (his Cut-Extrude7); `pocket_r`: or its floor corner's round (0.75 today)."""
from __future__ import annotations

import math

import numpy as np

from docs.dryfire.parts import geom as G

REPO = G.REPO
HOLE = REPO / "docs/cad/MOUNT-TAKEUP/Tensioner_hole.step"
OFF = np.array([-247.4868, 0.0])
F, C, L, Q = (np.array(p) for p in ((-189.9868, 38.40), (-196.9368, 40.0), (-201.376395, 37.70), (-185.46496, 16.29904)))      # nose, bend, rear end, front blend: his Sketch_Arm's centres
RN, RC, RL, RQ = 14.0, 11.0, 10.45, 8.0
REAR_A = math.radians(75.4)                                      # the rear edge's angle, tangent to the rear round
Z_T, Z_B = 19.0, 9.0
R3_Y = 16.50714691                                                # the root's upper round, R3 about this y and z 20 (Fillet23), read off the STEP
SPLIT = -204.0                                                   # the part is cut here while its edge is made: OpenCASCADE refuses the whole run at once
CHAIN, S_R, S_Y = 1.0, 40.0, 24.3                                # S_Y: where the S meets the chain's 1.0 line on the rear edge


def to_b(occ, w, back=False):
    """His part's frame to frame B, G.AFFINE's move, but as a turn and a shift: planes and cylinders stay what they are and join up."""
    if back:
        occ.translate(w, -G.AFFINE[3], -G.AFFINE[7], -G.AFFINE[11])
        occ.rotate(w, 0, 0, 0, 1, 0, 0, -math.pi / 2)
    else:
        occ.rotate(w, 0, 0, 0, 1, 0, 0, math.pi / 2)
        occ.translate(w, G.AFFINE[3], G.AFFINE[7], G.AFFINE[11])


def _tan(a, ra, b, rb):
    return G.tangent(a, ra, b, rb)


def path(w, w0=CHAIN, s_r=S_R, s_y=S_Y):
    """The chamfer's inner line on the arm's face, from the front blend round the nose to the rear edge: [(kind, points)], and its end points."""
    # front: the line that touches the nose's inner round on one side and the blend's on the other
    r1, r2 = RN - w, RQ + w0
    d = Q - F                                                    # -> the blend's centre
    D = np.hypot(*d)
    u, n = d / D, np.array([-d[1], d[0]]) / D
    s = (r1 + r2) / D
    k = math.sqrt(1 - s * s)
    m = min((s * u + k * n, s * u - k * n), key=lambda v: np.hypot(*(F + RN * v - np.array([-184.2161, 25.6446]))))
    pf, pq = F + r1 * m, Q - r2 * m                              # touching points on nose and blend
    seg = [("line", pq, pf)]
    a1, a2 = _tan(F, RN - w, C, RC - w)
    b1, b2 = _tan(C, RC - w, L, RL - w)
    e = np.array([math.cos(REAR_A), math.sin(REAR_A)])          # up the rear edge
    i = np.array([e[1], -e[0]])                                  # into the arm
    r_top = L - (RL - w) * i
    base = L - RL * i                                            # the rear edge, exactly tangent to its round
    seg += [("arc", pf, F, a1), ("line", a1, a2), ("arc", a2, C, b1), ("line", b1, b2), ("arc", b2, L, r_top)]
    dw = w - w0
    if dw > 1e-9:
        th = math.acos(1 - dw / (2 * s_r))
        ln = 2 * s_r * math.sin(th)
        p0 = base + e * (s_y - base[1]) / e[1] + w0 * i    # on the chain's inner line
        p1 = p0 + e * ln + dw * i
        mid = 0.5 * (p0 + p1)
        seg += [("line", r_top, p1), ("arc", p1, p1 - s_r * i, mid), ("arc", mid, p0 + s_r * i, p0)]
    else:
        p0 = base + e * (s_y - base[1]) / e[1] + w0 * i
        seg += [("line", r_top, p0)]
    return seg, dict(pf=pf, pq=pq, p0=p0, line_deg=math.degrees(math.atan2(*(pf - pq)[::-1])))


def grow(seg, h):
    """The same line h further out (h deeper at 45 deg)."""
    out = []

    def off(p, c, sign):
        v = (p - c) / np.hypot(*(p - c))
        return p + sign * h * v
    n = None
    pts = {}
    # outward direction at every joint, from the arcs next to it
    for s in seg:
        if s[0] == "line":
            continue
        _, p, c, q = s
        sg = side(p, c)
        for z in (p, q):
            pts[tuple(np.round(z, 9))] = off(z, c, sg)
    for s in seg:
        for z in ((s[1], s[2]) if s[0] == "line" else (s[1], s[3])):
            k = tuple(np.round(z, 9))
            if k not in pts:                                     # end of a line: the line's own normal, away from the arm's middle
                o = s[2] if z is s[1] else s[1]
                t = (z - o) / np.hypot(*(z - o))
                v = np.array([-t[1], t[0]])
                if v @ (z - np.array([-197.0, 35.0])) < 0:
                    v = -v
                pts[k] = z + h * v
    f = lambda z: pts[tuple(np.round(z, 9))]  # noqa: E731
    for s in seg:
        out.append(("line", f(s[1]), f(s[2])) if s[0] == "line" else ("arc", f(s[1]), s[2], f(s[3])))
    return out


def side(p, c):
    """+1: the arc is convex (its centre is on the arm's side)."""
    t = np.array([-197.0, 35.0])
    return 1.0 if (p - c) @ (p - t) > 0 else -1.0


def cutter(gmsh, w, z, up, depth, **k):
    """Solid outside `path` at the face z, its wall leaning 45 deg outwards into the metal; up = +1 for a top face, -1 for the underside."""
    occ = gmsh.model.occ
    seg, info = path(w, **k)
    wires = []
    over = 0.4                                                   # starts this far off the face
    for h in (-over, depth):
        q = grow(seg, h)
        zz = z - up * h
        ids, cs = {}, []

        def pt(p, zz=zz, ids=ids):
            key = (round(float(p[0]), 7), round(float(p[1]), 7))
            if key not in ids:
                ids[key] = occ.addPoint(p[0], p[1], zz)
            return ids[key]
        for s in q:
            cs.append(occ.addLine(pt(s[1]), pt(s[2])) if s[0] == "line" else occ.addCircleArc(pt(s[1]), occ.addPoint(s[2][0], s[2][1], zz), pt(s[3])))
        a, b = q[0][1], (q[-1][2] if q[-1][0] == "line" else q[-1][3])
        down = np.array([0.0, -6.0])                             # closed well inside the root, out of the cut's way
        cs += [occ.addLine(pt(b), pt(b + down)), occ.addLine(pt(b + down), pt(a + down)), occ.addLine(pt(a + down), pt(a))]
        wires.append(occ.addWire(cs))
    keep = [e for e in occ.addThruSections(wires, makeSolid=True, makeRuled=True) if e[0] == 3]
    z0, z1 = sorted((z + up * over, z - up * depth))
    # everything outside, up to the two ends' own normals: the cut stops square to the edge, in the plane of the chain's
    a, b = info["pq"], info["p0"]
    na, nb = (Q - a) / np.hypot(*(Q - a)), np.array([-math.sin(REAR_A), math.cos(REAR_A)])
    ring = [a + 9 * na, a, b, b + 30 * nb, np.array([-245.0, 75.0]), np.array([-150.0, 75.0]), np.array([-150.0, (a + 9 * na)[1]])]
    pl = [occ.addPoint(*p, z0) for p in ring]
    face = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(pl[i], pl[(i + 1) % len(pl)]) for i in range(len(pl))])])
    slab = [e for e in occ.extrude([(2, face)], 0, 0, z1 - z0) if e[0] == 3]
    tool, _ = occ.cut(slab, keep)
    return tool, info


def rim(gmsh, v):
    """The top edge of the outline: (edge, wall, top face), y > 0, without the block's rear end and the holes."""
    mid = lambda d, t: [(a + b) / 2 for a, b in zip(*gmsh.model.getParametrizationBounds(d, t))]  # noqa: E731
    own, out = {}, []
    for _, f in gmsh.model.getBoundary([(3, v)], oriented=False):
        for _, e in gmsh.model.getBoundary([(2, f)], oriented=False):
            own.setdefault(e, []).append(f)

    def vert(f):
        u = gmsh.model.getParametrizationBounds(2, f)
        return all(abs(gmsh.model.getNormal(f, [a, b])[2]) < 1e-5 for a in np.linspace(u[0][0], u[1][0], 3) for b in np.linspace(u[0][1], u[1][1], 3))
    for e, q in own.items():
        if len(q) != 2 or vert(q[0]) == vert(q[1]):
            continue
        w, t = q if vert(q[0]) else q[::-1]
        b = gmsh.model.getBoundingBox(2, t)
        if gmsh.model.getNormal(t, mid(2, t))[2] < 0.5 or b[2] < 18.9 or 0.4 < b[5] - b[2] < 0.6:
            continue
        g = gmsh.model.getBoundingBox(1, e)
        if (g[1] < 0 and g[4] < 0.1) or g[3] < -250.6 or gmsh.model.getCurvature(2, w, mid(2, w))[0] > 0.39:
            continue
        out.append((e, w, t))
    return out


def on_cut(gmsh, e, lo, hi):
    b = gmsh.model.getBoundingBox(1, e)
    return any(abs(b[i] - v) < 1e-3 and abs(b[i + 3] - v) < 1e-3 for i in (0, 1) for v in (lo[i], hi[i]))


def sharp_front(gmsh, w, keep=()):
    """The middle's top beside its front edge made again without the 1.0 x 45 deg edge, from the wall just below it: a flat top at z 23 and
    the root's upper round (R3), so that the chain can start on it and run up the root."""
    occ = gmsh.model.occ
    occ.synchronize()
    x0, x1, y1 = SPLIT, -190.0, R3_Y + 2.71633955                # y1: where the upper round meets the lower one
    slab, _ = occ.intersect(w, [(3, occ.addBox(x0, G.Y_SYM, 20.0, x1 - x0, y1 - G.Y_SYM, 1.0))], removeObject=False)
    new = slab
    for up in (1.0, 2.0):
        c = occ.copy(slab)
        occ.translate(c, 0, 0, up)
        new, _ = occ.fuse(new, c)
    shape, _ = occ.fuse([(3, occ.addBox(x0 - 1, G.Y_SYM - 1, 19.0, x1 - x0 + 2, R3_Y - G.Y_SYM + 1, 4.0))], [(3, occ.addCylinder(x0 - 1, R3_Y, 20.0, x1 - x0 + 2, 0, 0, 3.0))])
    new, _ = occ.intersect(new, shape)
    w, _ = occ.cut(w, [(3, occ.addBox(x0, G.Y_SYM - 1, 20.0, x1 - x0, y1 - G.Y_SYM + 1, 5.0))])
    w, _ = occ.fuse(w, new)
    occ.synchronize()
    G.tidy(gmsh, w + list(keep))
    return w


def pocket(gmsh, w, r):
    """The pocket's floor corner with a round r in place of 0.75; over 1.0 (its depth) the round runs out in the underside."""
    occ = gmsh.model.occ
    cx, y0, o, z = -205.4868, G.Y_SYM, 0.2, 18.9 - r
    bar = lambda q, z0, h: [(3, occ.addCylinder(cx, y0, z0, 0, 0, h, q)), (3, occ.addBox(cx, y0 - q, z0, 10.0, 2 * q, h))]  # noqa: E731
    fill, _ = occ.fuse(*[[q] for q in bar(4.0 + o, z, r + o)])
    tool = bar(4.0 - r, z - 1, 1 + r) + [(3, occ.addTorus(cx, y0, z, 4.0 - r, r)), (3, occ.addCylinder(cx, y0 + 4.0 - r, z, 10.0, 0, 0, r)), (3, occ.addCylinder(cx, y0 - 4.0 + r, z, 10.0, 0, 0, r))]
    fill, _ = occ.cut(fill, tool)
    slab, _ = occ.intersect(w, [(3, occ.addBox(-215.0, y0, 19.0, 20.0, 5.0, r + o))], removeObject=False)
    occ.translate(slab, 0, 0, z - 19.0)
    fill, _ = occ.intersect(fill, slab)
    if z < 17.9:
        fill, _ = occ.intersect(fill, [(3, occ.addBox(-220, y0, 17.9, 30, 10, 3))])
    w, _ = occ.fuse(w, fill)
    occ.synchronize()
    return w


def fill_pocket(gmsh, w):
    """No pocket: the plate under the middle flat at z 17.9 again."""
    occ = gmsh.model.occ
    occ.synchronize()
    slab, _ = occ.intersect(w, [(3, occ.addBox(-211.0, G.Y_SYM, 19.0, 12.0, 4.4, 0.6))], removeObject=False)       # the plate just above the pocket, up to its own front edge
    low = occ.copy(slab)
    occ.translate(low, 0, 0, -0.55)
    low2 = occ.copy(slab)
    occ.translate(low2, 0, 0, -1.1)                              # 17.9
    plug, _ = occ.fuse(slab, low + low2)
    w, _ = occ.fuse(w, plug)
    occ.synchronize()
    G.tidy(gmsh, w)
    return w


def wing(gmsh, wide_t=2.0, wide_b=2.0, chain=CHAIN, pocket_r=0.75, filled=False, step=None, **k):
    occ = gmsh.model.occ
    w = occ.importShapes(str(step or HOLE))
    to_b(occ, w)
    w, _ = occ.intersect(w, [(3, occ.addBox(-260, G.Y_SYM, 0, 90, 60, 40))])
    occ.synchronize()
    if filled:
        w = fill_pocket(gmsh, w)
    elif pocket_r > 0.75:
        w = pocket(gmsh, w, pocket_r)
    if chain:
        old = occ.copy(w)
        w = sharp_front(gmsh, w, old)
        done = []
        for lo, hi, edge in (((-260, -1), (SPLIT, 60), True), ((SPLIT, -1), (-170, 15.5), False), ((SPLIT, 15.5), (-170, 60), True)):
            q, _ = occ.intersect(w, [(3, occ.addBox(*lo, 0, hi[0] - lo[0], hi[1] - lo[1], 40))], removeObject=False)
            occ.synchronize()
            if edge:
                r = [e for e in rim(gmsh, q[0][1]) if not on_cut(gmsh, e[0], lo, hi)]
                q = occ.chamfer([q[0][1]], [e[0] for e in r], [e[2] for e in r], [chain], removeVolume=True)
            done += q
        occ.remove(w, recursive=True)
        w, _ = occ.fuse(done[:1], done[1:])
        w, _ = occ.intersect(w, old)                             # the middle's front edge as SolidWorks cut it, up to the corner at y 15.5
        occ.synchronize()
    for wide, z, up in ((wide_t, Z_T, 1), (wide_b, Z_B, -1)):
        if wide:
            tool, _ = cutter(gmsh, wide, z, up, wide + 0.3, w0=chain or CHAIN, **k)
            w, _ = occ.cut(w, tool)
            occ.synchronize()
    G.tidy(gmsh, w)
    if len(w) != 1:
        raise RuntimeError(f"{len(w)} pieces")
    return w


def mesh(out, size=1.0, **p):
    """STL of the whole part in frame B, for pictures and distances: the half's surface mesh and its mirror image."""
    import gmsh
    import trimesh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        w = wing(gmsh, **p)
        vol = gmsh.model.occ.getMass(3, w[0][1])
        for a, b in (("MeshSizeFromCurvature", 40), ("MeshSizeMax", size), ("Algorithm", 6)):
            gmsh.option.setNumber("Mesh." + a, b)
        gmsh.model.mesh.generate(2)
        gmsh.write(str(out))
    finally:
        gmsh.finalize()
    m = trimesh.load(out)
    info = dict(half_mm3=round(vol, 2), mesh_mm3=round(float(m.volume), 2), tight=bool(m.is_watertight))
    m.update_faces(~(np.abs(m.triangles[:, :, 1] - G.Y_SYM) < 1e-4).all(1))
    n = m.copy()
    n.vertices[:, 1] = 2 * G.Y_SYM - n.vertices[:, 1]
    n.invert()
    m = trimesh.util.concatenate([m, n])
    m.merge_vertices()
    m.export(out)
    return dict(info, whole_tight=bool(m.is_watertight))


def step(out, **p):
    """STEP of the whole part in his part's own frame."""
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        w = wing(gmsh, **p)
        half = occ.getMass(3, w[0][1])
        m = occ.copy(w)
        occ.mirror(m, 0, 1, 0, -G.Y_SYM)
        w, _ = occ.fuse(w, m)
        to_b(occ, w, back=True)
        occ.synchronize()
        G.tidy(gmsh, w)
        gmsh.write(str(out))
        return dict(half_mm3=round(half, 3), whole_mm3=round(occ.getMass(3, w[0][1]), 3), solids=len(w), faces=len(gmsh.model.getEntities(2)))
    finally:
        gmsh.finalize()
