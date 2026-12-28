"""Lever pivot: left cocking arm, half the pin and the body plates round it, for the contact solves (BODY-PINS).
Hinge hole at the origin, z = 6.5 - |y|, turned so that the hand bar lies on +x. Arm: the export's solid (solids/PlateArm.step, as LEVER-RING's)."""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
BAR = [(214.938, 13.545), (221.088, 14.345)]                    # hand bar's screws from the hinge, arm frame; the crank is at (86.4, 0)
TURN = -math.atan2((BAR[0][1] + BAR[1][1]) / 2, (BAR[0][0] + BAR[1][0]) / 2)
R_ARM, R_PIN, R_PLATE = 1.525, 1.5, 1.503


def rot(p):
    c, s = math.cos(TURN), math.sin(TURN)
    return p[0] * c - p[1] * s, p[0] * s + p[1] * c


def build(gmsh, floor=0., pin_end=16.5, q=0., push=0.):
    """floor: metal left outside the hole (0 = today's through hole). pin_end: |y| of the pin's end. q: round of the hole's inner mouth.
    push: direction in which the arm is pushed, rad; every play is closed that way, so the solve starts in contact."""
    o = gmsh.model.occ
    v = [d for d in o.importShapes(str(HERE / "solids/PlateArm.step")) if d[0] == 3]
    o.translate(v, 111.5, 0, 0)
    if floor:
        v, _ = o.fuse(v, [(3, o.addCylinder(0, 0, -10.4, 0, 0, floor, 2.0))])
    if q:                                                       # round the mouth at z -6.1
        p = [o.addPoint(*a) for a in ((0, 0, -6.1 - q), (R_ARM, 0, -6.1 - q), (R_ARM + q, 0, -6.1), (R_ARM + q, 0, -5.8), (0, 0, -5.8))]
        c = o.addPoint(R_ARM + q, 0, -6.1 - q)
        ln = [o.addLine(p[0], p[1]), o.addCircleArc(p[1], c, p[2]), o.addLine(p[2], p[3]), o.addLine(p[3], p[4]), o.addLine(p[4], p[0])]
        s = o.addPlaneSurface([o.addCurveLoop(ln)])
        v, _ = o.cut(v, [x for x in o.revolve([(2, s)], 0, 0, 0, 0, 0, 1, 2 * math.pi) if x[0] == 3])
    o.rotate(v, 0, 0, 0, 0, 0, 1, TURN)
    g1, g2, over = R_ARM - R_PIN, R_PLATE - R_PIN, .0005
    ux, uy = math.cos(push), math.sin(push)
    o.translate(v, (g1 + g2 + 2 * over) * ux, (g1 + g2 + 2 * over) * uy, 0)
    pin = o.addCylinder(0, 0, 6.5 - pin_end, 0, 0, pin_end, R_PIN)
    o.translate([(3, pin)], (g2 + over) * ux, (g2 + over) * uy, 0)
    a, b = o.addCylinder(0, 0, -6.0, 0, 0, 9.0, 9.0), o.addCylinder(0, 0, -7, 0, 0, 11, R_PLATE)
    o.cut([(3, a)], [(3, b)])
    o.synchronize()
    keep = o.getEntities(3)
    used = {abs(t) for d in keep for _, t in gmsh.model.getBoundary([d], oriented=False)}
    o.remove([d for d in o.getEntities(2) if d[1] not in used], True)
    o.synchronize()
    assert len(keep) == 3, keep
