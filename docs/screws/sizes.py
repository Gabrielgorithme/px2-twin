"""SCREW-HEADS: the front holder's new volume from his STEP, the figure the CAD edit is checked against.   python -m docs.screws.sizes"""
from pathlib import Path

import gmsh

STEP = Path(__file__).resolve().parents[1] / "cad/POSTS-SCREWS-CAD/step/FrontLimbHolder.step"


def main():
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    h = o.importShapes(str(STEP))
    o.synchronize()
    v0 = o.getMass(*h[0])
    face = [f for f in gmsh.model.getBoundary(h, oriented=False) if gmsh.model.getBoundingBox(*f)[5] < 1e-3]
    h, _ = o.fuse(h, [v for v in o.extrude(face, 0, 0, -1.0) if v[0] == 3])
    h, _ = o.fuse(h, [(3, o.addCylinder(0, y, -1.0, 0, 0, 5.5, 2.05)) for y in (4, -4)])                       # the 4.1 holes closed
    h, _ = o.cut(h, [(3, o.addCylinder(0, y, -2, 0, 0, 9, 1.6)) for y in (4, -4)])
    h, _ = o.cut(h, [(3, o.addCone(x, y, -1.0, 0, 0, 3.2 - r, 3.2, r)) for x, y, r in ((0, 4, 1.6), (0, -4, 1.6), (18, 0, 1.55), (-18, 0, 1.55))])
    assert len(h) == 1, h
    print("front holder mm3, now / new", round(v0, 1), round(o.getMass(*h[0]), 1))
    gmsh.finalize()


if __name__ == "__main__":
    main()
