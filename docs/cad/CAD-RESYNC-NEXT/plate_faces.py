"""CAD-RESYNC-NEXT: which faces PlateSliderV3_M has that PlateSliderV3 (its mirror source) has not.

12-20 reads (SolidWorks, docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20) of both plates, and the STEP of the plate as
saved 12-22 (PLATE-ROUNDS-CAD, exported after the save). Faces are paired by kind and area (0.02 mm2); a face that a new
round trimmed keeps its place, so it is paired on its box centre afterwards.

    python docs/cad/CAD-RESYNC-NEXT/plate_faces.py   -> plate_faces.json
Labels: measured (CAD read-back and CAD export)."""
import json
from collections import Counter
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RR = ROOT / "docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20"
KIND = {"Plane": "plane", "Cylinder": "cyl", "Cone": "cone", "Torus": "torus"}


def sw(name):
    fs = json.loads((RR / f"{name}.json").read_text(encoding="utf-8"))["faces"]
    return [{"k": f["k"], "area": f["area"], "box": f["box"], "r": f.get("r"), "feat": f["feat"]} for f in fs]


def step(path):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(path))
        gmsh.model.occ.synchronize()
        out = []
        for d, t in gmsh.model.getEntities(2):
            x = gmsh.model.occ.getBoundingBox(2, t)
            lo, hi = gmsh.model.getParametrizationBounds(2, t)
            uv = [(a + b) / 2 for a, b in zip(lo, hi)]
            k = np.abs(gmsh.model.getCurvature(2, t, uv))
            k = float(np.max(k))
            out.append({"k": KIND.get(gmsh.model.getType(2, t), gmsh.model.getType(2, t)), "area": round(gmsh.model.occ.getMass(2, t), 4),
                        "box": [round(v, 3) for v in x], "r": round(1 / k, 3) if k > 1e-9 else None})
        return out
    finally:
        gmsh.finalize()


def unpaired(a, b, tol=0.02):
    """Faces of a with no partner (same kind, same area) in b, and the reverse."""
    b = list(b)
    left = []
    for f in a:
        j = next((i for i, g in enumerate(b) if g["k"] == f["k"] and abs(g["area"] - f["area"]) < tol), None)
        left.append(f) if j is None else b.pop(j)
    return left, b


v3, m = sw("PlateSliderV3"), sw("PlateSliderV3_M")
now = step(ROOT / "docs/cad/PLATE-ROUNDS-CAD/PlateSliderV3_M_saved.step")
e1, l1 = unpaired(m, v3)
e2, l2 = unpaired(now, m)
out = {"label": "measured", "counts": {"PlateSliderV3 12-20": len(v3), "PlateSliderV3_M 12-20": len(m), "PlateSliderV3_M 12-22": len(now)},
       "kinds": {"V3": Counter(f["k"] for f in v3), "M_12-20": Counter(f["k"] for f in m), "M_12-22": Counter(f["k"] for f in now)},
       "M_12-20_not_in_V3": e1, "V3_not_in_M_12-20": l1, "M_12-22_not_in_M_12-20": e2, "M_12-20_not_in_M_12-22": l2}
# STEP cuts full cylinders in two and the rounds trim their neighbours, so the new faces are told by their radius
rad = lambda fs: {(f["k"], round(f["r"], 2)) for f in fs if f["k"] in ("cyl", "torus") and f["r"]}
old_r = {r for _, r in rad(m)} | {round(f["r"], 2) for f in m if f["r"]}
out["radii_new_12-22"] = sorted([k, r, round(sum(f["area"] for f in now if f["k"] == k and f["r"] and round(f["r"], 2) == r), 3)]
                                for k, r in rad(now) if k == "cyl" and r not in old_r or r in (0.3, 1.2))
(HERE / "plate_faces.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for k, v in out.items():
    if isinstance(v, list):
        print(k)
        for f in v:
            print("   ", f)
    else:
        print(k, v)
