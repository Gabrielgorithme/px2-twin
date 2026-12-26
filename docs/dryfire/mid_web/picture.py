"""MID-WEB: the one picture, a cut along the groove through the web's front end, today against new. -> docs/cards/MID-WEB_round.png

    python -m docs.dryfire.mid_web.picture <shape>"""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.mid_web import web as W


def main() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    shape = sys.argv[1]
    d = W.SHAPES[shape]
    v = json.loads((W.HERE / "verdict.json").read_text(encoding="utf-8"))["shapes"]
    u = {s: max(v[s][min(v[s])]["held_play"][n]["u"][1] for n in ("corner", "rest")) for s in ("today", shape)}
    f, R = 6.2 - d["up"], d["R"]
    t = np.linspace(0, np.pi / 2, 60)
    new = [(-6, 7.5), (-6, f), *zip(d["flat"] + R * np.sin(t), f - R + R * np.cos(t)), (d["flat"] + R, 3.5), (6, 3.5), (6, 7.5)]
    old = [(-6, 6.2), (0, 6.2), (0, 3.5), (d["flat"] + R, 3.5)]
    fig, ax = plt.subplots(figsize=(12, 6.6), dpi=100)
    ax.fill(*zip(*new), color="#b9c7d6", ec="#33485e", lw=2.5)
    ax.plot(*zip(*old), color="#c8321e", lw=3, ls=(0, (4, 2)))
    ax.plot(0, 6.2, "o", ms=20, mfc="none", mec="#c8321e", mew=3)
    ax.annotate(f"today: sharp corner\nloaded to {u['today']:.0%} of what it can take", (-0.12, 6.0), (-5.8, 4.2), fontsize=17, color="#c8321e", arrowprops=dict(arrowstyle="->", color="#c8321e", lw=2), va="center")
    ax.annotate(f"new: rounded\n{u[shape]:.0%}", (d["flat"] + R * 0.75, f - R + R * 0.66), (3.1, 5.4), fontsize=22, weight="bold", color="#1f3a56", arrowprops=dict(arrowstyle="->", color="#1f3a56", lw=2), va="center", ha="center")
    ax.text(-5.8, 6.85, f"thin web, {7.5 - f:.2f} mm (was 1.30)", fontsize=15, va="center", color="#1f3a56")
    ax.set_title("A rounded end keeps the inner plate's thin web whole in a dry fire", fontsize=19, pad=14)
    ax.text(0, 7.95, "cut through the plate, 4 mm thick; simulated, 9 dry fires in 10 stay under these numbers", ha="center", fontsize=13, color="#555")
    ax.set(xlim=(-6.1, 6.1), ylim=(8.15, 3.2), aspect="equal")
    ax.axis("off")
    out = W.REPO / "docs/cards/MID-WEB_round.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    print(out, u)


if __name__ == "__main__":
    main()
