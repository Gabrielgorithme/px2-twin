"""LEVER-LAND's one picture for Gabriel: the body at rest and at the top of its jump after a let-go, true scale. Needs the body of land.py (about 2 min)."""
import sys
from pathlib import Path

import matplotlib
import matplotlib.collections
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import land as A  # noqa: E402


def edges(T):
    e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return u[c == 1]


def main(B=None):
    B = B or A.body()
    o = A.land(B, energy=1.25, T=3.6e-3)
    X, T = B["M_"]["out"]
    i = B["off"]["out"]
    up = 2 * B["touch"]["mid"][0][-20] + 1
    q = o["q"][(o["q"] @ B["P"][up]).argmax()]
    u = (B["P"] @ q).reshape(-1, 2)[i:i + len(X)]
    f, ax = plt.subplots(figsize=(12, 4.6), dpi=100)
    e = edges(T)
    for P, c, w, z in ((X, "#9aa3ad", 1.4, 1), (X + u, "#1f5fbf", 2.0, 2)):
        s = np.stack([P[e[:, 0]], P[e[:, 1]]], 1)
        ax.add_collection(matplotlib.collections.LineCollection(s, colors=c, linewidths=w, zorder=z))
    for c in ((-15.5, 8.85), (-165.8, 15.06)):
        j = np.hypot(*(X - c).T).argmin()
        ax.add_patch(plt.Circle(X[j] + u[j], 4, fill=False, color="#d62728", lw=3, zorder=4))
    ax.text(-90, 47, "Let go of the lever after cocking: the front of the body\njumps up 6 to 7 mm and may stay bent", ha="center", va="center", fontsize=19, weight="bold")
    ax.text(-90, -21, "grey: at rest     blue: at the top of the jump     red: about 1.3 times what the plates can take", ha="center", fontsize=13)
    ax.annotate("lever hits here", (-7, 0), (-45, -13), fontsize=13, va="center", arrowprops=dict(arrowstyle="->", lw=2))
    ax.set_xlim(-275, 25)
    ax.set_ylim(-26, 58)
    ax.set_aspect("equal")
    ax.axis("off")
    f.tight_layout()
    f.savefig(HERE.parents[2] / "docs/cards/LEVER-LAND_jump.png")


if __name__ == "__main__":
    main()
