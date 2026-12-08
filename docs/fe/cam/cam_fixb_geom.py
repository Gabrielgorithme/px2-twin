"""Clean Fix B OCC builder (smooth tangent R5.2 primary lug + R10.2 H1 boss) without altering cam_fix_geom.py."""

from __future__ import annotations

import math
import numpy as np

from docs.fe.cam.cam_fix_geom import _smooth_fillet_ring
from docs.fe.cam.cam_geom import (
    BORE_R,
    H1_C_PART,
    H1_HOLE_R,
    H1_R,
    POST_C_PART,
    POST_R,
    R_PART_TO_B,
    STEP_PATH,
    T_PART_TO_B,
)


def build_leftcam_fixB_clean_B(
    gmsh,
    post_new_r: float = 5.2,
    post_root_r: float = 0.28,
    h1_new_r: float = 10.2,
    h1_root_r: float = 0.55,
) -> None:
    """Import LeftCam.step, build smooth tangent R5.2 lug+post and R10.2 H1 boss, and transform to frame B."""
    occ = gmsh.model.occ
    imported = occ.importShapes(str(STEP_PATH))
    vols = [d for d in imported if d[0] == 3]
    if not vols:
        occ.synchronize()
        vols = gmsh.model.getEntities(3)

    parts = []
    if post_new_r > POST_R:
        # Smooth tangent lug (z = -4.2..+0.3) from R11 disc to R=post_new_r post (keeps -2.5 deg cable clearance)
        D = float(np.linalg.norm(POST_C_PART))
        cos_a = (11.0 - float(post_new_r)) / D
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a**2))
        ux, uy = POST_C_PART / D
        nx, ny = ux * cos_a - uy * sin_a, ux * sin_a + uy * cos_a
        p_top_r11 = 11.0 * np.array([nx, ny])
        p_top_post = POST_C_PART + float(post_new_r) * np.array([nx, ny])

        p_bot_r11 = np.array([10.98953, -0.47981])
        dv = POST_C_PART - p_bot_r11
        L_b = float(np.linalg.norm(dv))
        ang_c = math.atan2(dv[1], dv[0])
        ang_t = ang_c - math.acos(float(post_new_r) / L_b)
        p_bot_post = POST_C_PART + float(post_new_r) * np.array([math.cos(ang_t), math.sin(ang_t)])

        pts = [
            occ.addPoint(0.0, 0.0, -4.2),
            occ.addPoint(float(p_bot_r11[0]), float(p_bot_r11[1]), -4.2),
            occ.addPoint(float(p_bot_post[0]), float(p_bot_post[1]), -4.2),
            occ.addPoint(float(p_top_post[0]), float(p_top_post[1]), -4.2),
            occ.addPoint(float(p_top_r11[0]), float(p_top_r11[1]), -4.2),
        ]
        ls = [occ.addLine(pts[i], pts[(i + 1) % 5]) for i in range(5)]
        f_lug = occ.addPlaneSurface([occ.addWire(ls)])
        ext_lug = occ.extrude([(2, f_lug)], 0.0, 0.0, 4.50)
        parts.extend([e for e in ext_lug if e[0] == 3])
        parts.append((3, occ.addCylinder(POST_C_PART[0], POST_C_PART[1], -4.2, 0.0, 0.0, 8.4, float(post_new_r))))
        if post_root_r > 0:
            parts.extend(_smooth_fillet_ring(occ, POST_C_PART[0], POST_C_PART[1], 0.30, float(post_new_r), float(post_root_r), +1.0))

    if h1_new_r > H1_R:
        parts.append((3, occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -4.2, 0.0, 0.0, 4.25, float(h1_new_r))))
        if h1_root_r > 0:
            parts.extend(_smooth_fillet_ring(occ, H1_C_PART[0], H1_C_PART[1], 0.0, float(h1_new_r), float(h1_root_r), -1.0))

    if parts:
        vols, _ = occ.fuse(vols, parts)
        cuts = []
        if post_new_r > POST_R:
            cuts.append((3, occ.addTorus(POST_C_PART[0], POST_C_PART[1], 2.1, float(post_new_r), 1.5)))
        if h1_new_r > H1_R:
            cuts.append((3, occ.addTorus(H1_C_PART[0], H1_C_PART[1], -2.1, float(h1_new_r), 1.5)))
        cuts.append((3, occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -5.0, 0.0, 0.0, 10.0, H1_HOLE_R)))
        cuts.append((3, occ.addCylinder(0.0, 0.0, -5.0, 0.0, 0.0, 10.0, BORE_R)))
        vols, _ = occ.cut(vols, cuts)

    phi_rad = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(vols, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi_rad)
    occ.translate(vols, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))
    occ.synchronize()
