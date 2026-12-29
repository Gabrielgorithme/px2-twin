"""CARRIAGE-TAPE-CAD: the picture for Gabriel. Section through one lane, old against new, drawn to scale from the read-back |y| positions."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig, ax = plt.subplots(figsize=(12, 6.4), dpi=100)
S = 1.0
def draw(x0, title, lane, tapes, note):
    X = lambda y: x0 + (y - 6.4) * S
    for a, b in ((6.4, 7.5), (10.5, 11.6)): ax.add_patch(Rectangle((X(a), 0), b - a, 5, fc="#c9ced6", ec="#5b6470"))
    for a, b in tapes: ax.add_patch(Rectangle((X(a), 0), b - a, 5, fc="#e8a33d", ec="none"))
    ax.add_patch(Rectangle((X(lane[0]), 0.5), lane[1] - lane[0], 4, fc="#3f78b5", ec="#1f4b7a"))
    ax.text(X((lane[0] + lane[1]) / 2), 2.5, "carriage\nplate", color="white", ha="center", va="center", fontsize=15)
    ax.text(X(6.95), 5.15, "inner\nplate", ha="center", va="bottom", fontsize=13); ax.text(X(11.05), 5.15, "outer\nplate", ha="center", va="bottom", fontsize=13)
    ax.text(X(9.0), 6.35, title, ha="center", fontsize=20, weight="bold"); ax.text(X(9.0), -0.3, note, ha="center", va="top", fontsize=15)
draw(0, "Old", (8.10, 10.00), ((7.5, 8.0), (10.0, 10.5)), "Plastic (orange) both sides\nNo room outside")
draw(6.3, "New", (7.85, 10.10), ((10.2, 10.5),), "Tape (orange) outside only\nRoom to slide, thicker plate")
ax.set_xlim(-0.2, 11.7); ax.set_ylim(-1.5, 7.9); ax.axis("off")
ax.text(5.75, 7.4, "The carriage gets room to slide", ha="center", fontsize=24, weight="bold")
fig.savefig(Path(__file__).resolve().parents[2] / "cards" / "CARRIAGE-TAPE-CAD_done.png", facecolor="white", bbox_inches="tight")
