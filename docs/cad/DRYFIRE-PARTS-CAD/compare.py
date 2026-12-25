"""Largest distance between two STEP solids in one frame, both ways, from fine surface meshes (chord error under 0.005 mm).

    python -m docs.cad.DRYFIRE-PARTS-CAD.compare is not importable (dash): run it as a file:  python docs/cad/DRYFIRE-PARTS-CAD/compare.py A.step B.step"""
import sys

import numpy as np
import trimesh


def surface(path, h=0.8, curv=90):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(path))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv)
    gmsh.model.mesh.generate(2)
    tag, x, _ = gmsh.model.mesh.getNodes()
    at = np.zeros((int(tag.max()) + 1, 3))
    at[tag.astype(int)] = x.reshape(-1, 3)
    tri = gmsh.model.mesh.getElementsByType(2)[1].astype(int).reshape(-1, 3)
    gmsh.finalize()
    m = trimesh.Trimesh(at, tri, process=False)
    trimesh.repair.fix_normals(m)
    return m


def far(a, b, n=12, apart=1.5):
    p = np.unique(np.r_[a.vertices[np.unique(a.faces)], a.triangles_center], axis=0)
    d = np.concatenate([trimesh.proximity.closest_point(b, q)[1] for q in np.array_split(p, 40)])
    out, i = [], np.argsort(-d)
    while len(i) and len(out) < n:
        out.append((round(float(d[i[0]]), 3), p[i[0]].round(2).tolist()))
        i = i[np.linalg.norm(p[i] - p[i[0]], axis=1) > apart]
    return out


if __name__ == "__main__":
    A, B = (surface(p) for p in sys.argv[1:3])
    print("volumes", A.is_watertight, round(abs(A.volume), 1), B.is_watertight, round(abs(B.volume), 1), "boxes", A.bounds.round(3).tolist(), B.bounds.round(3).tolist())
    print("first to second", *far(A, B), sep="\n  ")
    print("second to first", *far(B, A), sep="\n  ")
