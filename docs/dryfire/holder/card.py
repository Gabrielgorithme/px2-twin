"""HOLDER-SLIP: the picture for Gabriel: rear edge of the limb holder, today (R5) and proposed (R2), cut through the rear screw.

    python -m docs.dryfire.holder.card     -> docs/cards/HOLDER-SLIP_edge.png"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from docs.dryfire.holder import model as M  # noqa: E402


def outline(r):
    """Section of the holder behind the rear screw (x = s, y = n), z = 0."""
    t = np.linspace(np.pi, np.pi / 2, 40)
    arc = np.c_[-61 + r + r * np.cos(t), 7.5 - r + r * np.sin(t)]
    xb = -54.5 - 3.75
    if -61 + r > xb:                                                   # the counterbore cuts into the round
        arc = arc[arc[:, 0] < xb]
        top = [[xb, 7.5 - r + np.sqrt(r * r - (xb + 61 - r) ** 2)]]
    else:
        top = [[xb, 7.5]]
    return np.r_[[[-61, 0.15]], arc, top, [[xb, 6.5], [-56.55, 6.5], [-56.55, 4], [-58, 4], [-58, -0.85], [-59, -1.85]]]


def main():
    fig, ax = plt.subplots(1, 2, figsize=(12, 6.2), dpi=100, facecolor="white")
    for a, r, t in ((ax[0], 5.0, "Today"), (ax[1], 2.0, "Proposed")):
        a.add_patch(Polygon([[-58, 4], [-46, 4], [-46, -3.5], [-58, -3.5]], color="#c9ced6"))
        a.add_patch(Polygon([[-52.45, 4], [-47, 4], [-47, 7.5], [-50.75, 7.5], [-50.75, 6.5], [-52.45, 6.5]], color="#6d9eeb"))
        a.add_patch(Polygon(outline(r), color="#6d9eeb"))
        a.add_patch(Polygon([[-56.45, -1.5], [-52.45, -1.5], [-52.45, 6.5], [-50.95, 6.5], [-50.95, 10.5], [-57.95, 10.5], [-57.95, 6.5], [-56.45, 6.5]], color="#8a8f98"))
        a.text(-54.45, 8.5, "screw", ha="center", va="center", color="white", fontsize=15)
        a.text(-51, -2.3, "riser", ha="center", fontsize=15)
        a.set(xlim=(-63.5, -46), ylim=(-4, 13), aspect="equal")
        a.axis("off")
        a.set_title(t, fontsize=20)
    ax[0].annotate("thin edge:\nbends a little for good", (-58.4, 6.9), (-63.3, 11.4), fontsize=15, color="#b3261e", arrowprops=dict(arrowstyle="->", color="#b3261e", lw=2))
    ax[1].annotate("fuller edge", (-59.4, 7.4), (-63.3, 11.4), fontsize=15, color="#1b6e3c", arrowprops=dict(arrowstyle="->", color="#1b6e3c", lw=2))
    fig.suptitle("Rear limb holder: leave more metal behind the last screw", fontsize=22)
    fig.savefig(M.ROOT / "docs/cards/HOLDER-SLIP_edge.png", facecolor="white")


if __name__ == "__main__":
    main()
