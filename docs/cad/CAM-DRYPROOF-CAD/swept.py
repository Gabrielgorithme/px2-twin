"""CAM-DRYPROOF-CAD: the new metal stays inside the volume the old cam already sweeps round its axle, so limbs, clamps, bearing and frame keep the
gaps they had whatever the cam angle (the cords are in docs/cam_dryproof/clear.json). Per z layer (0.3 mm): largest and smallest radius of the
new surface more than 0.05 mm off the old one, against the old cam's largest radius.   python docs/cad/CAM-DRYPROOF-CAD/swept.py -> swept.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
import trimesh  # noqa: E402
from docs.cam_dryproof.cutter import mesh_of  # noqa: E402

(REPO / "scratch/dp").mkdir(parents=True, exist_ok=True)
OLD, NEW = "docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step", "docs/fe/inputs/LeftCam_2026-12-23_dp4.step"
a, b = mesh_of(OLD, 0.4), mesh_of(NEW, 0.4)
P = np.r_[b.vertices, trimesh.sample.sample_surface(b, 400000, seed=0)[0]]
O = np.r_[a.vertices, trimesh.sample.sample_surface(a, 3000000, seed=0)[0]]
P = P[cKDTree(O).query(P)[0] > 0.05]
r, ro = np.hypot(P[:, 0], P[:, 1]), np.hypot(O[:, 0], O[:, 1])
rows = []
for z in np.arange(-4.2, 4.2, 0.3):
    m, n = (P[:, 2] >= z) & (P[:, 2] < z + .3), (O[:, 2] >= z - .02) & (O[:, 2] < z + .32)
    if m.any():
        rows.append(dict(z=[round(float(z), 1), round(float(z + .3), 1)], new_r_mm=[round(float(r[m].min()), 2), round(float(r[m].max()), 2)], old_r_max_mm=round(float(ro[n].max()), 2)))
hole = {}                                                                  # new metal inside a hole of the old cam: must be none
for k, c, R in (("axle bore, R 5.0", (0, 0), 5.0), ("cable post's hole, R 3.5", (-8.1149, 21.3320), 3.5)):
    hole[k] = round(float(R - np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]).min()), 3)
out = dict(label="geometry", old=OLD, new=NEW, new_z_mm=[round(float(P[:, 2].min()), 3), round(float(P[:, 2].max()), 3)], old_z_mm=np.round(a.bounds[:, 2], 3).tolist(),
           least_margin_mm=round(min(q["old_r_max_mm"] - q["new_r_mm"][1] for q in rows), 2), into_holes_mm=hole, layers=rows)
Path(__file__).with_name("swept.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print({k: v for k, v in out.items() if k != "layers"})
