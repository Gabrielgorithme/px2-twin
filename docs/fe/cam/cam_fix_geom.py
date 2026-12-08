"""Modified-geometry OCC builders for FE-CAM smallest-fix verification (no CAD file edited).

Keeps cam_geom.py untouched so every baseline cache key in C:/PX2work/fe_cache remains valid.
"""

from __future__ import annotations

import math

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


def _smooth_fillet_ring(occ, cx: float, cy: float, z_face: float, r_cyl: float, rho: float, sign_z: float):
    """Build a solid fillet ring of radius rho around cylinder (cx, cy, r_cyl) from plane z_face.

    Uses an inner core radius (r_cyl - 0.5) well inside the cylinder to avoid grazing tangent
    slivers against existing STEP R0.2 fillets during OCC boolean fuse.
    """
    if sign_z > 0:
        ring = occ.addCylinder(cx, cy, z_face - 0.15, 0.0, 0.0, rho + 0.15, r_cyl + rho)
        core = occ.addCylinder(cx, cy, z_face - 0.25, 0.0, 0.0, rho + 0.40, r_cyl - 0.5)
        tor = occ.addTorus(cx, cy, z_face + rho, r_cyl + rho, rho)
    else:
        ring = occ.addCylinder(cx, cy, z_face - rho, 0.0, 0.0, rho + 0.15, r_cyl + rho)
        core = occ.addCylinder(cx, cy, z_face - rho - 0.15, 0.0, 0.0, rho + 0.40, r_cyl - 0.5)
        tor = occ.addTorus(cx, cy, z_face - rho, r_cyl + rho, rho)
    res, _ = occ.cut([(3, ring)], [(3, core), (3, tor)])
    return res


def build_leftcam_fix_B(
    gmsh,
    h1_root_r: float | None = None,
    h1_new_r: float | None = None,
    post_new_r: float | None = None,
    post_root_r: float | None = None,
    step_fillet_r: float | None = None,
) -> None:
    """Import LeftCam.step, apply clean Fix A or Fix B geometry additions, and transform to frame B."""
    occ = gmsh.model.occ
    imported = occ.importShapes(str(STEP_PATH))
    vols = [d for d in imported if d[0] == 3]
    if not vols:
        occ.synchronize()
        vols = gmsh.model.getEntities(3)

    modified = False

    # Fillet on the sharp z = 0 step: R11 cable-disc wall meeting the primary lobe underside
    # (concave circle edge at r = 11, z = 0, x_part -9.84..-3.03). Stays above the cable groove (z <= -0.6).
    if step_fillet_r:
        occ.synchronize()
        edges = []
        for _, e in gmsh.model.getEntities(1):
            bb = gmsh.model.getBoundingBox(1, e)
            if (abs(bb[2]) < 0.02 and abs(bb[5]) < 0.02 and abs(bb[0] + 9.84) < 0.05 and abs(bb[3] + 3.03) < 0.05
                    and abs(bb[1] - 4.92) < 0.05 and abs(bb[4] - 10.57) < 0.05):
                edges.append(e)
        if len(edges) != 1:
            raise RuntimeError(f"z = 0 step edge not found uniquely: {edges}")
        vols = occ.fillet([v[1] for v in vols], edges, [float(step_fillet_r)])
        vols = [d for d in vols if d[0] == 3]
        modified = True

    # Primary post enlargement + root fillet (Fix B) or root fillet alone
    if post_new_r is not None and post_new_r > POST_R:
        modified = True
        p_parts = [(3, occ.addCylinder(POST_C_PART[0], POST_C_PART[1], -4.2, 0.0, 0.0, 8.4, float(post_new_r)))]
        if post_root_r is not None and post_root_r > 0:
            p_parts.extend(
                _smooth_fillet_ring(occ, POST_C_PART[0], POST_C_PART[1], 0.30, float(post_new_r), float(post_root_r), +1.0)
            )
        vols, _ = occ.fuse(vols, p_parts)
        post_gr = occ.addTorus(POST_C_PART[0], POST_C_PART[1], 2.1, float(post_new_r), 1.5)
        vols, _ = occ.cut(vols, [(3, post_gr)])
    elif post_root_r is not None and post_root_r > 0:
        modified = True
        p_ring = _smooth_fillet_ring(occ, POST_C_PART[0], POST_C_PART[1], 0.30, POST_R, float(post_root_r), +1.0)
        vols, _ = occ.fuse(vols, p_ring)

    # H1 cable boss enlargement + root fillet (Fix B) or root fillet alone (Fix A)
    if h1_new_r is not None and h1_new_r > H1_R:
        modified = True
        h_parts = [(3, occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -4.2, 0.0, 0.0, 4.25, float(h1_new_r)))]
        if h1_root_r is not None and h1_root_r > 0:
            h_parts.extend(
                _smooth_fillet_ring(occ, H1_C_PART[0], H1_C_PART[1], 0.0, float(h1_new_r), float(h1_root_r), -1.0)
            )
        vols, _ = occ.fuse(vols, h_parts)
        h1_gr = occ.addTorus(H1_C_PART[0], H1_C_PART[1], -2.1, float(h1_new_r), 1.5)
        vols, _ = occ.cut(vols, [(3, h1_gr)])
    elif h1_root_r is not None and h1_root_r > 0:
        modified = True
        h_ring = _smooth_fillet_ring(occ, H1_C_PART[0], H1_C_PART[1], 0.0, H1_R, float(h1_root_r), -1.0)
        vols, _ = occ.fuse(vols, h_ring)

    if modified:
        # Guarantee fixturing holes (Ø6.97 H1 hole and Ø10 axle bore) remain exact
        h1_hole = occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -5.0, 0.0, 0.0, 10.0, H1_HOLE_R)
        bore = occ.addCylinder(0.0, 0.0, -5.0, 0.0, 0.0, 10.0, BORE_R)
        vols, _ = occ.cut(vols, [(3, h1_hole), (3, bore)])

    phi_rad = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(vols, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi_rad)
    occ.translate(vols, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))
    occ.synchronize()
