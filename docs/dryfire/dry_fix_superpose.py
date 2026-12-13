"""DRY-FIX: cam spot stresses for any (Tp, Ts) by superposing two solved load cases on the same mesh.

    python docs/dryfire/dry_fix_superpose.py KEY_DRY KEY_STOP [out.json]

The cam model is linear elastic with the cord directions held at the dry-fire peak pose, so the stress tensor at every
node is sigma = Tp * a + Ts * b. The two cached solves (same mesh, nodes identical) give a and b; any stop setting's
(Tp, Ts) from stop_study2.json is then read without a new solve. A third solve at a new (Tp, Ts) checks the
superposition (the frictionless pin contact is the only non-linearity). Simulated (FE) x simulated (loads).
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
os.environ.setdefault("PX2_CAM_STEP", "docs/dryfire/LeftCam_2026-12-12_trial7.step")
os.environ.setdefault("PX2_CAM_TRIAL", "3.214034,15.996704,4.5,0.6,0.3")

from tools import fe  # noqa: E402
from docs.dryfire import run_cam1212_base as RC  # noqa: E402

LOADS_DRY = (1389.96, 2749.17)
LOADS_STOP = (1119.0, 1574.0)
# (label, Tp, Ts): stop_study2.json runs (p2_sized, EA 222.5 unless stated)
CASES = [
    ("dry b E35", 1389.96, 2749.17),
    ("stop 2000/4 + tip 2000/3, b E35", 1119.0, 1574.0),
    ("stop 2000/4 + tip 2000/3, C E40", 1134.5, 1626.3),
    ("stop 2000/4 + tip 4000/3, b E35", 1015.7, 1341.5),
    ("stop 2000/4 + tip 2000/3, b E35, EA 270.2", 1284.2, 1922.0),
]


def vm(s):
    xx, yy, zz, xy, yz, zx = (s[:, i] for i in range(6))
    return np.sqrt(0.5 * ((xx - yy) ** 2 + (yy - zz) ** 2 + (zz - xx) ** 2) + 3.0 * (xy ** 2 + yz ** 2 + zx ** 2))


def main(k_dry, k_stop, out=None):
    fd, fs = fe.load(k_dry).fields(), fe.load(k_stop).fields()
    assert fd["nodes"].shape == fs["nodes"].shape and np.abs(fd["nodes"] - fs["nodes"]).max() < 1e-9, "meshes differ"
    M = np.array([LOADS_DRY, LOADS_STOP])          # [[Tp, Ts], ...]
    Minv = np.linalg.inv(M)
    sd, ss = fd["stress"].astype(float), fs["stress"].astype(float)
    a = Minv[0, 0] * sd + Minv[0, 1] * ss          # stress per N of Tp
    b = Minv[1, 0] * sd + Minv[1, 1] * ss          # stress per N of Ts
    Xp = RC.B_to_part(fd["nodes"])
    masks = RC.spot_masks(Xp)
    res = {"keys": [k_dry, k_stop], "n_nodes": int(len(Xp)), "cases": {}}
    for lab, tp, ts in CASES:
        v = vm(tp * a + ts * b)
        row = {}
        for k, m in masks.items():
            idx = np.nonzero(m)[0]
            j = int(idx[np.argmax(v[idx])])
            row[k] = dict(vm_MPa=round(float(v[j]), 1), margin=round(503.0 / float(v[j]), 3),
                          at_part=[round(float(x), 2) for x in Xp[j]])
        res["cases"][lab] = dict(Tp_N=tp, Ts_N=ts, spots=row)
        print(lab, tp, ts, " ".join(f"{k}={r['vm_MPa']}" for k, r in row.items()), flush=True)
    if out:
        Path(out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    main(*sys.argv[1:4])
