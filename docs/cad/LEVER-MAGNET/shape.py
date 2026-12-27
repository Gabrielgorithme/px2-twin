"""LEVER-MAGNET: the final shape, one place for its numbers, and the solids for the solves. Frame B, mm.

    python docs/cad/LEVER-MAGNET/shape.py  -> shape.json      (walls left, volumes for the edit scripts; computed on the CAD's own solids)

Plates: solids/MidPlateV2_2026-12-26.brep is the saved CAD (SHA-256 3ff41b6cce14..., volume 12641.65). Hand bar: ArmSpacer.step of the magnet proposal
(his file 603f79a9a2ad..., volume 1096.793). The plate's own frame: part x = -z, part y = x + 235.88673, inner face at part z 4."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLATE = str(HERE / "solids" / "MidPlateV2_2026-12-26.brep")
BAR = "C:/PX2work/scratch/mill_all/magnet/solids/ArmSpacer.step"
POCKET = dict(x=(-13.087, -8.087), z=(2.4, 4.5), depth=1.1)       # a slot with round ends, R = half its height; part y 222.8 to 227.8, part x -4.5 to -2.4
INNER_Y = 3.5
MAGNET = dict(x=-9.906, r=3.0, t=2.0)
BAR_POCKET_R, BAR_DEPTH_WAS, BAR_DEPTH = 3.1, 2.8, 2.2


def pocket(gmsh, floor_round=0.0):
    """the pocket as a volume, open towards the bow's middle"""
    occ = gmsh.model.occ
    (x0, x1), (z0, z1), d = POCKET["x"], POCKET["z"], POCKET["depth"]
    r = (z1 - z0) / 2
    zc, y0 = z0 + r, INNER_Y - 1.0
    t = [occ.addCylinder(x, y0, zc, 0, 1.0 + d, 0, r) for x in (x0 + r, x1 - r)]
    b = occ.addBox(x0 + r, y0, z0, x1 - x0 - 2 * r, 1.0 + d, z1 - z0)
    o, _ = occ.fuse([(3, b)], [(3, q) for q in t])
    occ.synchronize()
    assert len(o) == 1
    v = o[0][1]
    if floor_round:
        E = set()
        for _, s in gmsh.model.getBoundary([(3, v)], combined=False, oriented=False):
            if gmsh.model.getBoundingBox(2, s)[1] > INNER_Y + d - 1e-3:
                E |= {q for _, q in gmsh.model.getBoundary([(2, s)], oriented=False)}
        assert len(E) >= 4, E
        v = occ.fillet([v], sorted(E), [floor_round])[0][1]
        occ.synchronize()
    return (3, v)


def plate(gmsh, with_pocket=True, floor_round=0.1, patches=((-7.7, -6.3), (-13.0, -7.7)), y=(4.5, 7.5)):
    """tools/fe geometry: today's plate, with the pocket, the lever's landing patches imprinted on its lower edge (z 0)"""
    occ = gmsh.model.occ
    gmsh.option.setNumber("Geometry.ToleranceBoolean", 1e-4)
    v = [q for q in occ.importShapes(PLATE) if q[0] == 3]
    occ.synchronize()
    v0 = occ.getMass(*v[0])
    if with_pocket:
        v, _ = occ.cut(v, [pocket(gmsh, floor_round)])
        assert len(v) == 1
    if patches:
        occ.fragment(v, [(2, occ.addRectangle(a, y[0], 0, b - a, y[1] - y[0])) for a, b in patches])
    occ.synchronize()
    vol = gmsh.model.getEntities(3)
    assert len(vol) == 1, vol
    occ.remove([q for q in gmsh.model.getEntities(2) if not gmsh.model.getAdjacencies(*q)[0].size])
    occ.synchronize()
    print("volume mm3", round(v0, 2), "->", round(occ.getMass(*vol[0]), 2), flush=True)


def main():
    import gmsh
    import numpy as np
    out = dict(label="computed on the CAD's solids", pocket=POCKET)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    v = [q for q in occ.importShapes(PLATE) if q[0] == 3]
    occ.synchronize()
    was = occ.getMass(*v[0])
    p = pocket(gmsh)
    walls = []
    for d, t in gmsh.model.getBoundary(v, oriented=False):
        b = gmsh.model.getBoundingBox(d, t)
        if b[4] - b[1] > 1e-3:              # not the inner face the pocket is cut in
            q = occ.getDistance(3, p[1], 2, t)
            walls.append((round(q[0], 2), [round(c, 2) for c in q[4:7]]))
    c, _ = occ.cut(v, [p])
    occ.synchronize()
    assert len(c) == 1
    out["plate"] = dict(volume_mm3=[round(was, 3), round(occ.getMass(*c[0]), 3)], nearest_walls_mm=sorted(walls)[:5])
    gmsh.clear()
    v = occ.importShapes(BAR)
    occ.synchronize()
    was = occ.getMass(*v[0])
    S = {t: (gmsh.model.getType(2, t), gmsh.model.getBoundingBox(2, t)) for _, t in gmsh.model.getEntities(2)}
    floor = [t for t, (k, b) in S.items() if k == "Plane" and b[5] < 19.3 and b[2] > 10.5]
    holes = [t for t, (k, b) in S.items() if k == "Cylinder" and abs(b[5] - b[2] - 9) < 1e-3 and abs(gmsh.model.getCurvature(2, t, [sum(q) / 2 for q in zip(*gmsh.model.getParametrizationBounds(2, t))])[0] - 1 / 1.55) < 1e-3]
    assert len(floor) == 1 and len(holes) == 4, (floor, holes)
    n = np.array(gmsh.model.getNormal(floor[0], [0.5, 0.5]))
    c = np.array(occ.getCenterOfMass(2, floor[0]))
    n = n if n[1] > 0 else -n               # up, out of the pocket
    over = {}
    for depth in (BAR_DEPTH_WAS, BAR_DEPTH, 3.1):
        f = occ.addDisk(*(c + n * (BAR_DEPTH_WAS - depth)), BAR_POCKET_R, BAR_POCKET_R, zAxis=n.tolist())
        occ.synchronize()
        over[str(depth)] = round(min(occ.getDistance(2, f, 2, t)[0] for t in holes), 2)
    out["hand_bar"] = dict(volume_mm3=[round(was, 3), round(was + math.pi * BAR_POCKET_R**2 * (BAR_DEPTH_WAS - BAR_DEPTH), 3)], metal_over_screw_hole_by_depth_mm=over)
    gmsh.finalize()
    (HERE / "shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
