"""5-pose 3D interference verification on the 2026-12-07_p2 export pack (CAD-Z).

    python -m data.cad_exports.tools.cadz_pose_interference

Poses evaluated (Frame B, mm):
  - stowed            : exact saved Load pose (rear pin x = -19.1777, tilt = -55.109 deg)
  - catch             : rear pin x = -35.2100 (end of stow arc / start of straight stroke)
  - mid_stroke        : rear pin x = -108.0000
  - full_draw         : rear pin x = -180.7944 (CAD-02 full-draw pose)
  - full_draw_latched : rear pin x = -180.5000 (STR-MODEL latched string probe)
  - rear_stop         : rear pin x = -183.5197 (physical 4.3x0 nose stop on MidPlateV2)

Outputs:
  data/cad_exports/2026-12-07_p2/pose_interference.json
  updates data/cad_exports/2026-12-07_p2/checks.json with summary["pose_interference"]
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "data" / "cad_exports" / "2026-12-07_p2"

X_UPRIGHT = -35.209735  # exact PinPaths straight-to-arc junction (-15.209735 - 20.0)
ARC_C = np.array([-15.209735, 0.0])  # front curve centre
ARC_R = 17.0

POSES = {
    "stowed": None,  # exact saved Load pose
    "catch": -35.2100,
    "mid_stroke": -108.0000,
    "full_draw": -180.7944,
    "full_draw_latched": -180.5000,
    "rear_stop": -183.5197,
}

MOVING_GROUPS = {
    "lever",
    "midarm",
    "carriage",
    "rear_pin_sliders",
    "front_pin_sliders",
    "closer_bushings",
}


def write_json_lf(path: Path, obj) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1, default=float) + "\n")


def load_stl_transformed(mesh_path: Path, R_rowvec, T_mm) -> trimesh.Trimesh:
    m = trimesh.load(mesh_path, force="mesh")
    R = np.array(R_rowvec, dtype=np.float64).reshape(3, 3)
    v = m.vertices @ R + np.array(T_mm, dtype=np.float64)
    tm = trimesh.Trimesh(v, m.faces, process=True)
    tm.merge_vertices(digits_vertex=4)
    return tm


def to_mf(tm: trimesh.Trimesh) -> mf.Manifold | None:
    try:
        m = mf.Manifold(
            mf.Mesh(
                vert_properties=np.asarray(tm.vertices, dtype=np.float32),
                tri_verts=np.asarray(tm.faces, dtype=np.uint32),
            )
        )
        if m.num_vert() == 0 or m.volume() <= 0:
            return None
        return m
    except Exception:
        return None


def rot_xz_4x3(rad: float, pivot_xz: np.ndarray) -> np.ndarray:
    """4x3 affine matrix for Manifold.transform: CCW rotation in x-z plane (+x -> +z) by rad about pivot_xz."""
    c, s = math.cos(rad), math.sin(rad)
    px, pz = float(pivot_xz[0]), float(pivot_xz[1])
    return np.array([
        [c, 0.0, -s, px - c * px + s * pz],
        [0.0, 1.0, 0.0, 0.0],
        [s, 0.0, c, pz - s * px - c * pz],
    ], dtype=np.float64)


def xform_pts_xz(pts: np.ndarray, rad: float, pivot_xz: np.ndarray, dx: float = 0.0, dz: float = 0.0) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    px, pz = float(pivot_xz[0]), float(pivot_xz[1])
    x, z = pts[:, 0] - px, pts[:, 2] - pz
    out = pts.copy()
    out[:, 0] = px + c * x - s * z + dx
    out[:, 2] = pz + s * x + c * z + dz
    return out


def aabb_overlap(b1, b2, tol: float = 1e-4) -> bool:
    return (
        b1[0] <= b2[3] + tol and b2[0] <= b1[3] + tol
        and b1[1] <= b2[4] + tol and b2[1] <= b1[4] + tol
        and b1[2] <= b2[5] + tol and b2[2] <= b1[5] + tol
    )


def min_dist_verts(va: np.ndarray, vb: np.ndarray) -> float:
    from scipy.spatial import cKDTree
    d, _ = cKDTree(vb).query(va, k=1)
    return float(d.min())


def classify_pair(a: str, b: str, pose_name: str, vol: float) -> str:
    s = sorted((a, b))
    sa, sb = s[0], s[1]
    # Same-group intentional fastener / press-fit overlaps
    if ("PlateSliderV3-4" in sa or "PlateSliderV3-4" in sb) and ("M2.5x16-1" in sa or "M2.5x16-1" in sb):
        return "intentional_thread_engagement (M2.5x16 tap drill)"
    if ("PlateArm" in sa or "PlateArm" in sb) and ("3x27 Dowel-1" in sa or "3x33 Dowel-1" in sa or "M3x25" in sa or "3x27 Dowel-1" in sb or "3x33 Dowel-1" in sb or "M3x25" in sb):
        return "intentional_fastener_or_press_fit"
    if ("PlateMidarmV2" in sa or "PlateMidarmV2" in sb) and ("M3x8" in sa or "M3x8" in sb):
        return "intentional_thread_engagement (M3x8 tap drill)"
    if ("5x33 Dowel-2" in sa or "5x33 Dowel-2" in sb or "3x33 Dowel-1" in sa or "3x33 Dowel-1" in sb or "3x7.5 Dowel" in sa or "3x7.5 Dowel" in sb) and ("PlateSliderV3" in sa or "PlateSliderV3" in sb or "Oblong Slider" in sa or "Oblong Slider" in sb):
        return "intentional_press_fit_or_STL_chordal_fit"
    if "3x33 Dowel-1" in sa and ("SliderBody_" in sb or "MirrorSliderBody_" in sb) and vol < 0.2:
        return "lever_pivot_dowel_in_plate_bore_STL_chordal (<0.2 mm3)"
    # Pose-model artifacts (static/other moving parts kept in stowed/latched CAD pose)
    if "HandleSwivel-1" in sa or "HandleSwivel-1" in sb:
        return "pose_artifact_HandleSwivel_stowed (pivoting part in stowed pose)"
    if "LoadPrimaryString_ext-1" in sa or "LoadPrimaryString_ext-1" in sb:
        return "pose_artifact_string_latched_on_nut (string rides carriage hooks during cocking)"
    if ("Oblong Slider Trimmed" in sa or "Oblong Slider Trimmed" in sb) and ("NutV2-1" in sa or "NutV2-1" in sb):
        return "pose_artifact_NutV2_at_0deg_latched (closer bushings close open nut at rear stop)"
    if ("Oblong Slider Trimmed" in sa or "Oblong Slider Trimmed" in sb) and ("SliderBody_MidPlateV2" in sb or "MirrorSliderBody_MidPlateV2" in sb or "SliderBody_MidPlateV2" in sa or "MirrorSliderBody_MidPlateV2" in sa) and pose_name == "stowed":
        return "known_Parallel14_stowed_bushing_shortcut (0.000 mm3 when aligned along slot)"
    # Real CAD collisions (reported transparently)
    if ("PlateMidarmV2" in sa or "PlateMidarmV2" in sb) and ("SliderBody_MidPlateV2" in sa or "SliderBody_MidPlateV2" in sb or "MirrorSliderBody_MidPlateV2" in sa or "MirrorSliderBody_MidPlateV2" in sb) and pose_name == "stowed":
        return "REAL_CAD_INTERFERENCE: stowed midarm vs MidPlateV2 (Gabriel DESIGN_LOCK §6 PlateMidarmV2 top-edge stow relief not yet in CAD)"
    if ("PlateArm" in sa or "PlateArm" in sb) and ("HandleLeft" in sa or "HandleRight" in sa or "HandleLeft" in sb or "HandleRight" in sb):
        return "REAL_CAD_INTERFERENCE: PlateArm vs HandleLeft/Right (handles lack 140 deg crank relief)"
    if ("3x27 Dowel-1" in sa or "3x27 Dowel-1" in sb) and ("HandleLeft" in sa or "HandleLeft" in sb):
        return "REAL_CAD_INTERFERENCE: crank pin 3x27 Dowel-1 protrudes to y=+16.5 into HandleLeft-1"
    if ("PlateMidarmV2" in sa or "PlateMidarmV2" in sb) and ("Sear-1" in sa or "Sear-1" in sb):
        return "REAL_CAD_INTERFERENCE: PlateMidarmV2 vs Sear-1 pivot boss at rear stop (CAD-D4 sear pivot z 9.59)"
    if ("PlateMidarmV2" in sa or "PlateMidarmV2" in sb) and ("NutV2-1" in sa or "NutV2-1" in sb):
        return (
            "REAL_CAD_INTERFERENCE: PlateMidarmV2 vs frozen NutV2-1 at rear stop "
            "(0.0529 mm3/side at th_twin=0 deg Load pose; 1.8867 mm3/side, 0.367 mm deep at "
            "true rear-stop th_twin=-4.58 deg [rot_B_CCW=+4.58 deg], blocking nut closing at th_twin~+0.84 deg)"
        )
    if "Oblong Slider" in sa and ("SliderBody_" in sb or "MirrorSliderBody_" in sb) and vol < 0.35:
        return "slot_cap_or_STL_chordal_fit (<0.35 mm3)"
    if vol < 0.01:
        return "tessellation_surface_sliver (<0.01 mm3)"
    return "UNEXPECTED_INTERFERENCE"


def main() -> None:
    TR = json.loads((PACK / "transforms.json").read_text(encoding="utf-8"))["components"]
    ASB = json.loads((PACK / "raw" / "cadz_asbuilt_reads.json").read_text(encoding="utf-8"))

    crank_R = float(ASB["dims_mm"]["crank_R"])  # 86.4
    midarm_L = float(ASB["dims_mm"]["midarm_L"])  # 125.4

    def cyl_xz(key: str) -> np.ndarray:
        cys = ASB["cylinders"][key]["cylinders"]
        for cy in cys:
            if abs(abs(cy["axe"][1]) - 1.0) < 1e-6:
                return np.array([cy["origine"][0] * 1000.0, cy["origine"][2] * 1000.0], dtype=np.float64)
        raise ValueError(f"No Y-axis cylinder for {key}")

    def tr_xz(comp_name: str) -> np.ndarray:
        t = TR[comp_name]["Load"]["T_mm"]
        return np.array([float(t[0]), float(t[2])], dtype=np.float64)

    O = tr_xz("A. Arm-1/3x33 Dowel-1")
    REAR_S = tr_xz("A. Slider-1/5x33 Dowel-2")
    FRONT_S = tr_xz("A. Slider-1/3x33 Dowel-1")
    CRANK_S = tr_xz("A. Arm-1/3x27 Dowel-1")
    CLOSER_S = tr_xz("A. Slider-1/3x7.5 Dowel-1")
    PITCH = float(np.linalg.norm(FRONT_S - REAR_S))

    # Front-pin slider orientation in stowed Load (2x2 Oblong Slider-1 local y axis in x-z plane)
    R_fs = np.array(TR["A. Slider-1/2x2 Oblong Slider-1"]["Load"]["R_rowvec"]).reshape(3, 3)
    fs_long_xz = R_fs[1, [0, 2]]  # local y in stowed (points at -104 deg)
    # In straight slot (2x2 Oblong Slider-2), local y points along (-1, 0) = pi rad
    FRONT_SLIDER_TO_STRAIGHT_RAD = math.pi - math.atan2(float(fs_long_xz[1]), float(fs_long_xz[0]))
    # Normalize to (-pi, pi]
    FRONT_SLIDER_TO_STRAIGHT_RAD = (FRONT_SLIDER_TO_STRAIGHT_RAD + math.pi) % (2.0 * math.pi) - math.pi

    # Load all visible Load parts into meshes & manifolds
    meshes = {}
    manifolds = {}
    non_manifold = []
    for name, c in TR.items():
        if c["kind"] != "part" or not c["Load"]:
            continue
        if c["Load"]["suppressed"] or c["Load"]["hidden"]:
            continue
        mp = PACK / c["mesh"]
        tm = load_stl_transformed(mp, c["Load"]["R_rowvec"], c["Load"]["T_mm"])
        meshes[name] = tm
        mf_obj = to_mf(tm)
        if mf_obj is None:
            non_manifold.append(name)
        else:
            manifolds[name] = mf_obj

    print(f"Loaded {len(meshes)} visible Load parts; manifold={len(manifolds)}, non_manifold={non_manifold}")

    def crank_for(rear_xz: np.ndarray) -> np.ndarray:
        d = float(np.linalg.norm(rear_xz - O))
        a = (crank_R ** 2 - midarm_L ** 2 + d ** 2) / (2.0 * d)
        h = math.sqrt(crank_R ** 2 - a ** 2)
        u = (rear_xz - O) / d
        p = O + a * u
        n = np.array([-u[1], u[0]])
        c1, c2 = p + h * n, p - h * n
        return c1 if np.linalg.norm(c1 - CRANK_S) < np.linalg.norm(c2 - CRANK_S) else c2

    def ang(v: np.ndarray) -> float:
        return math.atan2(float(v[1]), float(v[0]))

    ALPHA_S = ang(CRANK_S - O)
    MIDARM_ANG_S = ang(REAR_S - CRANK_S)
    CAR_ANG_S = ang(FRONT_S - REAR_S)
    CAR_UPRIGHT_ANG = math.atan2(11.0, 20.0)
    TILT_S = CAR_ANG_S - CAR_UPRIGHT_ANG

    # Build rigid transform parameters (pivot_xz, d_rad, dx, dz) for each moving group at rear_x
    def group_xforms(rear_x: float | None):
        if rear_x is None:
            return None  # exact saved Load pose
        rear = np.array([rear_x, float(REAR_S[1])], dtype=np.float64)
        crank = crank_for(rear)
        d_alpha = ang(crank - O) - ALPHA_S
        d_mid = ang(rear - crank) - MIDARM_ANG_S
        # On straight stroke (rear_x <= X_UPRIGHT), carriage is upright (front at rear + (20, 11) -> tilt = 0)
        if rear_x <= X_UPRIGHT + 1e-6:
            tilt = 0.0
            front = rear + np.array([20.0, 11.0])
            front_slider_ang = FRONT_SLIDER_TO_STRAIGHT_RAD
            closer_ang = math.pi / 2.0  # turn long axis horizontal along the 4.2 mm straight slot
        else:
            tilt = TILT_S
            front = FRONT_S
            front_slider_ang = 0.0
            closer_ang = 0.0
        d_car = tilt - TILT_S
        return {
            "lever": (O, d_alpha, 0.0, 0.0),
            "midarm": (CRANK_S, d_mid, float(crank[0] - CRANK_S[0]), float(crank[1] - CRANK_S[1])),
            "carriage": (REAR_S, d_car, float(rear[0] - REAR_S[0]), float(rear[1] - REAR_S[1])),
            "rear_pin_sliders": (REAR_S, 0.0, float(rear[0] - REAR_S[0]), float(rear[1] - REAR_S[1])),
            "front_pin_sliders": (FRONT_S, front_slider_ang, float(front[0] - FRONT_S[0]), float(front[1] - FRONT_S[1])),
            "closer_bushings": (CLOSER_S, closer_ang, 0.0, 0.0),  # updated below
            "_meta": {
                "rear_pin_B_xz": [round(float(rear[0]), 4), round(float(rear[1]), 4)],
                "front_pin_B_xz": [round(float(front[0]), 4), round(float(front[1]), 4)],
                "crank_pin_B_xz": [round(float(crank[0]), 4), round(float(crank[1]), 4)],
                "crank_alpha_deg": round(math.degrees(ang(crank - O)), 3),
                "crank_opening_deg": round(-math.degrees(ang(crank - O)), 3),
                "carriage_tilt_deg": round(math.degrees(tilt), 3),
            },
        }

    # Fix closer_bushings translation: closer rod is rigidly fixed in carriage frame
    def closer_pos_for_carriage(rear: np.ndarray, d_car: float) -> np.ndarray:
        c, s = math.cos(d_car), math.sin(d_car)
        vx, vz = float(CLOSER_S[0] - REAR_S[0]), float(CLOSER_S[1] - REAR_S[1])
        return np.array([rear[0] + c * vx - s * vz, rear[1] + s * vx + c * vz])

    def apply_group_mf(m: mf.Manifold, pivot: np.ndarray, rad: float, dx: float, dz: float) -> mf.Manifold:
        mat = rot_xz_4x3(rad, pivot)
        mat[0, 3] += dx
        mat[2, 3] += dz
        return m.transform(mat.tolist())

    results = {}
    for pose_name, rear_x in POSES.items():
        gx = group_xforms(rear_x)
        if gx is not None:
            rear = np.array(gx["_meta"]["rear_pin_B_xz"])
            d_car = gx["carriage"][1]
            cpos = closer_pos_for_carriage(rear, d_car)
            gx["closer_bushings"] = (CLOSER_S, gx["closer_bushings"][1], float(cpos[0] - CLOSER_S[0]), float(cpos[1] - CLOSER_S[1]))
            gx["_meta"]["closer_rod_B_xz"] = [round(float(cpos[0]), 4), round(float(cpos[1]), 4)]
            meta = gx.pop("_meta")
        else:
            meta = {
                "rear_pin_B_xz": [round(float(REAR_S[0]), 4), round(float(REAR_S[1]), 4)],
                "front_pin_B_xz": [round(float(FRONT_S[0]), 4), round(float(FRONT_S[1]), 4)],
                "crank_pin_B_xz": [round(float(CRANK_S[0]), 4), round(float(CRANK_S[1]), 4)],
                "crank_alpha_deg": round(math.degrees(ALPHA_S), 3),
                "crank_opening_deg": round(-math.degrees(ALPHA_S), 3),
                "carriage_tilt_deg": round(math.degrees(TILT_S), 3),
                "closer_rod_B_xz": [round(float(CLOSER_S[0]), 4), round(float(CLOSER_S[1]), 4)],
            }

        pose_mf = {}
        pose_bb = {}
        for name, m in manifolds.items():
            grp = TR[name]["group"]
            if gx is not None and grp in gx:
                piv, rad, dx, dz = gx[grp]
                pm = apply_group_mf(m, piv, rad, dx, dz)
            else:
                pm = m
            pose_mf[name] = pm
            pose_bb[name] = pm.bounding_box()

        moving_names = [n for n in pose_mf if TR[n]["group"] in MOVING_GROUPS]
        all_names = list(pose_mf.keys())

        overlaps = []
        seen_pairs = set()
        for a in moving_names:
            ba = pose_bb[a]
            for b in all_names:
                if a == b:
                    continue
                pair = tuple(sorted((a, b)))
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                if not aabb_overlap(ba, pose_bb[b]):
                    continue
                inter = pose_mf[a] ^ pose_mf[b]
                vol = float(inter.volume())
                if vol > 1e-4:
                    cls = classify_pair(pair[0], pair[1], pose_name, vol)
                    overlaps.append({
                        "a": pair[0],
                        "b": pair[1],
                        "group_a": TR[pair[0]]["group"],
                        "group_b": TR[pair[1]]["group"],
                        "volume_mm3": round(vol, 4),
                        "classification": cls,
                    })
        overlaps.sort(key=lambda r: -r["volume_mm3"])
        real_cad = [r for r in overlaps if r["classification"].startswith("REAL_CAD_INTERFERENCE")]
        pose_art = [r for r in overlaps if r["classification"].startswith("pose_artifact")]
        unexpected = [r for r in overlaps if r["classification"] == "UNEXPECTED_INTERFERENCE"]

        # Key clearance checks per pose
        clearances = {}
        if gx is not None:
            def verts_pose(name):
                grp = TR[name]["group"]
                pts = meshes[name].vertices.copy()
                if grp in gx:
                    piv, rad, dx, dz = gx[grp]
                    return xform_pts_xz(pts, rad, piv, dx, dz)
                return pts
        else:
            def verts_pose(name):
                return meshes[name].vertices

        for lbl, na, nb in (
            ("PlateSliderV3_vs_MidPlate2", "A. Slider-1/PlateSliderV3-4", "A. Slider-1/SliderBody_MidPlate2-1"),
            ("PlateMidarmV2_vs_TriggerLeft", "A. Arm-1/PlateMidarmV2-2", "A. Slider-1/TriggerLeft-1"),
            ("PlateMidarmV2_vs_TriggerRight", "A. Arm-1/PlateMidarmV2_M-1", "A. Slider-1/TriggerRight-1"),
            ("4.3x0_vs_NutV2", "A. Slider-1/4.3x0 Oblong Slider-2", "A. Slider-1/NutV2-1"),
            ("PlateArm_vs_M4x30-6", "A. Arm-1/PlateArm-1", "A. Handles-1/M4x30-6"),
            ("SliderSpacer_vs_BoltHoldArm", "A. Slider-1/SliderSpacer-1", "A. Handles-1/BoltHoldArm-1"),
        ):
            if na in meshes and nb in meshes:
                clearances[lbl] = round(min_dist_verts(verts_pose(na), verts_pose(nb)), 4)

        if pose_name == "stowed":
            top_z = max(float(verts_pose(n)[:, 2].max()) for n in moving_names if "PlateSliderV3" in n or "SliderSpacer" in n)
            clearances["stowed_carriage_top_z_B_mm"] = round(top_z, 4)
            # Also check slot-aligned closer bushings (+31 deg about closer rod)
            slot_aligned = []
            for cb in ("A. Slider-1/2x1 Oblong Slider Trimmed-1", "A. Slider-1/Mirror2x1 Oblong Slider Trimmed-2"):
                cb_rot = apply_group_mf(pose_mf[cb], CLOSER_S, math.radians(31.0), 0.0, 0.0)
                for mp_name in ("A. Slider-1/SliderBody_MidPlateV2-1", "A. Slider-1/MirrorSliderBody_MidPlateV2-2"):
                    v = float((cb_rot ^ pose_mf[mp_name]).volume())
                    if v > 1e-4:
                        slot_aligned.append((cb, mp_name, round(v, 4)))
            clearances["closer_bushings_aligned_plus31deg_vs_MidPlateV2_mm3"] = slot_aligned

        if pose_name == "rear_stop":
            # px2_twin/core/frames.py::n_to_b reflects X (x_B = ox - x_N, z_B = oz + y_N), so
            # rot_B_CCW = -th_twin. CAD Load sits at th_twin = 0.00 deg (sear-nose dowel contact);
            # closing to true rear-stop th_twin = -4.58 deg is rot_B_CCW = +4.58 deg.
            nut_piv = np.array([-185.9867, 16.0])
            nut_rs = manifolds["A. Slider-1/NutV2-1"].transform(
                rot_xz_4x3(math.radians(4.58), nut_piv).tolist()
            )
            v_dowel_rs = float((nut_rs ^ manifolds["A. Slider-1/3x10 Dowel-1"]).volume())
            assert v_dowel_rs < 1e-6, f"Sign check failed: NutV2 vs sear nose dowel = {v_dowel_rs} mm3"

            inter_pos = pose_mf["A. Arm-1/PlateMidarmV2-2"] ^ nut_rs
            inter_neg = pose_mf["A. Arm-1/PlateMidarmV2_M-1"] ^ nut_rs
            v_pos = float(inter_pos.volume())
            v_neg = float(inter_neg.volume())
            bb_pos = inter_pos.bounding_box()

            pts2 = np.asarray(inter_pos.to_mesh().vert_properties)[:, [0, 2]]
            if len(pts2) == 0:  # no clash left (CAD-GAB3 relief): depth 0
                perp_depth = 0.0
            else:
                i_min = int(np.argmin(pts2[:, 0]))
                i_max = int(np.argmax(pts2[:, 0]))
                ch = pts2[i_max] - pts2[i_min]
                ch_u = ch / np.linalg.norm(ch)
                ch_n = np.array([-ch_u[1], ch_u[0]])
                perp = (pts2 - pts2[i_min]) @ ch_n
                perp_depth = float(perp.max() - perp.min())

            lo, hi = -1.0, 0.0
            for _ in range(25):
                mid = 0.5 * (lo + hi)
                nut_mid = manifolds["A. Slider-1/NutV2-1"].transform(
                    rot_xz_4x3(math.radians(mid), nut_piv).tolist()
                )
                if float((pose_mf["A. Arm-1/PlateMidarmV2-2"] ^ nut_mid).volume()) > 1e-7:
                    hi = mid
                else:
                    lo = mid

            clearances["PlateMidarmV2_vs_NutV2_at_minus4p58deg_mm3"] = round(v_pos, 4)
            clearances["PlateMidarmV2_M_vs_NutV2_at_minus4p58deg_mm3"] = round(v_neg, 4)
            clearances["PlateMidarmV2_vs_NutV2_at_minus4p58deg_depth_mm"] = round(perp_depth, 4)
            clearances["PlateMidarmV2_vs_NutV2_at_minus4p58deg_bbox_B_mm"] = [round(float(x), 4) for x in bb_pos]
            # CAD-GAB3: sweep the whole closing range 0..4.58 deg; with no clash anywhere the
            # bisection above has nothing to find, so report None (= closing not blocked).
            sweep_hit = []
            for k in range(0, 47):
                a_deg = min(0.1 * k, 4.58)
                nut_k = manifolds["A. Slider-1/NutV2-1"].transform(rot_xz_4x3(math.radians(a_deg), nut_piv).tolist())
                for side in ("A. Arm-1/PlateMidarmV2-2", "A. Arm-1/PlateMidarmV2_M-1"):
                    if float((pose_mf[side] ^ nut_k).volume()) > 1e-7:
                        sweep_hit.append(a_deg)
            clearances["PlateMidarmV2_pair_vs_NutV2_closing_sweep_0_to_4p58deg_hits"] = sorted(set(sweep_hit))
            clearances["PlateMidarmV2_vs_NutV2_blocking_th_twin_deg"] = round(-lo, 4) if (sweep_hit or v_pos > 1e-7) else None
            clearances["NutV2_at_minus4p58deg_vs_sear_nose_dowel_mm3"] = round(v_dowel_rs, 4)

        if non_manifold and moving_names:
            from scipy.spatial import cKDTree
            moving_pts = np.vstack([verts_pose(n) for n in moving_names])
            moving_tree = cKDTree(moving_pts)
            nm_min = min(float(moving_tree.query(verts_pose(nm), k=1)[0].min()) for nm in non_manifold)
            clearances["non_manifold_min_clearance_mm"] = round(nm_min, 4)

        results[pose_name] = {
            "pose": meta,
            "real_cad_count": len(real_cad),
            "real_cad": real_cad,
            "pose_artifact_count": len(pose_art),
            "unexpected_count": len(unexpected),
            "unexpected": unexpected,
            "all_non_zero_count": len(overlaps),
            "overlaps": overlaps,
            "clearances_mm": clearances,
        }
        print(f"POSE {pose_name:18s}: alpha={meta['crank_alpha_deg']:7.3f} deg, real_cad={len(real_cad)}, pose_art={len(pose_art)}, unexpected={len(unexpected)}, total_nonzero={len(overlaps)}")
        for r in real_cad:
            print("  REAL_CAD:", r["a"], "vs", r["b"], r["volume_mm3"], "mm3")
        for u in unexpected:
            print("  UNEXPECTED:", u)

    out_path = PACK / "pose_interference.json"
    write_json_lf(out_path, {
        "method": "Exact 3D mesh booleans (manifold3d) on 2026-12-07_p2 STL meshes placed by CAD linkage closure",
        "moving_groups": sorted(MOVING_GROUPS),
        "non_manifold_meshes_skipped": non_manifold,
        "poses": results,
    })

    chk = json.loads((PACK / "checks.json").read_text(encoding="utf-8"))
    chk["pose_interference"] = {
        k: {
            "real_cad_count": v["real_cad_count"],
            "pose_artifact_count": v["pose_artifact_count"],
            "unexpected_count": v["unexpected_count"],
            "all_non_zero_count": v["all_non_zero_count"],
            "clearances_mm": v["clearances_mm"],
        }
        for k, v in results.items()
    }
    write_json_lf(PACK / "checks.json", chk)
    print("Saved pose_interference.json and updated checks.json")


if __name__ == "__main__":
    main()
