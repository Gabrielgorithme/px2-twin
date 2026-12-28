"""way_round.png: the riser's two pins behind the foot of the right post and of a wrong one, to scale. python docs/cad/POST-WAY-ROUND/picture.py"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

t = np.linspace(0, 2 * np.pi, 1500)
foot = np.c_[12.35 * np.cos(t), np.minimum(12.35 * np.sin(t), 9.5)]
fig, ax = plt.subplots(1, 2, figsize=(12, 7.2), dpi=100, facecolor="white")
for a, k, title, c in ((ax[0], 1, "Right post: goes on, lies flat", "#1a7f37"), (ax[1], -1, "Post of the other side: both pins miss,\nit stays about 4 mm up", "#c62828")):
    a.fill(foot[:, 0], foot[:, 1], fc="#e4e8ee", ec="#445", lw=1.6)
    a.add_patch(Circle((0, 0), 2.55, fc="white", ec="#445", lw=1.4))
    for s, d in ((7.5 * k, 5.025), (-7.0 * k, 5.06)):
        hole = Circle((s, 2), d / 2, fc="white", ec="#445", lw=1.4)
        a.add_patch(hole)
    for s, near in ((7.5, 7.0), (-7.0, -7.5)):
        a.add_patch(Circle((s, 2), 2.5, fc="#c62828" if k < 0 else "#e8a33d", ec="none", zorder=3))
        if k < 0:                                     # what lies inside the hole is fine, the rest hits metal
            ok = Circle((s, 2), 2.5, fc="#e8a33d", ec="none", zorder=4)
            a.add_patch(ok)
            ok.set_clip_path(Circle((near, 2), 2.53, transform=a.transData))
    a.set_title(title, fontsize=15, color=c, pad=8)
    a.set_xlim(-14.5, 14.5)
    a.set_ylim(-18.5, 13)
    a.set_aspect("equal")
    a.axis("off")
a = ax[0]
for x in (-7.0, 0, 7.5):
    a.plot([x, x], [-0.8 if x else -2.8, -14.6], color="#667", lw=0.8)
for x0, x1, s in ((-7.0, 0, "7.0"), (0, 7.5, "7.5")):
    a.annotate("", (x0, -14), (x1, -14), arrowprops=dict(arrowstyle="<->", color="#333"))
    a.text((x0 + x1) / 2, -13.6, s, ha="center", fontsize=15, weight="bold")
a.text(7.5, -16.6, "limb's tip side\nsnug hole", ha="center", va="center", fontsize=12)
a.text(-7.0, -16.6, "other side\nlooser hole", ha="center", va="center", fontsize=12)
a.text(0, 10.4, "limb", ha="center", fontsize=12)
ax[1].text(0, -14.6, "red: where pin and metal collide", ha="center", fontsize=13, color="#c62828")
fig.subplots_adjust(0.01, 0.0, 0.99, 0.9, 0.02)
fig.savefig(Path(__file__).with_name("way_round.png"))
