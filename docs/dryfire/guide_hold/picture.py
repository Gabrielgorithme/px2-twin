"""GUIDE-HOLD: the picture for Gabriel -> docs/cards/GUIDE-HOLD_screws.png. The bow cut across at the front pair of screws, from his CAD's export; today and proposed."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib.patches import Polygon, Rectangle

from docs.dryfire.guide_hold import shapes as S
from docs.dryfire.hits import behind

X = -27.5
GREY, LINER, BLUE, RED, INK = "#c9ced4", "#e9dcc0", "#8fb8de", "#d62f2f", "#222222"


def cut(m):
    s = m.section([1, 0, 0], [X, 0, 0])
    g = shapely.Polygon()
    for loop in s.discrete:
        if len(loop) > 3:
            g = g.symmetric_difference(shapely.Polygon(loop[:, [1, 2]]).buffer(0))
    return [np.array(q.exterior.coords) for q in shapely.get_parts(g)]


def main() -> None:
    sc = behind.scene()
    f, ax = plt.subplots(1, 2, figsize=(12, 5.2), dpi=100, facecolor="white")
    zs = S.SCREW[X]
    for a, new in zip(ax, (False, True)):
        for n, c in (("SliderBody_MidPlateV2#1", GREY), ("MirrorSliderBody_MidPlateV2#1", GREY), ("SliderBody_OutPlateV2#1", GREY), ("MirrorSliderBody_OutPlateV2#1", GREY), ("IgliCoating#1", LINER), ("IgliCoating#2", LINER)):
            for p in cut(behind.part(sc, n)):
                if p[:, 1].min() > 18:
                    a.add_patch(Polygon(p, fc=c, ec=INK, lw=1))
        for p in cut(behind.part(sc, "BoltGuide#1")):
            if new:
                u = shapely.union(shapely.Polygon(p), shapely.box(-3.4, S.z_under(X) - S.DEEPER, 3.4, S.z_under(X) + 0.2))
                p = np.array(u.exterior.coords)
            a.add_patch(Polygon(p, fc=BLUE, ec=INK, lw=1.4))
        if new:
            for s in (1, -1):
                a.add_patch(Rectangle((min(s * 1.4, s * 7.4), zs - 1), 6.0, 2.0, fc=RED, ec=INK, lw=1))
                a.add_patch(Rectangle((min(s * 10, s * 12.5), zs - 0.8), 2.5, 1.6, fc="white", ec="none"))
            a.annotate("small screw,\none each side", (5.2, zs + 0.9), (6.4, 26.0), fontsize=15, color=RED, ha="center", weight="bold", arrowprops=dict(arrowstyle="-|>", color=RED, lw=2))
            a.annotate("hole for\nthe key", (-11.3, zs - 0.5), (-10.6, 16.6), fontsize=13, color=INK, ha="center", arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
            a.annotate("1 mm thicker\nunderneath", (0, S.z_under(X) - 0.98), (0, 16.6), fontsize=13, color=INK, ha="center", arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
        else:
            a.annotate("", (0, 27.6), (0, 24.2), arrowprops=dict(arrowstyle="-|>", color=RED, lw=5, mutation_scale=28))
            a.text(0.9, 26.0, "jumps out", fontsize=15, color=RED, weight="bold", va="center")
            a.text(0, 22.2, "bolt guide", fontsize=13, ha="center", va="center", color=INK)
            a.annotate("plates", (5.5, 19.3), (5.5, 16.9), fontsize=13, ha="center", color=INK, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
        a.set_title("Proposed: held by screws, front and back" if new else "Today: it only sits there", fontsize=17, pad=6, color=INK)
        a.set_xlim(-13.4, 13.4)
        a.set_ylim(15.6, 28.4)
        a.set_aspect("equal")
        a.axis("off")
    f.suptitle("Keep the bolt guide in the bow if it is fired with no bolt", fontsize=22, weight="bold", color=INK, y=0.965)
    f.text(0.5, 0.03, "The bow cut across, seen from the front", fontsize=12, ha="center", color="#666666")
    f.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.07, wspace=0.03)
    f.savefig(S.REPO / "docs" / "cards" / "GUIDE-HOLD_screws.png")


if __name__ == "__main__":
    main()
