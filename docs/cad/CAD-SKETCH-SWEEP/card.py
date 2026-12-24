"""The before / after picture: the plate's edge by the nut stop pin, from the sketch coordinates of fold_midplate2.py (same on the outer plates)."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GREY, BLUE, RED, INK = "#d9dde2", "#1769aa", "#c0392b", "#222222"
C, R = (-22.4, 43.8867), 3.0


def arc(c, r, a, b, way):
    t0, t1 = (math.atan2(p[1] - c[1], p[0] - c[0]) for p in (a, b))
    if way == "ccw" and t1 < t0:
        t1 += 2 * math.pi
    if way == "cw" and t1 > t0:
        t1 -= 2 * math.pi
    return [(c[0] + r * math.cos(t0 + (t1 - t0) * i / 60), c[1] + r * math.sin(t0 + (t1 - t0) * i / 60)) for i in range(61)]


J1, J2, J3, F2, F1 = (-19.7, 38.407803), (-22.101922, 40.436608), (-22.855346, 40.921458), (-23.643902, 46.616665), (-23, 47.617652)
edge = ([(-17.6, 33.5), (-17.6, 35.2)] + arc((-21.1, 35.2), 3.5, (-17.6, 35.2), J1, "ccw") + arc((-17.5, 43.448636), 5.5, J1, J2, "cw")
        + arc((-23.022307, 39.834203), 1.1, J2, J3, "ccw") + arc(C, R, J3, F2, "cw") + arc((-24.1, 47.617652), 1.1, F2, F1, "ccw") + [(-23, 52)])
fig, axs = plt.subplots(1, 2, figsize=(12, 7.2), dpi=100, facecolor="white")
for ax, new in zip(axs, (False, True)):
    ax.fill(*zip(*(edge + [(-11, 52), (-11, 33.5)])), color=GREY, lw=0)
    if new:
        ax.plot(*zip(*edge), color=BLUE, lw=4, solid_capstyle="round")
        ax.annotate("set it here:\nR 3 mm", (C[0] - 2.9, C[1] + 0.6), (-30.8, 49.3), fontsize=15, color=BLUE, weight="bold",
                    arrowprops=dict(arrowstyle="->", color=BLUE, lw=2))
    else:
        ax.plot([-17.6, -17.6, -23, -23], [33.5, 38.7, 38.7, 52], color=INK, lw=3)
        t = [2 * math.pi * i / 90 for i in range(91)]
        ax.plot([C[0] + R * math.cos(x) for x in t], [C[1] + R * math.sin(x) for x in t], color=RED, lw=3, ls="--")
        ax.annotate("bump and rounds\nadded on top", (C[0] - 2.9, C[1] + 0.6), (-30.8, 49.3), fontsize=15, color=RED, weight="bold",
                    arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    ax.set_title("Now: one outline" if new else "Before: square outline + add-ons", fontsize=18, color=INK, pad=10)
    ax.set_xlim(-31, -11)
    ax.set_ylim(33.5, 52)
    ax.set_aspect("equal")
    ax.axis("off")
fig.suptitle("Slider plates: same shape, now drawn in the original sketch", fontsize=21, weight="bold", color=INK, y=0.98)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig("docs/cards/CAD-SKETCH-SWEEP_plate_outline.png", facecolor="white")
