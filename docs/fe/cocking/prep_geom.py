"""Step 1: Prepare Frame-B STEP geometries and inspect twin GLB/STEP metadata for FE-COCK.

Outputs:
- docs/fe/inputs/SliderBody_OutPlateV2_frameB.step
- docs/fe/inputs/PlateMidarmV2.step
- docs/fe/inputs/PlateMidarmV2_M.step
- docs/fe/inputs/PlateSliderV3_CARW.step
- docs/fe/inputs/PlateSliderV3_M_CARW.step
- docs/fe/inputs/SliderSpacer_CARW.step
- docs/fe/cocking/geom_meta.json
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
import trimesh
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402

INP_DIR = REPO / "docs" / "fe" / "inputs"
OUT_DIR = REPO / "docs" / "fe" / "cocking"
STEP_1205 = Path(r"C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP")


def read_assigned_materials() -> dict:
    asb = json.loads((REPO / "data" / "cad_snapshots" / "2026-12-01_asbuilt.json").read_text(encoding="utf-8"))
    assigned = asb["materials"]["assigned"]
    out = {}
    for k in ("PlateArm", "PlateArm_ M", "PlateMidarmV2", "PlateMidarmV2_M",
              "SliderBody_OutPlateV2", "MirrorSliderBody_OutPlateV2",
              "PlateSliderV3", "PlateSliderV3_M", "SliderSpacer"):
        if k in assigned:
            out[k] = assigned[k]
    return out


def _sample_occ_points(step_path: Path, n: int = 8000) -> np.ndarray:
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(step_path))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.5)
        gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes()
        pts = xyz.reshape(-1, 3)
        if len(pts) > n:
            idx = np.linspace(0, len(pts) - 1, n, dtype=int)
            pts = pts[idx]
        return pts
    finally:
        gmsh.finalize()


def prepare_outplate_v2() -> dict:
    src = INP_DIR / "SliderBody_OutPlateV2.step"
    dst = INP_DIR / "SliderBody_OutPlateV2_frameB.step"
    m_glb = twin.part_mesh("SliderBody_OutPlateV2#1")
    v_glb = np.asarray(m_glb.vertices)
    lo_g, hi_g = m_glb.bounds
    pts_raw = _sample_occ_points(src)

    # Test all 4 sign combinations for x_B = ±y_p, y_B = ±z_p, z_B = ±x_p with det(R) = +1
    # Axis perm: (y_p, z_p, x_p) -> base det is +1; flipping 0 or 2 signs keeps det = +1
    candidates = []
    for sx, sy, sz in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
        # Wait: base matrix for (y, z, x) has rows [0,1,0; 0,0,1; 1,0,0] -> det = +1.
        # Actually check det explicitly.
        R = np.array([[0, sx, 0], [0, 0, sy], [sz, 0, 0]], float)
        if round(np.linalg.det(R)) != 1:
            continue
        p_rot = pts_raw @ R.T
        shift = 0.5 * ((lo_g - p_rot.min(0)) + (hi_g - p_rot.max(0)))
        p_b = p_rot + shift
        d_s2g = cKDTree(v_glb).query(p_b)[0]
        d_g2s = cKDTree(p_b).query(v_glb)[0]
        med = float(max(np.median(d_s2g), np.median(d_g2s)))
        p95 = float(max(np.percentile(d_s2g, 95), np.percentile(d_g2s, 95)))
        candidates.append((med, p95, R, shift, d_s2g, d_g2s))

    candidates.sort(key=lambda t: t[0])
    med, p95, R, shift, d_s2g, d_g2s = candidates[0]
    print(f"OutPlateV2 best proper rotation: med={med:.4f} mm, p95={p95:.4f} mm, shift={shift.round(4).tolist()}")

    # Build exact rigid transform: apply rotation + translation in OCC and export Frame-B STEP
    # Decompose R into axis-angle or Euler via affineTransform (3x4 row-major)
    mat4 = np.eye(4)
    mat4[:3, :3] = R
    mat4[:3, 3] = shift

    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        ents = gmsh.model.occ.importShapes(str(src))
        gmsh.model.occ.affineTransform(ents, mat4[:3, :].ravel().tolist())
        gmsh.model.occ.synchronize()
        vols = gmsh.model.getEntities(3)
        assert len(vols) == 1
        bb = gmsh.model.getBoundingBox(3, vols[0][1])
        vol = gmsh.model.occ.getMass(3, vols[0][1])
        # Extract all cylindrical holes along Y (axes along y_B)
        holes = []
        for dim, tag in gmsh.model.getEntities(2):
            if gmsh.model.getType(dim, tag) == "Cylinder":
                sbb = gmsh.model.getBoundingBox(dim, tag)
                dy = sbb[4] - sbb[1]
                rx = 0.5 * (sbb[3] - sbb[0])
                rz = 0.5 * (sbb[5] - sbb[2])
                if abs(dy - 2.0) < 0.05 and abs(rx - rz) < 0.05 and rx < 4.5:
                    cx = 0.5 * (sbb[0] + sbb[3])
                    cz = 0.5 * (sbb[2] + sbb[5])
                    holes.append(dict(x=round(cx, 4), z=round(cz, 4), r=round(0.5 * (rx + rz), 4)))
        # Deduplicate holes by (x, z, r)
        uniq_holes = []
        for h in sorted(holes, key=lambda q: (q["x"], q["z"])):
            if not any(math.hypot(h["x"] - u["x"], h["z"] - u["z"]) < 0.05 for u in uniq_holes):
                uniq_holes.append(h)
        gmsh.write(str(dst))
    finally:
        gmsh.finalize()

    # Check mirror symmetry of GLB
    m_mir = twin.part_mesh("MirrorSliderBody_OutPlateV2#1")
    va_m = np.asarray(m_glb.vertices).copy()
    va_m[:, 1] *= -1.0
    vb = np.asarray(m_mir.vertices)
    mir_err = float(max(cKDTree(vb).query(va_m)[0].max(), cKDTree(va_m).query(vb)[0].max()))

    return dict(
        step_frame_b=str(dst.relative_to(REPO)).replace("\\", "/"),
        affine_3x4=mat4[:3, :].round(6).tolist(),
        step_bbox=[round(float(x), 4) for x in bb],
        glb_bbox=np.round(m_glb.bounds, 4).tolist(),
        step_vol_mm3=round(float(vol), 3),
        glb_vol_mm3=round(float(m_glb.volume), 3),
        surface_dist_med_mm=round(med, 4),
        surface_dist_p95_mm=round(p95, 4),
        mirror_hausdorff_mm=round(mir_err, 5),
        holes_B=uniq_holes,
    )


def _export_single_solid(src_step: Path, keep_tag: int, out_step: Path) -> dict:
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(src_step))
        gmsh.model.occ.synchronize()
        vols = gmsh.model.getEntities(3)
        drop = [(d, t) for d, t in vols if t != keep_tag]
        gmsh.model.occ.remove(drop, recursive=True)
        gmsh.model.occ.synchronize()
        kept = gmsh.model.getEntities(3)
        assert len(kept) == 1, f"expected 1 solid, got {kept}"
        t = kept[0][1]
        bb = [round(float(x), 4) for x in gmsh.model.getBoundingBox(3, t)]
        vol = round(float(gmsh.model.occ.getMass(3, t)), 3)
        # Collect cylindrical bores along y
        bores = []
        for sd, st in gmsh.model.getBoundary([(3, t)], oriented=False):
            if gmsh.model.getType(sd, st) == "Cylinder":
                sbb = gmsh.model.getBoundingBox(sd, st)
                rx = 0.5 * (sbb[3] - sbb[0])
                rz = 0.5 * (sbb[5] - sbb[2])
                if abs(rx - rz) < 0.05 and 1.0 < rx < 4.0:
                    bores.append(dict(
                        x=round(0.5 * (sbb[0] + sbb[3]), 4),
                        z=round(0.5 * (sbb[2] + sbb[5]), 4),
                        r=round(0.5 * (rx + rz), 4),
                        y0=round(sbb[1], 3),
                        y1=round(sbb[4], 3),
                    ))
        gmsh.write(str(out_step))
        return dict(step=str(out_step.relative_to(REPO)).replace("\\", "/"), bbox=bb, vol_mm3=vol, bores=bores)
    finally:
        gmsh.finalize()


def extract_1205_solids() -> dict:
    # Import PX2_2026-12-05_b.STEP ONCE, strip to just the 5 target solids, write scratch/five_solids.step
    scratch_step = REPO / "scratch" / "fe_cock_five_solids.step"
    scratch_step.parent.mkdir(parents=True, exist_ok=True)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    found = {}
    try:
        gmsh.model.occ.importShapes(str(STEP_1205))
        gmsh.model.occ.synchronize()
        keep_tags = set()
        for d, t in gmsh.model.getEntities(3):
            vol = gmsh.model.occ.getMass(d, t)
            bb = gmsh.model.getBoundingBox(d, t)
            if 7800 < vol < 8400 and -150 < bb[0] < -145 and abs(bb[1]) < 0.1 and bb[4] > 6.0:
                found["midarm_L"] = (vol, bb)
                keep_tags.add(t)
            elif 7600 < vol < 8100 and -150 < bb[0] < -145 and bb[1] < -6.0 and abs(bb[4]) < 0.1:
                found["midarm_R"] = (vol, bb)
                keep_tags.add(t)
            elif 940 < vol < 980 and -26 < bb[0] < -22 and bb[4] > 9.5:
                found["slider_carw_L"] = (vol, bb)
                keep_tags.add(t)
            elif 890 < vol < 935 and -26 < bb[0] < -22 and bb[1] < -9.5:
                found["slider_carw_R"] = (vol, bb)
                keep_tags.add(t)
            elif 170 < vol < 185 and abs(bb[1] + 3.9) < 0.2 and abs(bb[4] - 3.9) < 0.2:
                found["spacer_carw"] = (vol, bb)
                keep_tags.add(t)
        assert len(found) == 5, f"Missing solids in STEP_1205: {list(found)}"
        drop = [(d, t) for d, t in gmsh.model.getEntities(3) if t not in keep_tags]
        gmsh.model.occ.remove(drop, recursive=True)
        gmsh.model.occ.synchronize()
        gmsh.write(str(scratch_step))
    finally:
        gmsh.finalize()
    print("Identified 12-05 STEP solids:", list(found))

    # Now re-read tiny scratch_step to re-identify the 5 tags (since write/import renumbers tags)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    tags_5 = {}
    try:
        gmsh.model.occ.importShapes(str(scratch_step))
        gmsh.model.occ.synchronize()
        for d, t in gmsh.model.getEntities(3):
            vol = gmsh.model.occ.getMass(d, t)
            bb = gmsh.model.getBoundingBox(d, t)
            if 7800 < vol < 8400 and bb[4] > 6.0:
                tags_5["midarm_L"] = t
            elif 7600 < vol < 8100 and bb[1] < -6.0:
                tags_5["midarm_R"] = t
            elif 940 < vol < 980 and bb[4] > 9.5:
                tags_5["slider_carw_L"] = t
            elif 890 < vol < 935 and bb[1] < -9.5:
                tags_5["slider_carw_R"] = t
            elif 170 < vol < 185:
                tags_5["spacer_carw"] = t
    finally:
        gmsh.finalize()
    assert len(tags_5) == 5, f"Lost solids in scratch_step: {tags_5}"

    res = {}
    mapping = [
        ("midarm_L", "PlateMidarmV2.step", "PlateMidarmV2#1"),
        ("midarm_R", "PlateMidarmV2_M.step", "PlateMidarmV2_M#1"),
        ("slider_carw_L", "PlateSliderV3_CARW.step", None),
        ("slider_carw_R", "PlateSliderV3_M_CARW.step", None),
        ("spacer_carw", "SliderSpacer_CARW.step", None),
    ]
    for key, fname, glb_node in mapping:
        info = _export_single_solid(scratch_step, tags_5[key], INP_DIR / fname)
        if glb_node:
            m_glb = twin.part_mesh(glb_node)
            pts = _sample_occ_points(INP_DIR / fname, n=6000)
            d_s2g = cKDTree(np.asarray(m_glb.vertices)).query(pts)[0]
            info["glb_vol_mm3"] = round(float(m_glb.volume), 3)
            info["glb_closed"] = bool(m_glb.is_volume)
            info["dist_to_glb_med_mm"] = round(float(np.median(d_s2g)), 4)
            info["dist_to_glb_p95_mm"] = round(float(np.percentile(d_s2g, 95)), 4)
            info["dist_to_glb_max_mm"] = round(float(d_s2g.max()), 4)
        res[key] = info
    return res


def fit_carriage_c_to_b() -> dict:
    """Fit exact C -> B rigid transform in the stowed 2026-12-04 GLB pose for PlateSliderV3#1."""
    # From CAD-11 / CAR-W: C points for PlateSliderV3:
    # rear_pin (0, 0), front_pin (20.0, 11.0), closer_stub (5.3225, 11.0), m3_hole (5.6361, 23.5916)
    sys.path.insert(0, str(REPO / "docs" / "carriage" / "CAR-W"))
    import car_w_study as S  # noqa: E402

    m_l = twin.part_mesh("PlateSliderV3#1")
    m_r = twin.part_mesh("PlateSliderV3_M#1")
    m_sp = twin.part_mesh("SliderSpacer#1")
    pb = S.xz_section(m_l, 9.05)
    hl = S.holes_of(pb)
    big = max(hl, key=lambda h: h[1])
    small = [h for h in hl if h is not big]
    m3 = min(small, key=lambda h: h[1])
    rest = sorted((h for h in small if h is not m3), key=lambda h: -np.linalg.norm(h[0] - big[0]))
    b_pts = [big[0], m3[0], rest[0][0], rest[1][0]]
    c_pts = [S.C_POINTS[k] for k in ("rear_pin", "m3_hole", "front_pin", "closer_stub")]
    R_b2c, t_b2c, resid = S.lsq_rigid(b_pts, c_pts)
    # Invert to get C -> B: x_B = R_c2b @ x_C + t_c2b
    R_c2b = R_b2c.T
    t_c2b = -R_c2b @ t_b2c
    # Also find SliderSpacer footprint in B and C
    sp_sec = S.xz_section(m_sp, 0.0)
    sp_holes = S.holes_of(sp_sec)
    # Check M3 hole on PlateSliderV3_M
    pb_r = S.xz_section(m_r, -9.05)
    hl_r = S.holes_of(pb_r)
    return dict(
        R_c2b=np.round(R_c2b, 6).tolist(),
        t_c2b=np.round(t_c2b, 4).tolist(),
        fit_residual_mm=round(float(resid), 5),
        holes_L_B=[[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)] for h in hl],
        holes_R_B=[[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)] for h in hl_r],
        spacer_hole_B=[[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)] for h in sp_holes],
        spacer_bounds_B=np.round(m_sp.bounds, 4).tolist(),
        spacer_xz_extents=np.round(sp_sec.bounds, 4).tolist(),
    )


