"""SEAR-ASM: one picture for the two fit questions left after the A. Slider update (numbers measured in CAD,
data/cad_snapshots/2026-12-20_SEAR-ASM.json)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

s = json.load(open("data/cad_snapshots/2026-12-20_SEAR-ASM.json"))
rows = s["swing_refine"]["rows"] + [[r["deg"], r["clear_mm"]["BackerBar7075-1"], None, None] for r in s["swing_deg_coarse"] if -50 <= r["deg"] <= 5]
rows = sorted({r[0]: r for r in rows}.values())
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=100)
# left: pin D axial stack (y, mm)
for (y0, y1, lab, col) in [(-7.5, -5.5, "plate", "#bbb"), (5.5, 7.5, "plate", "#bbb"), (-5.5, 0.175, "spacer A", "#8ab"),
                           (4.975, 5.5, "spacer B", "#8ab")]:
    a.add_patch(Rectangle((y0, 0.6), y1 - y0, 0.8, color=col)); a.text((y0 + y1) / 2, 1.5, lab, ha="center", fontsize=9)
a.add_patch(Rectangle((-0.225, -0.6), 5.6, 0.8, color="#d84", alpha=0.85)); a.text(2.575, -0.95, "new sear spring coil 5.6 mm", ha="center")
for x0, x1 in [(-0.225, 0.175), (4.975, 5.375)]:
    a.add_patch(Rectangle((x0, -0.6), x1 - x0, 2.0, fill=False, ec="red", lw=2))
a.text(2.575, 2.1, "room between spacers 4.8 mm: coil 0.8 mm too long\n(0.4 mm into each spacer, red boxes)", ha="center", color="red")
a.set_xlim(-8, 8); a.set_ylim(-1.4, 2.8); a.set_yticks([]); a.set_xlabel("along pin D (mm)")
a.set_title("1. Spring on pin D (side view)")
# right: sear cheek to backer bar over the swing
xs = [r[0] for r in rows if r[1] is not None and r[1] > -1]; ys = [r[1] for r in rows if r[1] is not None and r[1] > -1]
b.plot(xs, ys, "o-", color="#246"); b.axhline(0.2, color="red", ls="--"); b.text(-48, 0.24, "rule: 0.2 mm for a moving part", color="red")
b.annotate("0.021 mm at +2 deg\n(latched 0.030 mm)", (2, 0.021), (-30, 0.6), arrowprops=dict(arrowstyle="->"))
b.set_xlabel("sear angle (deg; 0 = latched, negative = firing)"); b.set_ylabel("gap sear +y cheek to backer bar (mm)")
b.set_title("2. Sear's plain side passes over the bar")
fig.suptitle("A. Slider updated as approved: two fits the approved parts do not meet (measured in CAD)")
fig.tight_layout(); fig.savefig("docs/cards/SEAR-ASM_fits.png", facecolor="white")
