"""TENSIONER-RESOLVE geometry: his CAD's Tensioner (docs/fe/inputs/Tensioner_2026-12-20.step, 19 772.8 mm3) placed in
frame B for tools/fe: x_B = X - 247.4868, y_B = -Z - 0.05, z_B = Y + 23.0001 (rigid; fitted to the twin's
Tensioner#1 in mesh set px2_2026-12-21: every twin vertex within 0.24 mm of the STEP's 0.4 mm surface nodes,
docs/tens_resolve/fit.json)."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STEP = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-20.step"
AFFINE = [1, 0, 0, -247.4868, 0, 0, -1, -0.05, 0, 1, 0, 23.0001]


def build(gmsh, **_):
    occ = gmsh.model.occ
    ents = occ.importShapes(str(STEP))
    occ.affineTransform(ents, AFFINE)
    occ.synchronize()


# the concave edge where the rear block's side face (y +10.5 / -10.6, below the plate) meets the plate's underside
# z 17.9, x -220.822..-215.987 (CAD: sharp; FE: singular). Machined from below, the corner-radius end mill leaves its
# corner radius there (his r 0.2 / 0.5 / 0.75 cutters). OCC cannot fillet the STEP's B-spline edges, so the round is
# added as a cove: a box in the empty corner minus a cylinder along the edge, fused to the part; the box
# meets them on coincident faces (eps 0: one clean solid, no new sliver faces; an overlap eps 0.01 left 1e-4 mm
# edges and zero-area faces that stalled gmsh).
EDGE_X = (-220.822, -215.987)
EDGE_Z = 17.9
EDGE_Y = (10.5, -10.6)  # +y side, -y side (part's mirror plane y -0.05)
EPS = 0.0


def build_cove(gmsh, r: float = 0.2, eps: float = EPS, tol: float = 0.0, **_):
    build(gmsh)
    occ = gmsh.model.occ
    vol = gmsh.model.getEntities(3)
    tools = []
    x0, x1 = EDGE_X
    for y, s in ((EDGE_Y[0], 1.0), (EDGE_Y[1], -1.0)):
        ya, yb = sorted((y - s * eps, y + s * r))
        bx = occ.addBox(x0, ya, EDGE_Z - r, x1 - x0, yb - ya, r + eps)
        cy = occ.addCylinder(x0 - 1.0, y + s * r, EDGE_Z - r, (x1 - x0) + 2.0, 0, 0, r)
        cut, _ = occ.cut([(3, bx)], [(3, cy)])
        tools += cut
    gmsh.option.setNumber("Geometry.ToleranceBoolean", tol)
    occ.fuse(vol, tools)
    occ.synchronize()
