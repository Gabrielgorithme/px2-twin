"""HANDLE-MILL-BONES-1: HANDLE-GRIP's own solves again on the bones with the room of the side plates opened to the inside from x 19 back to 4.0 -> fe.json
Only the bones' solids change: grip_a's (up.py) with geo.lip_cut taken off up to |y| 13, 2 mm more than the plan asks for. Cases, contacts, supports, meshes: grip_a/fe.py, untouched.
python fe.py make            the two solids -> scratch/mb1/work/solids
python fe.py CASE ... [--fine] [--mesh]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FOLD = HERE.parents[1]
sys.path[:0] = [str(HERE), str(FOLD / "grip_a"), str(FOLD / "option6"), str(ROOT)]
SRC, WORK = ROOT / "scratch/mb1/solids", ROOT / "scratch/mb1/work"
O, AX, AZ = np.array([-288.5754, -30.0]), np.array([0.95106, -0.30902]), np.array([0.30902, 0.95106])      # part frame of the bones in the handle's own frame


def make():
    import gmsh
    import geo as K
    (WORK / "solids").mkdir(parents=True, exist_ok=True)
    for f in SRC.glob("*.brep"):
        shutil.copy(f, WORK / "solids" / f.name)
    p = np.array(K.lip_cut().simplify(0.004).exterior.coords)[:-1]
    q = O + p[:, :1] * AX + p[:, 1:] * AZ
    for n in ("left", "right"):
        gmsh.initialize(["gmsh", "-nopopup"])
        try:
            gmsh.option.setNumber("General.Terminal", 0)
            occ = gmsh.model.occ
            b = [e for e in occ.importShapes(str(SRC / f"up_bone_{n}.brep")) if e[0] == 3]
            v0 = occ.getMass(*b[0])
            t = [occ.addPoint(x, 1.0, z) for x, z in q]
            f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(t[i], t[(i + 1) % len(t)]) for i in range(len(t))])])
            tool = [e for e in occ.extrude([(2, f)], 0, 12.0, 0) if e[0] == 3]
            r, _ = occ.cut(b, tool)
            occ.synchronize()
            v = [occ.getMass(*e) for e in r]
            k = r[int(np.argmax(v))]
            occ.remove([e for e in r if e != k], recursive=True)
            occ.synchronize()
            print(n, "mm3", round(v0, 1), "->", np.round(v, 2), flush=True)
            gmsh.write(str(WORK / "solids" / f"up_bone_{n}.brep"))
        finally:
            gmsh.finalize()


def main():
    import grip_a                                                  # noqa: F401  first: it puts the new outline into links.py
    import grip_p as P
    P.OUT = type(P.OUT)(WORK) if not isinstance(P.OUT, str) else str(WORK)
    import importlib.util
    s = importlib.util.spec_from_file_location("fe_grip", FOLD / "grip_a/fe.py")
    F = importlib.util.module_from_spec(s)
    s.loader.exec_module(F)
    F.HERE = HERE
    F.main()


if __name__ == "__main__":
    make() if sys.argv[1] == "make" else main()
