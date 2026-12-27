"""HANDLE-EASY-MILL: highest stress of the bow piece away from where the model holds the plate's edge against the bow (a held line has no true stress), old and new, and the
balance without the mirror hold (held in y only, it reports x and z of its ties) -> peaks.json. Reads the solves in the cache.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/easy_mill/peaks.py"""
import json
from pathlib import Path

import numpy as np

import easy as E                                                   # first: paths

CACHE, out = Path("C:/PX2work/fe_cache"), {}
for tag, f, held_z in (("today", E.HERE.parent / "grip_a" / "fe.json", (-21.2, -16.0)), ("new", E.HERE / "fe.json", (-16.7, -16.0))):
    J = json.loads(f.read_text(encoding="utf-8"))
    for n, r in J.items():
        if not n.startswith("bow_") or not (CACHE / r["key"] / "fields.npz").exists():
            continue
        q = np.load(CACHE / r["key"] / "fields.npz")
        t = q["tets"][np.asarray(q["body"]) == 0] if "body" in q else q["tets"]
        i = np.unique(t)
        p, v = q["nodes"][i], q["vm"][i]
        x, z = (p[:, [0, 2]] - E.C0) @ E.FN, (p[:, [0, 2]] - E.C0) @ E.FS
        far = ~((x < 1.5) & ((z > 4.5) | (z < -13.5)))             # 1.5 to 2.5 mm round the plate's two pressed edges
        k = np.nonzero(far)[0][np.argmax(v[far])]
        R = {a: np.array(b) for a, b in r["reactions_N"].items()}
        out.setdefault(n, {})[tag] = {"key": r["key"], "MPa_all": round(float(v.max())), "MPa_away_from_held_edges": round(float(v[k])), "u": round(float(v[k]) / 460, 2), "at_x_y_z_bow_axes": [round(float(c), 1) for c in (x[k], p[k, 1], z[k])],
                                      "sum_without_mirror_hold_N": np.round(sum(b for a, b in R.items() if a != "FIX0")).tolist()}
print(json.dumps(out, indent=1))
(E.HERE / "peaks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
