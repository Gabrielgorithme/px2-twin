"""CAM-STRONGER-CAD: the SolidWorks export against the solved copy s13.brep. Fine surface meshes of both, distance of every node of one to the
other's surface, both ways, grouped by region. Bigger than 0.02 mm is listed with its place.
  python docs/cad/CAM-STRONGER-CAD/compare.py <a.step|brep> <b.step|brep> <out.json>"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]


def load(p):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    v = gmsh.model.occ.importShapes(str(REPO / p))
    vol = sum(gmsh.model.occ.getMass(*d) for d in v if d[0] == 3)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.4)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 36)
    gmsh.model.mesh.generate(2)
    f = str(REPO / "scratch/cam/cmp.stl")
    gmsh.write(f)
    gmsh.finalize()
    return trimesh.load(f), round(vol, 3)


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


(A, va), (B, vb) = load(sys.argv[1]), load(sys.argv[2])
R = {"R1 round on the pad's edge": lambda p: (p[:, 0] < -11) & (p[:, 0] > -19) & (p[:, 1] < 14.5) & (p[:, 1] > 3) & (p[:, 2] < 1.1) & (p[:, 2] > -.7),
     "window by the string's dead end": lambda p: (p[:, 0] > -10.5) & (p[:, 0] < 7.6) & (p[:, 1] < -12) & (p[:, 1] > -30),      # CAM-DRYPROOF-CAD
     "lobe round": lambda p: (np.abs(np.hypot(p[:, 0] - .8645, p[:, 1] - 11.4675) - 3) < 1.1) & (p[:, 0] < 0.3) & (p[:, 2] > .55) & (p[:, 2] < 2.2)}
out = dict(a=sys.argv[1], b=sys.argv[2], volume_a_mm3=va, volume_b_mm3=vb)
for nm, X, Y in (("a_to_b", A, B), ("b_to_a", B, A)):
    P = X.vertices
    print(nm, len(P), len(Y.faces), flush=True)
    dd = dist(P, Y)
    rest = np.ones(len(P), bool)
    o = {}
    for k, f in R.items():
        w = f(P)
        rest &= ~w
        o[k] = dict(max_mm=round(float(dd[w].max()), 3), at=P[w][dd[w].argmax()].round(2).tolist())
    o["everywhere else"] = dict(max_mm=round(float(dd[rest].max()), 4), at=P[rest][dd[rest].argmax()].round(2).tolist())
    q, e, far = P[rest], dd[rest], []
    while e.max() > .02 and len(far) < 8:
        j = e.argmax()
        far.append([round(float(e[j]), 3), q[j].round(2).tolist()])
        e = np.where(np.linalg.norm(q - q[j], axis=1) < 1, 0, e)
    o["over 0.02"] = far
    out[nm] = o
print(json.dumps(out, indent=1))
(REPO / sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
