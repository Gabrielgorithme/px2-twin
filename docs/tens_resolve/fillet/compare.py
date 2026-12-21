"""Old (12-20 STEP) against new (12-21 read-back): is Fillet25 the only change?  -> compare.json
Per surface type, the summed face area of the old solid against SolidWorks' faces of today, with the five faces the
fillet touches and its own two faces listed apart (SolidWorks and OCC split round faces differently: sums compare)."""
import json
from collections import defaultdict
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
KIND = {"Plane": "plane", "Cylinder": "cylinder", "Torus": "torus", "Cone": "cone", "Sphere": "sphere",
        "BSpline surface": "bspline", "blend": "bspline"}


def main():
    rb = json.loads((HERE / "readback_2026-12-21.json").read_text(encoding="utf-8"))
    touched = {"underside plane z 17.9": [0], "block sides y 10.5 / -10.6": [9, 40], "R2 corners": [13, 44]}
    fil = [i for i, f in enumerate(rb["faces"]) if f["feature"] == "Fillet25"]
    skip = {i for v in touched.values() for i in v} | set(fil)
    new = defaultdict(float)
    for i, f in enumerate(rb["faces"]):
        if i not in skip:
            new[KIND.get(f["type"], f["type"])] += f["area_mm2"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    occ.importShapes(str(REPO / "docs/fe/inputs/Tensioner_2026-12-20.step"))
    occ.synchronize()
    old, old_t = defaultdict(float), {k: 0.0 for k in touched}
    for _, t in gmsh.model.getEntities(2):
        a, k = occ.getMass(2, t), KIND[gmsh.model.getType(2, t)]
        b = occ.getBoundingBox(2, t)
        if k == "plane" and abs(b[1] + 5.1) < .01 and abs(b[4] + 5.1) < .01 and a > 200:
            old_t["underside plane z 17.9"] += a
        elif k == "plane" and abs(abs(b[2]) - 10.55) < .01 and abs(b[2] - b[5]) < .01 and a > 200:
            old_t["block sides y 10.5 / -10.6"] += a
        elif k == "cylinder" and 26.6 < b[0] < 26.7 and 28.5 < b[3] < 28.7 and a < 20:
            old_t["R2 corners"] += a
        else:
            old[k] += a
    v = occ.getMass(3, 1)
    gmsh.finalize()
    out = {"label": "measured (CAD read-back)", "volume_mm3": {"old": round(v, 3), "new": round(rb["mass"]["volume_mm3"], 3)},
           "untouched_faces_area_mm2": {k: {"old": round(old[k], 3), "new": round(new[k], 3)} for k in sorted(new)},
           "touched_faces_area_mm2": {k: {"old": round(old_t[k], 3), "new": round(sum(rb["faces"][i]["area_mm2"] for i in v2), 3)}
                                      for k, v2 in touched.items()},
           "Fillet25_faces_area_mm2": [round(rb["faces"][i]["area_mm2"], 3) for i in fil]}
    (HERE / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


main()
