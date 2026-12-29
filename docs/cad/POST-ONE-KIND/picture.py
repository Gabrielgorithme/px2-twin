"""one_kind.png: the same post's foot on the left and on the right limb's seat, to scale (the pins' play is too small to see). python docs/cad/POST-ONE-KIND/picture.py"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

t = np.linspace(0, 2 * np.pi, 1500)
foot = np.c_[12.35 * np.cos(t), np.minimum(12.35 * np.sin(t), 9.5)]
fig, ax = plt.subplots(1, 2, figsize=(12, 6.8), dpi=100, facecolor="white")
for a, title in zip(ax, ("On the left limb", "On the right limb")):
    a.fill(foot[:, 0], foot[:, 1], fc="#e4e8ee", ec="#445", lw=1.6)
    a.add_patch(Circle((0, 0), 2.55, fc="white", ec="#445", lw=1.4))
    for s in (-7.5, 7.5):
        a.add_patch(Circle((s, 2), 2.52, fc="white", ec="#445", lw=1.4))
        a.add_patch(Circle((s, 2), 2.5, fc="#e8a33d", ec="none", zorder=3))
        a.plot([s, s], [-0.8, -14.6], color="#667", lw=0.8)
    a.plot([0, 0], [-2.8, -14.6], color="#667", lw=0.8)
    for x in (-7.5, 0):
        a.annotate("", (x, -14), (x + 7.5, -14), arrowprops=dict(arrowstyle="<->", color="#333"))
        a.text(x + 3.75, -13.6, "7.5", ha="center", fontsize=16, weight="bold")
    a.set_title(title, fontsize=15, pad=4)
    a.text(0, 10.4, "limb", ha="center", fontsize=12)
    a.set_xlim(-14.5, 14.5)
    a.set_ylim(-17, 13)
    a.set_aspect("equal")
    a.axis("off")
fig.suptitle("Same post, left or right: both pin holes are alike", fontsize=20, weight="bold", color="#1a7f37", y=0.975)
fig.text(0.5, 0.02, "Foot of the limb post seen from below. Orange: the two steel pins in the riser.", ha="center", fontsize=13)
fig.subplots_adjust(0.01, 0.06, 0.99, 0.85, 0.02)
fig.savefig(Path(__file__).with_name("one_kind.png"))
