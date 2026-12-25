"""Geometry helpers for FE-CAM: LeftCam.step transformed into frame B (Load pose), mirror check, and fix variants.

All geometry originates from docs/fe/inputs/LeftCam.step (CAD-FIX export, 6170.655 mm^3) and
data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json (Load transform, frame B).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
STEP_PATH = REPO / "docs" / "fe" / "inputs" / "LeftCam.step"
MASS_PROPS_PATH = REPO / "data" / "cad_exports" / "2026-12-04_TWIN-1C_cam" / "cam_mass_properties.json"

# Key part-frame features (LeftCam part frame, origin on Ø10 axle bore, z_part in [-4.2, +4.2])
POST_C_PART = np.array([12.5805, 8.5594], dtype=float)
POST_R = 4.0
POST_THROAT_PART = np.array([11.7643, -3.4129], dtype=float)

H1_C_PART = np.array([-8.1149, 21.3320], dtype=float)
H1_R = 8.0
H1_HOLE_R = 6.97 / 2.0
H1_FIXED_PT_PART = np.array([-10.8933, 1.5283], dtype=float)

BORE_R = 5.0


def load_transform() -> tuple[np.ndarray, np.ndarray]:
    """Return (R, T) for p_B = p_part @ R + T from TWIN-1C Load_transform."""
    data = json.loads(MASS_PROPS_PATH.read_text(encoding="utf-8"))
    lt = data["components"]["A. Cam-1/LeftCam-1"]["Load_transform"]
    R = np.array(lt["R_rowvec"], dtype=float).reshape(3, 3)
    T = np.array(lt["T_mm"], dtype=float)
    return R, T


R_PART_TO_B, T_PART_TO_B = load_transform()
AXLE_B = T_PART_TO_B.copy()
Z_AXIS_B = vec_dir = R_PART_TO_B[2, :].copy()  # part +z in frame B


def part_to_B(pts: np.ndarray | list[float] | tuple[float, ...]) -> np.ndarray:
    arr = np.asarray(pts, dtype=float)
    return arr @ R_PART_TO_B + T_PART_TO_B


def B_to_part(pts: np.ndarray | list[float] | tuple[float, ...]) -> np.ndarray:
    arr = np.asarray(pts, dtype=float)
    return (arr - T_PART_TO_B) @ R_PART_TO_B.T


def vec_part_to_B(v: np.ndarray | list[float] | tuple[float, ...]) -> np.ndarray:
    arr = np.asarray(v, dtype=float)
    return arr @ R_PART_TO_B


def vec_B_to_part(v: np.ndarray | list[float] | tuple[float, ...]) -> np.ndarray:
    arr = np.asarray(v, dtype=float)
    return arr @ R_PART_TO_B.T


def _fillet_ring_occ(occ, cx: float, cy: float, z_face: float, r_cyl: float, rho: float, sign_z: float):
    """Add a smooth fillet ring of radius rho around cylinder (cx, cy, r_cyl) starting on plane z_face.
    sign_z = +1 builds upward (z_face .. z_face+rho), sign_z = -1 builds downward (z_face-rho .. z_face).
    """
    if sign_z > 0:
        ring = occ.addCylinder(cx, cy, z_face - 0.05, 0, 0, rho + 0.05, r_cyl + rho)
        core = occ.addCylinder(cx, cy, z_face - 0.1, 0, 0, rho + 0.2, r_cyl - 0.02)
        tor = occ.addTorus(cx, cy, z_face + rho, r_cyl + rho, rho)
    else:
        ring = occ.addCylinder(cx, cy, z_face - rho, 0, 0, rho + 0.05, r_cyl + rho)
        core = occ.addCylinder(cx, cy, z_face - rho - 0.1, 0, 0, rho + 0.2, r_cyl - 0.02)
        tor = occ.addTorus(cx, cy, z_face - rho, r_cyl + rho, rho)
    res, _ = occ.cut([(3, ring)], [(3, core), (3, tor)])
    return res


def build_leftcam_B(
    gmsh,
    post_root_r: float | None = None,
    h1_root_r: float | None = None,
    post_extra_r: float | None = None,
    h1_collar_r: float | None = None,
    h1_cone_dr: float | None = None,
    post_cone_dr: float | None = None,
    h1_web_shift: float | None = None,
    h1_web_r: float | None = None,
    h1_web_rho: float | None = None,
) -> None:
    """Import LeftCam.step and transform into frame B (Load pose).

    Optional variant parameters apply local part-frame OCC additions BEFORE the frame-B transform
    for checking smallest-fix candidates without editing any CAD file.
    """
    occ = gmsh.model.occ
    imported = occ.importShapes(str(STEP_PATH))
    vols = [d for d in imported if d[0] == 3]
    if not vols:
        occ.synchronize()
        vols = gmsh.model.getEntities(3)

    add_parts = []
    if h1_web_shift is not None and h1_web_r is not None and h1_web_r > 0:
        # Eccentric lobe-side boss web along cable load direction U_S_POST_PART (stays strictly inside R8 on +y back)
        u_s = H1_FIXED_PT_PART - H1_C_PART
        u_s = u_s / np.linalg.norm(u_s)
        c_w = H1_C_PART + float(h1_web_shift) * u_s
        rho_w = float(h1_web_rho or 0.0)
        z_bot = -0.55
        web_cyl = occ.addCylinder(float(c_w[0]), float(c_w[1]), z_bot, 0.0, 0.0, 0.57, float(h1_web_r))
        add_parts.append((3, web_cyl))
        if rho_w > 0:
            ring_w = _fillet_ring_occ(occ, float(c_w[0]), float(c_w[1]), 0.0, float(h1_web_r), rho_w, -1.0)
            clip_w = occ.addCylinder(float(c_w[0]), float(c_w[1]), z_bot, 0.0, 0.0, 0.57, float(h1_web_r) + rho_w + 0.5)
            ring_w, _ = occ.intersect(ring_w, [(3, clip_w)])
            add_parts.extend(ring_w)

    if post_cone_dr is not None and post_cone_dr > 0:
        # Thicken lug/pillar (z=-4.2..0.30) + smooth conical root transition up to z=0.56 (strictly below z=0.60 groove)
        c_lug = occ.addCylinder(POST_C_PART[0], POST_C_PART[1], -4.2, 0.0, 0.0, 4.50, POST_R + post_cone_dr)
        cone_p = occ.addCone(POST_C_PART[0], POST_C_PART[1], 0.30, 0.0, 0.0, 0.26, POST_R + post_cone_dr, POST_R)
        add_parts.extend([(3, c_lug), (3, cone_p)])

    if post_extra_r is not None and post_extra_r > 0:
        # Solid cylinder thickening on the post below the groove and through the root/pillar
        c_post = occ.addCylinder(POST_C_PART[0], POST_C_PART[1], -4.2, 0, 0, 4.8, POST_R + post_extra_r)
        add_parts.append((3, c_post))

    if post_root_r is not None and post_root_r > 0:
        r_base = POST_R + (post_extra_r or 0.0)
        # Post root sits at z_part = 0.3 (lug top face) rising onto the post cylinder (z > 0.3)
        ring_p = _fillet_ring_occ(occ, POST_C_PART[0], POST_C_PART[1], 0.3, r_base, post_root_r, +1.0)
        # Keep only on the lug side (clip below z = 0.3 + post_root_r and outside groove z >= 0.6)
        clip = occ.addCylinder(POST_C_PART[0], POST_C_PART[1], 0.25, 0, 0, min(0.35, post_root_r + 0.05), r_base + post_root_r + 0.5)
        ring_p, _ = occ.intersect(ring_p, [(3, clip)])
        add_parts.extend(ring_p)

    if h1_collar_r is not None and h1_collar_r > 0:
        # Collar / thickened root skirt around H1 boss between z=-0.6 and z=0.0
        col = occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -0.6, 0, 0, 0.6, H1_R + h1_collar_r)
        add_parts.append((3, col))

    if h1_root_r is not None and h1_root_r > 0:
        r_h1 = H1_R + (h1_collar_r or 0.0)
        ring_h = _fillet_ring_occ(occ, H1_C_PART[0], H1_C_PART[1], 0.0, r_h1, h1_root_r, -1.0)
        # Restrict below z=0 and above z=-0.6 (cable groove bottom edge)
        clip_h = occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -min(0.6, h1_root_r), 0, 0, min(0.6, h1_root_r) + 0.05, r_h1 + h1_root_r + 0.5)
        ring_h, _ = occ.intersect(ring_h, [(3, clip_h)])
        add_parts.extend(ring_h)

    if add_parts:
        vols, _ = occ.fuse(vols, add_parts)
        # Re-cut Ø6.97 H1 hole and Ø10 axle bore cleanly to guarantee fixturing holes stay exact
        h1_hole = occ.addCylinder(H1_C_PART[0], H1_C_PART[1], -5.0, 0, 0, 10.0, H1_HOLE_R)
        bore = occ.addCylinder(0.0, 0.0, -5.0, 0, 0, 10.0, BORE_R)
        vols, _ = occ.cut(vols, [(3, h1_hole), (3, bore)])

    # Pure rigid-body rotation about +z followed by translation T (preserves analytic STEP surfaces and exact volume)
    phi_rad = math.atan2(R_PART_TO_B[0, 1], R_PART_TO_B[0, 0])
    occ.rotate(vols, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, phi_rad)
    occ.translate(vols, float(T_PART_TO_B[0]), float(T_PART_TO_B[1]), float(T_PART_TO_B[2]))
    occ.synchronize()


def _cam_group_shifts() -> tuple[np.ndarray, np.ndarray]:
    """translate_B of LeftCam#1 and MirrorLeftCam#1 from the live FE manifest (first LeftCam entry)."""
    ent, mir = _cam_group_entries()
    return np.asarray(ent.get("translate_B", [0.0, 0.0, 0.0]), float), np.asarray(mir.get("translate_B", [0.0, 0.0, 0.0]), float)


