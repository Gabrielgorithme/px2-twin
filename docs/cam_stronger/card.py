"""CAM-STRONGER: the one picture for Gabriel. Grey = his cam today, orange = the added metal (s13 minus today).
  python docs/cam_stronger/card.py "102 %" "76 %"     -> docs/cards/CAM-STRONGER.png
Without numbers: the shape only.
  python docs/cam_stronger/card.py "102 %" "76 %" cad_r02   -> docs/cards/CAM-STRONGER-CAD_done.png (the SolidWorks export, after the edit)
"""
import sys
from pathlib import Path

import gmsh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MP
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_stronger.shapes import step_of  # noqa: E402


def sections(tag, zs):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(REPO / step_of(tag)))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.6)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
    gmsh.model.mesh.generate(2)
    gmsh.write(str(REPO / "scratch/cs/card.stl"))
    gmsh.finalize()
    m = trimesh.load(REPO / "scratch/cs/card.stl")
    out = []
    for z in zs:
        T = np.eye(4)
        T[2, 3] = -z
        out.append(unary_union(m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_2D(to_2D=T)[0].polygons_full))
    return out


def draw(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.area < 0.05:
            continue
        v, c = [], []
        for r in [p.exterior, *p.interiors]:
            q = np.array(r.coords)
            v += q.tolist()
            c += [MP.MOVETO] + [MP.LINETO] * (len(q) - 2) + [MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, c), **kw))


Z = [-0.3, 0.3, 0.8]
DONE = sys.argv[3] if len(sys.argv) > 3 else None
A, B = sections("today", Z), sections(DONE or "s13", Z)
full = unary_union(sections("today", [0.02, 0.3, 2.0, -2.0]))
new = unary_union([b.difference(a.buffer(0.01)).buffer(-0.03).buffer(0.03) for a, b in zip(A, B)])
fig, ax = plt.subplots(figsize=(12, 9.4), dpi=100)
draw(ax, full, fc="#d5d8dc", ec="#5f6670", lw=1.2)
draw(ax, new, fc="#f28c28", ec="#b85f0c", lw=1.0)
ax.set_xlim(-38, 48)
ax.set_ylim(-36, 34)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Your two cams now carry a little more metal" if DONE else "Your cam: a little more metal where it works hardest", fontsize=24, loc="left", pad=12, color="#1f2328")
if len(sys.argv) > 2:
    old, neu = sys.argv[1], sys.argv[2]
    ax.text(23, 17, "Hottest spot, at each shot", fontsize=15, color="#444")
    ax.text(23, 8, old, fontsize=46, color="#5f6670", weight="bold")
    ax.text(23, 4.5, "of its limit, before" if DONE else "of its limit, today", fontsize=15, color="#444")
    ax.text(23, -6, neu, fontsize=46, color="#c4620a", weight="bold")
    ax.text(23, -9.5, "now, with the orange metal" if DONE else "with the orange metal", fontsize=15, color="#444")
ax.text(23, -20, "Orange: about 0.5 mm thicker.\nSame outline, same tracks.", fontsize=14, color="#444", va="top")
(REPO / "docs/cards").mkdir(exist_ok=True)
fig.savefig(REPO / f"docs/cards/CAM-STRONGER{'-CAD_done' if DONE else ''}.png", bbox_inches="tight", facecolor="white")
