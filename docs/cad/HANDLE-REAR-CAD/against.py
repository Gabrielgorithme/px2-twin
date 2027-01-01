"""HANDLE-REAR-CAD: drawn part against its target solid, both ways, in the part's own axes, mm. Outside SolidWorks.
python docs/cad/HANDLE-REAR-CAD/against.py <name> <drawn.step> <target.step> [limit] -> compare.json (simulated, geometry)
A distance runs from a spot on one exact surface to the nearest spot of the other's fine mesh (chord error 0.005). Spots: 0.35 mm apart."""
import json
import sys
from pathlib import Path

import build123d as b
import numpy as np
import pyvista as pv
import trimesh

HERE = Path(__file__).resolve().parent


def surf(f):
    s = b.import_step(f)
    v, t = b.Compound(list(s.solids())).tessellate(0.005, 0.1)
    return trimesh.Trimesh(np.array([(p.X, p.Y, p.Z) for p in v]), np.array(t), process=False), sum(q.volume for q in s.solids())


def far(a, c, lim):
    p = np.r_[a.vertices, trimesh.sample.sample_surface(a, int(min(a.area / .12, 60000)), seed=1)[0]]
    d = np.abs(pv.PolyData(p).compute_implicit_distance(pv.make_tri_mesh(c.vertices, c.faces))["implicit_distance"])
    o = {"spots": len(p), "max": round(float(d.max()), 3), "share over limit %": round(100 * float((d > lim).mean()), 2), "worst": []}
    got = []
    for i in np.argsort(-d):
        if d[i] < lim or len(got) >= 14:
            break
        if all(np.linalg.norm(p[i] - g) > 2 for g in got):
            got.append(p[i])
            o["worst"].append([*[round(float(x), 2) for x in p[i]], round(float(d[i]), 3)])
    return o


if __name__ == "__main__":
    n, x, y = sys.argv[1:4]
    lim = float(sys.argv[4]) if len(sys.argv) > 4 else .05
    (A, va), (B, vb) = surf(x), surf(y)
    r = {"limit": lim, "volume drawn": round(va, 1), "volume target": round(vb, 1), "drawn to target": far(A, B, lim), "target to drawn": far(B, A, lim)}
    print(n, json.dumps(r))
    f = HERE / "compare.json"
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    res[n] = r
    f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
