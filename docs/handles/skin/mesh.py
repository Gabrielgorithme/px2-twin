"""Exact skin -> triangles with the surface's own normals and curvature, frame B, handle down: mesh.py OUTDIR name=file.step[@] ...
@ : the file is in the part's own axes (a CAD export) and is placed with places.json. Needs build123d (PYTHONPATH=scratch/ocp). Simulated geometry."""
import sys
from pathlib import Path
sys.path.insert(0, "docs/handles/rear")
ARG = sys.argv[1:]
sys.argv = ["x"]
import build123d as b
import numpy as np
from nanocct.BRep import BRep_Tool
from nanocct.BRepMesh import BRepMesh_IncrementalMesh
from nanocct.GeomLProp import GeomLProp_SLProps
from nanocct.TopAbs import TopAbs_REVERSED
from nanocct.TopLoc import TopLoc_Location
import shapes as S


def skin(p, tol=.004, ang=.08):
    """X, N, K (mean bend 1/mm, seen from outside: + bulges), T, F (face number per triangle)"""
    BRepMesh_IncrementalMesh(p.wrapped, tol, False, ang, True)
    X, N, K, T, F, at = [], [], [], [], [], 0
    for fi, f in enumerate(p.faces()):
        L = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(f.wrapped, L)
        if t is None:
            print("   face without mesh", fi, round(f.area, 1))
            continue
        g, s, tr = BRep_Tool.Surface_s(f.wrapped), -1 if f.wrapped.Orientation() == TopAbs_REVERSED else 1, L.Transformation()
        q = GeomLProp_SLProps(g, 2, 1e-9)
        for i in range(1, t.NbNodes() + 1):
            c, uv = t.Node(i).Transformed(tr), t.UVNode(i)
            q.SetParameters(uv.X(), uv.Y())
            X.append((c.X(), c.Y(), c.Z()))
            ok = q.IsNormalDefined()
            m = q.Normal() if ok else None
            N.append((s * m.X(), s * m.Y(), s * m.Z()) if ok else (0, 0, 0))
            K.append(-s * q.MeanCurvature() if ok and q.IsCurvatureDefined() else 0)
        for i in range(1, t.NbTriangles() + 1):
            a = t.Triangle(i)
            a = [a.Value(k) - 1 + at for k in (1, 2, 3)]
            T.append(a if s > 0 else a[::-1])
            F.append(fi)
        at += t.NbNodes()
    return dict(X=np.array(X), N=np.array(N), K=np.array(K), T=np.array(T), F=np.array(F))


if __name__ == "__main__":
    d = Path(ARG[0])
    d.mkdir(parents=True, exist_ok=True)
    for a in ARG[1:]:
        n, f = a.split("=")
        s = b.import_step(f.rstrip("@"))
        s = b.Compound(s.solids()) if len(s.solids()) > 1 else s.solids()[0]
        s = s.moved(S.loc(n + "-1")) if f.endswith("@") else s
        m = skin(s)
        np.savez(d / f"{n}.npz", **m)
        print(n, len(m["T"]), "triangles,", int((abs(m["N"]).sum(1) == 0).sum()), "without normal", flush=True)
