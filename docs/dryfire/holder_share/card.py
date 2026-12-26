"""The picture for the question: the holder seen from outside, today's three screws against screw, dowel, screw. Sizes from the model."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

fig, ax = plt.subplots(figsize=(12, 5.4), dpi=100)
fig.patch.set_facecolor("white")
for x0, title, col in ((0, "Now: 3 screws", "#b5483a"), (48, "New: 2 screws and a pin", "#2f7d4f")):
    ax.add_patch(FancyBboxPatch((x0, -9), 34, 18, boxstyle="round,pad=0,rounding_size=2", fc="#d9dee3", ec="#59636d", lw=1.8))
    for k, x in enumerate((6.5, 18.0, 29.5)):
        if x0 and k == 1:
            ax.add_patch(Circle((x0 + x, 0), 4, fc="#f3c14b", ec="#6b4e00", lw=2))
            continue
        ax.add_patch(Circle((x0 + x, 0), 3.5, fc="#6f7a85", ec="#2f363d", lw=1.6))
        ax.add_patch(Circle((x0 + x, 0), 1.6, fc="#2f363d", ec="none"))
    ax.text(x0 + 17, 12.5, title, ha="center", fontsize=21, weight="bold", color=col)
ax.annotate("", (46, 0), (36, 0), arrowprops=dict(arrowstyle="-|>", lw=3, color="#59636d"))
ax.text(17, -14.5, "one screw can take\nmost of the pull alone", ha="center", va="center", fontsize=16)
ax.text(65, -14.5, "the 8 mm steel pin takes it,\nthe screws only clamp", ha="center", va="center", fontsize=16)
ax.text(41, 18.5, "Rear limb holder: a steel pin instead of the middle screw", ha="center", fontsize=22, weight="bold")
ax.set_xlim(-3, 85)
ax.set_ylim(-19, 22)
ax.set_aspect("equal")
ax.axis("off")
fig.savefig(Path(__file__).resolve().parents[3] / "docs/cards/HOLDER-SHARE_pin.png", bbox_inches="tight")
