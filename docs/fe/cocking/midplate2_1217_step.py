"""FE-TEST-1219: a round-edged STEP of the px2_2026-12-17 SliderBody_MidPlate2 for the reference solve of the window
fillet (R3.5, centre x -226.837, z 16.502), where the twin's faceted plate (33-gon arc, 11 deg kinks) gives a weak
singularity (117.9 -> 130.4 -> 139.4 MPa at h 0.16 / 0.08 / 0.04 mm).

Source: docs/fe/inputs/SliderBody_MidPlate2_frameB.step (the 12-07 plate, FE-HANDLE's STEP solve). The twin meshes
px2_2026-12-07_final -> px2_2026-12-17 differ in exactly two places (read back from the two twin meshes, printed
below): the rear bush hole at (x -222.897, z 6.5) went from r 3.25 to r 3.0, and the stop boss at x -195 .. -189 grew
the top edge from z 23.0 to 25.4. This script fills the bush hole and cuts it again at r 3.0; the boss is left out
(33 mm from the fillet, on the free top edge; stated in the handoff). It then checks every 12-17 twin vertex against
the new STEP's surface: the only ones farther than 0.1 mm must be the boss's.

    python docs/fe/cocking/midplate2_1217_step.py -> docs/fe/inputs/SliderBody_MidPlate2_1217hole_frameB.step
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

import gmsh  # noqa: E402
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

from tools.fe import twin  # noqa: E402

SRC = REPO / "docs" / "fe" / "inputs" / "SliderBody_MidPlate2_frameB.step"
OUT = REPO / "docs" / "fe" / "inputs" / "SliderBody_MidPlate2_1217hole_frameB.step"
BUSH = (-222.897, 6.5)  # (x, z), axis along y, plate y 7.5 .. 10.5
R_OLD, R_NEW = 3.25, 3.0


def build() -> None:
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        (vol,) = [t for t in occ.importShapes(str(SRC)) if t[0] == 3]
        fill = occ.addCylinder(BUSH[0], 7.5, BUSH[1], 0, 3.0, 0, R_OLD + 0.02)  # exactly the plate thickness
        fused, _ = occ.fuse([vol], [(3, fill)])
        hole = occ.addCylinder(BUSH[0], 7.0, BUSH[1], 0, 4.0, 0, R_NEW)
        cut, _ = occ.cut(fused, [(3, hole)])
        occ.removeAllDuplicates()
        occ.synchronize()
        assert len(gmsh.model.getEntities(3)) == 1, gmsh.model.getEntities(3)
        gmsh.write(str(OUT))
    finally:
        gmsh.finalize()


def check() -> dict:
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(OUT))
        gmsh.model.occ.synchronize()
        bb = gmsh.model.getBoundingBox(-1, -1)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 0.1)
        gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes()
        P = xyz.reshape(-1, 3)
    finally:
        gmsh.finalize()
    V = np.asarray(twin.part_mesh("SliderBody_MidPlate2#1", "px2_2026-12-17", merged=False).vertices, float)
    d, _ = cKDTree(P).query(V)
    far = d > 0.1
    boss = (V[:, 0] > -197) & (V[:, 0] < -187) & (V[:, 2] > 20.5)
    out = dict(bbox=[round(v, 3) for v in bb], n_twin_vertices=int(len(V)), max_dist_mm=round(float(d.max()), 3),
               max_dist_off_boss_mm=round(float(d[~boss].max()), 3), n_far=int(far.sum()),
               n_far_off_boss=int((far & ~boss).sum()))
    print(out, flush=True)
    assert abs(bb[1] - 7.5) < 1e-3 and abs(bb[4] - 10.5) < 1e-3, "plate thickness changed"
    assert out["n_far_off_boss"] == 0, "the STEP differs from the 12-17 twin plate away from the stop boss"
    return out


if __name__ == "__main__":
    build()
    check()
