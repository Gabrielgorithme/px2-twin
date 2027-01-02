"""PLATE-BAR-FIT: least gap between the cable bar and the middle plates' top edge, both sides, before and after the redraw -> gap.json (from slice.py's cuts).
The plate is 2 mm thick there, |y| 5.5 to 7.5, with straight walls: gap to its outline, and sideways to its faces. Negative = depth inside the plate."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE, S = Path(__file__).resolve().parent, Path(__file__).resolve().parents[3] / "scratch/pbf"
B = np.vstack([np.load(f) for f in sorted(S.glob("bar_[+-]?.??.npy"))])
B = B[(B[:, 0] > -249) & (B[:, 0] < -199)]
dy = np.maximum(0, np.maximum(5.5 - abs(B[:, 1]), abs(B[:, 1]) - 7.5))


def top(n):
    q = np.load(S / f"plate_{n}_+6.50.npy")[:, [0, 2]]
    hole = ((abs(q[:, 0] + 216) < 1.5) & (q[:, 1] < 14.3)) | ((q[:, 0] > -213) & (q[:, 1] < 14.5))
    q = q[(q[:, 0] > -249.01) & (q[:, 0] < -195.3) & (q[:, 1] > 12.99) & ~hole]
    q = q[np.argsort(q[:, 0])]
    x = np.linspace(-249, -199, 40000)
    return np.c_[x, np.interp(x, q[:, 0], q[:, 1])]


out = {"_label": "from CAD, mm; negative: inside the plate"}
for n in ("before", "after"):
    Q = top(n)
    d = cKDTree(Q).query(B[:, [0, 2]])[0]
    ins = B[:, 2] < np.interp(B[:, 0], Q[:, 0], Q[:, 1])
    g = np.where(ins, np.where(dy > 0, dy, -d), np.hypot(d, dy))
    for s, side in ((1, "left"), (-1, "right")):
        m = B[:, 1] * s > 0
        k = g[m].argmin()
        out[f"{n}, {side}"] = {"least": round(float(g[m][k]), 3), "at_B": B[m][k].round(2).tolist(),
                               "by x": {f"{a} to {b}": round(float(g[m & (B[:, 0] >= a) & (B[:, 0] < b)].min()), 3) for a, b in ((-249, -230), (-230, -227), (-227, -222.6), (-222.6, -210), (-210, -199))}}
    q = Q[(Q[:, 0] > -247) & (Q[:, 0] < -211)][::10]                                  # the widest place: from the plate's edge to the bar, within its 2 mm
    w = cKDTree(B[(dy == 0) & (B[:, 1] > 0)][:, [0, 2]]).query(q)[0]
    wide = q[w > 0.35]
    out[f"{n}, widest"] = {"gap": round(float(w.max()), 3), "at_Bx_Bz": q[w.argmax()].round(2).tolist(), "over 0.35, Bx": [round(float(wide[:, 0].min()), 1), round(float(wide[:, 0].max()), 1)]}
print(json.dumps(out, indent=1))
(HERE / "gap.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
