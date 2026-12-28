"""FRONT-SAFE: the axle cap and the limb clamp with M4 screws, cut from his own solids (25 December export), for the volumes the edit scripts expect.
Cap: 0.5 thicker on its outer side, holes 4.3, no countersink. Clamp: the two tapped holes 3.3 (M4) instead of 2.5, same 4.0 depth.
    python docs/cad/FRONT-SAFE/cap_shape.py      -> cap_shape.json, ExtLimbClamp_new.step, LimbClamp_new.step"""
import json
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
S = "C:/PX2work/scratch/ahead/BENCH-FRONT/solids/"
X = (-6.507, 6.507)
out = {"label": "CAD volumes, mm3"}
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ


def vol():
    return round(sum(occ.getMass(*v) for v in occ.getEntities(3)), 3)


# cap: part frame y -3 (outer face) to 3 (split face), z the axle's direction
cap = occ.importShapes(S + "ExtLimbClamp.step")
out["cap_old"] = vol()
plug = [(3, occ.addCylinder(x, -3, 0, 0, 6, 0, 3.3)) for x in X]
plug, _ = occ.intersect(plug, [(3, occ.addBox(-10, -3, -4, 20, 6, 8))])
bore = [(3, occ.addCylinder(0, 2.757, -5, 0, 0, 10, 3.025))]
plug, _ = occ.cut(plug, bore)
cap, _ = occ.fuse(cap, plug)
slab = occ.copy(cap)
occ.translate(slab, 0, -0.5, 0)
slab, _ = occ.intersect(slab, [(3, occ.addBox(-11, -3.5, -5, 22, 0.6, 10))])
cap, _ = occ.fuse(cap, slab)
cap, _ = occ.cut(cap, [(3, occ.addCylinder(x, -5, 0, 0, 10, 0, 2.15)) for x in X])
out["cap_new"] = vol()
occ.synchronize()
gmsh.write(str(HERE / "ExtLimbClamp_new.step"))
gmsh.clear()
clamp = occ.importShapes(S + "LimbClamp.step")
out["clamp_old"] = vol()
occ.cut(clamp, [(3, occ.addCylinder(10 + x, -7.6, -13.0, 0, 4.0, 0, 1.65)) for x in X])
out["clamp_new"] = vol()
occ.synchronize()
gmsh.write(str(HERE / "LimbClamp_new.step"))
gmsh.finalize()
out["walls_mm"] = {"hole 4.3 to axle bore": round(6.507 - 2.15 - 3.025, 2), "hole 4.3 to cap's end": round(10 - 6.507 - 2.15, 2), "M4 thread to axle bore": round(6.507 - 2 - 3.025, 2),
                   "head 7.0 to cap's side": 0.5, "hole floor to limb slot": round(-2.55 + 3.6, 2)}
A = {"M3": 5.03, "M4": 8.78}
m = {"M3 x 8 countersunk": 7.85e-3 * (4.52 * 6.35 + 22.6), "M4 x 10 socket head": 7.85e-3 * (8.0 * 10 + 154 - 3.0**2 * 0.866 * 2)}
out["grams_per_side_at_the_tips"] = round(4 * (m["M4 x 10 socket head"] - m["M3 x 8 countersunk"]) + 2 * 2.81e-3 * (out["cap_new"] - out["cap_old"] + out["clamp_new"] - out["clamp_old"]), 1)
(HERE / "cap_shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
