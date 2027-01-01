"""HANDLE-REAR-LOOK: shape A's grip halves ("flow") in HANDLE-KEY-SEAT's own model (docs/fe/handle_key_seat/seat.py: both halves, his key, his hook; 400 N knock at the toe, one side's slot 0.05 off) -> halves.json. CalculiX on Winder. simulated.
Only the two halves differ from HANDLE-LIP-CAD's row downK_left_5_spot.   Run: python docs/fe/handle_rear/halves.py downK_left_5 foldedK_left_5 --spot [--mesh]"""
import importlib.util
import os
import shutil
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
SHAPE = os.environ.get("REAR_SHAPE", "flow")
CAD = ROOT / "scratch/easy_cad"
CAD.mkdir(exist_ok=True)
for n in ("HandleKey", "HandleMiddle"):
    shutil.copy(ROOT / f"scratch/rear/step/{n}.step", CAD / f"{n}.step")
for side, s in (("left", 1), ("right", -1)):                         # frame B -> the solver's: 21 lower, the handle's middle (y -0.05) at 0, both on the +y side
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    b = [e for e in occ.importShapes(str(ROOT / f"scratch/rear/{SHAPE}/HandleBone{side.capitalize()}.step")) if e[0] == 3]
    assert len(b) == 1
    occ.translate(b, 0, 0.05, -21.0)
    if s < 0:
        occ.mirror(b, 0, 1, 0, 0)
    occ.synchronize()
    print(side, "box", np.round(occ.getBoundingBox(*b[0]), 2), "mm3", round(occ.getMass(*b[0]), 1))
    gmsh.write(str(CAD / f"fe_bone_{side}.brep"))
    gmsh.finalize()
_s = importlib.util.spec_from_file_location("seat", ROOT / "docs/fe/handle_key_seat/seat.py")
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
T.OUT = ROOT / f"scratch/key_seat_{SHAPE}"
T.OUT.mkdir(exist_ok=True)


class Here:                                                          # seat.py writes HERE / "seat.json"
    def __truediv__(self, _):
        return HERE / f"halves_{SHAPE}.json"


T.HERE = Here()
case = T.case
T.case = lambda n, z=1.0: (lambda c: c | {"name": f"rear_{SHAPE}_{n}"})(case(n, z))
if __name__ == "__main__":
    T.main()
