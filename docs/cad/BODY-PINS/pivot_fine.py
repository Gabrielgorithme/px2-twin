"""Second density of the lever's snap-back (closed hole, 0.3 round, element 0.2): reads the finished CalculiX output in the cache.
The session that sent the solve ended before its result came back (12-28 03:23), so there is no result.json; nothing is solved or written to the cache here.
    python docs/cad/BODY-PINS/pivot_fine.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from pivot_cases import case, read
from tools import fe
from tools.fe import ccx
from tools.fe.case import normalise, settings

KEY, COARSE = "299384e5889eb6ff", "closed:kick:0.3:0.3"


class Raw:
    def __init__(self, f):
        self.f = f

    def fields(self):
        return self.f


def sides(f):
    X, vm, a = f["nodes"], f["vm"], np.unique(f["tets"][f["body"] == 0])
    r, th = np.hypot(X[a, 0], X[a, 1]), np.degrees(np.arctan2(X[a, 1], X[a, 0]))
    out = {}
    for name, m in (("loaded side, within 45 deg", (r < 6) & (np.abs(th) < 45)), ("loaded side, 1 mm off", (r > 2.55) & (r < 6) & (np.abs(th) < 45))):
        k = a[m]
        j = k[vm[k].argmax()]
        d = np.linalg.norm(X[a] - X[j], axis=1)
        out[name] = [round(float(vm[j])), X[j].round(2).tolist(), "neighbours within 0.5", np.sort(vm[a[(d < .5) & (d > 0)]])[::-1][:5].round().astype(int).tolist()]
    return out


c = normalise(case("closed", "kick", .3, .2))
d = settings()["cache"] / KEY
job = c["name"]
assert "Job finished" in (d / f"{job}.log").read_text(errors="replace")
nodes, tets, body, block = [], [], [], ""                             # from the solved deck: a mesh built again is not node for node the same
for line in open(d / f"{job}.inp", encoding="utf-8"):
    if line.startswith("*"):
        block = line.strip().upper()
        if block.startswith("*MATERIAL"):
            break
    elif block.startswith("*NODE"):
        nodes.append([float(v) for v in line.split(",")[1:4]])
    elif block.startswith("*ELEMENT"):
        tets.append([int(v) - 1 for v in line.split(",")[1:11]])
        body.append(int(block[-1]))
nodes, tets, body = np.array(nodes), np.array(tets), np.array(body)
n = len(nodes)
frd = ccx.read_frd(d / f"{job}.frd", n)
S = frd["STRESS"]
assert not np.isnan(S).any()
f = dict(nodes=nodes, body=body, tets=tets, stress=S, vm=ccx.von_mises(S), cpress=np.array([np.nan, 0.]))
row = {"key": KEY, **read(Raw(f), .3)}
row.pop("contact peak")
old = json.loads((HERE / "pivot_results.json").read_text())[COARSE]
res = {"fine, element 0.2": {**row, **sides(f)}, "coarse, element 0.3": {**old, **sides(fe.load(old["key"]).fields())}}
(HERE / "pivot_fine.json").write_text(json.dumps(res, indent=1) + "\n", newline="\n")
for k, v in res.items():
    print(k)
    for a, b in v.items():
        print("   ", a, b)
