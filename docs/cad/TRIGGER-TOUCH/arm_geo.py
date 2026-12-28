"""TRIGGER-TOUCH: one cocking mid arm (left half) for the solves, from the CAD's own STEP, with or without the wider trigger pocket.
Solve frame: eye (rear carriage pin) at the origin, crank pin at (125.4, 0), z as in the part (inner face 5.5, pocket floor 0, outer face -0.95)."""
import math
from pathlib import Path

import numpy as np

STEP = str(Path(__file__).resolve().parents[1] / "LEVER-RING" / "solids" / "PlateMidarmV2.step")
EYE, CRANK, OLD_SCREW, SCREW = (-54.916, 3.456), (70.4313, -0.1777), (-12.95, 22.0), (-16.5, 17.5)     # part mm; the screw as moved by LEVER-RING
ANG = math.atan2(CRANK[1] - EYE[1], CRANK[0] - EYE[0])


def to_solve(p):
    x, y, c, s = p[0] - EYE[0], p[1] - EYE[1], math.cos(ANG), math.sin(ANG)
    return x * c + y * s, -x * s + y * c


WEB = [(9.704347, 5.468759), (14.465144, 5.074443), (16.087233, 4.940093), (18.887748, 5.310194), (33.66647, 4.086141)]        # the outer web's edge under the scallop, solve frame (read from the STEP)


def from_solve(q):
    c, s = math.cos(ANG), math.sin(ANG)
    return EYE[0] + q[0] * c - q[1] * s, EYE[1] + q[0] * s + q[1] * c


def prism(o, path):
    """Pocket-deep prism (z 0 to 5.6, the pocket's floor is z 0) from a closed path of lines and arcs: [(x, y) | (x, y, cx, cy)], the 4-tuple an arc from the point before."""
    p = [o.addPoint(q[0], q[1], 0) for q in path]
    e = []
    for i, q in enumerate(path):
        a, b = p[i - 1], p[i]
        e.append(o.addCircleArc(a, o.addPoint(q[2], q[3], 0), b) if len(q) == 4 else o.addLine(a, b))
    f = o.addPlaneSurface([o.addCurveLoop(e)])
    return [x for x in o.extrude([(2, f)], 0, 0, 5.6) if x[0] == 3]


def pocket(Rb=21.5, phi=130., D9=12.1, r5=5.5, Rs=14.12, c21=(-31.864, 23.061), c5=(-5.419, 28.503), c14=(-31.556, -2.944)):
    """What the wider TriggerPocket takes off, as closed paths for prism(). The bulge by the trigger's front edge (Rb, 21.5 today) gets a tangent line to
    the R5.5 arc. The scallop under the eye keeps its R14.1 (cut here at 14.12, so that
    no sliver is left between the old wall and the new one); from phi (deg round its centre) on a tangent line runs to the R1.5 corner, which moves
    toward the eye with D9 (12.1 today)."""
    a = math.atan2(c5[1] - c21[1], c5[0] - c21[0]) - math.acos(min(1., (Rb + r5) / math.dist(c5, c21)))
    d = (math.cos(a), math.sin(a))
    A, B = (c21[0] + Rb * d[0], c21[1] + Rb * d[1]), (c5[0] - r5 * d[0], c5[1] - r5 * d[1])
    S = (c21[0] + Rb * 0.5, c21[1] - Rb * math.sqrt(0.75))
    x9, f = EYE[0] + D9, math.radians(phi)
    n = (math.cos(f), math.sin(f))
    P = (c14[0] + Rs * n[0], c14[1] + Rs * n[1])
    cx = x9 + 1.5                                                     # corner's centre: 1.5 inside the line x9 and inside the tangent line
    cy = c14[1] + (Rs - 1.5 - (cx - c14[0]) * n[0]) / n[1]
    T, E = (c14[0], c14[1] + Rs), (c14[0] + math.sqrt(Rs ** 2 - (5 - c14[1]) ** 2), 5.)
    Q = (cx + 1.5 * n[0], cy + 1.5 * n[1])
    return [[S, (*A, *c21), B, (-6., 27.), (-6., 3.), (S[0], 3.)], [(x9, 1.), (x9, cy), (*Q, cx, cy), P, (*T, *c14), (*E, *c14), (E[0], 1.)]]


