"""HOLDER-SLIP: the picture for Gabriel: rear edge of the limb holder, today and proposed (1 mm thicker, end round R2 instead of R5), cut through the rear screw.

    python -m docs.dryfire.holder.card     -> docs/cards/HOLDER-SLIP_edge.png"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from docs.dryfire.holder import model as M  # noqa: E402


def outline(r, top):
    """Section of the holder behind the rear screw (x = s, y = n), z = 0; top = its outer face, the counterbore floor 1 mm below."""
    t = np.linspace(np.pi, np.pi / 2, 40)
    arc = np.c_[-61 + r + r * np.cos(t), top - r + r * np.sin(t)]
    xb = -54.5 - 3.75
    if -61 + r > xb:                                                   # the counterbore cuts into the round
        arc = arc[arc[:, 0] < xb]
        end = [[xb, top - r + np.sqrt(r * r - (xb + 61 - r) ** 2)]]
    else:
        end = [[xb, top]]
    return np.r_[[[-61, 0.15]], arc, end, [[xb, top - 1], [-56.55, top - 1], [-56.55, 4], [-58, 4], [-58, -0.85], [-59, -1.85]]]


def main():
    fig, ax = plt.subplots(1, 2, figsize=(12, 6.2), dpi=100, facecolor="white")
    for a, r, top, t in ((ax[0], 5.0, 7.5, "Today"), (ax[1], 2.0, 8.5, "Proposed")):
        f = top - 1
        a.add_patch(Polygon([[-58, 4], [-46, 4], [-46, -3.5], [-58, -3.5]], color="#c9ced6"))
        a.add_patch(Polygon([[-52.45, 4], [-47, 4], [-47, top], [-50.75, top], [-50.75, f], [-52.45, f]], color="#6d9eeb"))
        a.add_patch(Polygon(outline(r, top), color="#6d9eeb"))
        a.add_patch(Polygon([[-56.45, f - 8], [-52.45, f - 8], [-52.45, f], [-50.95, f], [-50.95, f + 4], [-57.95, f + 4], [-57.95, f], [-56.45, f]], color="#8a8f98"))
        a.text(-54.45, f + 2, "screw", ha="center", va="center", color="white", fontsize=15)
        a.text(-49.6, -2.3, "riser", ha="center", fontsize=15)
        a.text(-59.4, 2.2, "holder", ha="center", va="center", rotation=90, color="white", fontsize=15)
        a.set(xlim=(-65.5, -46), ylim=(-4, 14.5), aspect="equal")
        a.axis("off")
        a.set_title(t, fontsize=20)
    ax[0].annotate("thin edge: stays bent\nafter a dry fire", (-58.4, 6.9), (-65.3, 11.8), fontsize=15, color="#b3261e", arrowprops=dict(arrowstyle="->", color="#b3261e", lw=2))
    ax[1].annotate("1 mm thicker,\nfuller end", (-59.3, 8.45), (-65.3, 12.2), fontsize=15, color="#1b6e3c", arrowprops=dict(arrowstyle="->", color="#1b6e3c", lw=2))
    fig.suptitle("Rear limb holder: 1 mm more metal so a dry fire doesn't bend it", fontsize=21)
    fig.savefig(M.ROOT / "docs/cards/HOLDER-SLIP_edge.png", facecolor="white")


if __name__ == "__main__":
    main()
