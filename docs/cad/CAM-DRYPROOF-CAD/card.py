"""CAM-DRYPROOF-CAD: Gabriel's picture, old cam against new, seen from the string side with the added metal in green.
  python docs/cad/CAM-DRYPROOF-CAD/card.py -> docs/cards/CAM-DRYPROOF-CAD_done.png"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from docs.cam_dryproof.cutter import mesh_of  # noqa: E402

OLD, NEW = "docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step", "docs/fe/inputs/LeftCam_2026-12-23_dp4.step"
ZS = (-3.9, -2.1, -0.3, 0.3, 2.1, 3.9)
INK, GREEN = "#222222", "#2e9e4f"


def draw(ax, g, **k):
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        v, c = [], []
        for ring in (p.exterior, *p.interiors):
            q = list(ring.coords)
            v += q
            c += [MP.MOVETO] + [MP.LINETO] * (len(q) - 2) + [MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, c), **k))


def section(m, z):
    """The cut at z with its holes (cutter.py's own section fills them, which is safe there)."""
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    F = list(polygonize(unary_union([LineString(s.vertices[e.points][:, :2]) for e in s.entities])))
    full = [Polygon(f.exterior) for f in F]
    return unary_union([f for f in F if sum(q.contains(f.representative_point()) for q in full) % 2 == 1])


a, b = mesh_of(OLD, .4), mesh_of(NEW, .4)
S = [(section(a, z), section(b, z)) for z in ZS]
old = unary_union([s for s, _ in S])
add = unary_union([n.difference(s.buffer(.05)) for s, n in S]).buffer(-.05).buffer(.05)
fig = plt.figure(figsize=(12, 7.2), dpi=100, facecolor="white")
fig.text(.5, .93, "Your cams now hold in a dry fire", fontsize=26, weight="bold", ha="center", color=INK)
for x, title, sub, new in ((.03, "Old: this bent", "stress 43 % over the bending limit", False), (.52, "New: this just holds", "right at the bending limit", True)):
    ax = fig.add_axes([x, .15, .45, .66])
    draw(ax, old, facecolor="#c9ced6", edgecolor="#5b6470", lw=1)
    if new:
        draw(ax, add, facecolor=GREEN, edgecolor="none")
    ax.set(xlim=(-34, 18), ylim=(-34, 31), aspect="equal")
    ax.axis("off")
    fig.text(x + .225, .845, title, fontsize=21, weight="bold", ha="center", color=GREEN if new else "#c0392b")
    fig.text(x + .225, .105, sub, fontsize=15, ha="center", color=INK)
fig.text(.5, .035, "Green = metal added, about 2 g per cam. Simulated, not yet tested.", fontsize=14, ha="center", color="#555555")
fig.savefig(REPO / "docs/cards/CAM-DRYPROOF-CAD_done.png")
