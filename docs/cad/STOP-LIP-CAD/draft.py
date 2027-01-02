"""STOP-LIP-CAD: the block with its lip, as a STEP draft (not his CAD) -> StopBlock98A_lip_draft.step, in the part's own frame.

The saved block (STOP-BLOCK-KEEP's outline with his 0.2 mm rounds; volume checked against the CAD read-back of 2027-01-01) plus the lip,
full length, its two free edges rounded 0.2 like the rest.
    python docs/cad/STOP-LIP-CAD/draft.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE.parent / "STOP-BLOCK-KEEP")]
import gmsh  # noqa: E402
import shape as s  # noqa: E402

LIP = [(6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968)]
k = s.corners()
PTS = [(6.0, 0.0), (9.75, 0.0), s.F0, s.F1, k["A"], k["S"], k["F"], k["G"], k["H"]]


def rounded(pts, lip):
    occ = gmsh.model.occ
    s.build(gmsh)
    occ.synchronize()
    v = gmsh.model.getEntities(3)[0]
    if lip:
        q = [occ.addPoint(0, *p) for p in LIP]
        # the lip's foot is sunk 0.1 into the block so that the two fuse cleanly
        d = (0.1 * s.N[0], 0.1 * s.N[1])
        q = [occ.addPoint(0, LIP[0][0] - d[0], LIP[0][1] - d[1]), occ.addPoint(0, LIP[1][0] - d[0], LIP[1][1] - d[1]), q[2], q[3]]
        f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(q[i], q[(i + 1) % 4]) for i in range(4)])])
        occ.fuse([v], [e for e in occ.extrude([(2, f)], 8.1, 0, 0) if e[0] == 3])
        occ.synchronize()
        v = gmsh.model.getEntities(3)[0]
    ed = []
    for _, e in gmsh.model.getEntities(1):
        b = gmsh.model.getBoundingBox(1, e)
        if b[3] - b[0] > 3 and b[4] - b[1] < 1e-3 and b[5] - b[2] < 1e-3 and any(math.dist((b[1], b[2]), p) < 2e-3 for p in pts):
            ed.append(e)
    occ.fillet([v[1]], ed, [0.2])
    occ.synchronize()
    e = gmsh.model.getEntities(3)
    assert len(e) == 1
    return occ.getMass(3, e[0][1])


if __name__ == "__main__":
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.4)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
    (REPO / "scratch/stop_block").mkdir(parents=True, exist_ok=True)
    v = {}
    for nm, lip in (("old", False), ("new", True)):
        gmsh.clear()
        v[nm] = rounded(PTS + (LIP[2:] if lip else []), lip)
        if lip:
            gmsh.write(str(HERE / "StopBlock98A_lip_draft.step"))
        gmsh.model.mesh.generate(2)
        gmsh.write(str(REPO / f"scratch/stop_block/{nm}.stl"))
    gmsh.finalize()
    print({a: round(b, 3) for a, b in v.items()}, "saved CAD 166.667; added", round(v["new"] - v["old"], 2), "mm3")
    assert abs(v["old"] - 166.667) < 0.01
