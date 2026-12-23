"""Old against new outline of the +y wing (section of the two STEPs at z 14), for Gabriel.
    python -m docs.tens_resolve.slot_nose.picture <old.step> <new.step> <out.png>"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.path import Path as P  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402

from docs.tens_resolve.slot_nose.clearance import surface  # noqa: E402


def outline(step):
    s = surface(step, 0.5).section([0, 0, 1], [0, 0, 14.0])
    v, c = [], []
    for q in s.discrete:
        q = np.asarray(q)[:, :2]
        if q[:, 1].max() > 20:
            v += [q]
            c += [P.MOVETO] + [P.LINETO] * (len(q) - 2) + [P.CLOSEPOLY]
    return P(np.vstack(v), c)


def main(old, new, out):
    a, b = outline(old), outline(new)
    f, ax = plt.subplots(figsize=(12, 9), dpi=100)
    ax.add_patch(PathPatch(b, fc="#f28e2b", ec="#b85c00", lw=2.5))
    ax.add_patch(PathPatch(a, fc="#c9ced6", ec="#5b6472", lw=1.5))
    ax.set_xlim(-216, -168)
    ax.set_ylim(18, 53)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(-196.2, 39.6, "knob slot\n(not changed)", ha="center", va="center", fontsize=15, color="#333")
    ax.text(-206, 30, "old part", fontsize=20, color="#333", ha="center")
    ax.annotate("added metal\n2.5 mm wider", (-180.7, 41.0), (-174.2, 47.5), fontsize=20, color="#b85c00", ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color="#b85c00", lw=2))
    f.suptitle("Tensioner: a wider nose, so a dry fire no longer bends it", fontsize=23, y=0.95)
    f.text(0.5, 0.05, "28 % less stress at the slot's edge", fontsize=26, ha="center", weight="bold", color="#222")
    f.savefig(out, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:])
