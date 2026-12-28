"""STEP of a lofted part (step_out.py) -> fine STL in scratch/cad for compare.py, with gmsh. Runs outside SolidWorks: python step_stl.py HandleBoneRight [size mm]"""
import sys

import gmsh
import numpy as np
import trimesh
from compare import CAD, ROOT

for name in sys.argv[1:]:
    gmsh.initialize(["gmsh", "-nopopup"])
    try:
        for k, v in (("General.Terminal", 0), ("Mesh.MeshSizeFromCurvature", 90), ("Mesh.MeshSizeMax", 1.5), ("Mesh.MeshSizeMin", 0.05), ("Mesh.Algorithm", 6), ("Mesh.Binary", 1)):
            gmsh.option.setNumber(k, v)
        gmsh.model.occ.importShapes(str(ROOT / f"scratch/step/{name}.step"))
        gmsh.model.occ.synchronize()
        solids = gmsh.model.getEntities(3)
        gmsh.model.mesh.generate(2)
        f = CAD / f"{name}.stl"
        gmsh.write(str(f))
        m = trimesh.load(f)
        m.merge_vertices()
        print(name, "solids", len(solids), "exact volume", round(sum(gmsh.model.occ.getMass(*s) for s in solids), 1), "mesh", round(m.volume, 1), "closed", m.is_watertight, "triangles", len(m.faces), "box", np.round(m.bounds, 2).tolist())
    finally:
        gmsh.finalize()
