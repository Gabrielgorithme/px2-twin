"""Card picture for the release jam (SEAR-CAD session 7): the nut's push angle on the sear through the release swing,
against the friction lock line. Data: scratch/s5/diag_jam_*.json (docs/sear_cad/diag_jam.py, simulated twin)."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
S5 = ROOT / "scratch" / "s5"
RUNS = [("f0_l2cad_v-0.52_c2.8_s-14.0", "build 0 (fires)", "#8a8f98", "-"),
        ("f12_l2cad_v-0.52_c2.8_s-14.0", "build 12 (fires)", "#b0b5bd", "-"),
        ("f154_l2cad_v-0.60_c3.25_s-16.9", "build 154, axle moved 0.08 mm (fires)", "#2a6fdb", "--"),
        ("f154_l2cad_v-0.52_c2.8_s-14.0", "build 154 (stuck, does not fire)", "#d1342f", "-")]
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=100)
fig.patch.set_facecolor("white")
for key, lab, col, ls in RUNS:
    tr = json.loads((S5 / f"diag_jam_{key}.json").read_text())["trace"]
    best = {}
    for t in tr:
        x = round(-t[1], 2)
        best[x] = min(best.get(x, 99), t[3])
    xs, ys = zip(*sorted(best.items()))
    ax.plot(xs, ys, ls, color=col, lw=2.2, label=lab)
    k = min(range(len(ys)), key=lambda i: ys[i])
    ax.plot([xs[k]], [ys[k]], "o", color=col, ms=8, mec="white", mew=2)
    ax.annotate(f"{ys[k]:.1f}°", (xs[k], ys[k]), xytext=((-44, -4) if "moved" in lab else (8, -16) if "stuck" in lab else (8, 6) if "12" in lab else (8, -18)),
                textcoords="offset points", fontsize=11, color="#222")
dry, greased = math.degrees(math.atan(0.30)), math.degrees(math.atan(0.15))
ax.axhline(dry, color="#d1342f", lw=1.2, ls=":")
ax.text(29.5, dry + 0.6, f"dry metal locks below {dry:.1f}° (friction 0.30)", ha="right", fontsize=11, color="#a01f1b")
ax.axhline(greased, color="#2e8b57", lw=1.2, ls=":")
ax.text(29.5, greased + 0.6, f"greased locks below {greased:.1f}° (friction 0.15)", ha="right", fontsize=11, color="#1f6b40")
ax.set_xlim(-3, 30)
ax.set_ylim(0, 50)
ax.set_xlabel("how far the sear has swung open after the trigger breaks (degrees)", fontsize=12)
ax.set_ylabel("angle between the nut's push and the line\nto the sear's pivot (degrees; bigger = pushes it open easily)", fontsize=11)
ax.set_title("Firing: the nut must shove the sear out of the way. Halfway through, it pushes almost straight at the "
             "sear's pivot.\nOn 2 of 217 simulated builds (dry parts) that dip goes under the friction lock: "
             "the bow stays cocked, held only by friction.", fontsize=12, loc="left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.8)
ax.legend(loc="upper right", frameon=False, fontsize=11)
fig.tight_layout()
out = ROOT / "docs" / "cards" / "SEAR-CAD_jam.png"
fig.savefig(out, facecolor="white")
print(out)
