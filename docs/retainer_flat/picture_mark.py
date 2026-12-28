"""The question's picture: where the pin presses its mark. python -m docs.retainer_flat.picture_mark
True scale, cut through the pin's axis in the push direction; the red spot is the largest outline of the yielded strip in edge_results.json."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AL, PIN, WEB, RED, EDGE = "#c9d3dc", "#8a949c", "#e8dcc4", "#d0211c", "#222222"
fig, ax = plt.subplots(figsize=(10, 5.4), dpi=120)
t = np.linspace(0, np.pi / 2, 20)
floor = [(2.0 + .5 * np.cos(a), 6.6 + .5 * np.sin(a)) for a in t]                # R0.5 corner of the hole
hole = [(-2.5, 2.5), (-2.8, 2.5), (-2.5, 2.8), *[(-x, y) for x, y in floor], *floor[::-1], (2.5, 2.8), (2.8, 2.5)]
ax.fill([-5.5, 5.5, 5.5, -5.5], [2.5, 2.5, 8.4, 8.4], fc=AL, ec=EDGE, lw=1.2)
ax.fill(*zip(*hole), fc="white", ec=EDGE, lw=1.2)
ax.fill([-5.5, 5.5, 5.5, -5.5], [0.4, 0.4, 2.5, 2.5], fc=WEB, ec=EDGE, lw=1.2)
end = [(2.2 + .3 * np.cos(a), 6.3 + .3 * np.sin(a)) for a in t]
ax.fill(*zip(*[(-2.5, .4), (2.5, .4), *end, *[(-x, y) for x, y in end[::-1]]]), fc=PIN, ec=EDGE, lw=1.2)
ax.fill([2.5, 2.6, 2.6, 2.5], [6.26, 6.28, 6.32, 6.35], fc=RED, ec=RED, lw=2, zorder=5)
ax.annotate("metal squashed\n0.1 mm deep, like a hair", xy=(2.62, 6.3), xytext=(6.1, 6.9), fontsize=21, weight="bold", color=RED, va="center", arrowprops=dict(arrowstyle="-|>", color=RED, lw=3))
ax.text(0, 4.2, "steel pin", fontsize=18, ha="center", color="white", weight="bold")
ax.text(-4.0, 7.6, "limb post", fontsize=18, ha="center")
ax.text(-4.0, 1.3, "riser", fontsize=18, ha="center")
ax.text(6.1, 4.3, "Hidden inside the hole.\nA hard shot or a dry fire\nmakes it once. Later shots\ndo not make it bigger.", fontsize=16, va="center")
ax.set_xlim(-5.6, 13.4)
ax.set_ylim(.4, 8.5)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("The new pin can press a hair-thin mark into the limb post", fontsize=18, weight="bold", pad=16)
fig.tight_layout()
fig.savefig(Path(__file__).parents[1] / "cards" / "RETAINER-FLAT_mark.png")
