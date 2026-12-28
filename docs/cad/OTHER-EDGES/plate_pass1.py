"""OTHER-EDGES: the plates with the R5 chin tried first (not kept), first fine pass, read from CalculiX's .frd while the peak-refining passes still queue.
    python docs/cad/OTHER-EDGES/plate_pass1.py     -> plate_pass1.json   (simulated; same loads, supports and spot meshes as today's rows)
The slot spot has the same local size in this pass as in today's final one (right 0.0625 mm); later passes refine the part's peak node only."""
import json
import re

import numpy as np

import plate_fe as F
from tools import fe
from tools.fe import ccx

C = F.Path("C:/PX2work/fe_cache")
E = r"[ -]\d\.\d{5}E[+-]\d\d"


def nodes(p):
    X, on = [], False
    with open(p) as f:
        for ln in f:
            if ln.startswith("    2C"):
                on = True
            elif on and ln.startswith(" -1"):
                X.append([float(v) for v in re.findall(E, ln[13:])])
            elif on and ln.startswith(" -3"):
                return np.array(X)


if __name__ == "__main__":
    out = dict(label="simulated, first fine pass", limit_MPa=F.P.FATIGUE, rows={})
    for tag, key, today in (("R", "cc607b1a56da7a7a", "4187590c626daff2"), ("L", "2048cfe2163da26f", "b6d956949d72294c")):
        p = C / key / f"oe_{tag}.frd"
        X = nodes(p)
        vm = ccx.von_mises(ccx.read_frd(p, len(X))["STRESS"])
        f = fe.load(today).fields()
        out["rows"][tag] = dict(today=F.spots(f["nodes"], f["vm"], tag), soft=dict(fe_key=key, n_nodes=len(X), **F.spots(X, vm, tag)))
        print(tag, json.dumps(out["rows"][tag], indent=0, default=float).replace("\n", " "))
    (F.HERE / "plate_pass1.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
