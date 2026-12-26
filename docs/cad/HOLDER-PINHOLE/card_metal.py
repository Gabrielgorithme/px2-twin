"""HOLDER-PINHOLE's question: how much of its strength the holder uses at the pin hole in a dry fire, in today's aluminium and in the riser's.
    python docs/cad/HOLDER-PINHOLE/card_metal.py -> docs/cards/HOLDER-PINHOLE_metal.png   (numbers from docs/dryfire/holder_pinhole/results.json, simulated)"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
res = json.loads((ROOT / "docs/dryfire/holder_pinhole/results.json").read_text(encoding="utf-8"))
use = [res[f"dry:2600:p10new:60LR20B30:mu50:snug{s}"]["steps"]["fire"]["dowels"]["dowel middle"]["hole_vm"] / y for s, y in (("", 276.0), (":7075", 460.0))]
fig, ax = plt.subplots(figsize=(12, 5.6), dpi=100, facecolor="white")
for y, u, name, col in ((1, use[0], "Today's\naluminium", "#b5483a"), (0, use[1], "The riser's\naluminium", "#2f7d4f")):
    ax.barh(y, 1.0, color="#e9ecf1", height=0.55)
    ax.barh(y, u, color=col, height=0.55)
    ax.text(0.02, y, f"{100 * u:.0f} %", va="center", fontsize=44, weight="bold", color="white")
    ax.text(-0.02, y, name, va="center", ha="right", fontsize=20)
ax.plot([0.85, 0.85], [-0.42, 1.42], color="#222", lw=3, ls="--")
ax.text(0.85, 1.47, "our target", ha="center", fontsize=17)
ax.text(1.0, -0.5, "starts to give", ha="right", va="top", fontsize=17, color="#555")
ax.set(xlim=(-0.24, 1.02), ylim=(-0.75, 1.75))
ax.axis("off")
fig.suptitle("Limb holder in a dry fire: how much of its strength it uses", fontsize=23, weight="bold")
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.9)
fig.savefig(ROOT / "docs/cards/HOLDER-PINHOLE_metal.png", facecolor="white")
