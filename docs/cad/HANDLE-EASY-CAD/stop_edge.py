"""HANDLE-EASY-CAD: the stop edge of the grip halves, both meshes of each round side by side: highest von Mises stress of the half at a distance of more than d from the place where the flat ends and the contact's pressure peaks -> stop_edge.json. Simulated."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
fe = json.loads((HERE.parents[2] / "docs/handles/fold/mill/plan/fe.json").read_text(encoding="utf-8"))
C = Path("C:/PX2work/fe_cache")
D = (0.0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2)
out = {}
for k in [k for k in fe if ("_edge_" in k or "_edge10_" in k or k.endswith("_edge")) and k.startswith("grip_")]:
    f = C / fe[k]["key"] / "fields.npz"
    if not f.exists():
        continue
    z = np.load(f)
    X, T, vm, cp = z["nodes"], z["tets"][z["body"] == 0], z["vm"], np.nan_to_num(z["cpress"])
    p = np.unique(T)
    s = -1 if X[p, 1].mean() < 0 else 1
    p = p[(X[p, 0] > -322) & (X[p, 0] < -288) & (np.abs(X[p, 1]) < 9) & (X[p, 2] > -26)]
    i = p[vm[p].argmax()]
    on = p[cp[p] > 5]                                              # pressed nodes
    far = np.linalg.norm(X[p] - X[i], axis=1)
    c = np.unique(T[(T == i).any(1)][:, :4])
    r = {"key": fe[k]["key"], "peak_MPa": round(float(vm[i])), "at_x_y_z": X[i].round(3).tolist(), "elements_mm": round(float(np.median(np.linalg.norm(X[c] - X[i], axis=1)[1:])), 3),
         "farther_than_mm": {str(d): round(float(vm[p[far > d]].max())) for d in D[1:]}, "pressed": {"x": X[on, 0].round(2)[[X[on, 0].argmin(), X[on, 0].argmax()]].tolist(), "y": np.abs(X[on, 1]).round(2)[[np.abs(X[on, 1]).argmin(), np.abs(X[on, 1]).argmax()]].tolist(), "peak_MPa": round(float(cp[p].max())), "peak_at": X[p[cp[p].argmax()]].round(3).tolist()}}
    q = p[np.argsort(-vm[p])[:12]]
    r["highest_nodes"] = [[*X[j].round(2).tolist(), round(float(vm[j]))] for j in q]
    r["below_the_peak_mm"] = {str(d): round(float(np.mean(vm[p][(np.abs(np.hypot(X[p, 0] - X[i, 0], X[p, 1] - X[i, 1])) < 0.35) & (np.abs(X[i, 2] - X[p, 2] - d) < 0.12)]))) if ((np.hypot(X[p, 0] - X[i, 0], X[p, 1] - X[i, 1]) < 0.35) & (np.abs(X[i, 2] - X[p, 2] - d) < 0.12)).any() else None for d in (0.0, 0.3, 0.6)}
    out[k] = r
    print(k, json.dumps(r))
(HERE / "stop_edge.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