def _cam_group_entries() -> tuple[dict, dict]:
    from tools.fe import twin  # CAD-RESYNC-LAST: the live entries (retired ones left out), not FE-CAM.json's own
    ent = next(e for e in twin.manifest_entries() if e["part"] == "LeftCam#1")
    mir = next((m for m in ent.get("mirror_parts", []) if isinstance(m, dict) and m["part"] == "MirrorLeftCam#1"), {})
    return ent, mir


def _off_placement(v: np.ndarray, target: dict) -> np.ndarray:
    """Twin vertices with the target's field placement taken off (rotate_B, LIMB-TWIN 12-18, then translate_B)."""
    from tools.fe import twin
    return twin._unplace(v, twin._rotation(target.get("rotate_B")), target.get("translate_B"))


def check_geometry_and_mirror() -> dict:
    """Verify LeftCam.step against CAD-FIX mass properties and LeftCam#1 / MirrorLeftCam#1 GLB mirror relation."""
    import gmsh
    from scipy.spatial import cKDTree
    from tools.fe import twin

    cad_mp = json.loads(MASS_PROPS_PATH.read_text(encoding="utf-8"))["components"]
    cad_left = cad_mp["A. Cam-1/LeftCam-1"]
    cad_right = cad_mp["MirrorA. Cam-3/MirrorLeftCam-1"]

    # Measure STEP in part frame and frame B
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(STEP_PATH))
        gmsh.model.occ.synchronize()
        vols = gmsh.model.getEntities(3)
        step_vol = float(gmsh.model.occ.getMass(3, vols[0][1]))
        step_com_part = [float(x) for x in gmsh.model.occ.getCenterOfMass(3, vols[0][1])]
        step_bbox_part = [float(x) for x in gmsh.model.getBoundingBox(3, vols[0][1])]
    finally:
        gmsh.finalize()

    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        build_leftcam_B(gmsh)
        vols_b = gmsh.model.getEntities(3)
        step_vol_b = float(gmsh.model.occ.getMass(3, vols_b[0][1]))
        step_com_b = [float(x) for x in gmsh.model.occ.getCenterOfMass(3, vols_b[0][1])]
        step_bbox_b = [float(x) for x in gmsh.model.getBoundingBox(3, vols_b[0][1])]
    finally:
        gmsh.finalize()

    ms = twin.mesh_set_info()
    m_left = twin.part_mesh("LeftCam#1", merged=False)
    m_right = twin.part_mesh("MirrorLeftCam#1", merged=False)
    # FE-EXPORT Decision 4/13: on px2_2026-12-07_final the cam group sits rigidly shifted from px2_2026-12-04 (each side
    # by its own translate_B in manifest.d/FE-CAM.json, 0.05 mm in -y on both); the mirror relation is a property of the
    # shapes, so each side's recorded shift is taken off before comparing (zero when the manifest has none).
    # LIMB-TWIN 12-18: on px2_2026-12-17 each side is also turned (rotate_B, LIMB-PATH's cam re-pose): the whole
    # placement is taken off, so the bounds are those of the placed-back vertices.
    sh_left, sh_right = _cam_group_shifts()
    ent_l, ent_r = _cam_group_entries()
    v_left = _off_placement(np.asarray(m_left.vertices, dtype=float), ent_l)
    v_right = _off_placement(np.asarray(m_right.vertices, dtype=float), ent_r)
    lb = np.array([v_left.min(0), v_left.max(0)])
    rb = np.array([v_right.min(0), v_right.max(0)])
    v_right_mir = v_right.copy()
    v_right_mir[:, 1] *= -1.0
    d_mir, _ = cKDTree(v_left).query(v_right_mir)

    cad_vol = float(cad_left["volume_mm3"])
    vol_diff_pct = 100.0 * (step_vol - cad_vol) / cad_vol
    com_b_diff_cad = float(np.linalg.norm(np.array(step_com_b) - np.array(cad_left["com_B_mm"])))
    com_b_diff_glb = float(np.linalg.norm(np.array(step_com_b) - np.array(m_left.center_mass)))

    glb_bbox_mirror_err = float(max(
        abs(lb[0][0] - rb[0][0]),
        abs(lb[1][0] - rb[1][0]),
        abs(lb[0][1] + rb[1][1]),
        abs(lb[1][1] + rb[0][1]),
        abs(lb[0][2] - rb[0][2]),
        abs(lb[1][2] - rb[1][2]),
    ))

    return {
        "step_file": str(STEP_PATH.relative_to(REPO)).replace("\\", "/"),
        "cad_volume_mm3": round(cad_vol, 4),
        "step_volume_mm3": round(step_vol, 4),
        "step_volume_B_mm3": round(step_vol_b, 4),
        "volume_diff_pct": round(vol_diff_pct, 5),
        "cad_mass_g": round(float(cad_left["mass_g"]), 4),
        "step_com_part_mm": [round(x, 5) for x in step_com_part],
        "cad_com_part_mm": cad_left["part_frame"]["com_mm"],
        "step_com_B_mm": [round(x, 4) for x in step_com_b],
        "cad_com_B_mm": cad_left["com_B_mm"],
        "com_B_diff_vs_cad_mm": round(com_b_diff_cad, 5),
        "com_B_diff_vs_glb_mm": round(com_b_diff_glb, 5),
        "step_bbox_part_mm": [round(x, 4) for x in step_bbox_part],
        "step_bbox_B_mm": [round(x, 4) for x in step_bbox_b],
        "glb_mesh_set": ms["id"],
        "glb_sha256": ms["glb_sha256"],
        "glb_group_shift_left_B_mm": [round(float(x), 6) for x in sh_left],
        "glb_group_shift_right_B_mm": [round(float(x), 6) for x in sh_right],
        "glb_left_n_vertices": int(len(v_left)),
        "glb_right_n_vertices": int(len(v_right)),
        "glb_left_volume_mm3": round(float(m_left.volume), 3),
        "glb_right_volume_mm3": round(float(m_right.volume), 3),
        "glb_left_bbox_B_mm": [round(float(x), 3) for x in np.r_[m_left.bounds[0], m_left.bounds[1]]],
        "glb_right_bbox_B_mm": [round(float(x), 3) for x in np.r_[m_right.bounds[0], m_right.bounds[1]]],
        "mirror_cad_volume_diff_mm3": round(abs(float(cad_left["volume_mm3"]) - float(cad_right["volume_mm3"])), 5),
        "mirror_cad_com_y_sum_mm": round(float(cad_left["com_B_mm"][1] + cad_right["com_B_mm"][1]), 5),
        "mirror_glb_bbox_err_mm": round(glb_bbox_mirror_err, 5),
        "mirror_glb_median_vertex_dist_mm": round(float(np.median(d_mir)), 6),
        "mirror_glb_p95_vertex_dist_mm": round(float(np.percentile(d_mir, 95)), 6),
        "mirror_relation_verified": bool(
            abs(vol_diff_pct) < 0.05
            and abs(step_vol_b - step_vol) < 0.05
            and com_b_diff_cad < 0.01
            and abs(float(cad_left["volume_mm3"]) - float(cad_right["volume_mm3"])) < 0.05
            and abs(float(cad_left["com_B_mm"][1] + cad_right["com_B_mm"][1])) < 0.01
            and glb_bbox_mirror_err < 0.01
            and float(np.median(d_mir)) < 1e-3
        ),
    }
