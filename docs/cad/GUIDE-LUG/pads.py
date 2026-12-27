"""For GUIDE-PAD: how deep the carriage's front plastic pads (2x1 Oblong Slider) run into the bolt guide's underside. -> pads.json

    python docs/cad/GUIDE-LUG/pads.py [solid name in solids.json "feet" ...]      needs scratch/pc/guide_*.brep (strength.py take)

The pad's flange as a disc: R3.0 about the front pin's line z 17, |y| 2.5 to 3.5 (box read in his CAD, 2x1 Oblong Slider-4 and -5 in A. Slider), moved along the slot.
Checked against SolidWorks' own overlap in the pose A. Slider is saved in (same file's `solidworks`). Nominal, no play, no tilt of the pad. Simulated on CAD geometry."""
import json
import sys
from pathlib import Path

import gmsh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
XS = (-171.0, -165.0, -159.4, -150.0, -140.0, -136.0, -133.0, -130.0, -60.0, -16.0)

feet = json.loads((HERE / "solids.json").read_text(encoding="utf-8"))["feet"]
o = dict(label="simulated on CAD geometry, nominal, mm and mm3; one pad, frame B; depth = pad's top z 20.0 less the guide's lowest point over it",
         solidworks=dict(label="measured in CAD, A. Slider opened read-only 2026-12-27, saved pose, interference(BoltGuide-1)", volume_mm3_each=0.0607, pads=["2x1 Oblong Slider-4", "2x1 Oblong Slider-5"],
                         overlap_in_the_guides_part_frame=dict(x=[13.065, 14.401], y=[2.5, 3.533], z=[-3.241, -3.103]), pad_box_in_the_guides_part_frame=dict(x=[10.17, 17.29], y=[2.5, 7.5], z=[-9.12, -3.09])),
         at_x={})
gmsh.initialize(interruptible=False)
gmsh.option.setNumber("General.Terminal", 0)
c = gmsh.model.occ
for n in sys.argv[1:] or ["foot2", "saved"]:
    s = c.importShapes(str(REPO / "scratch/pc" / feet[n]["brep"]))
    row = {}
    for x in XS:
        t = c.addCylinder(x, 2.5, 17, 0, 1.0, 0, 3.0)
        before = c.getMass(3, t)
        r, _ = c.intersect([(3, t)], s, removeObject=False, removeTool=False)
        r = [q for q in r if q[0] == 3 and c.getMass(*q) < 0.5 * before]
        row[str(x)] = dict(depth=round(20.0 - min(c.getBoundingBox(*q)[2] for q in r), 3), volume=round(sum(c.getMass(*q) for q in r), 4)) if r else dict(depth=0.0, volume=0.0)
    o["at_x"][n] = row
    print(n, row)
gmsh.finalize()
(HERE / "pads.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
