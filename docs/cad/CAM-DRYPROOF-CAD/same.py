"""Faces of two STEP exports, area and centroid (OCC), after an optional flip of z on the first. python same.py a.step b.step [flipz]"""
import sys

import gmsh
import numpy as np


def faces(p):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    v = gmsh.model.occ.importShapes(p)
    gmsh.model.occ.synchronize()
    F = np.array([[gmsh.model.occ.getMass(2, t), *gmsh.model.occ.getCenterOfMass(2, t)] for _, t in gmsh.model.getEntities(2)])
    V = sum(gmsh.model.occ.getMass(*d) for d in v if d[0] == 3)
    gmsh.finalize()
    return F, V


(A, va), (B, vb) = faces(sys.argv[1]), faces(sys.argv[2])
if "flipz" in sys.argv:
    A[:, 3] *= -1
d = np.abs(A[:, None] - B[None]).max(2)
print(dict(faces=[len(A), len(B)], volume=[round(va, 3), round(vb, 3)], worst_diff=round(float(max(d.min(1).max(), d.min(0).max())), 4)))
