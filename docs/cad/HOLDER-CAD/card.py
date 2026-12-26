"""HOLDER-CAD: old against new, the rear limb holder cut along its middle (sizes from the saved CAD, x along the limb, y out of the riser, mm).

    python docs/cad/HOLDER-CAD/card.py   -> old_new.png"""
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

BLUE, STEEL, RISER, PIN = "#6d9eeb", "#8a8f98", "#d3d7de", "#f3c14b"


def screw(a, x, seat, hole, ahead):
    a.add_patch(Rectangle((x - 3.75, seat), 7.5 + 2 * ahead, 6, color="white"))                         # head pocket; the front one is open ahead
    a.add_patch(Rectangle((x - hole / 2, 4), hole, seat - 3.99, color="white"))
    a.add_patch(Rectangle((x - 3.5, seat), 7, 4, color=STEEL))
    a.add_patch(Rectangle((x - 2, seat - 8), 4, 8, color=STEEL))


def view(a, r, top, front, title, pin):
    a.add_patch(Polygon([[-58, 4], [-28, 4], [-26.4, 2.5], [-19, 0.3], [-19, -3.5], [-58, -3.5]], color=RISER))
    t = np.linspace(np.pi, np.pi / 2, 40)
    a.add_patch(Polygon(np.r_[[[-61, 0.15]], np.c_[-61 + r + r * np.cos(t), top - r + r * np.sin(t)], [[front, top], [front, 4], [-58, 4], [-58, -0.85], [-59, -1.85]]], color=BLUE))
    for x in (-54.5, -31.5) if pin else (-54.5, -43.0, -31.5):
        screw(a, x, top - 1, 4.3 if pin else 4.1, x == -31.5)
    if pin:
        c = 0.43
        a.add_patch(Polygon([[-47, 8.3 - 1.6], [-47 + c, 8.3], [-39 - c, 8.3], [-39, 6.7], [-39, -2.1], [-39 - c, -3.7], [-47 + c, -3.7], [-47, -2.1]], fc=PIN, ec="#6b4e00", lw=1.5))
        a.text(-43, 2.3, "steel\npin", ha="center", va="center", fontsize=13, color="#4a3600")
    a.text(-23.5, -2.4, "riser", ha="center", fontsize=14)
    a.set(xlim=(-76, -9), ylim=(-4.6, 14.6), aspect="equal")
    a.axis("off")
    a.text(-76, 13.6, title, fontsize=21, va="top", weight="bold", color="#2f7d4f" if pin else "#b5483a")


fig, ax = plt.subplots(2, 1, figsize=(12, 8.4), dpi=100, facecolor="white")
view(ax[0], 5.0, 7.5, -28.0, "Old: 3 screws", False)
view(ax[1], 2.0, 8.5, -27.0, "New: 2 screws and a pin", True)
g = dict(color="#1b6e3c", fontsize=15)
arr = dict(arrowstyle="->", color="#1b6e3c", lw=2)
ax[1].annotate("1 mm thicker,\nsquarer end", (-60.6, 7.6), (-75.5, 5.6), arrowprops=arr, **g)
ax[1].annotate("1 mm longer", (-27.0, 5.6), (-21.5, 9.0), arrowprops=arr, **g)
fig.suptitle("Rear limb holder: a steel pin takes the pull, the screws only clamp", fontsize=21)
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.93, hspace=0.02)
fig.savefig(Path(__file__).with_name("old_new.png"), facecolor="white")
