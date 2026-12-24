"""CLOSER-CLEAR-CAD picture: nut, midarm and closer bushing at the rear stop, old against new (CAD outlines).
    python docs/cad/CLOSER-CLEAR-CAD/card.py -> docs/cards/CLOSER-CLEAR-CAD_done.png"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

import margin as M  # noqa: E402

ds = M.design()
P = json.loads((M.HERE / "poses.json").read_text(encoding="utf-8"))
M.pinch("new", {})
n, nut0, cuts, e0, j0 = M._C["geo"]
nut = affinity.rotate(affinity.translate(nut0, *n), 8.45, origin=tuple(n))
at = P["closer_pin_B"]
old, new = (affinity.translate(f(ds)["bush_C"], *at) for f in (M.OLD, M.new_closer))
R = np.array(P["midarm"][:9]).reshape(3, 3)
P0 = json.loads((M.REPO / "docs/cad/TWIN-TRUTH-FIX/placements.json").read_text(encoding="utf-8"))["placements"]["A. Arm-1/PlateMidarmV2-2"]["T"]
D = np.array(P0[:9]).reshape(3, 3).T @ R
turn = np.degrees(np.arctan2(D[0, 2], D[0, 0]))
arm = M.L._place(cuts[1], e0, P["rear_pin_B"], turn)
print("old in nut mm2", round(nut.intersection(old).area, 3), "new", round(nut.intersection(new).area, 4), "arm", round(nut.intersection(arm).area, 4))


def fill(a, g, c, ec, **k):
    for p in getattr(g, "geoms", [g]):
        a.fill(*np.asarray(p.exterior.coords).T, color=c, ec=ec, lw=2.5, **k)


fig, ax = plt.subplots(1, 1, figsize=(12, 8), dpi=100)
for g, c, ec in ((arm, "#e9dcc3", "#a07a35"), (nut, "#d5dae1", "#59626e"), (new, "#cfe3f5", "#1f6fb2")):
    fill(ax, g, c, ec)
fill(ax, nut.intersection(old), "#d9534a", "#b3261e")
ax.add_patch(plt.Circle(at, 1.5, fc="white", ec="#1f6fb2", lw=2.5))
ax.plot(*np.asarray(old.exterior.coords).T, color="#d9534a", lw=3, ls=(0, (4, 2)))
for t, p, q, c in (("old bushing pressed\ninto the nut here", nut.intersection(old).centroid.coords[0], (-190.5, 23.0), "#b3261e"),
                   ("new bushing: plain round,\njust clear", (at[0] + 1.9, at[1] + 1.3), (-174.3, 21.6), "#1f6fb2")):
    ax.annotate(t, p, q, fontsize=20, color=c, ha="center", arrowprops={"arrowstyle": "->", "color": c, "lw": 2.5})
ax.text(-186.4, 18.2, "nut", fontsize=20, color="#3d444d", ha="center")
ax.text(-184.0, 5.6, "lever plate", fontsize=20, color="#7a5a20", ha="center")
ax.set_xlim(-196, -168), ax.set_ylim(4.5, 25), ax.set_aspect("equal"), ax.axis("off")
ax.set_title("The closing bushing no longer squeezes the nut", fontsize=24)
fig.tight_layout()
fig.savefig(M.REPO / "docs/cards/CLOSER-CLEAR-CAD_done.png")
