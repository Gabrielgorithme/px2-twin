"""TENS-BAR-CAD: does the bar in SolidWorks reflect like the approved file? Exact surface directions (from the two STEPs, not from display triangles) at the same spots, degrees. PYTHONPATH=scratch/ocp python docs/cad/TENS-BAR-CAD/normals.py <drawn.step> [out.json]. Simulated geometry."""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]


def spots(f, h=.4):
    """spots on every face, 0.4 mm apart, with the surface's own direction; where the mesh has an edge between faces the spot is left out"""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h)
    gmsh.model.occ.importShapes(f)
    gmsh.model.occ.synchronize()
    gmsh.model.mesh.generate(2)
    P, N, K = [], [], []
    for _, t in gmsh.model.getEntities(2):
        i, x, u = gmsh.model.mesh.getNodes(2, t, False, True)
        if len(i):
            P.append(x.reshape(-1, 3)), N.append(np.array(gmsh.model.getNormal(t, u)).reshape(-1, 3)), K.append(np.full(len(i), t))
    gmsh.finalize()
    return np.concatenate(P), np.concatenate(N), np.concatenate(K)


(p, n, k), (q, m, _) = spots(sys.argv[1], .43), spots(str(REPO / "docs/tens_topo/result/Tensioner_final.step"))
# the target's direction at a drawn spot: a plane through its 8 nearest spots' directions
d, j = cKDTree(q).query(p, 8)
A = np.concatenate([np.ones((len(p), 8, 1)), q[j] - p[:, None]], 2)
s = np.sign(np.einsum("ijk,ik->ij", m[j], n))
same = (np.abs(np.einsum("ijk,ik->ij", m[j], n)) > .97).all(1)                     # all on the same smooth stretch, not across an edge
c = np.einsum("ijk,ikl->ijl", np.linalg.pinv(A, rcond=1e-3), m[j] * s[..., None])[:, 0]
c /= np.linalg.norm(c, axis=1)[:, None]
a = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", c, n), -1, 1)))
v = (p[:, 0] > 25.5) & same & (d[:, 0] < .4) & (np.hypot(p[:, 0] - 57, np.abs(p[:, 2]) - 38.55) > 7.6)
o = {"label": "simulated geometry, degrees", "spots on arms, tips, hollows and bridge": int(v.sum()), "median": round(float(np.median(a[v])), 3), "99 % under": round(float(np.percentile(a[v], 99)), 3), "max": round(float(a[v].max()), 2), "over 1 degree": int((a[v] > 1).sum()),
     "worst": [[*np.round(p[v][i], 1).tolist(), round(float(a[v][i]), 2)] for i in np.argsort(-a[v])[:6]]}
print(json.dumps(o, indent=1))
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
