"""GUIDE-PAD: the front inner pad under the bolt guide at the rear stop, old against new, from the triangles of his CAD (tess.py). -> old_new.png

    python docs/cad/GUIDE-PAD/picture.py <before.npz> <after.npz>"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room as R  # noqa: E402

F = R.frames(R.STOP, 0.0)["front"]
f, ax = plt.subplots(1, 2, figsize=(12, 6.6), dpi=100, facecolor="white")
for a, src, title, c in zip(ax, sys.argv[1:3], ("Before: it rubs", "Now: 0.5 mm free"), ("#c22020", "#1d7a3a")):
    z = np.load(src)
    d = R.pad(z["A. Slider-1~2x1 Oblong Slider-4"])
    own = (*d["pin"], R.frames(*R.on_arc(R.STOWED))["front"][2] + (d["axis"] - R.frames(*R.on_arc(R.STOWED))["front"][2] + 90) % 180 - 90)
    flange, body = (shapely.Polygon(R.xf(shapely.get_coordinates(g.exterior), own, F)) for g, *_ in d["prisms"])
    t = z["A. Slider-1~BoltGuide-1"].astype(float)
    guide = shapely.union_all([shapely.Polygon(q[:, [0, 2]]).buffer(1e-3) for q in t]).intersection(shapely.box(-169.5, 19, -157.5, 21.6))
    for g in shapely.get_parts(guide):
        if g.geom_type == "Polygon":
            a.fill(*g.exterior.xy, color="#9aa7b5", lw=0)
    a.fill(*flange.exterior.xy, color="#e8b84a", lw=0)
    a.fill(*body.exterior.xy, color="#c8922a", lw=0)
    a.add_patch(plt.Circle(F[:2], 1.5, color="#5b6470"))
    a.text(-168.6, 20.6, "bolt guide", fontsize=16, color="#20262d")
    a.text(F[0], 12.95, "plastic pad", fontsize=16, color="#7a5510", ha="center")
    a.annotate("", (F[0] + 0.2, 19.7), (F[0] + 4.6, 18.3), arrowprops=dict(arrowstyle="-|>", color=c, lw=3))
    a.set_title(title, fontsize=22, weight="bold", color=c)
    a.set(xlim=(-169.5, -157.5), ylim=(12.4, 21.6), aspect="equal")
    a.axis("off")
f.suptitle("The carriage's front pads no longer touch the bolt guide", fontsize=22, weight="bold", y=0.98)
f.text(0.5, 0.03, "Seen from the side with the carriage all the way back. The rim that keeps the pad in its slot is lower and longer.", fontsize=13, ha="center", color="#666666")
f.subplots_adjust(left=0.02, right=0.98, top=0.82, bottom=0.08, wspace=0.06)
f.savefig(HERE / "old_new.png")
