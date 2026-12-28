"""Left cocking arm, half the crank pin and the mid arm's eye, for the contact solves (from the work ahead of 12-27, with the holes' mouths rounded).
Pin axis z (y_B = 6.5 - z), crank hole at the origin, mid arm along +x. The arm is the export's own (solids/PlateArm.step), the ring is added to it."""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RING_R, RING_TOP, ROOT, HOLE_END, PIN_END = 3.5, 6.55, 0.5, 12.4, 12.0


def Y(y_b):
    return 6.5 - y_b


def mouth(o, r, z, q, down):
    """Cutter that rounds a hole's mouth: hole r, face at z, round q; down=True when the metal lies below z."""
    s = -1 if down else 1
    p = [o.addPoint(*a) for a in ((0, 0, z + s * q), (r, 0, z + s * q), (r + q, 0, z), (r + q, 0, z - s * 0.3), (0, 0, z - s * 0.3))]
    c = o.addPoint(r + q, 0, z + s * q)
    lines = [o.addLine(p[0], p[1]), o.addCircleArc(p[1], c, p[2]), o.addLine(p[2], p[3]), o.addLine(p[3], p[4]), o.addLine(p[4], p[0])]
    f = o.addPlaneSurface([o.addCurveLoop(lines)])
    return [x for x in o.revolve([(2, f)], 0, 0, 0, 0, 0, 1, 2 * math.pi) if x[0] == 3]


def arm(o, gmsh, kind, qa=0.0, punch=False):
    v = [d for d in o.importShapes(str(HERE / "solids/PlateArm.step")) if d[0] == 3]
    o.translate(v, 25.1, 0, 0)
    if kind == "old":
        return v
    o.synchronize()
    gb = gmsh.model.getBoundingBox
    f = [t for t in o.getEntities(2) if abs(gb(*t)[2] + 1) < .01 and abs(gb(*t)[5] + 1) < .01 and o.getMass(*t) > 800][0]
    prism = [x for x in o.extrude([f], 0, 0, 1.2) if x[0] == 3]           # room over the 7.5 level: ends at the stow step's wall
    prism, _ = o.fuse(prism, [(3, o.addCylinder(0, 0, -1.4, 0, 0, 1.8, 1.8))])
    zt, R, q = Y(RING_TOP), RING_R, ROOT
    p = [o.addPoint(*a) for a in ((0, 0, -1.3), (R + q, 0, -1.3), (R + q, 0, -1.0), (R, 0, -1.0 + q), (R, 0, zt), (0, 0, zt))]
    c = o.addPoint(R + q, 0, -1.0 + q)
    lines = [o.addLine(p[0], p[1]), o.addLine(p[1], p[2]), o.addCircleArc(p[2], c, p[3]), o.addLine(p[3], p[4]), o.addLine(p[4], p[5]), o.addLine(p[5], p[0])]
    s = o.addPlaneSurface([o.addCurveLoop(lines)])
    ring = [x for x in o.revolve([(2, s)], 0, 0, 0, 0, 0, 1, 2 * math.pi) if x[0] == 3]
    ring, _ = o.intersect(ring, prism)
    v, _ = o.fuse(v, ring + [(3, o.addCylinder(0, 0, Y(14.5), 0, 0, 7.2, 1.8))])
    e = Y(HOLE_END)
    hole = [(3, o.addCylinder(0, 0, e, 0, 0, 7, 1.5)), (3, o.addCone(0, 0, e, 0, 0, -1.5 / math.tan(math.radians(59)), 1.5, 0))]
    if qa:
        hole += mouth(o, 1.5, zt, qa, True)
    if punch:
        hole.append((3, o.addCylinder(0, 0, -9, 0, 0, 4, 0.75)))
    v, _ = o.cut(v, hole)
    o.synchronize()
    keep = {abs(t) for d in v for _, t in gmsh.model.getBoundary([d], oriented=False)}
    o.remove([d for d in o.getEntities(3) if d not in v], True)
    o.remove([d for d in o.getEntities(2) if d[1] not in keep], True)
    return v


def build(gmsh, kind="old", angle=0., sign=1, parts="all", gap=0.05, over=0.0005, qa=0., qm=0., punch=False):
    """qa, qm: round of the mouth of the arm's and of the mid arm's hole. sign 1: the eye pulls, its far side touches the pin."""
    o = gmsh.model.occ
    v = arm(o, gmsh, kind, qa, punch)
    assert len(v) == 1, v
    if parts == "arm":
        o.synchronize()
        return
    end = 13.5 if kind == "old" else PIN_END
    o.addCylinder(0, 0, Y(end), 0, 0, end, 1.5)
    o.rotate(v, 0, 0, 0, 0, 0, 1, -math.radians(angle))
    a, b = o.addCylinder(0, 0, Y(6.45), 0, 0, 6.45, 3.5), o.addBox(0, -3.5, Y(6.45), 16, 7, 6.45)
    m, _ = o.fuse([(3, a)], [(3, b)])
    o.synchronize()                                                       # the CAD's R1 round along the eye's outer edge leaves only 0.95 of flat face
    gb = gmsh.model.getBoundingBox
    edge = [t for d, t in gmsh.model.getBoundary(gmsh.model.getBoundary(m, oriented=False), combined=False, oriented=False)
            if abs(gb(d, t)[2] - .05) < .01 and abs(gb(d, t)[5] - .05) < .01 and gb(d, t)[0] < 15]
    m = o.fillet([m[0][1]], sorted(set(edge)), [0.95])
    cut = [(3, o.addCylinder(0, 0, -3, 0, 0, 12, 1.5 + gap))] + (mouth(o, 1.5 + gap, Y(6.45), qm, False) if qm else [])
    m, _ = o.cut(m, cut)
    o.translate(m, sign * (gap + over), 0, 0)
    o.synchronize()