def inspect_platearm() -> dict:
    """Inspect PlateArm#1 and PlateArm_ M#1 bore centers & bounding boxes in px2_2026-12-04 GLB."""
    sys.path.insert(0, str(REPO / "docs" / "carriage" / "CAR-W"))
    import car_w_study as S  # noqa: E402

    out = {}
    for nm, y_thick, y_web in (("PlateArm#1", 11.0, 13.5), ("PlateArm_ M#1", -11.0, -13.5)):
        m = twin.part_mesh(nm)
        sec = S.xz_section(m, y_thick)
        holes = S.holes_of(sec)
        # Pivot bore is near (-229.89, 6.0), crank bore near (-144.13, -4.55)
        out[nm] = dict(
            bbox_B=np.round(m.bounds, 4).tolist(),
            vol_mm3=round(float(m.volume), 3),
            holes_at_y11=[[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)] for h in holes],
        )
    # Also check boss at y=15.0 for pivot bore and y=5.5 near grip for ArmSpacer
    m_l = twin.part_mesh("PlateArm#1")
    sec_boss = S.xz_section(m_l, 15.0)
    out["PlateArm_boss_y15_holes"] = [[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)]
                                      for h in S.holes_of(sec_boss)]
    sec_grip = S.xz_section(m_l, 5.5)
    out["PlateArm_grip_y5p5_bounds"] = np.round(sec_grip.bounds, 4).tolist()
    out["PlateArm_grip_y5p5_holes"] = [[round(float(h[0][0]), 4), round(float(h[0][1]), 4), round(float(h[1]), 4)]
                                       for h in S.holes_of(sec_grip)]
    return out


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = {
        "assigned_materials_cad": read_assigned_materials(),
        "outplate_v2": prepare_outplate_v2(),
        "step_1205": extract_1205_solids(),
        "carriage": fit_carriage_c_to_b(),
        "platearm": inspect_platearm(),
    }
    (OUT_DIR / "geom_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    print("Wrote", OUT_DIR / "geom_meta.json")
    print("PlateArm assigned material:", meta["assigned_materials_cad"].get("PlateArm"))


if __name__ == "__main__":
    main()
