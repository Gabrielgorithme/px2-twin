"""Old against new wall of the BoltGuide's front cradle -> docs/cards/BOLT-GUIDE-REAL_wall.png"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from px2_twin.cad_outline import REPO
from px2_twin.sims.bolt import guide_real as gr

G = gr.load(gr.WALL_178_SET)
x = np.arange(-25.4, -12.83, 0.01)
now, new = G.wall(x), gr.raised(G, 0.2, x)
fig, ax = plt.subplots(figsize=(12, 5.6), dpi=100)
ax.fill_between(x, -1.2, now, color="#aab4be", ec="#44505c", lw=1.5)
ax.fill_between(x, now, np.maximum(new, now), color="#e67e22")
ax.text(-19.1, 0.5, "bolt guide, front end (side view)", ha="center", fontsize=17)
ax.annotate("0.2 mm higher", (-19.1, 1.95), (-19.1, 2.6), ha="center", fontsize=24, color="#c0560b",
            arrowprops=dict(arrowstyle="-|>", color="#c0560b", lw=2))
ax.set(xlim=(-25.6, -12.6), ylim=(-1.25, 3.0), aspect="equal")
ax.axis("off")
fig.suptitle("A slightly higher wall keeps the bolt in its guide,\neven when the shot lifts its nose", fontsize=23)
fig.tight_layout()
fig.savefig(REPO / "docs/cards/BOLT-GUIDE-REAL_wall.png", facecolor="white")
