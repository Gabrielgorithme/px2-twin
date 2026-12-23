"""CAM-DRYPROOF: what the bond round the 4 mm steel core has to carry in the dry fire (read from the cached d12core solve).
Shear and normal traction on the core's skin, nodal stress (tractions are continuous across a bonded joint, so the mean of both sides is
fair). -> core_bond.json     python -m docs.cam_dryproof.core_bond
"""
import json
from pathlib import Path

import numpy as np

from docs.cam_stronger import run_fe as R
from docs.cam_dryproof.shapes import POST
from docs.fe.cam.cam_geom import R_PART_TO_B
from tools.fe.case import settings

HERE = Path(__file__).resolve().parent
fe = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["d12core_own_fine"]
with np.load(settings()["cache"] / fe["key"] / "fields.npz") as z:
    X, s = R.B_to_part(z["nodes"]), z["stress"]
r = X[:, :2] - POST
m = (np.abs(np.hypot(*r.T) - 2.0) < 2e-3) & (np.abs(X[:, 2]) < 4.0)
n = np.c_[r[m] / 2.0, np.zeros(m.sum())] @ np.array(R_PART_TO_B)[:3, :3].T
S = s[m][:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)
t = np.einsum("nij,nj->ni", S, n)
sn = (t * n).sum(1)
sh = np.sqrt(np.maximum((t * t).sum(1) - sn ** 2, 0))
Z = X[m][:, 2]
out = dict(key=fe["key"], nodes=int(m.sum()), label="simulated, one density, perfect bond", bands={})
for a, b in ((-4, 0), (0, 0.6), (0.6, 3.6), (3.6, 4)):
    k = (Z >= a) & (Z < b)
    out["bands"][f"z {a} to {b}"] = dict(shear_max_MPa=round(float(sh[k].max()), 1), shear_p90=round(float(np.percentile(sh[k], 90)), 1), shear_mean=round(float(sh[k].mean()), 1),
                                         pull_max_MPa=round(float(sn[k].max()), 1), pull_mean=round(float(sn[k].mean()), 1))
(HERE / "core_bond.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
