"""KNOB-LOOK: B's contact edges read a little way in from the edge, and the metal over the limits, on both meshes -> edges.json

    python -m docs.dryfire.knob_look.edges"""
import json

import numpy as np

from docs.dryfire.knob_look import model as M

db, out = json.loads(M.OUT.read_text(encoding="utf-8")), {"label": "simulated; MPa; distance from the node of the highest stress"}
for n in ("B5", "B5_fine"):
    f = np.load(M.C.DS.CACHE / db[n]["key"] / "fields.npz")
    X, vm, t, b = f["nodes"], f["vm"], f["tets"], f["body"]
    rr = np.linalg.norm(X[:, :2] - M.S, axis=1)
    P = X[t[:, :4]]
    vol, mean, q = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, vm[t].mean(1), P.mean(1)
    near = np.linalg.norm(q[:, :2] - M.S, axis=1) < 13
    o = out[n] = {}
    for body, name, lim in ((0, "arm round the knob", 460), (1, "knob", 460), (2, "screw", 940)):
        on = np.isin(np.arange(len(X)), np.unique(t[b == body])) & (rr < 13)
        i = np.flatnonzero(on)
        p = X[i[vm[i].argmax()]]
        d = np.linalg.norm(X - p, axis=1)
        e = (b == body) & near
        o[name] = dict(highest=round(float(vm[i].max()), 1), at=p.round(2).tolist(), highest_beyond={f"{a} mm": round(float(vm[on & (d > a) & (d < 1.5)].max()), 1) for a in (0.2, 0.3, 0.5)}, highest_element_mean=round(float(mean[e].max()), 1),
                       mm3_over={str(v): round(float(vol[e & (mean > v)].sum()), 3) for v in (round(0.85 * lim), lim)})
(M.HERE / "edges.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=0))
