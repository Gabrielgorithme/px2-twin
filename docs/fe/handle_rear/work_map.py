"""HANDLE-REAR-LOOK step 1: what the bow piece's outer ends carry, read from HANDLE-LOOK's saved solves (no new solve) -> work_map.json. simulated, one density.
Part axes: x out of the bow's face, y sideways, z up along the face from the middle M6; MPa von Mises at the nodes of the bow piece.  Run: python docs/fe/handle_rear/work_map.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402

a = np.radians(23.227)
FN, FS, C0 = np.array([-np.cos(a), np.sin(a)]), np.array([np.sin(a), np.cos(a)]), np.array([-309.0411, 15.6463 - 21])
REGION = {"outer end, low (|y| over 10, z under -7)": lambda x, y, z: (y > 10) & (z < -7),
          "its lowest 5 mm (|y| over 10, z under -11.7)": lambda x, y, z: (y > 10) & (z < -11.7),
          "outer strip beside the screw (|y| over 18)": lambda x, y, z: (y > 18) & (z > -7),
          "round the outer screw (|y| over 10, z over -7)": lambda x, y, z: (y > 10) & (z > -7),
          "whole piece": lambda x, y, z: y > -99}
saved = json.loads((ROOT / "docs/fe/handle_look/fe.json").read_text(encoding="utf-8"))
out = {"label": "simulated, one density, HANDLE-LOOK's saved solves; limit 460 MPa", "unit": "MPa: highest, median"}
for n, r in saved.items():
    if not isinstance(r, dict) or "key" not in r:
        continue
    try:
        q = fe.load(r["key"]).fields()
    except Exception as e:  # noqa: BLE001
        out[n] = "not in this PC's cache: " + str(e)[:80]
        continue
    i = np.unique(q["tets"][np.asarray(q["body"]) == 0] if "body" in q else q["tets"])
    p, v = q["nodes"][i], q["vm"][i]
    x, y, z = (p[:, [0, 2]] - C0) @ FN, np.abs(p[:, 1]), (p[:, [0, 2]] - C0) @ FS
    out[n] = {k: [round(float(v[m].max()), 1), round(float(np.median(v[m])), 1)] for k, f in REGION.items() if (m := f(x, y, z)).any()}
(HERE / "work_map.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
