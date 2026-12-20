"""CAM-H1-OVAL: outline picture, today's round H1 boss against the oval (cable layer, part frame, seen from the cable
side's opposite, i.e. part +z up, as Sketch9 is drawn).  python docs/cam_h1_oval/outline_plot.py"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

H1 = np.array([-8.1149, 21.3320])
L = 4.0
U = np.array([math.cos(math.radians(82)), math.sin(math.radians(82))])
C2 = H1 + L * U


def arc(c, r, a0, a1, n=200):
    t = np.radians(np.linspace(a0, a1, n))
    return c[0] + r * np.cos(t), c[1] + r * np.sin(t)


def stadium(r):
    x1, y1 = arc(H1, r, 172, 352)
    x2, y2 = arc(C2, r, -8, 172)
    return np.r_[x1, x2, x1[:1]], np.r_[y1, y2, y1[:1]]


fig, ax = plt.subplots(figsize=(12, 9), dpi=100)
# plate (lobe) outline near H1, Sketch9: R8 arc -21.8..132.1 deg, the lobe wall and the line to the R6
x, y = arc(H1, 8.0, -21.8, 132.1)
ax.plot(x, y, color="#555", lw=2.0, label="plate (string side) outline: unchanged, string groove round it")
ax.plot([-0.687, -6.617], [18.362, 3.531], color="#555", lw=2.0)
ax.plot([-13.476, -22.0], [27.27, 19.6], color="#555", lw=2.0)
x, y = arc(np.array([0.0, 0.0]), 11.0, 60, 140)
ax.plot(x, y, color="#999", lw=1.5, ls="--", label="hub cable disc R11 (cable layer)")
# bosses
x, y = arc(H1, 8.0, 0, 360)
ax.plot(x, y, color="#1f5fbf", lw=2.5, label="today: round boss R8 (cable layer)")
x, y = stadium(8.0)
ax.plot(x, y, color="#d0501f", lw=2.5, label=f"oval: stretched {L:.1f} mm away from the cable pull")
x, y = stadium(6.5)
ax.plot(x, y, color="#d0501f", lw=1.0, ls=":", label="oval loop seat floor (6.5 from the axis)")
x, y = arc(H1, 3.5, 0, 360)
ax.fill(x, y, color="#ddd", zorder=0)
ax.plot(x, y, color="#777", lw=1.0)
ax.text(H1[0], H1[1], "Ø7 fixture\nhole (kept)", ha="center", va="center", fontsize=8)
# cable pull and string departure
ua = np.array([math.cos(math.radians(-98)), math.sin(math.radians(-98))])
ax.annotate("", xy=H1 + 11.0 * ua, xytext=H1 + 5.0 * ua,
            arrowprops=dict(arrowstyle="->", color="#2a8a2a", lw=2))
ax.text(-10.0, 10.6, "cable pull\n(to the hub)", color="#2a8a2a", fontsize=9, ha="right")
p = H1 + 7.84 * np.array([math.cos(math.radians(86.4)), math.sin(math.radians(86.4))])
d = np.array([math.sin(math.radians(86.4)), -math.cos(math.radians(86.4))])
ax.plot([p[0], p[0] + 9 * d[0]], [p[1], p[1] + 9 * d[1]], color="#7a3fa0", lw=2)
ax.text(p[0] + 4, p[1] + 0.6, "string leaves the plate's R8 here at the shot (86°):\na full-height oval would move it",
        color="#7a3fa0", fontsize=9)
ax.plot(*(H1 + np.array([[0, 0], [0, 0]])), "k+")
ax.text(-5.9, 13.0, "H1 root R0.5\n(hot spot, near side,\nunchanged)", fontsize=9, color="#1f5fbf")
ax.plot([-5.70], [13.34], "o", color="#1f5fbf")
ax.set_aspect("equal")
ax.set_xlim(-22, 8)
ax.set_ylim(9, 36)
ax.set_xlabel("part x (mm), axle at (0, 0)")
ax.set_ylabel("part y (mm)")
ax.set_title("LeftCam H1 cable boss: today (round R8) vs oval trial (cable layer only)")
ax.legend(loc="upper left", fontsize=8.5, framealpha=0.95)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(Path(__file__).parent / "outline_round_vs_oval.png")
print("ok")
