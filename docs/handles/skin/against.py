"""New parts against today's: how far each spot of the new faces lies from today's part (+ wood or metal added, - taken) -> against.json. against.py SET   (meshes of mesh.py, base = today). Simulated geometry."""
import json
import sys
import numpy as np
import trimesh

s = sys.argv[1]
out = {"label": "simulated geometry, mm, + added, - taken, against today's surfaces"}
for n in ("HandleCheekLeft", "HandleCheekRight", "HandleLeft", "HandleRight", "HandleBowPiece"):
    a, c = (np.load(f"scratch/skin/m/{d}/{n}.npz") for d in ("base", s))
    A, C = (trimesh.Trimesh(z["X"], z["T"], process=False) for z in (a, c))
    r = {}
    for k, (P, B, sg) in {"new to today": (C, A, 1), "today to new": (A, C, -1)}.items():
        p, f = trimesh.sample.sample_surface(P, 9000, seed=1)
        g = (p[:, 0] < -262) & (p[:, 0] > -326) & (abs(p[:, 1]) > 9) & (p[:, 2] > -5) & (p[:, 2] < 18)
        q, d, i = trimesh.proximity.closest_point(B, p[g])
        sgn = np.sign(((p[g] - q) * B.face_normals[i]).sum(1)) * d * sg
        v = {}
        for w, j in (("added", sgn.argmax()), ("taken", sgn.argmin())):
            v[w] = [round(float(sgn[j]), 2), p[g][j].round(1).tolist()]
        v["share of spots over 0.5"] = round(float((abs(sgn) > .5).mean()), 4)
        r[k] = v
        e = np.argsort(-abs(sgn))[:400:80]
        print(n, k, v, "| worst:", [(round(float(sgn[j]), 2), p[g][j].round(1).tolist()) for j in e])
    out[n] = r
json.dump(out, open("docs/handles/skin/against.json", "w", encoding="utf-8", newline="\n"), indent=1)
