"""STEP -> closed surface mesh with gmsh (its faces share their edges, so it closes): solid_mesh.py DIR  writes DIR/*.stl"""
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh


def mesh(step, h=3.0, turn=24):
    gmsh.initialize(["m", "-nopopup"])
    try:
        for k, v in {"General.Terminal": 0, "Mesh.MeshSizeMax": h, "Mesh.MeshSizeMin": 0.05, "Mesh.MeshSizeFromCurvature": turn, "Mesh.Algorithm": 6, "Geometry.OCCImportLabels": 0, "General.NumThreads": 4}.items():
            gmsh.option.setNumber(k, v)
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        gmsh.model.mesh.generate(2)
        t, x, _ = gmsh.model.mesh.getNodes()
        at = np.zeros(int(t.max()) + 1, int)
        at[t] = np.arange(len(t))
        f = []
        for _, s in gmsh.model.getEntities(2):
            ty, _, n = gmsh.model.mesh.getElements(2, s)
            f += [at[q].reshape(-1, 3) for k, q in zip(ty, n) if k == 2]
        m = trimesh.Trimesh(np.asarray(x).reshape(-1, 3), np.vstack(f), process=False)
    finally:
        gmsh.finalize()
    m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces())
    trimesh.repair.fix_normals(m, multibody=True)
    return m


if __name__ == "__main__":
    for f in sorted(Path(sys.argv[1]).glob("*.step")):
        m = mesh(f)
        m.export(f.with_suffix(".stl"))
        print(f.stem, len(m.faces), "closed", m.is_watertight, round(m.volume, 1), flush=True)
