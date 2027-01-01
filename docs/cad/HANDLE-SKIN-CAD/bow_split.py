"""HandleBowPiece against its target by area: which spots over 0.05 lie on the clean skin itself, on the 1.0 bevel, on the foot round R2, or elsewhere. -> scratch/cad/cmp/HandleBowPiece_split.json (simulated geometry, frame B)
Area of a spot: the skin = within 0.02 of the skin sheet and facing the same way (3 deg); bevel and foot by the face that carries the spot."""
import importlib.util
import json
import sys
import build123d as b
import numpy as np
import pyvista as pv
import trimesh
sys.argv = ["x"]
sys.path.insert(0, "docs/handles/rear")
import shapes as S
k = importlib.util.spec_from_file_location("a", "docs/cad/HANDLE-REAR-CAD/against.py")
R = importlib.util.module_from_spec(k); k.loader.exec_module(R)
D, T = "scratch/cad/cmp/HandleBowPiece_B.step", "docs/handles/skin/step/HandleBowPiece.step"
b.export_step(b.import_step("docs/handles/skin/cad/Sheet_HandleBowPiece.step").moved(S.loc("HandleBowPiece-1")), "scratch/cad/cmp/sheet_B.step")
sh, _ = R.surf("scratch/cad/cmp/sheet_B.step")
sh2 = sh.copy(); sh2.vertices[:, 1] = -.1 - sh2.vertices[:, 1]
mesh = lambda m: pv.make_tri_mesh(m.vertices, m.faces)
import trimesh.proximity  # noqa: E402


def on(p, n, m):
    """spot on the sheet m: close to it and facing like it (a bevel starts at the skin's edge but faces elsewhere)"""
    _, e, t = trimesh.proximity.closest_point(m, p)
    return (e < .02) & (np.abs((n * m.face_normals[t]).sum(1)) > np.cos(np.radians(3)))


dist = lambda p, m: np.abs(pv.PolyData(p).compute_implicit_distance(mesh(m))["implicit_distance"])
out = {"label": "simulated geometry, mm, limit 0.05"}
(A, _), (B, _) = R.surf(D), R.surf(T)
for name, a, c in (("drawn to target", A, B), ("target to drawn", B, A)):
    p, f = trimesh.sample.sample_surface(a, 60000, seed=1)
    d, n = dist(p, c), a.face_normals[f]
    skin = on(p, n, sh) | on(p, n, sh2)
    y = np.abs(p[:, 1] + .05)
    foot = ~skin & (y < 11.6) & (p[:, 2] < 9) & (d > .05)
    low = ~skin & ~foot
    r = {}
    for q, m in (("skin", skin), ("foot round", foot), ("rest, bevel included", low)):
        e = d[m]
        r[q] = {"spots": int(m.sum()), "max": round(float(e.max()), 3) if len(e) else None, "over 0.05": int((e > .05).sum())}
        if len(e) and e.max() > .05:
            w = np.where(m)[0][np.argsort(-e)[:400]]
            w = w[d[w] > .05]
            r[q]["box"] = [[round(float(v), 1) for v in p[w].min(0)], [round(float(v), 1) for v in p[w].max(0)]]
            r[q]["at"] = [[round(float(v), 2) for v in (*p[i], *n[i], d[i])] for i in w[::max(1, len(w) // 8)]]
    out[name] = r
    print(name, json.dumps(r, indent=0))
json.dump(out, open("scratch/cad/cmp/HandleBowPiece_split.json", "w", newline="\n"), indent=1)
