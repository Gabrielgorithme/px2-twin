"""FRONT-SAFE: the axle cap old against new, a cut through the two screws, true sizes.   python docs/cad/FRONT-SAFE/picture_cap.py  -> docs/cards/FRONT-SAFE_cap_screws.png"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

INK, RED, GREEN, STEEL = "#222222", "#c62828", "#2e7d32", "#59636e"
fig, ax = plt.subplots(1, 2, figsize=(12, 6.6))
for a, new in zip(ax, (False, True)):
    t = 6.5 if new else 6.0
    a.add_patch(Rectangle((-10, -5.05), 20, 5.05, fc="#dfe5e8", ec=INK))
    a.add_patch(Rectangle((-10, 0), 20, t, fc="#b9c6cd", ec=INK))
    a.add_patch(Circle((0, 0.14), 3.02, fc="#8d99a6", ec=INK))
    a.text(0, 0.14, "cam\naxle", ha="center", va="center", fontsize=12)
    a.text(0, -4.2, "limb clamp", ha="center", va="center", fontsize=13)
    a.text(0, t - 1.4, "axle cap", ha="center", va="center", fontsize=13)
    for x in (-6.5, 6.5):
        if new:
            a.add_patch(Rectangle((x - 2, -3.5), 4, t + 3.5, fc=STEEL, ec=INK))
            a.add_patch(Rectangle((x - 3.5, t), 7, 4, fc=STEEL, ec=INK))
        else:
            a.add_patch(Rectangle((x - 1.5, -2.05), 3, 7, fc=STEEL, ec=INK))
            a.add_patch(Polygon([(x - 1.5, t - 1.7), (x - 2.75, t - 0.45), (x - 2.75, t - 0.05), (x + 2.75, t - 0.05), (x + 2.75, t - 0.45), (x + 1.5, t - 1.7)], fc=STEEL, ec=INK))
    a.set_title("New: thicker screws hold it\n(their heads stand 4 mm out)" if new else "Today: fired without a bolt,\nthe screws bend", fontsize=18, color=GREEN if new else RED)
    a.text(0, -7.3, "79 % of what they can take" if new else "114 % of what they can take", ha="center", va="center", fontsize=19, color=GREEN if new else RED, weight="bold")
    a.set_xlim(-12, 12)
    a.set_ylim(-8.5, 11.5)
    a.set_aspect("equal")
    a.axis("off")
fig.tight_layout()
fig.savefig(Path(__file__).resolve().parents[2] / "cards/FRONT-SAFE_cap_screws.png", dpi=100, facecolor="white")
