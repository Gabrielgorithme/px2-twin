"""Are the ripples in the skin itself? Curved faces of the STEPs read along their own lines (no triangles): curvature across each line, its sign changes, and the wave's height against a running cubic 8 mm long -> waves.json. Simulated geometry."""
import json
import sys

import build123d as b
import numpy as np
from nanocct.BRepAdaptor import BRepAdaptor_Surface
from nanocct.GeomLProp import GeomLProp_SLProps
from nanocct.BRep import BRep_Tool
from nanocct.BRepTopAdaptor import BRepTopAdaptor_FClass2d
from nanocct.gp import gp_Pnt2d
from nanocct.TopAbs import TopAbs_OUT

out = {"label": "simulated geometry, exact STEP faces, 0.3 mm steps or finer"}
for k in sys.argv[1:] or ["now/HandleCheekLeft", "now/HandleLeft", "now/HandleBoneLeft", "now/HandleBoneRight", "now/HandleWoodLeft", "new/HandleBoneLeft", "new/HandleBoneRight", "new/HandleWoodLeft", "new/HandleBowPiece"]:
    w, n = k.split("/")
    p = b.import_step(f"scratch/rear/{'step' if w == 'now' else 'keep_soft'}/{n}.step").solids()[0]
    for f in sorted(p.faces(), key=lambda f: -f.area):
        if f.area < 60 or f.geom_type not in (b.GeomType.BSPLINE, b.GeomType.BEZIER, b.GeomType.OTHER, b.GeomType.REVOLUTION, b.GeomType.EXTRUSION, b.GeomType.OFFSET):
            continue
        S, T = BRep_Tool.Surface_s(f.wrapped), BRepTopAdaptor_FClass2d(f.wrapped, 1e-6)
        a = BRepAdaptor_Surface(f.wrapped)
        u, v = np.linspace(a.FirstUParameter(), a.LastUParameter(), 100), np.linspace(a.FirstVParameter(), a.LastVParameter(), 100)
        best = {"wave": 0.0, "turns": 0}
        for d in (0, 1):
            for c in (u if d else v)[8:-8:7]:
                P, N, K = [], [], []
                for t in (v if d else u):
                    q = (c, t) if d else (t, c)
                    if T.Perform(gp_Pnt2d(*q)) == TopAbs_OUT:
                        continue
                    L = GeomLProp_SLProps(S, *q, 2, 1e-7)
                    if not L.IsNormalDefined():
                        continue
                    o_, m_ = L.Value(), L.Normal()
                    P.append((o_.X(), o_.Y(), o_.Z())); N.append((m_.X(), m_.Y(), m_.Z()))
                P, N = np.array(P), np.array(N)
                if len(P) < 20:
                    continue
                s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
                if s[-1] < 6 or np.diff(s).max() > 1.5:
                    continue
                g = np.arange(0, s[-1], .2)
                P, N = np.column_stack([np.interp(g, s, P[:, i]) for i in range(3)]), np.column_stack([np.interp(g, s, N[:, i]) for i in range(3)])
                tg = np.gradient(P, .2, axis=0); cu = (np.gradient(N, .2, axis=0) * tg).sum(1)[3:-3]
                cu = np.convolve(cu, np.ones(5) / 5, "valid")
                big = cu[abs(cu) > .004]
                turns = int((np.diff(np.sign(big)) != 0).sum())
                h, m = 0.0, 20
                for i in range(m, len(g) - m, 4):
                    x = g[i - m:i + m + 1] - g[i]
                    r = P[i - m:i + m + 1]
                    r = np.column_stack([r[:, j] - np.polyval(np.polyfit(x, r[:, j], 3), x) for j in range(3)]) @ N[i]
                    h = max(h, float(r.max() - r.min()))
                if h > best["wave"]:
                    best.update({"wave": round(h, 4), "line": "uv"[1 - d], "curvature 1/mm": [round(float(cu.min()), 3), round(float(cu.max()), 3)], "length": round(float(s[-1]), 1)})
                best["turns"] = max(best["turns"], turns)
        sf = a.Surface().Surface() if hasattr(a.Surface(), "Surface") else S
        kn = (a.NbUKnots(), a.NbVKnots(), a.UDegree(), a.VDegree()) if "BSpline" in str(a.GetType()) else None
        row = {"area": round(f.area), "centre": [round(t, 1) for t in f.center()], "knots u, v, degrees": kn, "wave mm, top to bottom": best["wave"], "curvature sign changes along a line": best["turns"], **{q: best[q] for q in ("curvature 1/mm", "length") if q in best}}
        out.setdefault(k, []).append(row); print(k, row, flush=True)
name = "waves" + ("" if len(sys.argv) < 2 else "_" + sys.argv[1].replace("/", "_")) + ".json"
json.dump(out, open("docs/handles/rear/" + name if len(sys.argv) < 2 else "scratch/rear/" + name, "w", encoding="utf-8", newline="\n"), indent=1)
