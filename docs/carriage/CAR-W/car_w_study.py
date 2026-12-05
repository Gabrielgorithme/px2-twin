"""CAR-W: carriage string seats brought in next to the nut (design study, no SolidWorks).

    python docs/carriage/CAR-W/car_w_study.py            # geometry, clearances, stow sweep, strength -> car_w_metrics.json
    python docs/carriage/CAR-W/car_w_study.py --solve    # first re-solve draw_legs_kink.json (twin draw_force, ~5 min)
    python docs/carriage/CAR-W/lane_fe.py                # plate-lane FE (chord and post) -> lane_fe_metrics.json
    python docs/carriage/CAR-W/midplate_bridge_fe.py     # MidPlateV2 front bridge FE -> midplate_bridge_metrics.json

Frames: C (carriage: x forward, z up, rear pin at (0, 0); z_B = z_C + 6 upright) and B (body, mm). y is |y_B|: the
+y part (PlateSliderV3); the -y part (PlateSliderV3_M) is its mirror. Sources, read only:
- data/meshes/px2_2026-12-04/px2.glb (TWIN-13 export of the CAD, Load pose = stowed): PlateSliderV3 section at
  |y| 9.05, MidPlate2, MidPlateV2, FrontSpacer, IgliCoating (CAD geometry, tessellated: about 0.02 mm).
- data/cad_snapshots/2026-12-01_cam_grooves_hooks.json (CAD-11) values copied below: C points of the plate's holes,
  the seat channel, the CAD-09 no-sliding seat.
- docs/carriage/CAR-W/draw_legs_kink.json: twin draw_force (build p2_pick, E 35) with the string held at kink y 4.4
  and 10.0: tension, strain and leg direction at every draw sample (simulated).
Labels in the JSON: CAD (read), design (chosen here), simulated, assumed.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MESH = ROOT / "data" / "meshes" / "px2_2026-12-04" / "px2.glb"
LEGS = HERE / "draw_legs_kink.json"
OUT = HERE / "car_w_metrics.json"

# ---------------------------------------------------------------- inputs (CAD read or cited)
C_POINTS = {  # CAD-11 snapshot, frame C
    "rear_pin": (0.0, 0.0), "front_pin": (20.0, 11.0), "closer_stub": (5.3225, 11.0), "m3_hole": (5.6361, 23.5916)}
SEAT_LOW_C = (-2.6559, 18.6692)        # CAD-11 channel lower R1.5 centre (notch bottom seat)
SEAT_NOSLIDE_C = (-2.7851, 19.3888)    # CAD-09 no-sliding seat (0.731 up the channel axis)
CHANNEL_TOP_C = (-3.0253, 20.7268)     # CAD-11 channel axis top (upper R1.5 centre)
REAR_STOP_PIN_X = -183.52              # B, CAD-GAB2 / twin rear stop
PIN_Z = 6.0                            # B, rear slot centre
BODY_TOP_Z_C = 17.0                    # z_B 23.0 (MidPlateV2, OutPlateV2, IgliCoating, MidPlate2 tops), C upright
NUT_HALF_W = (3.30, 3.325)             # ordered NutV2 6.60-6.65 (DESIGN_LOCK 3); CAD mesh 3.3125
BOLTGUIDE_HALF_W = 3.40                # mesh: BoltGuide |y| <= 3.40 above z_B 23.0 (3.9 only below 23.0)
CORD_D = {"nominal": 2.673, "max": 2.85}   # STR-SIZE served centre, Halo .017
CORD_BARE_D = 1.895                    # STR-SIZE bare bundle (its D/d rule)
E_SCALE_40 = 40.0 / 35.0               # BAL-04 / STR-SIZE scaling of loads from E 35 to E 40 (assumed)
SY_7075_MIN = 455.0                    # ASTM B209 minimum used by STR-12 (CAD-14 card: 505 typical)

# ---------------------------------------------------------------- design (chosen in CAR-W)
D = {
    "tooth_inner_y": 3.90,      # inner face of tooth and head: 0.50 from the BoltGuide wall (3.40), 0.575 from the nut (3.325)
    "edge_round_R": 1.50,       # vertical round where the string turns (tooth outer-rear edge)
    "kink_y": 4.40,             # centre of that round = where the string turns (the twin's kink y)
    "tooth_outer_y": 5.90,      # = kink_y + R: tooth outer face, straight along x
    "tooth_front_x_C": 4.00,    # tooth front face (was 1.80): longer root, peak 269 -> 186 MPa (tooth_fe3d.py)
    "tooth_root_fillet_R": 1.0,  # tooth outer face, round and seat wall -> head underside (floor fillet)
    "tooth_front_corner_R": 1.1, # tooth front face -> head underside (x-z profile corner)
    "head_bottom_z_C": 17.60,   # 0.60 above the body top (z_B 23.60)
    "window_z_C": (17.60, 21.20),   # string-leg window through the plate lane, under the head
    "post_x_C": 12.50,          # rear face of the post (window front)
    "window_corner_R": 1.80,    # window front corners (lane FE: R1.8 is the best of R1.1-2.2 that the string clears)
    "head_front_x_C": 9.45,     # head ends where the old plate's top met its front edge
    "lane_y": (8.10, 10.00),
    "rub_clearance": 0.50,      # plate lane to MidPlate2 at the rear stop
    "front_top": [(5.53, 26.89), (12.0, 26.89), (14.0, 26.2), (18.4, 17.0)],  # new upper-front outline of the lane
    "joint_screw_hole_C": (6.00, 24.00),   # M2.5 ISO 4762 12.9 in a d 4.8 x 2.6 counterbore (spacer_joint.py; the M3
                                           # countersink d 6.0 does not fit the 5.69 band above the window)
    "kink_equivalent_twin": 5.05,    # the twin's kink (R1.5 construction) with the same string length: equivalent_kink()
}


def equivalent_kink(uy, r_cord=CORD_D["nominal"] / 2):
    """Kink y of the twin's construction (string centreline arc R1.5 at the kink, across line fixed) that gives the
    same half length as the real seat. Real seat: the cord (radius r) wraps the R_e round centred at (x_w + R_e,
    kink_y); today: it wraps the sharp outer edge at (x_w, 10.0). For a far cam point along u = (ux, uy):
    dL = dy (1 - uy) + d(rho) theta - dx ux, theta = acos(uy). Returns (k_eq, dL per side)."""
    ux = math.sqrt(1 - uy * uy)
    th = math.acos(uy)
    dL = (D["kink_y"] - 10.0) * (1 - uy) + (D["edge_round_R"] + r_cord - r_cord) * th - D["edge_round_R"] * ux
    return 10.0 + dL / (1 - uy), dL


def window_polygon():
    """Leg window through the plate lane: open to the rear (the old notch mouth), R1.1 front corners."""
    z0, z1 = D["window_z_C"]
    r = D["window_corner_R"]
    return unary_union([box(-12, z0, D["post_x_C"] - r, z1), box(-12, z0 + r, D["post_x_C"], z1 - r),
                        Point(D["post_x_C"] - r, z0 + r).buffer(r, quad_segs=16),
                        Point(D["post_x_C"] - r, z1 - r).buffer(r, quad_segs=16)])


def channel_polygon():
    """Seat channel of the tooth: CAD-11's channel (R1.5 stadium along its axis) with the lower arc raised to the
    CAD-09 no-sliding seat; everything behind the lower centre over the window height is open (catch mouth)."""
    lower_c = np.asarray(SEAT_NOSLIDE_C)
    stad = LineString([tuple(lower_c), tuple(CHANNEL_TOP_C)]).buffer(1.5, quad_segs=32)
    return unary_union([stad, box(-12, D["head_bottom_z_C"] - 1, float(lower_c[0]), D["window_z_C"][1] + 0.1)])


def lsq_rigid(src, dst):
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    cs, cd = src.mean(0), dst.mean(0)
    U, _, Vt = np.linalg.svd((src - cs).T @ (dst - cd))
    R = (U @ Vt).T
    if np.linalg.det(R) < 0:
        raise RuntimeError("reflection in fit")
    t = cd - R @ cs
    return R, t, float(np.abs(src @ R.T + t - dst).max())


def c_to_b(g, pin_x, pin_z, tilt_deg):
    return affinity.translate(affinity.rotate(g, tilt_deg, origin=(0, 0)), pin_x, pin_z)


# ---------------------------------------------------------------- mesh sections (CAD)
def load_mesh():
    import trimesh
    sc = trimesh.load(str(MESH), force="scene")
    geo = {}
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        geo[n] = m
    return geo


def xz_section(m, y):
    s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        return Polygon()
    polys = sorted((Polygon(e[:, [0, 2]]).buffer(0) for e in s.discrete if len(e) > 3), key=lambda p: -p.area)
    out = Polygon()
    for p in polys:
        out = out.symmetric_difference(p)
    return out


def holes_of(p):
    res = []
    for g in getattr(p, "geoms", [p]):
        for i in g.interiors:
            c = np.asarray(i.coords)
            cen = c.mean(0)
            res.append((cen, float(np.linalg.norm(c - cen, axis=1).mean())))
    return res


def plate_now_C(geo):
    """Current PlateSliderV3 section (|y| 9.05) in C, fitted on its four holes. Returns (PC, info, load_pose)."""
    PB = xz_section(geo["PlateSliderV3#1"], 9.05)
    hl = holes_of(PB)
    big = max(hl, key=lambda h: h[1])
    small = [h for h in hl if h is not big]
    m3 = min(small, key=lambda h: h[1])
    rest = sorted((h for h in small if h is not m3), key=lambda h: -np.linalg.norm(h[0] - big[0]))
    src = [big[0], m3[0], rest[0][0], rest[1][0]]
    dst = [C_POINTS["rear_pin"], C_POINTS["m3_hole"], C_POINTS["front_pin"], C_POINTS["closer_stub"]]
    R, t, resid = lsq_rigid(src, dst)
    PC = affinity.affine_transform(PB, [R[0, 0], R[0, 1], R[1, 0], R[1, 1], t[0], t[1]])
    tilt = -math.degrees(math.atan2(R[1, 0], R[0, 0]))
    info = {"source": "mesh px2_2026-12-04, PlateSliderV3#1 section at |y| 9.05, fitted to CAD-11's C points (CAD)",
            "fit_residual_mm": round(resid, 4), "rear_bore_d": round(2 * big[1], 2),
            "area_mm2": round(PC.area, 3), "bounds_C": [round(v, 3) for v in PC.bounds],
            "load_pose_B": {"rear_pin": [round(float(v), 3) for v in big[0]], "tilt_deg": round(tilt, 3)}}
    fp = np.asarray(rest[0][0])
    cx = float(fp[0] - math.sqrt(17.0 ** 2 - fp[1] ** 2))
    return PC, info, (np.asarray(big[0]), tilt, fp, cx)


# ---------------------------------------------------------------- CAD stow kinematics (CAD Load pose = stowed)
def stow_poses(front_arc_centre_x, n=105, straight_mm=8.0):
    """Rear pin on z 6.0; front pin on z 17.0, then on the R17 arc about (cx, 0) to 104.1 deg (CAD stowed pose)."""
    pitch = math.hypot(20.0, 11.0)
    base = math.degrees(math.atan2(11.0, 20.0))
    poses = []
    for s in np.linspace(-straight_mm, 0.0, 9):         # last mm of the upright stroke before the arc
        fx = front_arc_centre_x + s
        poses.append((fx - pitch * math.cos(math.radians(base)), PIN_Z, 0.0, ("straight", float(s))))
    for ph in np.linspace(0.0, 104.1, n):
        fx = front_arc_centre_x + 17.0 * math.sin(math.radians(ph))
        fz = 17.0 * math.cos(math.radians(ph))
        rx = fx - math.sqrt(pitch ** 2 - (fz - PIN_Z) ** 2)
        tilt = math.degrees(math.atan2(fz - PIN_Z, fx - rx)) - base
        poses.append((rx, PIN_Z, tilt, ("arc", float(ph))))
    return poses


def design_geometry(PC, M2):
    """The design's x-z outlines in C: head (inner, outer), tooth, lane after, front extension, window, relief."""
    z0, z1 = D["window_z_C"]
    channel = channel_polygon()
    plate_above = PC.intersection(box(-20, z1, D["head_front_x_C"], 40))
    tooth = box(-6, D["head_bottom_z_C"], D["tooth_front_x_C"], z1 + 0.01).difference(channel)
    head_inner = unary_union([plate_above, tooth]).buffer(0)   # |y| 3.90 - 5.90
    head_outer = plate_above.buffer(0)                          # |y| 5.90 - 8.10
    # bottom edge 1 mm inside the old plate (its front edge, (9.45, 21.88)-(22.03, 14.44), reads ~0.1 lower in the mesh)
    front_ext = Polygon([(5.0, 20.0)] + D["front_top"] + [(17.6, 16.0), (9.0, 20.9)]).buffer(0)
    M2C = affinity.translate(M2, -REAR_STOP_PIN_X, -PIN_Z)
    relief = M2C.buffer(D["rub_clearance"], join_style=2)
    lane_raw = unary_union([PC, front_ext]).difference(window_polygon())
    lane = lane_raw.difference(relief)
    if hasattr(lane, "geoms"):
        lane = max(lane.geoms, key=lambda g: g.area)
    return dict(channel=channel, tooth=tooth, head_inner=head_inner, head_outer=head_outer, front_ext=front_ext,
                lane=lane, lane_raw=lane_raw, M2C=M2C)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--solve", action="store_true", help="re-solve draw_legs_kink.json with the twin")
    a = ap.parse_args(argv)
    if a.solve:
        solve_legs()

    geo = load_mesh()
    res: dict = {"task": "CAR-W", "frames": "C (carriage: x fwd, z up, rear pin (0,0)); B (body). y = |y_B|, +y part",
                 "design": {k: v for k, v in D.items()}}
    PC, info, (load_pin_B, load_tilt, fp_load, cx) = plate_now_C(geo)
    res["plate_now"] = info
    res["cad_stow"] = {"front_pin_load_B": [round(float(v), 3) for v in fp_load], "front_arc_centre_x_B": round(cx, 3),
                       "note": "CAD Load pose = stowed. The twin's stow_kinematics puts the arc centre at x -19.85 "
                               "(catch = brace - hx); the CAD's is used for every stow and tuck-in check here."}
    lane_y = 9.05
    M2 = xz_section(geo["SliderBody_MidPlate2#1"], lane_y)
    FS = xz_section(geo["FrontSpacer#1"], lane_y)
    FS_in = xz_section(geo["FrontSpacer#1"], 7.8)
    IGc = xz_section(geo["IgliCoating#2"], -7.75)
    mpv2 = {y: xz_section(geo["SliderBody_MidPlateV2#1"], y) for y in (3.95, 4.5, 5.0, 5.5, 5.85, 6.0, 6.5, 7.0, 7.45)}
    G = design_geometry(PC, M2)
    head_inner, head_outer, lane_new, M2C = G["head_inner"], G["head_outer"], G["lane"], G["M2C"]
    z0, z1 = D["window_z_C"]

    lower_c = np.asarray(SEAT_NOSLIDE_C)
    wall_x_at_seat = float(lower_c[0] + 1.5)
    round_centre_x = wall_x_at_seat + D["edge_round_R"]
    res["seat"] = {
        "cord_centre_C": [round(float(v), 4) for v in lower_c], "cord_centre_z_B": round(float(lower_c[1]) + PIN_Z, 3),
        "lower_arc_bottom_z_C": round(float(lower_c[1]) - 1.5, 3),
        "raise_vs_plate_notch_bottom_mm": round(float(np.linalg.norm(lower_c - np.asarray(SEAT_LOW_C))), 3),
        "wall_x_C_at_seat_height": round(wall_x_at_seat, 3),
        "turning_round": {"centre_x_C": round(round_centre_x, 3), "centre_y": D["kink_y"], "R": D["edge_round_R"]},
        "label": "design; channel and wall = CAD-11 channel, lower arc raised along its axis to the CAD-09 no-sliding seat"}
    res["lane"] = {"area_before_mm2": round(PC.area, 2), "area_after_mm2": round(lane_new.area, 2),
                   "front_extension_added_mm2": round(G["front_ext"].difference(PC).area, 2),
                   "relief_removed_mm2": round(G["lane_raw"].area - lane_new.area, 3),
                   "window_C": {"x": ["open rear", D["post_x_C"]], "z": [z0, z1], "front_corner_R": D["window_corner_R"]}}

    # ---- 1. string legs in plan (kink 4.4)
    legs = json.loads(LEGS.read_text(encoding="utf-8"))["runs"]
    run = legs[str(D["kink_equivalent_twin"])]
    xr, Rr = round_centre_x, D["edge_round_R"]
    band = lane_new.intersection(box(-12, float(lower_c[1]) - CORD_D["max"] / 2, 40, float(lower_c[1]) + CORD_D["max"] / 2))
    post_x = float(band.bounds[0])     # rearmost lane material at cord height (the post with its R1.8 corners)
    rows = []
    for r in run["rows"]:
        ux, uy = abs(r["u"][0]), abs(r["u"][1])
        p_in = np.array([xr, D["kink_y"]]) + Rr * np.array([-uy, ux])   # the cord leaves the round here
        lat = (p_in[1] + (post_x - p_in[0]) * uy / ux - D["lane_y"][1]) if ux > 1e-6 else 1e9
        rows.append(dict(phase=r["phase"], string_x_B=r["string_x_B"], ux=ux, uy=uy, lat_at_post=float(lat),
                         wrap_deg=math.degrees(math.acos(min(uy, 1.0)))))
    worst = min(rows, key=lambda q: q["lat_at_post"])
    fd = [r for r in run["rows"] if r["phase"] == "draw"][-1]
    res["legs"] = {
        "source": "draw_legs_kink.json (twin draw_force, p2_pick E 35, kink 4.4; simulated leg directions)",
        "n_samples": len(rows), "uy_range": [round(min(q["uy"] for q in rows), 4), round(max(q["uy"] for q in rows), 4)],
        "rear_stop_uy": round(abs(run["rows"][-1]["u"][1]), 4), "full_draw_uy": round(abs(fd["u"][1]), 4),
        "max_wrap_on_round_deg": round(max(q["wrap_deg"] for q in rows), 1),
        "lane_rearmost_x_C_in_cord_band": round(post_x, 3), "lateral_clearance_there_min_mm": round(worst["lat_at_post"], 3),
        "worst_at": {"phase": worst["phase"], "string_x_B": worst["string_x_B"]},
        "note": "The cord leaves the R1.5 round tangentially; the tooth's flat outer face (|y| 5.90) continues that "
                "round convexly, so the cord never comes back onto it. In the cord band the plate lane exists only at "
                "the post (x >= post_x): the clearance above is the cord's inner surface beyond the lane's outer face "
                "(|y| 10.0) there; the cord's outer side is free (nothing outboard of the lane above z_C 17.0)."}

    # ---- 2. string effect (simulated, E 35)
    def at(rows_, ph):
        return [r for r in rows_ if r["phase"] == ph][-1]
    r10, r44, rnut = legs["10.0"]["rows"], run["rows"], legs["3.5236"]["rows"]
    tab = {}
    for name, ph in (("full_draw", "draw"), ("rear_stop", "overtravel")):
        a10, a44, an = at(r10, ph), at(r44, ph), at(rnut, ph)
        tab[name] = {"string_x_B": a10["string_x_B"]}
        for k in ("Tp_N", "Ts_N", "hook_N", "strain_total_pct"):
            tab[name][k] = {"today (plates, kink 10.0)": a10[k], "CAR-W (kink 5.0 equivalent)": a44[k],
                            "string on the nut (kink 3.5236)": an[k]}
        tab[name]["share_of_carriage_to_nut_jump_removed_Tp"] = round((a10["Tp_N"] - a44["Tp_N"]) / (a10["Tp_N"] - an["Tp_N"]), 3)
    uy_rs = abs(at(r44, "overtravel")["u"][1])
    k_eq, dL = equivalent_kink(uy_rs)
    res["string_effect"] = {"label": "simulated (twin draw_force, p2_pick, E 35)", "table": tab, "brace_x_B": run["brace_x_B"],
                            "equivalent_kink": {"uy_rear_stop": round(uy_rs, 4), "dL_per_side_mm_vs_today": round(dL, 3),
                                                "k_eq": round(k_eq, 3), "used": D["kink_equivalent_twin"],
                                                "sensitivity_k_eq_cord_max": round(equivalent_kink(uy_rs, CORD_D["max"] / 2)[0], 3),
                                                "note": "same-length kink of the twin's R1.5 construction; the cord radius "
                                                        "cancels to first order (both seats wrap the same cord)"}}

    # ---- 3. clearances over the stroke (upright)
    res["stroke"] = {
        "head_bottom_to_body_top_mm": round(D["head_bottom_z_C"] - BODY_TOP_Z_C, 3),
        "tooth_to_boltguide_mm": round(D["tooth_inner_y"] - BOLTGUIDE_HALF_W, 3),
        "tooth_to_nut_mm": [round(D["tooth_inner_y"] - NUT_HALF_W[1], 3), round(D["tooth_inner_y"] - NUT_HALF_W[0], 3)],
        "nut_angles": "the nut swings in x-z only and stays within |y| 3.325 at every angle (open 40-60 deg near the "
                      "rear stop, latched): the head is at |y| >= 3.90",
        "cord_to_window_bottom_mm": round(float(lower_c[1]) - CORD_D["max"] / 2 - z0, 3),
        "cord_to_window_top_mm": round(z1 - (float(lower_c[1]) + CORD_D["max"] / 2), 3),
        "cord_to_spacer_mm": round(21.40 - (float(lower_c[1]) + CORD_D["max"] / 2), 3),
        "cord_vs_boltguide_walls_mm": {"today (notch bottom seat)": round((SEAT_LOW_C[1] - CORD_D["nominal"] / 2) - 19.33, 3),
                                       "CAR-W seat": round((float(lower_c[1]) - CORD_D["nominal"] / 2) - 19.33, 3),
                                       "note": "negative = the cord crosses below the BoltGuide wall tops (z_C 19.33); "
                                               "BAL-05 cuts them, DESIGN_LOCK 6"},
    }
    lane_rs = c_to_b(lane_new, REAR_STOP_PIN_X, PIN_Z, 0)
    old_rs = c_to_b(PC, REAR_STOP_PIN_X, PIN_Z, 0)
    res["rear_stop_midplate2"] = {
        "before_overlap_mm2_xz": round(old_rs.intersection(M2).area, 3),
        "after_min_dist_mm": round(lane_rs.distance(M2), 3),
        "boss_dist_before_mm": round(c_to_b(PC.intersection(box(-6, -6, 0, 2)), REAR_STOP_PIN_X, PIN_Z, 0).distance(M2), 3),
        "label": "CAD (mesh sections at |y| 9.05), rear stop pin B -183.52"}

    # ---- 4. stow sweep (CAD kinematics)
    poses = stow_poses(cx)
    end = poses[-1]
    res["cad_stow"]["end_pose_check"] = {"rear_pin_x_B": round(end[0], 3), "tilt_deg": round(end[2], 3),
                                         "cad_rear_pin_x_B": round(float(load_pin_B[0]), 3), "cad_tilt_deg": round(load_tilt, 3)}

    def sweep(poly):
        return unary_union([c_to_b(poly, p[0], p[1], p[2]) for p in poses]).buffer(0)
    sw_inner, sw_outer = sweep(head_inner), sweep(head_outer)
    groove = {str(y): round(((sw_inner if y < D["tooth_outer_y"] else sw_outer).buffer(0.3).intersection(sec)).area, 2)
              for y, sec in mpv2.items()}
    gpoly = unary_union([sw_inner.buffer(0.3).intersection(mpv2[y]) for y in (3.95, 4.5, 5.0, 5.5, 5.85)]).buffer(0)
    gpoly_o = unary_union([sw_outer.buffer(0.3).intersection(mpv2[y]) for y in (6.0, 6.5, 7.0, 7.45)]).buffer(0)
    new_front = G["front_ext"].difference(PC)
    fs_pocket = sweep(new_front).buffer(0.5).intersection(FS)
    fs_holes = holes_of(FS)
    res["tuck_in"] = {
        "label": "CAD geometry (mesh) and CAD stow kinematics; design clearances 0.3 (MidPlateV2) and 0.5 (FrontSpacer)",
        "MidPlateV2_groove_mm2_by_y": groove,
        "MidPlateV2_groove_inner_layer_B": _poly_summary(gpoly), "MidPlateV2_groove_outer_layer_B": _poly_summary(gpoly_o),
        "FrontSpacer_pocket_B": _poly_summary(fs_pocket),
        "FrontSpacer_pocket_to_screw_holes_mm": [round(fs_pocket.distance(Point(c).buffer(r)), 2) for c, r in fs_holes],
        "FrontSpacer_pocket_depth_x_mm": round(fs_pocket.bounds[2] - 6.4, 2) if not fs_pocket.is_empty else 0.0,
        "head_outer_vs_FrontSpacer_y7.8_mm2": round(sw_outer.intersection(FS_in).area, 3),
        "head_outer_vs_IgliCoating_-y_mm2": round(sw_outer.buffer(0.3).intersection(IGc).area, 3),
        "stowed_top_z_B": {"before (plate)": round(c_to_b(PC, *end[:3]).bounds[3], 3),
                           "after (head)": round(c_to_b(head_inner, *end[:3]).bounds[3], 3),
                           "after (lane)": round(c_to_b(lane_new, *end[:3]).bounds[3], 3),
                           "stow zone limit (twin stow.zmax)": 23.0},
    }

    # ---- 5. strength (hand calc; loads simulated, E 40 scaling and overload assumed)
    rs44 = at(r44, "overtravel")
    ux, uy = abs(rs44["u"][0]), abs(rs44["u"][1])
    cases = {"E40 rear stop (nominal peak)": rs44["Tp_N"] * E_SCALE_40,
             "600 N on the hooks (overload, STR-09/STR-16 reading)": 600.0 / (2.0 * ux)}
    res["strength"] = {"leg_u_rear_stop": [round(ux, 4), round(uy, 4)], "material": "7075-T6 (CAD-14), Sy 455 min (assumed)",
                       "cases": {}}
    zc = float(lower_c[1])
    for cname, Tp in cases.items():
        Fx, Fy = Tp * ux, Tp * (1.0 - uy)
        c = {"Tp_N": round(Tp, 1), "Fx_per_side_N": round(Fx, 1), "Fy_inward_per_side_N": round(Fy, 1)}
        # S1 tooth root under the head (tooth |y| 3.90-5.90 hanging from z 21.2); one-sided 45 deg spread
        h = z1 - zc
        b_y = D["tooth_outer_y"] - D["tooth_inner_y"]
        L_eff = 1.5 + h
        L_t = D["tooth_front_x_C"] - (-1.56)
        sig = Fy * h / (L_eff * b_y ** 2 / 6.0) + Fx * h / (b_y * L_t ** 2 / 6.0)
        tau = 1.5 * math.hypot(Fx, Fy) / (L_eff * b_y)
        vm = math.sqrt(sig ** 2 + 3 * tau ** 2)
        c["S1_tooth_root"] = {"h_mm": round(h, 3), "b_y_mm": round(b_y, 2), "L_eff_mm": round(L_eff, 2),
                              "sigma_MPa": round(sig, 1), "tau_MPa": round(tau, 1), "von_mises_MPa": round(vm, 1),
                              "SF_on_455": round(SY_7075_MIN / vm, 2)}
        # S4 post at the window bottom (horizontal cut z 17.6, lane only, 1.9 thick)
        xs = _chord_x(lane_new, z0 + 0.01, xmin=post_x - 0.01)
        Lp = xs[1] - xs[0]
        sp_ = Fx * (zc - z0) / (1.9 * Lp ** 2 / 6.0)
        tp_ = 1.5 * Fx / (1.9 * Lp)
        c["S4_post_base"] = {"length_mm": round(Lp, 2), "von_mises_MPa": round(math.sqrt(sp_ ** 2 + 3 * tp_ ** 2), 1)}
        # S3 chord over the window at the post (lane only): nominal beam value; the FE (lane_fe.py) gives the corner peak
        top = _top_at(lane_new, post_x)
        hc = top - z1
        M = Fx * (0.5 * (top + z1) - zc)
        c["S3_chord_at_post_nominal"] = {"height_mm": round(hc, 2), "M_Nmm": round(M, 0),
                                         "sigma_MPa": round(M / (1.9 * hc ** 2 / 6.0) + Fx / (1.9 * hc), 1)}
        # S5 in-plan couple per side, carried by the clamped joint head - spacer - head (M3x20)
        x_r, y_r = round_centre_x, D["kink_y"] + 0.75
        Mz = Fx * (lane_y - y_r) + Fy * (5.64 - x_r)
        Lsp = 9.28 - 2.18
        c["S5_spacer_joint"] = {"Mz_per_side_Nmm": round(Mz, 0),
                                "pivot_on_rear_edge": {"spacer_compression_N": round(Mz / (5.64 - 2.18), 0),
                                                       "screw_tension_N": round(Mz / (5.64 - 2.18) - Fy, 0)},
                                "preload_for_no_gapping_N": round(max(Mz / (Lsp / 6.0) - Fy, 0.0), 0),
                                "note": "first-pass rectangle estimate; superseded by spacer_joint.py (real spacer "
                                        "outline, M2.5 joint, friction band)"}
        # cord on the R1.5 round
        Dd = 2 * D["edge_round_R"] / CORD_BARE_D
        eff = 0.5 if Dd < 1 else 1 - 0.5 / math.sqrt(Dd)
        strength = 10 * 556.0 * 0.75 * eff
        c["cord_on_round"] = {"D_over_d": round(Dd, 3), "bend_eff": round(eff, 3), "realised_N": round(strength, 0),
                              "SF": round(strength / Tp, 2),
                              "contact_p_MPa": round(Tp / ((D["edge_round_R"] + CORD_D["nominal"] / 2) * CORD_D["nominal"]), 1),
                              "wrap_deg": round(math.degrees(math.acos(uy)), 1),
                              "rule": "STR-SIZE: n x 556 N x 0.75 x (1 - 0.5/sqrt(D/d)), D = 2R, d = bare bundle (typical)"}
        res["strength"]["cases"][cname] = c
    rs10 = at(r10, "overtravel")
    res["strength"]["today_for_comparison"] = {
        "per_side_Fx_N_E40": round(rs10["Tp_N"] * E_SCALE_40 * abs(rs10["u"][0]), 1),
        "cord_SF_E40_sharp_edge": round(10 * 556.0 * 0.75 * 0.5 / (rs10["Tp_N"] * E_SCALE_40), 2)}
    lf = HERE / "lane_fe_metrics.json"
    if lf.exists():
        res["strength"]["S3_lane_FE"] = json.loads(lf.read_text(encoding="utf-8")).get("summary")
    tf = HERE / "tooth_fe3d_metrics.json"
    if tf.exists():
        res["strength"]["S1_tooth_FE"] = json.loads(tf.read_text(encoding="utf-8")).get("summary")
    bl = HERE / "bridge_load_metrics.json"
    if bl.exists():
        res["tuck_in"]["MidPlateV2_bridge_load"] = json.loads(bl.read_text(encoding="utf-8")).get("runs")
    bf = HERE / "midplate_bridge_metrics.json"
    if bf.exists():
        res["tuck_in"]["MidPlateV2_bridge_FE"] = json.loads(bf.read_text(encoding="utf-8")).get("summary")

    res["outlines_C"] = {"lane_after": _coords(lane_new.simplify(0.02)), "head_inner_xz": _coords(head_inner.simplify(0.02)),
                         "head_outer_xz": _coords(head_outer.simplify(0.02))}
    OUT.write_text(json.dumps(res, indent=1, default=_np), encoding="utf-8", newline="\n")
    _figure(PC, G, legs, round_centre_x, gpoly, mpv2, poses, fs_pocket, FS)
    for k in ("legs", "string_effect", "stroke", "rear_stop_midplate2", "tuck_in", "strength", "lane"):
        print(k, json.dumps(res[k], indent=1, default=_np))


