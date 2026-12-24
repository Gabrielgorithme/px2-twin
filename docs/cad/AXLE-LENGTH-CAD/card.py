"""Card picture: the cam axle in its clamps, today against proposed. Lengths read in A. Cam 2026-12-23 (mm along the axle)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, FancyBboxPatch as F

fig, ax = plt.subplots(figsize=(12, 6.6), dpi=100)
for y, L, r, col, name, gap in ((9, 25.0, .5, "#c0504d", "Before: 25 mm", "0.6 mm"), (-9, 26.1, 1., "#3a8a4d", "New: 26.1 mm", "0.05 mm")):
    for s in (-1, 1):
        ax.add_patch(R((min(s*4.6, s*17), y-5), 12.4, 10, fc="#c9ced6", ec="#555"))
        ax.add_patch(R((min(s*4.6, s*13.1), y-3.025), 8.5, 6.05, fc="white", ec="#555"))
    ax.add_patch(R((-4.2, y-6.5), 8.4, 13, fc="#e8c98a", ec="#555"))
    ax.add_patch(F((-L/2+r, y-3+r), L-2*r, 6-2*r, boxstyle=f"round,pad={r}", fc=col, ec="black"))
    ax.text(0, y, name, ha="center", va="center", color="white", fontsize=21, weight="bold")
    ax.annotate(gap + "\nat each end", ((L/2+13.1)/2, y), (18.6, y), va="center", fontsize=18, color=col, weight="bold",
                arrowprops=dict(arrowstyle="->", color=col, lw=2.5))
    ax.text(-10.8, y+3.9, "limb clamp", ha="center", va="center", fontsize=13)
    ax.text(0, y+4.8, "cam", ha="center", va="center", fontsize=13)
ax.set_xlim(-18, 26.5); ax.set_ylim(-17, 17); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("A longer cam axle keeps the limb clamps off the cam", fontsize=20)
ax.text(4.2, -16.6, "The same axle file is also in your old SliderPlatesAssembly", ha="center", fontsize=15)
fig.savefig("docs/cards/AXLE-LENGTH-CAD_longer.png", facecolor="white", bbox_inches="tight")
