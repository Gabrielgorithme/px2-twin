"""The one picture for Gabriel's question: a cut through one limb clamp along the axle, the dent at the axle's inner end.
The metal is drawn from the bore's real sizes; the dent is drawn 30 times deeper than it is, and says so.

    python -m docs.dryfire.clamp_bore.card <dent in mm>     -> docs/cards/CLAMP-BORE.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

dent = float(sys.argv[1])
fig, ax = plt.subplots(figsize=(12, 7.2), dpi=100)
fig.subplots_adjust(0.02, 0.02, 0.98, 0.88)
AL, ST, RED = "#cfd5da", "#7d8790", "#d62f2f"
ax.fill([0, 13, 13, 0], [3, 3, 8.2, 8.2], AL)                       # clamp above the axle
ax.fill([8.5, 13, 13, 8.5], [-3, -3, 3, 3], AL)                      # end wall of the bore
ax.fill([0, 8, 8, 0], [-8.2, -8.2, -3, -3], "#e1e5e8")               # cap
z = np.linspace(4.2, 8.3, 60)
d = 30 * dent * np.clip((z - 4.2) / 3.2, 0, 1) ** 1.5
ax.fill_between(z, 3, 3 + d, color="white")
ax.fill_between(z, 3 + d, 3 + d + 0.35, color=RED, lw=0)
ax.fill([-5, 7.9, 7.9, -5], [-2.97, -2.97, 2.97, 2.97], ST)
ax.text(1.2, 0, "axle", color="white", fontsize=24, va="center")
ax.text(1.0, 6.6, "limb clamp", color="#333", fontsize=22, va="center")
ax.text(1.0, -6.0, "clamp cap", color="#555", fontsize=20, va="center")
ax.annotate(f"dent {dent:.2f} mm deep", xy=(7.7, 3 + d.max() + 0.2), xytext=(14.2, 5.8), fontsize=29, color=RED, weight="bold", va="center",
            arrowprops=dict(arrowstyle="-|>", color=RED, lw=3, relpos=(0, 0.5)))
ax.text(14.2, 4.6, "drawn 30 times deeper\nthan it is", fontsize=19, color="#444", va="top")
ax.set_xlim(-5, 27)
ax.set_ylim(-9, 9)
ax.set_aspect("equal")
ax.axis("off")
fig.suptitle("After a dry fire, the end of the axle leaves a dent inside the limb clamp", fontsize=23, y=0.96, color="#222")
fig.savefig(Path(__file__).resolve().parents[2] / "cards" / "CLAMP-BORE.png", facecolor="white")