def _np(o):
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    raise TypeError(type(o))


def _coords(p):
    g = max(getattr(p, "geoms", [p]), key=lambda q: q.area)
    return [[round(x, 3), round(z, 3)] for x, z in g.exterior.coords]


def _poly_summary(p):
    if p.is_empty:
        return None
    return {"area_mm2": round(p.area, 2), "bounds": [round(v, 2) for v in p.bounds]}


def _top_at(poly, x):
    L = LineString([(x, -50), (x, 60)]).intersection(poly)
    return max(c[1] for g in getattr(L, "geoms", [L]) for c in g.coords)


def _chord_x(poly, z, xmin=-99.0):
    L = LineString([(xmin, z), (60, z)]).intersection(poly)
    g = min(getattr(L, "geoms", [L]), key=lambda q: min(c[0] for c in q.coords))
    xs = sorted(c[0] for c in g.coords)
    return xs[0], xs[-1]


def _figure(PC, G, legs, xr, gpoly, mpv2, poses, fs_pocket, FS):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(22, 8))
    ax = axs[0]
    for g, st, lab in ((PC, "k:", "plate today"), (G["lane"], "b-", "plate lane after (|y| 8.10-10.00)"),
                       (G["head_inner"], "r-", "head + tooth (|y| 3.90-5.90)"), (G["head_outer"], "m--", "head (|y| 5.90-8.10)")):
        for q in getattr(g, "geoms", [g]):
            x, z = q.exterior.xy
            ax.plot(x, z, st, lw=1, label=lab)
            lab = None
    m2 = G["M2C"]
    m2 = max(getattr(m2, "geoms", [m2]), key=lambda q: q.area)
    x, z = m2.exterior.xy
    ax.plot(x, z, color="0.6", lw=0.8, label="MidPlate2 at the rear stop")
    ax.axhline(17.0, color="g", lw=0.6)
    ax.text(18, 16.3, "body top", color="g", fontsize=7)
    ax.add_patch(plt.Circle(SEAT_NOSLIDE_C, CORD_D["nominal"] / 2, fill=False, color="orange"))
    ax.set_xlim(-8, 26); ax.set_ylim(-6, 29); ax.set_aspect("equal"); ax.grid(lw=0.3); ax.legend(fontsize=7, loc="lower right")
    ax.set_title("x-z, frame C (upright)")
    ax = axs[1]
    run = legs[str(D["kink_equivalent_twin"])]["rows"]
    ax.add_patch(plt.Rectangle((-1.56, D["tooth_inner_y"]), D["tooth_front_x_C"] + 1.56, D["tooth_outer_y"] - D["tooth_inner_y"],
                               color="r", alpha=0.3))
    ax.add_patch(plt.Rectangle((-4.7, 8.1), D["post_x_C"] + 4.7, 1.9, color="b", alpha=0.10))
    ax.add_patch(plt.Rectangle((D["post_x_C"], 8.1), 4.2, 1.9, color="b", alpha=0.5))
    ax.add_patch(plt.Circle((xr, D["kink_y"]), D["edge_round_R"], fill=False, color="r"))
    for r in run[::12] + [run[-1]]:
        ux, uy = abs(r["u"][0]), abs(r["u"][1])
        nrm = np.array([-uy, ux])
        for off, col in ((D["edge_round_R"], "orange"), (D["edge_round_R"] + CORD_D["max"], "0.7")):
            p = np.array([xr, D["kink_y"]]) + off * nrm
            q = p + 40 * np.array([ux, uy])
            ax.plot([p[0], q[0]], [p[1], q[1]], lw=0.5, color=col)
    ax.axhline(3.325, color="k", lw=0.8); ax.text(-4.5, 2.6, "nut side face 3.325", fontsize=7)
    ax.axhline(3.40, color="0.5", lw=0.6, ls="--")
    ax.set_xlim(-5, 26); ax.set_ylim(0, 16); ax.set_aspect("equal"); ax.grid(lw=0.3)
    ax.set_title("plan at cord height: tooth (red), lane window and post (blue), string legs brace -> rear stop")
    ax = axs[2]
    for y in (5.0,):
        sec = mpv2[y]
        for q in getattr(sec, "geoms", [sec]):
            x, z = q.exterior.xy; ax.plot(x, z, "b-", lw=0.8, label="MidPlateV2 |y| 5.0")
            for i in q.interiors:
                x, z = i.xy; ax.plot(x, z, "b-", lw=0.6)
    for q in getattr(FS, "geoms", [FS]):
        x, z = q.exterior.xy; ax.plot(x, z, "g-", lw=0.8, label="FrontSpacer |y| 9.05")
    for p in poses[::10] + [poses[-1]]:
        q = c_to_b(G["head_inner"], p[0], p[1], p[2]); x, z = q.exterior.xy; ax.plot(x, z, "r-", lw=0.3)
    for g, col in ((gpoly, "r"), (fs_pocket, "g")):
        for q in getattr(g, "geoms", [g]):
            if not q.is_empty:
                x, z = q.exterior.xy; ax.fill(x, z, color=col, alpha=0.45)
    ax.set_xlim(-32, 16); ax.set_ylim(-10, 34); ax.set_aspect("equal"); ax.grid(lw=0.3); ax.legend(fontsize=7)
    ax.set_title("stow sweep (CAD kinematics); filled: MidPlateV2 groove (red), FrontSpacer pocket (green)")
    fig.tight_layout()
    fig.savefig(HERE / "car_w_design.png", dpi=100)


