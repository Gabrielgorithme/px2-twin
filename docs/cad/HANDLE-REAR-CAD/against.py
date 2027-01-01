"""HANDLE-REAR-CAD: drawn part against its target solid, both ways, in the part's own axes, mm. Outside SolidWorks.
python docs/cad/HANDLE-REAR-CAD/against.py <name> <drawn.step> <target.step> [limit] -> compare.json (simulated, geometry)
A distance runs from a spot on one exact surface to the nearest spot of the other's fine mesh (chord error 0.005). Spots: 0.35 mm apart."""
import copy
import json
import sys
from pathlib import Path

import build123d as b
import numpy as np
import pyvista as pv
import trimesh
from nanocct.BRepTools import BRepTools

HERE = Path(__file__).resolve().parent
HOLES = []


def surf(f):
    """fine triangles of every face; a face the mesher gives up on (one old loft face does) is tried with other settings, and named if it stays open"""
    s = b.import_step(f)
    V, T, n = [], [], 0
    for F in s.faces():
        for tol, ang in ((.005, .1), (.008, .15), (.003, .07), (.012, .2), (.02, .3), (.05, .5)):
            w = F if tol == .005 else copy.deepcopy(F)
            if tol != .005:
                BRepTools.Clean_s(w.wrapped)
            v, t = w.tessellate(tol, ang)
            p = np.array([(q.X, q.Y, q.Z) for q in v]).reshape(-1, 3)
            t = np.array(t, int).reshape(-1, 3)
            ar = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1).sum() / 2 if len(t) else 0
            if abs(ar - F.area) < .02 * F.area + .05:
                break
        else:
            q = F.bounding_box()
            print("   not meshed:", Path(f).name, round(F.area, 1), [round(x, 1) for x in (*q.min, *q.max)])
            HOLES.append([*q.min, *q.max])
            continue
        V.append(p)
        T.append(t + n)
        n += len(p)
    return trimesh.Trimesh(np.concatenate(V), np.concatenate(T), process=False), sum(q.volume for q in s.solids())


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
