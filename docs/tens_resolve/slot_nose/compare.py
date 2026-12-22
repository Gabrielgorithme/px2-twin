"""Two checks from the exported files -> readings.json: (1) the saved part's STEP against the solved shape and against the old
part, face by face (area and centroid); (2) the PX2 clearances and overlaps before and after (assembly_check.py).
    python -m docs.tens_resolve.slot_nose.compare"""
import json
from pathlib import Path

import numpy as np

from docs.tens_resolve.geom import AFFINE

R = Path(__file__).resolve().parents[3]
T = R / "scratch" / "tn"


def faces(p):
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        o = gmsh.model.occ
        e = o.importShapes(str(p))
        o.affineTransform(e, AFFINE)
        o.synchronize()
        return np.array([[o.getMass(2, t), *o.getCenterOfMass(2, t)] for _, t in gmsh.model.getEntities(2)]), \
            [gmsh.model.getBoundingBox(2, t) for _, t in gmsh.model.getEntities(2)]
    finally:
        gmsh.finalize()


new, bn = faces(R / "docs/fe/inputs/Tensioner_2026-12-22_nose.step")
sol, _ = faces(T / "r100.step")
old, _ = faces(R / "docs/fe/inputs/Tensioner_2026-12-22.step")


def off(a, b):
    return np.array([np.abs(b - q).max(1).min() for q in a])


d = dict(faces=dict(new=len(new), solved=len(sol), old=len(old)), new_vs_solved_max_difference=round(float(off(new, sol).max()), 6))
ch = np.flatnonzero(off(new, old) > 1e-3)
b = np.array([bn[i] for i in ch])
d["faces_changed_vs_old"] = len(ch)
d["lowest_abs_y_of_a_changed_face"] = round(float(min(min(abs(q[1]), abs(q[4])) for q in b)), 2)
slot = [i for i in range(len(new)) if -205 < bn[i][0] and bn[i][3] < -186.6 and abs(new[i][2]) > 34.6 and abs(new[i][2]) < 43.5 and abs(new[i][3] - 13.7) < .01]
d["slot_wall_faces"] = dict(n=len(slot), max_difference_to_old=round(float(off(new[slot], old).max()), 6))
a, z = (json.loads((T / f"asm_{t}.json").read_text()) for t in ("before", "after"))
for c in ("Load", "Preload"):
    p, q = ({r["b"]: r["distance_mm"] for r in s[c]["clearance"]} for s in (a, z))
    k = {n: [p.get(n), q.get(n)] for n in sorted(set(p) | set(q)) if abs((p.get(n) or 0) - (q.get(n) or 0)) > 0.005}

    def vol(s):
        o = {}
        for r in s[c]["interference"]:
            n = " / ".join(sorted((r["a"], r["b"])))
            o[n] = round(o.get(n, 0) + r["volume_mm3"], 4)
        return o
    v, w = vol(a), vol(z)
    d[c] = dict(parts_measured=[len(p), len(q)], distance_changed_mm=k,
                cable_mm=[[x[n] for n in x if "Cable" in n and "Strings" in n] for x in (p, q)],
                overlap_changed_mm3={n: [v.get(n), w.get(n)] for n in sorted(set(v) | set(w)) if abs((v.get(n) or 0) - (w.get(n) or 0)) > 0.0005 and "HandleStock" not in n.split(" / ")[1] + n.split(" / ")[0] or (n in w) != (n in v)})
print(json.dumps(d, indent=1))
Path(__file__).with_name("readings.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