def solve_legs():
    sys.path.insert(0, str(ROOT))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.registry import discover_sims
    from px2_twin.twin.build import _v, build_design, cam_polylines, load_definition
    defn = load_definition("p2_pick")
    design = build_design(defn)
    polys = cam_polylines(defn, design)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    sim = discover_sims()["draw_force"]
    lky = float(_v(defn, "length_kink_y"))
    runs = {}
    for ky in (D["kink_equivalent_twin"], 10.0, 3.5236):
        out, _, _, _ = sim._solve(design, cad, probe_string_xs=None, kink_y=ky, length_kink_y=lky, cam_polylines=polys)
        rows = []
        for ph, pts in (("draw", out.points), ("overtravel", out.overtravel_points)):
            for p in pts:
                rows.append(dict(phase=ph, string_x_B=round(p.string_x_B, 4), draw_mm=round(p.draw_mm, 4),
                                 Tp_N=round(p.Tp_N, 3), Ts_N=round(p.Ts_N, 3), hook_N=round(p.hook_N, 3),
                                 strain_total_pct=round(p.strain_total_pct, 5),
                                 u=[round(v, 6) for v in p.u_primary] if p.u_primary is not None else None))
        runs[str(ky)] = dict(kink_y_B=ky, length_kink_y_B=lky, brace_x_B=out.brace.x_B,
                             stored_energy_J=out.stored_energy_J, rows=rows)
    LEGS.write_text(json.dumps({"source": "px2_twin draw_force._solve on build p2_pick (preset str03_pick_camD_30x5, "
                                          "E 35, cam D), kink_y as keyed, length_kink_y 3.5236; simulated",
                                "runs": runs}, indent=0), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
