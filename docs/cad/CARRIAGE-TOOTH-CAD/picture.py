"""CARRIAGE-TOOTH-CAD: the picture for Gabriel, old against new, carriage pushed to one side. Gaps are the read-back values, drawn 12 times too big (said in the picture)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig, ax = plt.subplots(figsize=(12, 6.4), dpi=100)
for x0, title, gap, col in ((0, "Old", 0.03, "#b3372f"), (6.3, "New", 0.12, "#2c7a3f")):
    g = gap * 12
    ax.add_patch(Rectangle((x0, 0), 1.6, 5, fc="#c9ced6", ec="#5b6470")); ax.text(x0 + 0.8, 2.5, "inner\nplate", ha="center", va="center", fontsize=15)
    ax.add_patch(Rectangle((x0 + 1.6 + g, 0.5), 2.0, 4, fc="#3f78b5", ec="#1f4b7a")); ax.text(x0 + 2.6 + g, 2.5, "carriage\ntooth", color="white", ha="center", va="center", fontsize=15)
    ax.text(x0 + 2.4, 5.4, title, ha="center", fontsize=20, weight="bold")
    ax.text(x0 + 2.4, -0.4, "%.2f mm" % gap, ha="center", va="top", fontsize=30, weight="bold", color=col)
ax.text(5.1, 7.0, "The folded carriage tooth no longer nearly rubs", ha="center", fontsize=24, weight="bold")
ax.text(5.1, 6.4, "carriage pushed to one side, gap drawn 12 times bigger", ha="center", fontsize=14, color="#444")
ax.set_xlim(-0.3, 11.8); ax.set_ylim(-1.7, 7.6); ax.axis("off")
fig.savefig(Path(__file__).resolve().parents[2] / "cards" / "CARRIAGE-TOOTH-CAD_done.png", facecolor="white", bbox_inches="tight")
