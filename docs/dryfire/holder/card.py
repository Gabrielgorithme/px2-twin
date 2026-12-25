"""HOLDER-SLIP: the picture for Gabriel: the rear limb holder cut through its three screws, today and proposed (1 mm thicker, 1 mm longer in
front, end round R2 instead of R5), one above the other at the same scale.

    python -m docs.dryfire.holder.card     -> docs/cards/HOLDER-SLIP_edge.png"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

from docs.dryfire.holder import model as M  # noqa: E402

BLUE, GREY, RISER = "#6d9eeb", "#8a8f98", "#c9ced6"


def view(a, r, top, front, title):
    """Section at z = 0 (x = along the limb, y = out of the riser); top = outer face, the screw seats 1 mm below."""
    seat = top - 1
    a.add_patch(Polygon([[-58, 4], [-28, 4], [-26.4, 2.5], [-19, 0.3], [-19, -3.5], [-58, -3.5]], color=RISER))
    t = np.linspace(np.pi, np.pi / 2, 40)
    body = np.r_[[[-61, 0.15]], np.c_[-61 + r + r * np.cos(t), top - r + r * np.sin(t)], [[front, top], [front, 4], [-58, 4], [-58, -0.85], [-59, -1.85]]]
    a.add_patch(Polygon(body, color=BLUE))
    for x in M.SCREWS.values():
        a.add_patch(Rectangle((x - 3.75, seat), 7.5 + (x == M.SCREWS["front"]), 6, color="white"))      # the counterbore; the front one is open ahead
        a.add_patch(Rectangle((x - 2.05, 4), 4.1, seat - 3.99, color="white"))
        a.add_patch(Rectangle((x - 3.5, seat), 7, 4, color=GREY))
        a.add_patch(Rectangle((x - 2, seat - 8), 4, 8, color=GREY))
    a.text(-49, -2.8, "riser", ha="center", fontsize=14)
    a.text(-59.5, 2.0, "holder", ha="center", va="center", rotation=90, color="white", fontsize=12)
    a.set(xlim=(-74, -11), ylim=(-4, 14.5), aspect="equal")
    a.axis("off")
    a.text(-74, 13, title, fontsize=20, va="top")


def main():
    fig, ax = plt.subplots(2, 1, figsize=(12, 8.2), dpi=100, facecolor="white")
    view(ax[0], 5.0, 7.5, -28.0, "Today")
    view(ax[1], 2.0, 8.5, -27.0, "Proposed")
    red, green = dict(color="#b3261e", fontsize=15), dict(color="#1b6e3c", fontsize=15)
    arrow = lambda c: dict(arrowstyle="->", color=c["color"], lw=2)  # noqa: E731
    ax[0].annotate("thin edge", (-58.6, 6.7), (-73.5, 7.0), arrowprops=arrow(red), **red)
    ax[0].annotate("thin wall", (-28.6, 5.3), (-22.5, 7.5), arrowprops=arrow(red), **red)
    ax[1].annotate("1 mm thicker", (-59.4, 8.4), (-74, 7.4), arrowprops=arrow(green), **green)
    ax[1].annotate("1 mm longer", (-27.4, 6.0), (-22.5, 8.5), arrowprops=arrow(green), **green)
    fig.suptitle("Rear limb holder: more metal where a dry fire bends it", fontsize=21)
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93, hspace=0.02)
    fig.savefig(M.ROOT / "docs/cards/HOLDER-SLIP_edge.png", facecolor="white")


if __name__ == "__main__":
    main()
