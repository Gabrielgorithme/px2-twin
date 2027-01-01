"""sections across the handle at given x (y right, z up), several shapes: cross.py OUT names x[,x]"""
import sys
sys.path.insert(0, "docs/handles/rear")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sheet import scene_of
from view import color

ns, xs = sys.argv[2].split(","), [float(v) for v in sys.argv[3].split(",")]
fig, ax = plt.subplots(len(ns), len(xs), figsize=(6.2 * len(xs), 6.2 * len(ns)), squeeze=False)
for r, n in zip(ax, ns):
    o = scene_of(n)
    for a, x in zip(r, xs):
        for k, m in o.items():
            b = m.bounds
            if b[0] > x or b[1] < x or b[3] < 0 or b[2] > 30 or b[4] > 20 or b[5] < -22:
                continue
            s = m.slice(normal=(1, 0, 0), origin=(x + 1e-4, 0, 0))
            if not s.n_points:
                continue
            L = s.lines.reshape(-1, 3)[:, 1:]
            P = s.points[:, [1, 2]]
            a.plot(*np.stack([P[L[:, 0]], P[L[:, 1]], np.full((len(L), 2), np.nan)], 1).reshape(-1, 2).T, color=color(k, True), lw=2)
            i = np.argmax(P[:, 0])
            if 0 < P[i, 0] < 26 and -22 < P[i, 1] < 16:
                a.text(*P[i], k.replace("Handle", "").split("#")[0], fontsize=7)
        a.set_xlim(0, 27); a.set_ylim(-20, 14); a.set_aspect("equal"); a.grid(alpha=.3); a.set_title(f"{n} x {x}")
plt.tight_layout()
plt.savefig(sys.argv[1], dpi=55)
