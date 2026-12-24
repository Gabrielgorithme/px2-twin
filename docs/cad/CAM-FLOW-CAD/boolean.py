"""Two cam exports against each other: metal only in one (volume, box), and the largest distance between the surfaces, both ways, from fine surface
meshes.   python docs/cad/CAM-FLOW-CAD/boolean.py a.step b.step out.json"""
import json
import sys

import gmsh
import numpy as np
import trimesh
from scipy.spatial import cKDTree


def lumps(a, b):
    o = gmsh.model.occ
    gmsh.clear()
    r, _ = o.cut(o.importShapes(a), o.importShapes(b))
    L = sorted(([round(o.getMass(*d), 4), [round(v, 2) for v in o.getBoundingBox(*d)]] for d in r if d[0] == 3), reverse=True)
    return dict(mm3=round(sum(x[0] for x in L), 3), lumps=L[:12])


def mesh(p, h=0.4):
    gmsh.clear()
    gmsh.model.occ.importShapes(p)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 40)
    gmsh.model.mesh.generate(2)
    tag, X, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(tag.max()) + 1, int)
    ix[tag.astype(int)] = np.arange(len(tag))
    T = np.concatenate([np.array(t).astype(int) for _, t in [(0, gmsh.model.mesh.getElementsByType(2)[1])]]).reshape(-1, 3)
    return X.reshape(-1, 3), trimesh.Trimesh(X.reshape(-1, 3), ix[T], process=False)


def dist(P, Y):
    """Exact distance to the surface: every triangle whose centroid could still be the nearest one is tried (the nearest-30 search
    used first read a false 0.29 mm on the raised floor, where slivers crowd out the triangle the point lies on)."""
    V = Y.triangles
    c, size = V.mean(1), np.linalg.norm(V - V.mean(1)[:, None], axis=2).max(1)
    best = cKDTree(Y.vertices).query(P)[0]                       # upper bound
    edge = np.r_[0, np.quantile(size, [.5, .8, .95]), size.max() + 1e-9]
    for lo, hi in zip(edge, edge[1:]):
        w = (size >= lo) & (size < hi)
        T, t = V[w], cKDTree(c[w])
        for o in range(0, len(P), 2000):
            q = P[o:o + 2000]
            L = t.query_ball_point(q, best[o:o + len(q)] + hi)
            n = np.array([len(x) for x in L])
            if n.sum():
                j, r = np.concatenate([x for x in L if x]).astype(int), np.repeat(np.arange(len(q)), n)
                d = np.linalg.norm(trimesh.triangles.closest_point(T[j], q[r]) - q[r], axis=1)
                np.minimum.at(best, o + r, d)
    return best


def gap(P, Y):
    """Largest distance from surface points P to the other solid's fine surface mesh Y (its facets are within 0.003 mm of the true surface)."""
    d = dist(P, Y)
    e, L = d.copy(), []
    while e.max() > 0.006 and len(L) < 15:
        j = int(e.argmax())
        L.append([round(float(e[j]), 4), P[j].round(2).tolist()])
        e = np.where(np.linalg.norm(P - P[j], axis=1) < 1, 0, e)
    return dict(points=len(P), largest_mm=round(float(d.max()), 4), points_over_002=int((d > 0.02).sum()), places=L)


if __name__ == "__main__":
    a, b, out = sys.argv[1:4]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        res = {"only in a": lumps(a, b), "only in b": lumps(b, a)}
        (A, ma), (B, mb) = mesh(a), mesh(b)
    finally:
        gmsh.finalize()
    res.update({"a to b": gap(A, mb), "b to a": gap(B, ma)})
    res = dict(label="geometry", a=a.replace("\\", "/").split("/")[-1], b=b.replace("\\", "/").split("/")[-1], **res)
    open(out, "w", encoding="utf-8", newline="\n").write(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=0))