def rounded(o, path, r, upto=60.):
    """The scallop's prism with its bottom edge rounded along the wall (every edge of the path but the three open ones), and a filler 0 to r high: filler
    fused to the arm, then this cut, leaves a round of radius r between the wall and the pocket's floor."""
    from itertools import pairwise
    tool = prism(o, path)
    o.synchronize()
    import gmsh
    pts = [np.array(q[:2]) for q in path]
    walls = [(a, b) for a, b in pairwise(pts)][:5]                     # x9 line, corner, tangent line, two arcs
    ids = []
    for _, t in gmsh.model.getBoundary(tool, combined=False, oriented=False, recursive=False):
        for _, c in gmsh.model.getBoundary([(2, t)], oriented=False):
            e = [gmsh.model.getValue(0, q[1], []) for q in gmsh.model.getBoundary([(1, c)], oriented=False)]
            if len(e) == 2 and max(abs(e[0][2]), abs(e[1][2])) < 1e-6 and any(min(max(np.hypot(*(e[0][:2] - a)), np.hypot(*(e[1][:2] - b))), max(np.hypot(*(e[1][:2] - a)), np.hypot(*(e[0][:2] - b)))) < 1e-5 for a, b in walls):
                ids.append(c)
    ids = sorted(set(ids))
    assert len(ids) == 5, ids
    fill = o.copy(tool)
    off = np.subtract(path[4][2:], (-31.556, -2.944))                  # the _M half is drawn beside it
    own = [np.array(gmsh.model.getValue(0, t, [])[:2]) for _, t in gmsh.model.getEntities(0)]     # the web's corners themselves: a rounded copy leaves slivers
    at = lambda q: np.add(from_solve(q), off)                          # noqa: E731
    edge = [min(own, key=lambda p, q=at(w): np.hypot(*(p - q))) for w in WEB]
    assert max(np.hypot(*(p - at(w))) for p, w in zip(edge, WEB)) < 1e-4, edge
    d = edge[0] - edge[1]
    # the round ends at solve x = upto
    end = [edge[-1], at((60., 1.92))] if upto == 60. else [at((upto, 4.))]
    out = [tuple(q) for q in (edge[0] + 4 * d, *edge[:-1], *end, at((upto, 40.)), at((-20., 40.)))]
    web = prism(o, out)
    box = (3, o.addBox(-200, -200, r, 500, 500, 20))
    fill, _ = o.cut(fill, [box])
    fill, _ = o.intersect(fill, web)                                   # only where the outer web lies under it
    return o.fillet([tool[0][1]], ids, [r]), fill


def build(gmsh, cuts=None, screw=SCREW, floor=0.):
    o = gmsh.model.occ
    v = [d for d in o.importShapes(STEP) if d[0] == 3]
    v, _ = o.fuse(v, [(3, o.addCylinder(*OLD_SCREW, -0.95, 0, 0, 6.45, 1.3))])
    tool = [(3, o.addCylinder(*screw, -2, 0, 0, 9, 1.25))]
    paths = pocket(**cuts) if cuts else []
    for i, c in enumerate(paths):
        if floor and i == 1:
            t, fill = rounded(o, c, floor)
            v, _ = o.fuse(v, fill)
            tool += t
        else:
            tool += prism(o, c)
    v, _ = o.cut(v, tool)
    if floor:                                                         # a box inside the arm: this fuse only merges faces the cut left split
        v, _ = o.fuse(v, [(3, o.addBox(-20., 9., 1., 1., 1., 1.))])
    o.translate(v, -EYE[0], -EYE[1], 0)
    o.rotate(v, 0, 0, 0, 0, 0, 1, -ANG)
    o.synchronize()
    v = o.getEntities(3)
    assert len(v) == 1, v
