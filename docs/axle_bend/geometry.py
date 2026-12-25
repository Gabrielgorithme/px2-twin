"""AXLE-BEND: the joint's lengths along the axle, measured on the exports of his saved parts.   python -m docs.axle_bend.geometry  -> geometry.json

Clamp: LimbClamp_s31.step (the part saved 12-23, sha d8b72cd8 in docs/cad/DRYFIRE-GAINS/readback.json). Cam: LeftCam_gr02.step (saved 12-23).
Axle and the clamp's place along it: the twin meshes of his CAD of 12-22 (the 12-23 edit moved the clamps in the bow's plane only)."""
from __future__ import annotations

import json
import os
from pathlib import Path

import gmsh

from px2_twin.sims.carriage_statics.plate_notch_round import _restore_process_env

HERE = Path(__file__).resolve().parent
CORNER = 0.5                          # torus faces at the floor: curvature 2 /mm
CAD = HERE.parents[1] / "docs/cad/DRYFIRE-GAINS"


def faces(step):
    env0 = dict(os.environ)
    gmsh.initialize()               # rewrites the Windows PATH behind os.environ's back: git is then not found
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        return [(gmsh.model.getType(2, t), gmsh.model.getBoundingBox(2, t), gmsh.model.occ.getMass(2, t)) for _, t in gmsh.model.getEntities(2)]
    finally:
        gmsh.finalize()
        _restore_process_env(env0)


def clamp_depth():
    """From the clamp's face towards the cam to the first flat across the bore behind it."""
    z = [b[2] for k, b, a in faces(CAD / "LimbClamp_s31.step") if k == "Plane" and b[5] - b[2] < 0.01]
    return min(v for v in z if v > min(z) + 5) - min(z)


def cam_flat():
    return max(b[5] for k, b, a in faces(CAD / "LeftCam_gr02.step") if k == "Plane" and b[5] - b[2] < 0.01 and a > 100)


def main():
    from tools.fe.twin import part_mesh
    dep, zc = clamp_depth(), cam_flat()
    ax, up, lo = (part_mesh(n).bounds for n in ("6X25#1", "LimbClamp#1", "LimbClamp_Lower#1"))
    m0 = (up[0][2] - lo[1][2]) / 2
    half = (ax[1][2] - ax[0][2]) / 2
    out = {"label": "his CAD, saved parts (measured on exports)", "bore_mouth_from_cam_middle_mm": round(m0, 2), "bore_depth_mm": round(dep, 2),
           "bore_floor_from_cam_middle_mm": round(m0 + dep, 2), "bore_floor_corner_radius_mm": CORNER,
           "axle_length_mm": round(2 * half, 2), "gap_axle_end_to_floor_mm": round(m0 + dep - half, 2), "cam_flat_face_mm": round(zc, 2),
           "gap_clamp_to_cam_mm": round(m0 - zc, 2)}
    (HERE / "geometry.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
