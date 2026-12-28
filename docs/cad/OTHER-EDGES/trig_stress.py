"""OTHER-EDGES: what the solved trigger (TRIGGER-FIELD, latched, 600 N string) carries where the bevels and the web corner lie.
    python docs/cad/OTHER-EDGES/trig_stress.py     -> trig_stress.json"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import shapely  # noqa: E402

import room  # noqa: E402
from tools import fe  # noqa: E402

LINES = {"bevel, straight back": ([[-12.84, 16.02], [-10.81, 6.45]], 5.25), "bevel, blade's back": ([[-14.16, 21.51], [-15.70, 23.31], [-17.62, 24.91]], 3.75),
         "web corner": ([[1.0, 18.0], [2.0, 16.39], [2.9, 15.9], [3.94, 16.91]], None)}
q = fe.load("754bc439d6efb00c")
f = q.fields()
out = dict(label="simulated, latched at the 600 N string, two densities (TRIGGER-FIELD)", limit_MPa=460.0, rows={})
for b, part in ((0, "TriggerLeft"), (1, "TriggerRight")):
    i = np.unique(f["tets"][f["body"] == b])
    X, vm = f["nodes"][i], f["vm"][i]
    row = {"worst in the part": round(float(vm.max()), 1)}
    for n, (p, y) in LINES.items():
        d = shapely.distance(shapely.LineString(room.trig_to_b(p)), shapely.points(X[:, [0, 2]]))
        near = (d < 1.0) & (np.abs(np.abs(X[:, 1]) - y) < 1.0 if y else True)
        row[n] = dict(nodes=int(near.sum()), MPa=round(float(vm[near].max()), 1), u=round(float(vm[near].max()) / 460, 3))
    out["rows"][part] = row
    print(part, X.min(0).round(2), X.max(0).round(2), row)
(HERE / "trig_stress.json").write_text(json.dumps(out, indent=1) + "\n", newline="\n")
