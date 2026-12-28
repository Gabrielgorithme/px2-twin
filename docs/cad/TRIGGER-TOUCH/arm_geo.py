"""TRIGGER-TOUCH: one cocking mid arm (left half) for the solves, from the CAD's own STEP, with or without the wider trigger pocket.
Solve frame: eye (rear carriage pin) at the origin, crank pin at (125.4, 0), z as in the part (inner face 5.5, pocket floor 0, outer face -0.95)."""
import math
from pathlib import Path

STEP = str(Path(__file__).resolve().parents[1] / "LEVER-RING" / "solids" / "PlateMidarmV2.step")
EYE, CRANK, OLD_SCREW, SCREW = (-54.916, 3.456), (70.4313, -0.1777), (-12.95, 22.0), (-16.5, 17.5)     # part mm; the screw as moved by LEVER-RING
ANG = math.atan2(CRANK[1] - EYE[1], CRANK[0] - EYE[0])


def to_solve(p):
    x, y, c, s = p[0] - EYE[0], p[1] - EYE[1], math.cos(ANG), math.sin(ANG)
    return x * c + y * s, -x * s + y * c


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


def build(gmsh, cuts=None, screw=SCREW):
    o = gmsh.model.occ
    v = [d for d in o.importShapes(STEP) if d[0] == 3]
    v, _ = o.fuse(v, [(3, o.addCylinder(*OLD_SCREW, -0.95, 0, 0, 6.45, 1.3))])
    tool = [(3, o.addCylinder(*screw, -2, 0, 0, 9, 1.25))]
    for c in pocket(**cuts) if cuts else []:
        tool += prism(o, c)
    v, _ = o.cut(v, tool)
    o.translate(v, -EYE[0], -EYE[1], 0)
    o.rotate(v, 0, 0, 0, 0, 0, 1, -ANG)
    o.synchronize()
    v = o.getEntities(3)
    assert len(v) == 1, v
