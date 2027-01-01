"""CAD-RESYNC-REAR: HANDLE-REAR-LOOK's governing handle solves (docs/fe/handle_rear/solve.py and halves.py: loads, holds, contacts, limits unchanged) on the bow piece and grip halves as saved on 1 January
(HANDLE-SKIN-CAD's skin), which lie over 0.05 mm off the shapes solved there. CalculiX on Winder. simulated; 400 N knock assumed.

    python docs/cad/CAD-RESYNC-REAR/handle_solve.py place                                                   steps/*.step -> frame B, scratch/rear/<SHAPE>/
    python docs/cad/CAD-RESYNC-REAR/handle_solve.py bow bow_folded_turn bow_folded_back bow_down [--fine]   -> handle_bow.json
    python docs/cad/CAD-RESYNC-REAR/handle_solve.py halves downK_left_5 foldedK_left_5 --spot               -> handle_halves.json
    ... halves downK_left_5 (second density), halves downK_left_5_100 --spot --finer (the same case, all of the load, on a third mesh)
First: docs/handles/fold/easy_mill/easy.py key bow."""
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
SHAPE = "keep_cad0101"                                                  # "keep": the lower edge is held only where the middle part stands behind it, as for the shape he chose


def place():
    import gmsh
    parts = json.loads((REPO / "data/cad_sync/records/2027-01-01_wholebow_rear.json").read_text(encoding="utf-8"))["parts"]
    out = REPO / "scratch/rear" / SHAPE
    out.mkdir(parents=True, exist_ok=True)
    for n in ("HandleBowPiece", "HandleBoneLeft", "HandleBoneRight"):
        t = np.array(parts[n]["instances"][0]["transform"])
        R, o = t[:9].reshape(3, 3).T, t[9:12]
        gmsh.initialize(["g", "-nopopup"])
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        b = [e for e in occ.importShapes(str(HERE / f"steps/{n}.step")) if e[0] == 3]
        occ.affineTransform(b, np.c_[R, o].ravel().tolist())
        occ.synchronize()
        v = occ.getMass(*b[0])
        assert len(b) == 1 and abs(v - parts[n]["volume_mm3"]) < 2e-3 * v, (n, v)
        print(n, "box B", np.round(occ.getBoundingBox(*b[0]), 2), "mm3", round(v, 1), "CAD", parts[n]["volume_mm3"])
        gmsh.write(str(out / f"{n}.step"))
        gmsh.finalize()


def bow_as_saved():
    import gmsh
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    b = [e for e in gmsh.model.occ.importShapes(str(HERE / "steps/HandleBowPiece.step")) if e[0] == 3]
    gmsh.model.occ.synchronize()
    print("part axes box", np.round(gmsh.model.occ.getBoundingBox(*b[0]), 2), "mm3", round(gmsh.model.occ.getMass(*b[0]), 1))
    (REPO / "scratch/look").mkdir(exist_ok=True)
    gmsh.write(str(REPO / "scratch/look/bow_new.brep"))
    gmsh.finalize()


def run(script, name, argv):
    os.environ["REAR_SHAPE"] = SHAPE
    sys.argv = [script, *argv]
    s = importlib.util.spec_from_file_location("rear_" + Path(script).stem, REPO / "docs/fe/handle_rear" / script)
    m = importlib.util.module_from_spec(s)
    src = (REPO / "docs/fe/handle_rear" / script).read_text(encoding="utf-8")
    if script == "solve.py":                                            # his export is already in the part's own axes: taken as it is, one move less (a second free transform made the half cut fail)
        assert src.count("\nown_axes()\n") == 1
        bow_as_saved()
        src = src.replace("\nown_axes()\n", "\n")
    exec(compile(src, s.origin, "exec"), m.__dict__)                    # noqa: S102

    class Here:                                                         # the study's own result file stays as it is
        def __truediv__(self, _):
            return HERE / name
    if script == "solve.py":
        src = src.split('if __name__ == "__main__":')[1]
        m.HERE = Here()
        exec(compile("if True:" + src, script, "exec"), m.__dict__)     # noqa: S102  its own main block
    else:
        m.T.HERE = Here()
        if "--finer" in argv:                                           # every size 8 % smaller: another mesh where the first one's contact settled in a wrong state
            old = m.T.case
            m.T.case = lambda n, z=1.0: old(n, 0.92 * z)
        m.T.main()


if __name__ == "__main__":
    a = sys.argv[1:]
    place() if a[0] == "place" else run("solve.py", "handle_bow.json", a[1:]) if a[0] == "bow" else run("halves.py", "handle_halves.json", a[1:])
