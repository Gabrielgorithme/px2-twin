"""PLATE-BAR-FIT: the picture for Gabriel, a cut lengthwise through the left plate (y 6.5), today and trimmed -> docs/cards/PLATE-BAR-FIT_trim.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402
from shapely.ops import polygonize, unary_union  # noqa: E402
import numpy as np  # noqa: E402

R = Path(__file__).resolve().parents[3]


def area(P):
    """closed area from slice.py's curves (150 points each), their ends joined within 0.02 mm"""
    ends, L = [], []
    for i in range(0, len(P), 150):
        q = P[i:i + 150][:, [0, 2]].copy()
        for k in (0, -1):
            near = [e for e in ends if np.hypot(*(e - q[k])) < 0.02]
            q[k] = near[0] if near else q[k]
            ends.append(q[k].copy())
        L.append(LineString(q))
    return unary_union(list(polygonize(unary_union(L))))


def draw(ax, a, **k):
    for g in getattr(a, "geoms", [a]):
        if g.geom_type == "Polygon" and not g.is_empty:
            from matplotlib.path import Path as MP
            from matplotlib.patches import PathPatch
            rings = [g.exterior, *g.interiors]
            ax.add_patch(PathPatch(MP.make_compound_path(*[MP(np.asarray(r.coords)) for r in rings]), **k))


S = R / "scratch/pbf"
load = lambda n: np.load(S / f"{n}_+6.50.npy")  # noqa: E731
bar = area(load("bar"))
screw = Point(-226.387, 17.668).buffer(2.05)
bar = bar.difference(screw)
holes = [((-216, 13.2), 1.0), ((-210.5, 12.25), 1.5), ((-222.897, 6.5), 3.0)]
fig, axs = plt.subplots(2, 1, figsize=(12, 11.4), dpi=100)
fig.subplots_adjust(0.02, 0.02, 0.98, 0.88, hspace=0.12)
plates = {n: area(load(f"plate_{n}")).difference(unary_union([Point(c).buffer(r) for c, r in holes])) for n in ("before", "after")}
for ax, n, t, c in ((axs[0], "before", "Today: 0.5 mm into each other", "#b03a2e"), (axs[1], "after", "Trimmed: 0.3 mm free", "#1e7d45")):
    draw(ax, plates[n], fc="#c9ced6", ec="#5d646d", lw=1.6)
    draw(ax, bar, fc="#8fb4dc", ec="#2f5f93", lw=1.6)
    draw(ax, screw, fc="#eef0f2", ec="#7b828b", lw=1.2)
    if n == "before":
        draw(ax, plates[n].intersection(bar), fc="#e0281a", ec="#e0281a", lw=1)
        ax.annotate("clash", (-223.3, 15.0), (-225.6, 11.3), fontsize=24, color=c, weight="bold", arrowprops=dict(arrowstyle="-|>", color=c, lw=3))
    else:
        q = np.load(S / "plate_before_+6.50.npy")
        q = q[(q[:, 0] > -229) & (q[:, 0] < -215) & (q[:, 2] > 12.9)]
        q = q[np.argsort(q[:, 0])]
        q = q[~((abs(q[:, 0] + 216) < 1.2) & (q[:, 2] < 14.3))]
        ax.plot(q[:, 0], q[:, 2], "--", color="#b03a2e", lw=2)
        ax.annotate("old edge", (-221.9, 16.4), (-225.9, 11.0), fontsize=22, color="#b03a2e", arrowprops=dict(arrowstyle="-|>", color="#b03a2e", lw=2.5))
    ax.text(-213.2, 20.6, "Cable bar", fontsize=24, ha="center", color="#173a5e")
    ax.text(-213.5, 10.0, "Middle plate of the body", fontsize=24, ha="center", color="#333")
    ax.text(-226.4, 17.67, "screw", fontsize=13, ha="center", va="center", color="#555")
    ax.set_title(t, fontsize=28, weight="bold", color=c, loc="left")
    ax.set_xlim(-235, -205)
    ax.set_ylim(9.6, 23.4)
    ax.set_aspect("equal")
    ax.axis("off")
fig.suptitle("Trim the edge of the plate under the bar", fontsize=32, weight="bold", x=0.02, ha="left")
fig.savefig(R / "docs/cards/PLATE-BAR-FIT_trim.png", facecolor="white")
