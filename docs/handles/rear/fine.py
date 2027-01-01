"""near-exact triangles with the surface's own normals, for the pictures: fine.py PART now|new -> scratch/rear/pic_now|new/PART.npz (needs build123d)"""
import sys
sys.path.insert(0, "docs/handles/rear")
n, w = sys.argv[1:3]
sys.argv = ["x"]
from pathlib import Path

import build123d as b
import numpy as np
from nanocct.BRep import BRep_Tool
from nanocct.BRepMesh import BRepMesh_IncrementalMesh
from nanocct.GeomLProp import GeomLProp_SLProps
from nanocct.TopAbs import TopAbs_REVERSED
from nanocct.TopLoc import TopLoc_Location
import shapes as S

p = S.part(n) if w == "now" else b.import_step(f"scratch/rear/keep_soft/{n}.step")
BRepMesh_IncrementalMesh(p.wrapped, .004, False, .08, True)
X, N, T, at, bad = [], [], [], 0, 0
for f in p.faces():
    L = TopLoc_Location()
    t = BRep_Tool.Triangulation_s(f.wrapped, L)
    if t is None:
        continue
    g, s, tr = BRep_Tool.Surface_s(f.wrapped), -1 if f.wrapped.Orientation() == TopAbs_REVERSED else 1, L.Transformation()
    q = GeomLProp_SLProps(g, 1, 1e-9)
    for i in range(1, t.NbNodes() + 1):
        c = t.Node(i).Transformed(tr); uv = t.UVNode(i); q.SetParameters(uv.X(), uv.Y())
        X.append((c.X(), c.Y(), c.Z()))
        if q.IsNormalDefined():
            m = q.Normal(); N.append((s * m.X(), s * m.Y(), s * m.Z()))
        else:
            N.append((0, 0, 0)); bad += 1
    for i in range(1, t.NbTriangles() + 1):
        a = t.Triangle(i); a = [a.Value(k) - 1 + at for k in (1, 2, 3)]
        T.append(a if s > 0 else a[::-1])
    at += t.NbNodes()
d = Path(f"scratch/rear/pic_{w}"); d.mkdir(exist_ok=True)
np.savez(d / f"{n}.npz", X=np.array(X), N=np.array(N), T=np.array(T))
print(n, w, len(T), "triangles, normals missing", bad)
