"""GUIDE-GLUE: the picture for Gabriel -> docs/cards/GUIDE-GLUE_pockets.png. The bow cut across at the front lugs, from his CAD's export; today and proposed."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib.patches import Polygon

from docs.dryfire.guide_glue import shapes as S
from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.hits import behind

X = -35.7  # inside today's front lugs, between the pockets' corner reliefs
GREY, BLUE, RED, INK = "#c9ced4", "#8fb8de", "#d62f2f", "#222222"


def cut(m):
    g = shapely.Polygon()
    for loop in m.section([1, 0, 0], [X, 0, 0]).discrete:
        if len(loop) > 3:
            g = g.symmetric_difference(shapely.Polygon(loop[:, [1, 2]]).buffer(0))
    return g


def main() -> None:
    sc = behind.scene()
    f, ax = plt.subplots(1, 2, figsize=(12, 5.4), dpi=100, facecolor="white")
    zu = S.z_under(X)
    box = shapely.box
    for a, new in zip(ax, (False, True)):
        guide = cut(behind.part(sc, "BoltGuide#1"))
        plates = [max(shapely.get_parts(cut(behind.part(sc, n))), key=lambda q: q.bounds[3]) for n in ("SliderBody_MidPlateV2#1", "MirrorSliderBody_MidPlateV2#1")]
        if new:
            guide = guide.intersection(box(-S.BAR_Y, 0, S.BAR_Y, 40)).union(box(-S.LUG_Y, zu - S.DEEPER, S.LUG_Y, S.LUG_TOP)).union(box(-S.BAR_Y, zu - S.DEEPER, S.BAR_Y, zu + 0.2))
            plates = [p.union(box(*sorted((s * S.FACE_Y, s * 7.5))[:1], 19.1, sorted((s * S.FACE_Y, s * 7.5))[1], 23.0)).difference(box(-S.POCKET_Y, zu - S.DEEPER, S.POCKET_Y, S.ROOF)) for p, s in zip(plates, (1, -1))]
        for p, c in [(q, GREY) for q in plates] + [(guide, BLUE)]:
            for q in shapely.get_parts(p):
                a.add_patch(Polygon(np.array(q.exterior.coords), fc=c, ec=INK, lw=1.4))
        if new:
            for s in (1, -1):
                a.annotate("", (s * 3.9, 22.5), (s * 5.4, 24.9), arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.5))
            a.text(0, 25.15, "metal left over the lugs", fontsize=17, color=RED, weight="bold", ha="center")
        else:
            a.annotate("", (0, 26.2), (0, 23.8), arrowprops=dict(arrowstyle="-|>", color=RED, lw=5, mutation_scale=28))
            a.text(0.6, 25.15, "jumps out", fontsize=17, color=RED, weight="bold", va="center")
        a.text(0, 22.0, "bolt guide", fontsize=15, ha="center", va="center", color=INK)
        for s in (1, -1):
            a.text(s * 5.9, 21.0, "plate", fontsize=14, ha="center", va="center", color=INK)
        a.set_title("Proposed: pockets closed on top" if new else "Today: pockets open on top", fontsize=18, pad=4, color=INK)
        a.set_xlim(-8, 8)
        a.set_ylim(18.6, 26.4)
        a.set_aspect("equal")
        a.axis("off")
    f.suptitle("Keep the bolt guide in, with no screws and no glue", fontsize=23, weight="bold", color=INK, y=0.965)
    f.text(0.5, 0.03, "The bow cut across at the front lugs, seen from the front", fontsize=13, ha="center", color="#666666")
    f.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.07, wspace=0.03)
    f.savefig(REPO / "docs/cards/GUIDE-GLUE_pockets.png")


if __name__ == "__main__":
    main()
