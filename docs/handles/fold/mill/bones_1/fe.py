"""HANDLE-MILL-BONES-1: HANDLE-GRIP's own solves again on the changed bones -> fe.json
Only the bones' solids change: grip_a's (up.py) with the walnut fields flat (their deeper middles filled) and the side plates' room opened to the inside (geo.lip_cut). Left out, because they only add metal here: slot corner R2.7, stub root R0.5, higher head seats, shallower hollows. Cases, contacts, supports, meshes: grip_a/fe.py, untouched.
fe_first_shape.json: the same with the rear wall at x 4.0 and up to |y| 13, replaced (it raised the round of the plates' pocket from 245 to 278 MPa).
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
    fr = lambda p, e=0.004: O + (c := np.array(p.simplify(e).exterior.coords)[:-1])[:, :1] * AX + c[:, 1:] * AZ
    for n in ("left", "right"):
        gmsh.initialize(["gmsh", "-nopopup"])
        try:
            gmsh.option.setNumber("General.Terminal", 0)
            occ = gmsh.model.occ
            b = [e for e in occ.importShapes(str(SRC / f"up_bone_{n}.brep")) if e[0] == 3]
            v0 = occ.getMass(*b[0])

            def plate(p, y0, y1, e=0.004):
                q = fr(p, e)
                t = [occ.addPoint(x, y0, z) for x, z in q]
                f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(t[i], t[(i + 1) % len(t)]) for i in range(len(t))])])
                return [e for e in occ.extrude([(2, f)], 0, y1 - y0, 0) if e[0] == 3]
            b, _ = occ.fuse(b, sum((plate(p.buffer(0.3), K.FIELD_Y - 0.2, K.FACE, 0.05) for p in K.deeper(n)), []))
            print(n, "fields filled", np.round([occ.getMass(*e) for e in b], 1))
            r, _ = occ.cut(b, plate(K.lip_cut(), 1.0, K.ROOM_Y))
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
