"""CAD-STOW Round 3: two-step flat-mill relief (StowStep1 at |y| 6.40, StowStep2 at |y| 6.70) replacing
Chamfer-StowEdge (0.55 x 0.70 mm, 38.16 deg) on SliderBody_MidPlateV2 / MirrorSliderBody_MidPlateV2.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/CAD-STOW/stow_steps.py

Both steps are pure line+arc closed contours cut from the inner face (part_Z = 4.0 mm) with the same
Ø2 flat end mill (every internal corner >= R1.1 mm, zero splines, zero overhang/undercut).
- StowStep1 (depth 2.90 mm -> |y| 6.40, 1.10 mm web): encloses the 3D 0.30 mm keepout at |y| 6.20.
- StowStep2 (depth 3.20 mm -> |y| 6.70, 0.80 mm web): encloses the 3D 0.30 mm keepout at |y| 6.40,
  starting strictly above B_z = 11.40 so the critical bridge corner B (2.48, 11.0) is untouched.
At |y| >= 6.70, PlateSliderV3 clears the as-drawn MidPocket by >= 0.300 mm everywhere.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "MID-BR"))
sys.path.insert(0, str(ROOT / "docs" / "carriage" / "CAR-W"))

import car_w_study as S  # noqa: E402
import geom  # noqa: E402

OUT = HERE / "stow_steps.json"

# Exact as-drawn MidPocket in SliderBody_MidPlateV2 (Frame B, mm; measured from CAD faces)
A1_C, A1_R = np.array([-19.4367, 0.7136]), 30.700757
A2_C, A2_R = np.array([4.0132, 14.8877]), 3.3
A5_C, A5_R = np.array([-23.5597, -3.6746]), 30.038879
A7_C, A7_R = np.array([3.7445, 11.0959]), 1.1
P_TOP_F = np.array([1.1380, 23.5000])
P_A1_A2 = np.array([6.8373, 16.5947])
P_A2_L2 = np.array([6.5623, 12.7924])
P_L2_A7 = np.array([4.5943, 10.3970])
P_A7_L5 = np.array([2.8113, 10.5130])
P_L5_A5 = np.array([0.1593, 14.7580])
P_A5_L6 = np.array([-8.0937, 22.0770])
P_L6_TOP = np.array([-10.8867, 23.5000])


def arc_pts(c, r, p0, p1, sense, step=0.005):
    c = np.asarray(c, float)
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    if sense > 0:
        while a1 <= a0:
            a1 += 2 * math.pi
    else:
        while a1 >= a0:
            a1 -= 2 * math.pi
    n = max(16, int(abs(a1 - a0) * r / step))
    t = np.linspace(a0, a1, n)
    return list(zip(c[0] + r * np.cos(t), c[1] + r * np.sin(t)))


def chain_poly(segs):
    pts = []
    for s in segs:
        if s[0] == "L":
            pts += [tuple(map(float, s[1])), tuple(map(float, s[2]))]
        else:
            pts += arc_pts(s[1], s[2], s[3], s[4], s[5])
    return Polygon(pts).buffer(0)


def exact_cad_midpocket():
    segs = [
        ("L", P_L6_TOP, P_TOP_F),
        ("A", A1_C, A1_R, P_TOP_F, P_A1_A2, -1),
        ("A", A2_C, A2_R, P_A1_A2, P_A2_L2, -1),
        ("L", P_A2_L2, P_L2_A7),
        ("A", A7_C, A7_R, P_L2_A7, P_A7_L5, -1),
        ("L", P_A7_L5, P_L5_A5),
        ("A", A5_C, A5_R, P_L5_A5, P_A5_L6, 1),
        ("L", P_A5_L6, P_L6_TOP),
    ]
    return chain_poly(segs)


def tangent_line_circle_to_circle(c1, r1, c2, r2, ccw1=False, ccw2=True):
    """Common tangent segment from circle 1 (ccw1) to circle 2 (ccw2)."""
    d = c2 - c1
    dist = np.linalg.norm(d)
    if ccw1 == ccw2:
        cos_a = (r1 - r2) / dist
        if abs(cos_a) > 1.0:
            raise ValueError("No tangent")
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
        u = d / dist
        v = np.array([-u[1], u[0]])
        for sgn in (1.0, -1.0):
            n = cos_a * u + sgn * sin_a * v
            p1 = c1 + r1 * n
            p2 = c2 + r2 * n
            tdir = p2 - p1
            cr = n[0] * tdir[1] - n[1] * tdir[0]
            if (ccw1 and cr > 0) or (not ccw1 and cr < 0):
                return p1, p2
    else:
        cos_a = (r1 + r2) / dist
        if abs(cos_a) > 1.0:
            raise ValueError("No tangent")
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
        u = d / dist
        v = np.array([-u[1], u[0]])
        for sgn in (1.0, -1.0):
            n = cos_a * u + sgn * sin_a * v
            p1 = c1 + r1 * n
            p2 = c2 - r2 * n
            tdir = p2 - p1
            cr = n[0] * tdir[1] - n[1] * tdir[0]
            if (ccw1 and cr > 0) or (not ccw1 and cr < 0):
                return p1, p2
    raise RuntimeError("No tangent found")


def build_step_contour(r_arc5_off, c_bowl, r_bowl, top_deg_from_x=153.0, z_air=23.6, x_air_top=-6.0, p_air_mid=(3.2, 14.5)):
    """Closed G1-tangent line+arc step contour:
    Top-rear tangent line (at top_deg_from_x from +x, tangent to Arc5_off) ->
    Arc5_off (CW, sense -1) ->
    Lower straight wall (tangent from Arc5_off to concave Bowl arc) ->
    Bowl arc (CCW, sense +1, radius r_bowl >= 1.1 mm) ->
    Straight exit to p_air_mid (in MidPocket air) ->
    Air closure to (x_air_top, z_air) -> Top-rear air point.
    """
    ang_rad = math.radians(top_deg_from_x - 90.0)
    p_l6_a5 = A5_C + r_arc5_off * np.array([math.cos(ang_rad), math.sin(ang_rad)])
    u_top = np.array([math.cos(math.radians(top_deg_from_x)), math.sin(math.radians(top_deg_from_x))])
    t_air = (z_air - p_l6_a5[1]) / u_top[1]
    p_top_rear = p_l6_a5 + t_air * u_top

    p_a5_low, p_line_bowl = tangent_line_circle_to_circle(A5_C, r_arc5_off, c_bowl, r_bowl, ccw1=False, ccw2=True)

    dv_air = np.array(p_air_mid) - c_bowl
    da = np.linalg.norm(dv_air)
    if da <= r_bowl + 0.05:
        raise ValueError("p_air_mid inside bowl")
    ang_base = math.atan2(dv_air[1], dv_air[0])
    ang_exit = ang_base - math.acos(r_bowl / da)
    p_bowl_exit = c_bowl + r_bowl * np.array([math.cos(ang_exit), math.sin(ang_exit)])

    segs = [
        ("L", p_top_rear, p_l6_a5),
        ("A", A5_C, r_arc5_off, p_l6_a5, p_a5_low, -1),
        ("L", p_a5_low, p_line_bowl),
        ("A", c_bowl, r_bowl, p_line_bowl, p_bowl_exit, 1),
        ("L", p_bowl_exit, np.array(p_air_mid)),
        ("L", np.array(p_air_mid), np.array([x_air_top, z_air])),
        ("L", np.array([x_air_top, z_air]), p_top_rear),
    ]
    poly = chain_poly(segs)
    return poly, segs, dict(
        p_top_rear=p_top_rear.round(4).tolist(),
        p_l6_a5=p_l6_a5.round(4).tolist(),
        p_a5_low=p_a5_low.round(4).tolist(),
        p_line_bowl=p_line_bowl.round(4).tolist(),
        bowl_centre=c_bowl.round(4).tolist(),
        bowl_r=round(float(r_bowl), 4),
        p_bowl_exit=p_bowl_exit.round(4).tolist(),
        p_air_mid=list(p_air_mid),
        p_air_top=[x_air_top, z_air],
        arc5_r=round(float(r_arc5_off), 4),
        top_deg_from_x=round(float(top_deg_from_x), 3),
    )


def main():
    geo, plate, cx = geom.load_all()
    poses = S.stow_poses(cx)
    pk_cad = exact_cad_midpocket()
    mat_out = geom.front_section(geo, 7.0, -40.0)
    mat_after = mat_out.difference(pk_cad)

    ys = sorted(set(list(np.round(np.arange(5.902, 6.002, 0.005), 4)) + list(np.round(np.arange(6.02, 6.96, 0.02), 4))))
    swe = {y: unary_union([S.c_to_b(geom.plate_section_C(plate, y), q[0], q[1], q[2]) for q in poses]).buffer(0) for y in ys}

    def req_at(y):
        return unary_union([swe[yp].buffer(math.sqrt(max(0.0, 0.30 ** 2 - (y - yp) ** 2))) for yp in ys if abs(y - yp) < 0.2999]).buffer(0)

    req620 = req_at(6.20)
    req640 = req_at(6.40)
    req670 = req_at(6.70)
    assert req670.intersection(mat_after).area == 0.0

    must1 = req620.intersection(mat_after).buffer(0.03)
    must2 = req640.intersection(mat_after).buffer(0.03)

    # Search Step 1 (|y| 6.20..6.40)
    best1 = None
    for r5 in np.arange(29.10, 29.36, 0.04):
        for top_deg in (151.0, 152.5, 154.0):
            for cx_b in np.arange(2.50, 3.25, 0.05):
                for cz_b in np.arange(11.30, 12.05, 0.05):
                    try:
                        p1, s1, g1 = build_step_contour(r5, np.array([cx_b, cz_b]), 1.1, top_deg)
                    except Exception:
                        continue
                    if must1.difference(p1).area > 1e-4:
                        continue
                    in_mat = p1.intersection(mat_after)
                    b_pt = Point(2.48, 11.0)
                    d_b = 0.0 if in_mat.contains(b_pt) else b_pt.distance(in_mat)
                    score = in_mat.area - 4.0 * min(d_b, 0.25)
                    if best1 is None or score < best1[0]:
                        best1 = (score, in_mat.area, d_b, r5, top_deg, cx_b, cz_b)
    assert best1 is not None, "No Step1 solution found"
    _, _, _, r5_0, td_0, cxb_0, czb_0 = best1
    best1 = None
    for r5 in np.arange(r5_0 - 0.04, r5_0 + 0.05, 0.01):
        for top_deg in np.arange(td_0 - 1.5, td_0 + 1.6, 0.5):
            for cx_b in np.arange(cxb_0 - 0.10, cxb_0 + 0.11, 0.02):
                for cz_b in np.arange(czb_0 - 0.10, czb_0 + 0.11, 0.02):
                    try:
                        p1, s1, g1 = build_step_contour(r5, np.array([cx_b, cz_b]), 1.1, top_deg)
                    except Exception:
                        continue
                    if must1.difference(p1).area > 1e-4:
                        continue
                    in_mat = p1.intersection(mat_after)
                    b_pt = Point(2.48, 11.0)
                    d_b = 0.0 if in_mat.contains(b_pt) else b_pt.distance(in_mat)
                    score = in_mat.area - 4.0 * min(d_b, 0.25)
                    if best1 is None or score < best1[0]:
                        best1 = (score, in_mat.area, d_b, r5, top_deg, cx_b, cz_b, p1, g1)

    _, area1, db1, r5_1, td_1, cxb_1, czb_1, poly1, geo1 = best1
    print(f"Step1 best: mat_area={area1:.3f} mm2, dist_to_B(2.48,11.0)={db1:.3f} mm, r5={r5_1:.2f}, top_deg={td_1:.1f}, bowl=({cxb_1:.2f},{czb_1:.2f})")

    # Search Step 2 (|y| 6.40..6.70), strictly inside Step1 in material & above z=11.35
    best2 = None
    for r5 in np.arange(29.60, 29.88, 0.04):
        for top_deg in (151.0, 152.5, 154.0):
            for cx_b in np.arange(2.15, 2.95, 0.05):
                for cz_b in np.arange(11.90, 12.85, 0.05):
                    try:
                        p2, s2, g2 = build_step_contour(r5, np.array([cx_b, cz_b]), 1.1, top_deg, p_air_mid=(3.0, 15.0))
                    except Exception:
                        continue
                    if must2.difference(p2).area > 1e-4:
                        continue
                    in_mat2 = p2.intersection(mat_after)
                    if in_mat2.difference(poly1).area > 1e-4:
                        continue
                    min_z = in_mat2.bounds[1]
                    if min_z < 11.35:
                        continue
                    score = in_mat2.area - 0.5 * (min_z - 11.35)
                    if best2 is None or score < best2[0]:
                        best2 = (score, in_mat2.area, min_z, r5, top_deg, cx_b, cz_b)
    assert best2 is not None, "No Step2 solution found"
    _, _, _, r5_0, td_0, cxb_0, czb_0 = best2
    best2 = None
    for r5 in np.arange(r5_0 - 0.04, r5_0 + 0.05, 0.01):
        for top_deg in np.arange(td_0 - 1.5, td_0 + 1.6, 0.5):
            for cx_b in np.arange(cxb_0 - 0.10, cxb_0 + 0.11, 0.02):
                for cz_b in np.arange(czb_0 - 0.10, czb_0 + 0.11, 0.02):
                    try:
                        p2, s2, g2 = build_step_contour(r5, np.array([cx_b, cz_b]), 1.1, top_deg, p_air_mid=(3.0, 15.0))
                    except Exception:
                        continue
                    if must2.difference(p2).area > 1e-4:
                        continue
                    in_mat2 = p2.intersection(mat_after)
                    if in_mat2.difference(poly1).area > 1e-4:
                        continue
                    min_z = in_mat2.bounds[1]
                    if min_z < 11.35:
                        continue
                    score = in_mat2.area - 0.5 * (min_z - 11.35)
                    if best2 is None or score < best2[0]:
                        best2 = (score, in_mat2.area, min_z, r5, top_deg, cx_b, cz_b, p2, g2)

    _, area2, minz2, r5_2, td_2, cxb_2, czb_2, poly2, geo2 = best2
    print(f"Step2 best: mat_area={area2:.3f} mm2, min_z={minz2:.3f} mm, r5={r5_2:.2f}, top_deg={td_2:.1f}, bowl=({cxb_2:.2f},{czb_2:.2f})")

    def min_3d_dist_to_solid(poly_cut_at_y, y):
        mat_y = mat_out.difference(pk_cad.union(poly_cut_at_y))
        pts = [np.array(pt) for pt in mat_y.exterior.coords if -13.0 <= pt[0] <= 7.0 and 9.5 <= pt[1] <= 23.05]
        dmin = 99.0
        for yp, sw in swe.items():
            dy = abs(y - yp)
            if dy >= dmin:
                continue
            for pt in pts:
                d = math.hypot(sw.distance(Point(pt)), dy)
                if d < dmin:
                    dmin = d
        return dmin

    d_620 = min_3d_dist_to_solid(poly1, 6.20)
    d_640 = min_3d_dist_to_solid(poly2, 6.40)
    d_670 = min_3d_dist_to_solid(Polygon(), 6.70)
    print(f"3D min clearances (mm): y=6.20 -> {d_620:.4f}, y=6.40 -> {d_640:.4f}, y=6.70 -> {d_670:.4f}")

    vol_est = area1 * 0.20 + area2 * 0.30
    res = {
        "step1": {
            "y_range_mm": [6.20, 6.40],
            "cut_depth_from_inner_mm": 2.90,
            "web_left_mm": 1.10,
            "mat_area_mm2": round(area1, 4),
            "dist_to_B_248_110_mm": round(db1, 4),
            "miss_req620_mm2": round(req620.intersection(mat_after).difference(poly1).area, 6),
            "min_3d_dist_y620_mm": round(d_620, 4),
            "geometry": geo1,
        },
        "step2": {
            "y_range_mm": [6.40, 6.70],
            "cut_depth_from_inner_mm": 3.20,
            "web_left_mm": 0.80,
            "mat_area_mm2": round(area2, 4),
            "min_z_in_material_mm": round(minz2, 4),
            "miss_req640_mm2": round(req640.intersection(mat_after).difference(poly2).area, 6),
            "undercut_outside_step1_mm2": round(poly2.intersection(mat_after).difference(poly1).area, 6),
            "min_3d_dist_y640_mm": round(d_640, 4),
            "geometry": geo2,
        },
        "min_3d_dist_y670_mm": round(d_670, 4),
        "estimated_volume_removed_mm3": round(vol_est, 3),
    }
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
