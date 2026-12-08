"""LimbClamp frame-B geometries for FE-BOW (separated from bow_geom.py so Tensioner cache keys stay intact)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import bow_geom as BG

STEP_CLAMP = BG.STEP_CLAMP
R_CLAMP = BG.R_CLAMP
T_CLAMP = BG.T_CLAMP
PIN_LOC = BG.PIN_LOC
Z_PIN_LOC = BG.Z_PIN_LOC
Z_LIMB_LOC = BG.Z_LIMB_LOC
CAM_Z_MID_B = BG.CAM_Z_MID_B
clamp_to_B = BG.clamp_to_B
clamp_vec_B = BG.clamp_vec_B
_occ_affine_4x4 = BG._occ_affine_4x4
limb_clamp_rigid = BG.limb_clamp_rigid


def limb_clamp_assembly(gmsh):
    """Self-equilibrating 3-body LimbClamp assembly in frame B (LimbClamp#1 pose):
    - body 0: LimbClamp.step + fused LimbClampSpacer
    - body 1: 6X25 steel axle pin (R = PIN_LOC[2] = 3.025 mm line-to-line initial touch, z_loc -17.0 .. -9.1)
    - body 2: ExtLimbClamp half-clamp (y -13.5..-7.5) with half-bore and exact M3 bolt holes (x = 3.493, 16.507)
    """
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP_CLAMP))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    clamp_vols, _ = occ.fuse(part, [(3, sp_)])

    # Body 1: 6X25 steel axle pin (z_loc -17.0 .. -9.1), R=3.025 matching FE-CCX line-to-line initial contact
    pin = occ.addCylinder(PIN_LOC[0], PIN_LOC[1], Z_PIN_LOC[0], 0, 0, Z_PIN_LOC[1] - Z_PIN_LOC[0], PIN_LOC[2])

    # Body 2: ExtLimbClamp half-clamp (x 0..20, y -13.5..-7.5, z -17..-9) with half-bore and two Ø2.5 M3 bolt holes
    ext_blk = occ.addBox(0.0, -13.5, -17.0, 20.0, 6.0, 8.0)
    ext_bore = occ.addCylinder(PIN_LOC[0], PIN_LOC[1], -17.5, 0, 0, 9.0, PIN_LOC[2])
    ext_m3_1 = occ.addCylinder(3.493, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_m3_2 = occ.addCylinder(16.507, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_vols, _ = occ.cut([(3, ext_blk)], [(3, ext_bore), (3, ext_m3_1), (3, ext_m3_2)])

    all_vols = clamp_vols + [(3, pin)] + ext_vols
    occ.affineTransform(all_vols, _occ_affine_4x4())
    occ.synchronize()
