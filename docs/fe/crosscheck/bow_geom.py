"""FE-BOW geometry definitions in frame B for Tensioner.step and LimbClamp.step (CalculiX via tools/fe).

Separated from fe_bow.py so post-processing edits do not alter the py geometry fingerprint / FE cache keys.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
STEP_TENSIONER = REPO / "docs" / "fe" / "inputs" / "Tensioner.step"
STEP_CLAMP = REPO / "docs" / "fe" / "inputs" / "LimbClamp.step"

# Tensioner frame-B placement (CAD-A3 section 2 / sync_fe.py)
TENS_ORIGIN_B = (-247.487, -0.05, 23.0)
TENS_Y_SYM = -0.05

# LimbClamp#1 frame-B transform from CAD Load pose (docs/cad/CAD-A3/positions_before.json)
_POS_CLAMP = json.loads((REPO / "docs" / "cad" / "CAD-A3" / "positions_before.json").read_text(encoding="utf-8"))[
    "Load"
]["A. Cam-1/LimbClamp-1"]
R_CLAMP = np.array(_POS_CLAMP[:9], float).reshape(3, 3)  # row-vector: p_B = p_loc @ R_CLAMP + T_CLAMP
T_CLAMP = np.array(_POS_CLAMP[9:12], float) * 1000.0
PIN_LOC = (10.0, -7.743, 3.025)
Z_PIN_LOC = (-17.0, -9.1)
Z_LIMB_LOC = (-12.45, 14.5)
CAM_Z_MID_B = 23.317206  # exact mirror plane between LimbClamp#1 (upper) and LimbClamp_Lower#1


def clamp_to_B(pts_loc) -> np.ndarray:
    return np.asarray(pts_loc, float) @ R_CLAMP + T_CLAMP


def clamp_vec_B(v_loc) -> np.ndarray:
    return np.asarray(v_loc, float) @ R_CLAMP


def _occ_affine_4x4():
    M = np.eye(4)
    M[:3, :3] = R_CLAMP.T
    M[:3, 3] = T_CLAMP
    return M[:3, :].ravel().tolist()


def tensioner_half(gmsh):
    """CAD-A3 Tensioner.step placed in frame B and cut at mirror plane y >= -0.05 (+Y half)."""
    occ = gmsh.model.occ
    ents = occ.importShapes(str(STEP_TENSIONER))
    vols = [e for e in ents if e[0] == 3]
    if len(vols) > 1:
        vols = occ.fuse(vols[:1], vols[1:])[0]
    occ.rotate(vols, 0, 0, 0, 1, 0, 0, math.pi / 2)
    occ.translate(vols, *TENS_ORIGIN_B)
    occ.synchronize()
    x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(3, vols[0][1])
    half = occ.addBox(x0 - 5.0, TENS_Y_SYM, z0 - 5.0, (x1 - x0) + 10.0, (y1 - TENS_Y_SYM) + 5.0, (z1 - z0) + 10.0)
    occ.intersect(vols, [(3, half)])
    occ.synchronize()


def limb_clamp_rigid(gmsh):
    """LimbClamp.step + fused LimbClampSpacer in frame B (LimbClamp#1 pose), matching AS-SIZE-FE / FE-CCX."""
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP_CLAMP))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    fused, _ = occ.fuse(part, [(3, sp_)])
    occ.affineTransform(fused, _occ_affine_4x4())
    occ.synchronize()


def limb_clamp_assembly(gmsh):
    """LimbClamp.step + fused spacer (body 0), 6X25 steel pin (body 1), ExtLimbClamp with M3 holes (body 2),
    and upper limb seat block on compression wall (body 3) in frame B (LimbClamp#1 pose).
    """
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP_CLAMP))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    clamp_vols, _ = occ.fuse(part, [(3, sp_)])

    # Body 1: 6X25 Ø6 steel axle pin (z_loc -17.0 .. -9.1)
    pin = occ.addCylinder(PIN_LOC[0], PIN_LOC[1], Z_PIN_LOC[0], 0, 0, Z_PIN_LOC[1] - Z_PIN_LOC[0], 3.0)

    # Body 2: ExtLimbClamp half-clamp (x 0..20, y -13.5..-7.5, z -17..-9) with half-bore and two Ø2.5 M3 bolt holes
    ext_blk = occ.addBox(0.0, -13.5, -17.0, 20.0, 6.0, 8.0)
    ext_bore = occ.addCylinder(PIN_LOC[0], PIN_LOC[1], -17.5, 0, 0, 9.0, PIN_LOC[2])
    ext_m3_1 = occ.addCylinder(3.49, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_m3_2 = occ.addCylinder(16.51, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_vols, _ = occ.cut([(3, ext_blk)], [(3, ext_bore), (3, ext_m3_1), (3, ext_m3_2)])

    # Body 3: Limb seat pad inside slot at upper half (x 3.05..19.9, y 0.5..2.54, z 2.0..14.5)
    seat = occ.addBox(3.05, 0.5, 2.0, 16.85, 2.04, 12.5)

    all_vols = clamp_vols + [(3, pin)] + ext_vols + [(3, seat)]
    occ.affineTransform(all_vols, _occ_affine_4x4())
    occ.synchronize()
