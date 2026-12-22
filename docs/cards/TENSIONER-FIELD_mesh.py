"""Picture for TENSIONER-FIELD's card: plan section (frame B, z 15) at the Tensioner's rear corner, the twin's part
(px2_2026-12-21) against the solved part (fe_cache 9e4bed245bf73766).   python docs/cards/TENSIONER-FIELD_mesh.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import api, twin  # noqa: E402

f = api.load("9e4bed245bf73766").fields()
new = trimesh.Trimesh(np.asarray(f["nodes"], float), twin.fe_surface(f["tets"], full=False)[0], process=False)
old = twin.part_mesh("Tensioner#1", mesh_set="px2_2026-12-21")
print("largest twin-vertex to solved-part distance, mm:", round(float(twin._point_to_mesh_distance(new, np.asarray(old.vertices)).max()), 2))
fig, ax = plt.subplots(figsize=(10, 8), dpi=120)
for m, c, w, lab in ((old, "#c0392b", 4, "Part the 3D viewer draws (older)"), (new, "#1f5fa8", 4, "Your part today (stress solved on this)")):
    for k, e in enumerate(m.section([0, 0, 1], [0, 0, 15.0]).discrete):
        ax.plot(e[:, 0], e[:, 1], color=c, lw=w, label=lab if k == 0 else None)
ax.set(xlim=(-223, -212), ylim=(9.5, 18.3), aspect="equal")
ax.axis("off")
ax.annotate("up to 1 mm apart", xy=(-218.1, 14.0), xytext=(-222.6, 16.6), fontsize=24, weight="bold",
            arrowprops=dict(arrowstyle="->", lw=3))
ax.set_title("The 3D viewer still has the old Tensioner corner", fontsize=23, weight="bold", pad=14)
ax.legend(loc="lower right", fontsize=16, frameon=False)
fig.savefig(REPO / "docs/cards/TENSIONER-FIELD_mesh.png", bbox_inches="tight", facecolor="white")
