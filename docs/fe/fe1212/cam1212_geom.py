"""FE-1212: Gabriel's saved LeftCam of 12-12 16:06 (H1 post root R0.5, R11 hub step R0.5, main post root R0.5, cable
groove extended to polar 81.7 deg), from the coordinator's STEP export, in frame B by FE-CAM's transform.

Input: docs/fe/inputs/LeftCam_2026-12-12_fillets.step (copied from OneDrive/PX2/STEP; the old LeftCam.step is kept).
"""

from __future__ import annotations

import math
from pathlib import Path

from docs.fe.cam.cam_geom import R_PART_TO_B, T_PART_TO_B

REPO = Path(__file__).resolve().parents[3]
STEP_1212 = REPO / "docs" / "fe" / "inputs" / "LeftCam_2026-12-12_fillets.step"


def build_leftcam1212_B(gmsh) -> None:
    occ = gmsh.model.occ
    imported = occ.importShapes(str(STEP_1212))
    vols = [d for d in imported if d[0] == 3]
    if not vols:
        occ.synchronize()
        vols = gmsh.model.getEntities(3)
    phi = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(vols, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi)
    occ.translate(vols, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))
    occ.synchronize()
