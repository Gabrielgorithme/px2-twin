"""CAM-DRYPROOF-CAD: what the edit added and removed, by boolean of the two SolidWorks exports: every lump of new metal with its box, and any
metal the old cam had that the new one has not (must be none).   python docs/cad/CAM-DRYPROOF-CAD/boolean.py [new.step] -> boolean.json"""
import json
import sys
from pathlib import Path

import gmsh

REPO = Path(__file__).resolve().parents[3]
OLD = "docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step"
NEW = "docs/fe/inputs/LeftCam_2026-12-23_dp4.step"
out = dict(label="geometry", old=OLD, new=NEW)
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
try:
    occ = gmsh.model.occ
    for k, p, q in (("added", NEW, OLD), ("removed", OLD, NEW)):
        occ.synchronize()
        gmsh.clear()
        a, b = occ.importShapes(str(REPO / p)), occ.importShapes(str(REPO / q))
        r, _ = occ.cut(a, b)
        occ.synchronize()
        L = [dict(mm3=round(occ.getMass(*d), 4), box=[round(v, 2) for v in occ.getBoundingBox(*d)]) for d in r if d[0] == 3]
        L.sort(key=lambda x: -x["mm3"])
        out[k] = dict(total_mm3=round(sum(x["mm3"] for x in L), 3), lumps=[x for x in L if x["mm3"] > 0.002])
finally:
    gmsh.finalize()
Path(__file__).with_name("boolean.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for k in ("added", "removed"):
    print(k, out[k]["total_mm3"])
    for x in out[k]["lumps"]:
        print("  ", x)
