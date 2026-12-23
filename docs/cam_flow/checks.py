"""CAM-FLOW: the redrawn cam against the cam it is drawn on (his, before the dry-fire metal).
  boolean  what was added and what was removed, lump by lump. Removed must be only the old ramp and the window by the dead end: both string
           tracks, the bore, both posts and the holes are then unchanged
  swept    new metal stays inside the volume the old cam sweeps round its axle, height by height, so limbs, clamps, bearing and frame keep
           their gaps at any cam angle (method of docs/cad/CAM-DRYPROOF-CAD/swept.py); and no new metal in the axle bore or the cable post's hole
  python -m docs.cam_flow.checks f2     -> checks.json"""
import json
import sys
from pathlib import Path

import numpy as np

from docs.cam_flow.shape import BASE, H1, REPO, step_of


def boolean(new):
    import gmsh
    out = {}
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        for k, p, q in (("added", new, BASE), ("removed", BASE, new)):
            gmsh.clear()
            a, b = occ.importShapes(str(REPO / p)), occ.importShapes(str(REPO / q))
            r, _ = occ.cut([d for d in a if d[0] == 3], [d for d in b if d[0] == 3])
            L = [dict(mm3=round(occ.getMass(*d), 4), box=[round(v, 2) for v in occ.getBoundingBox(*d)]) for d in r if d[0] == 3]
            L.sort(key=lambda x: -x["mm3"])
            out[k] = dict(total_mm3=round(sum(x["mm3"] for x in L), 3), lumps=[x for x in L if x["mm3"] > 0.002])
    finally:
        gmsh.finalize()
    return out


def swept(new):
    import trimesh
    from scipy.spatial import cKDTree
    from docs.cam_dryproof.cutter import mesh_of
    a, b = mesh_of(BASE, 0.4), mesh_of(new, 0.4)
    P = np.r_[b.vertices, trimesh.sample.sample_surface(b, 400000, seed=0)[0]]
    O = np.r_[a.vertices, trimesh.sample.sample_surface(a, 3000000, seed=0)[0]]
    # a new window wall is also "surface off the old one", but no new metal reaches past it: harmless for the largest radius
    P = P[cKDTree(O).query(P)[0] > 0.05]
    r, ro, rows = np.hypot(P[:, 0], P[:, 1]), np.hypot(O[:, 0], O[:, 1]), []
    for z in np.arange(-4.2, 4.2, 0.3):
        m, n = (P[:, 2] >= z) & (P[:, 2] < z + .3), (O[:, 2] >= z - .02) & (O[:, 2] < z + .32)
        if m.any():
            rows.append(dict(z=[round(float(z), 1), round(float(z + .3), 1)], new_r_max_mm=round(float(r[m].max()), 2), old_r_max_mm=round(float(ro[n].max()), 2)))
    hole = {k: round(float(R - np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]).min()), 3) for k, c, R in (("axle bore, R 5.0", (0, 0), 5.0), ("cable post's hole, R 3.5", H1, 3.5))}
    return dict(new_z_mm=[round(float(P[:, 2].min()), 3), round(float(P[:, 2].max()), 3)], old_z_mm=np.round(a.bounds[:, 2], 3).tolist(),
                least_margin_mm=round(min(q["old_r_max_mm"] - q["new_r_max_mm"] for q in rows), 2), into_holes_mm_negative_is_clear=hole, layers=rows)


if __name__ == "__main__":
    f = Path(__file__).with_name("checks.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in sys.argv[1:]:
        res[t] = dict(label="geometry", old=BASE, new=step_of(t), boolean=boolean(step_of(t)), swept=swept(step_of(t)))
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        for k in ("added", "removed"):
            print(k, res[t]["boolean"][k]["total_mm3"], *res[t]["boolean"][k]["lumps"], sep="\n  ")
        print({k: v for k, v in res[t]["swept"].items()})
