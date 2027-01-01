"""HANDLE-REAR-LOOK: do the bow piece's supports carry the load? Reads the finished solves of fe.json -> balance.json. simulated.
FIX0 is the mirror plane: it holds y only. Its x and z entries are forces of the middle screw's tie and of other holds on shared nodes, not supports, yet the solver's printed total counts them. So x and z are summed here over the holds that act there (FIX1 to FIX3)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.getcwd())
from tools.fe.case import settings  # noqa: E402

d = json.load(open("docs/fe/handle_rear/fe.json", encoding="utf-8"))
out = {"label": "simulated; N, x and z, half model"}
for n, v in d.items():
    if not n.startswith("keep ") or "side" in n:                     # sideways: FIX0 holds x and z there, its own balance had no warning
        continue
    r = json.load(open(settings()["cache"] / v["key"] / "result.json", encoding="utf-8"))
    R, a = {k: np.array(q, float) for k, q in r["reactions"].items()}, np.array(r["applied"], float)
    s = sum(q for k, q in R.items() if k != "FIX0")
    p = np.array(r["reaction"], float)
    g = np.linalg.norm(a[[0, 2]])
    out[n] = {"applied": a[[0, 2]].round(1).tolist(), "holds that act": s[[0, 2]].round(1).tolist(), "miss %": round(100 * np.linalg.norm((s + a)[[0, 2]]) / g, 2), "miss % with the printed total": round(100 * np.linalg.norm((p + a)[[0, 2]]) / g, 2), "x and z booked on the mirror plane": R["FIX0"][[0, 2]].round(1).tolist()}
    print(n, out[n])
json.dump(out, open("docs/fe/handle_rear/balance.json", "w", encoding="utf-8", newline="\n"), indent=1)
