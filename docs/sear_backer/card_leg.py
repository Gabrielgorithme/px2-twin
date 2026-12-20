"""SEAR-BACKER: one picture for the spacer amendment (5a) question. Numbers measured in CAD (A. Slider read 12-20):
the sear's +y cheek under the S1 leg spans y 3.5..5.25; the 1.4 mm leg sits at y 3.975..5.375 today and at
3.775..5.175 with the approved 0.2 mm coil move; rule 0.2 mm from each side.
    python docs/sear_backer/card_leg.py -> docs/cards/SEAR-BACKER_leg.png
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
fig, ax = plt.subplots(figsize=(12, 4.6), dpi=100)
fig.patch.set_facecolor("white")
rows = [("today", 3.975, 5.375, "#9aa3ad"), ("approved: coil moved 0.2 mm", 3.775, 5.175, "#d9822b"),
        ("best possible: leg centred", 3.675, 5.075, "#4c8c4a")]
for i, (lab, y0, y1, col) in enumerate(rows):
    yb = 2 - i
    ax.add_patch(Rectangle((3.5, yb - 0.3), 1.75, 0.6, color="#cfd8e3", zorder=1))
    ax.add_patch(Rectangle((y0, yb - 0.18), y1 - y0, 0.36, color=col, zorder=2))
    ax.text(2.75, yb, lab, va="center", ha="left", fontsize=11)
    a, b = y0 - 3.5, 5.25 - y1
    ax.text(3.5 + a / 2 if a > 0 else 3.45, yb + 0.42, f"{a:+.3f} mm", ha="center", fontsize=10, color="red" if a < 0.2 else "black")
    ax.text(5.25 - b / 2 if b > 0 else 5.35, yb + 0.42, f"{b:+.3f} mm", ha="center", fontsize=10, color="red" if b < 0.2 else "black")
ax.axvline(3.5, color="#555", lw=0.8, ls=":")
ax.axvline(5.25, color="#555", lw=0.8, ls=":")
ax.set_xlim(2.7, 5.9); ax.set_ylim(-0.7, 2.8); ax.set_yticks([])
ax.set_xlabel("position along pin D, y (mm)")
ax.set_title("Sear spring leg (1.4 mm wire, coloured) on the sear's side cheek (grey, 1.75 mm wide)\n"
             "edge margin each side: approved move gives 0.275 / 0.075 mm, rule 0.2 mm; centred best is 0.175 / 0.175 mm",
             fontsize=11)
fig.tight_layout()
out = ROOT / "docs/cards/SEAR-BACKER_leg.png"
fig.savefig(out, facecolor="white")
print(out)
