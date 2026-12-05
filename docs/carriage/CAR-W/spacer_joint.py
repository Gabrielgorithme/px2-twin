"""CAR-W: the head - SliderSpacer - head screw joint (audit #1 rework: the M3 countersink did not fit).

    python docs/carriage/CAR-W/spacer_joint.py      # -> spacer_joint_metrics.json

The M3x20 countersunk screw sits in PlateSliderV3_M's outer face (CAD: countersink d 6.0, 1.5 deep). On the new plate
its hole lies in the band between the string-window ceiling (z_C 21.2) and the top edge (26.89): 5.69 mm. No M3 head
(d >= 5.5) fits that band with real walls, flush or counterbored, and the stow sweep leaves no room for a proud head.
This script states each fastener option with numbers and sizes the chosen one:
1. fit: walls of each option in the plate (lane |y| 8.1-10, head |y| 3.9-8.1) and the SliderSpacer, frame C;
2. stow and stroke sweep of a proud screw head on the outer face against every body part (CAD mesh);
3. joint: tightening torque -> preload band (friction range), screw stress, head bearing (7075 allowable 250 MPa,
   TRIG-FIX), thread stripping, and the preload that keeps the head - spacer interface closed (no gapping) under the
   seat load, with the real SliderSpacer outline (CAD mesh), at E 40 and at 600 N on the hooks;
4. the plate section through the counterbore and the head-to-lane hand-over in front of it (hand).
Labels in the JSON: CAD (read), design, simulated (loads), assumed.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity, contains_xy
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import car_w_study as S  # noqa: E402

OUT = HERE / "spacer_joint_metrics.json"
SY, BEARING_ALLOW = 455.0, 250.0          # 7075-T6 min yield; 7075 bearing allowable (TRIG-FIX, TIP-PIN)
Y_LANE_OUT, Y_LANE_IN, Y_IN = 10.0, 8.10, 3.90

# ---------------------------------------------------------------- fasteners (ISO tables, assumed as read from the standards)
M3 = dict(d=3.0, P=0.5, d2=2.675, d3=2.387, As=5.03)
M25 = dict(d=2.5, P=0.45, d2=2.208, d3=1.948, As=3.39)
ISO4762_M25 = dict(dk=4.50, k=2.50, dw=4.18, da=3.10, Rp=1100.0, Rm=1220.0)   # class 12.9
CHOSEN = dict(
    screw="M2.5x16 ISO 4762 socket head cap screw, class 12.9, black oxide, thread and head oiled",
    hole_C=(6.00, 24.00),      # x_C, z_C: 0.36 forward of CAD-11's M3 (5.636): balances no-gap and the head-to-lane hand-over
    cbore_d=4.80, cbore_depth=2.60,   # from PlateSliderV3_M's outer face |y| 10.0 -> floor at |y| 7.40
    clear_d=2.70,              # through PlateSliderV3_M (under the floor) and the SliderSpacer
    tap="M2.5 through PlateSliderV3 (tap drill 2.05)",
    torque_Nmm=570.0,
    mu=(0.10, 0.14),           # thread and head friction, both oiled before assembly (assumed); dry 0.16 reported too
    phi_n=0.15,                # load factor n*Phi for the eccentric service load (assumed, typical small joint)
)
Y_FLOOR = Y_LANE_OUT - CHOSEN["cbore_depth"]


def spacer_C(geo):
    """SliderSpacer x-z outline in C (CAD mesh section, fitted with the plate's transform)."""
    PB = S.xz_section(geo["PlateSliderV3#1"], 9.05)
    hl = S.holes_of(PB)
    big = max(hl, key=lambda h: h[1])
    small = [h for h in hl if h is not big]
    m3 = min(small, key=lambda h: h[1])
    rest = sorted((h for h in small if h is not m3), key=lambda h: -np.linalg.norm(h[0] - big[0]))
    R, t, _ = S.lsq_rigid([big[0], m3[0], rest[0][0], rest[1][0]],
                          [S.C_POINTS[k] for k in ("rear_pin", "m3_hole", "front_pin", "closer_stub")])
    T = [R[0, 0], R[0, 1], R[1, 0], R[1, 1], t[0], t[1]]
    sec = affinity.affine_transform(S.xz_section(geo["SliderSpacer#1"], 0.0), T)
    hole = S.holes_of(sec)[0]
    return Polygon(sec.exterior.coords), (float(hole[0][0]), float(hole[0][1]), 2 * hole[1]), T


def wall(poly, c, r):
    """Smallest wall between a circle (centre c, radius r) and the boundary of poly (negative: breaks out)."""
    p = Point(c)
    d = poly.exterior.distance(p) if poly.contains(p) else -poly.exterior.distance(p)
    return round(d - r, 3)


def tightening(T, mu, d, head_r):
    """Preload from torque (thread + head friction), ISO metric 60 deg thread. head_r = friction radius of the head."""
    phi = math.atan(d["P"] / (math.pi * d["d2"]))
    rho = math.atan(mu / math.cos(math.radians(30)))
    kG = 0.5 * d["d2"] * math.tan(phi + rho)
    F = T / (kG + mu * head_r)
    ds = 0.5 * (d["d2"] + d["d3"])
    sig = F / d["As"]
    tau = 16 * kG * F / (math.pi * ds ** 3)
    return F, sig, tau, math.sqrt(sig ** 2 + 3 * tau ** 2)


def section_props(poly, h=0.02):
    minx, minz, maxx, maxz = poly.bounds
    X, Z = np.meshgrid(np.arange(minx + h / 2, maxx, h), np.arange(minz + h / 2, maxz, h))
    m = contains_xy(poly, X, Z)
    A = m.sum() * h * h
    xc = X[m].mean()
    I = ((X[m] - xc) ** 2).sum() * h * h
    return A, float(xc), float(I), minx, maxx


def preload_no_gap(contact, xs, Fx, Fy, x_r, lever):
    """Preload that keeps the interface closed at its front edge. Linear pressure on rigid faces in x (moment about z):
    the seat's inward force Fy acts at x_r (compression behind the contact), the forward force Fx makes the couple
    Fx * lever (lane at |y| 9.05 vs seat at |y| 5.15), opening the front edge; the preload acts at the screw x."""
    A, xc, I, x0, x1 = section_props(contact)
    C = Fx * lever
    coef = 1 / A + (xs - xc) * (x1 - xc) / I
    need = -(Fy / A + (Fy * (x_r - xc) - C) * (x1 - xc) / I) / coef
    rear_under_preload = 1 / A + (xs - xc) * (x0 - xc) / I     # > 0: rear edge stays closed under preload alone
    kern = (xs - xc) * (xc - x0) / I * A
    return dict(A_mm2=round(A, 2), xc=round(xc, 3), I_mm4=round(I, 1), front_x=round(x1, 2),
                preload_needed_N=round(max(need, 0.0), 0), rear_edge_closed_under_preload=bool(rear_under_preload > 0),
                eccentricity_over_kern=round(kern, 3))


def sweep_proud(geo, PC, disc):
    """Distance from the outer-face sweep of a screw-head disc (C) to every fixed body part, at |y| levels outboard of
    the plate (stroke from the rear stop to the stow arc, then the CAD stow arc)."""
    _, _, (_, _, _, cx) = S.plate_now_C(geo)
    poses = S.stow_poses(cx)
    stroke = [(x, S.PIN_Z, 0.0, "up") for x in np.linspace(S.REAR_STOP_PIN_X, poses[0][0], 120)]
    sw = unary_union([S.c_to_b(disc, *p[:3]) for p in stroke + poses]).buffer(0)
    moving = ("PlateSlider", "SliderSpacer", "M3x20 Countersunk", "Oblong Slider")
    rows = {}
    for y in (10.02, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 11.0, 12.0):
        hits = []
        for sign in (1, -1):
            for n, m in geo.items():
                if any(k in n for k in moving) or not (m.bounds[0][1] <= sign * y <= m.bounds[1][1]):
                    continue
                sec = S.xz_section(m, sign * y)
                if sec.is_empty:
                    continue
                d = sec.distance(sw)
                if d < 0.5:
                    hits.append([n, round(d, 3), round(sec.intersection(sw).area, 2)])
        rows[str(y)] = hits
    return rows


def main():
    geo = S.load_mesh()
    PC, _, _ = S.plate_now_C(geo)
    M2 = S.xz_section(geo["SliderBody_MidPlate2#1"], 9.05)
    G = S.design_geometry(PC, M2)
    lane = Polygon(G["lane"].exterior.coords)          # outline only (the holes are far from the band)
    head = G["head_outer"]
    head = Polygon(max(getattr(head, "geoms", [head]), key=lambda g: g.area).exterior.coords)
    SP, sp_hole, T = spacer_C(geo)
    metrics = json.loads(S.OUT.read_text(encoding="utf-8"))
    cases = metrics["strength"]["cases"]
    x_r = metrics["seat"]["turning_round"]["centre_x_C"]
    lever = 9.05 - (S.D["kink_y"] + 0.75)
    res = {"task": "CAR-W", "labels": {"geometry": "CAD (mesh) and design", "loads": "simulated (car_w_metrics.json)",
                                       "fastener data, friction, bearing allowable": "assumed"},
           "band_at_CAD_hole_C": {"x": 5.636, "window_ceiling_z": S.D["window_z_C"][1],
                                  "top_edge_z": round(S._top_at(lane, 5.636), 3)},
           "spacer_C": {"area_mm2": round(SP.area, 2), "bounds": [round(v, 3) for v in SP.bounds],
                        "CAD_hole": [round(v, 3) for v in sp_hole]}}

    # ---- 1. fit of each option
    c_old = (5.6361, 24.00)
    opt = {}
    opt["M3x20 countersunk as CAD (countersink d 6.0 at the outer face, 1.5 deep)"] = {
        "hole_C": c_old, "wall_lane_at_face_mm": wall(lane, c_old, 3.0), "wall_lane_d3.2_mm": wall(lane, c_old, 1.6),
        "verdict": "breaks into the string window and through the top edge; the 90 deg cone pushes outward on knife edges"}
    opt["M3 cap or low head (d 5.5) in a counterbore d 5.8"] = {
        "best_wall_mm": round(max(wall(lane, (x, z), 2.9) for x in np.arange(5.4, 6.4, 0.05) for z in np.arange(23.8, 24.3, 0.01)), 3),
        "verdict": "no wall: the band (5.69) is narrower than the counterbore"}
    disc = Point(c_old).buffer(2.75, 64)
    opt["M3 low head DIN 7984 (d 5.5, k 2.0) standing on the outer face"] = {
        "sweep_hits_by_abs_y": sweep_proud(geo, PC, disc),
        "verdict": "the plate's outer face runs 0.0-0.1 mm from IgliCoating and about 0.5 from OutPlateV2 in the stow "
                   "swing: a head standing 2.0 proud cuts both (no room for any proud head)"}
    opt["M2.5 countersunk ISO 14581 (d 4.7, countersink d 5.0)"] = {
        "wall_at_face_mm": round((5.69 - 5.0) / 2, 3),
        "verdict": "0.35 at the face, and the cone's wedge load (radial = axial for 90 deg) bends those edges: rejected"}
    xs, zs = CHOSEN["hole_C"]
    rc, rh, rf = CHOSEN["cbore_d"] / 2, CHOSEN["clear_d"] / 2, ISO4762_M25["dw"] / 2
    opt["CHOSEN: M2.5 ISO 4762 12.9 in a counterbore d 4.8 x 2.6"] = {
        "hole_C": [xs, zs],
        "lane_layer_|y|8.1-10_counterbore_wall_mm": wall(lane, (xs, zs), rc),
        "head_layer_|y|7.4-8.1_counterbore_wall_mm": wall(head, (xs, zs), rc),
        "head_floor_bearing_ring_d4.18_to_head_edge_mm": wall(head, (xs, zs), rf),
        "head_layer_|y|3.9-7.4_hole_d2.7_wall_mm": wall(head, (xs, zs), rh),
        "spacer_hole_d2.7_wall_mm": wall(SP, (xs, zs), rh),
        "spacer_bearing_ring_d4.18_inside_spacer_mm": wall(SP, (xs, zs), rf),
        "screw_head_top_|y|": round(Y_FLOOR + ISO4762_M25["k"], 2),
        "thread_engagement_mm": round(16.0 - (Y_FLOOR - Y_IN) - 2 * Y_IN, 2),
        "screw_tip_|y|": round(16.0 - Y_FLOOR, 2)}
    res["options_fit"] = opt
    # walls along x for the chosen family (the choice of x_C)
    scan = []
    for x in np.arange(5.6, 6.61, 0.1):
        c = (round(float(x), 2), zs)
        nm = {k: preload_no_gap(SP.difference(Point(c).buffer(rh, 64)), c[0], v["Fx_per_side_N"],
                                v["Fy_inward_per_side_N"], x_r, lever) for k, v in cases.items()}
        scan.append({"x_C": c[0], "wall_lane": wall(lane, c, rc), "wall_head_slice": wall(head, c, rc),
                     "floor_ring_to_head_edge": wall(head, c, rf), "spacer_hole_wall": wall(SP, c, rh),
                     "preload_needed_E40_N": nm[list(cases)[0]]["preload_needed_N"],
                     "preload_needed_600N_N": nm[list(cases)[1]]["preload_needed_N"],
                     "eccentricity_over_kern": nm[list(cases)[0]]["eccentricity_over_kern"]})
    res["x_scan_z24.045"] = scan

    # ---- 3. joint
    head_r = 0.25 * (ISO4762_M25["dw"] + ISO4762_M25["da"])
    A_bear = math.pi / 4 * (ISO4762_M25["dw"] ** 2 - ISO4762_M25["da"] ** 2)
    Tq = CHOSEN["torque_Nmm"]
    lo = tightening(Tq, CHOSEN["mu"][1], M25, head_r)
    hi = tightening(Tq, CHOSEN["mu"][0], M25, head_r)
    nom = Tq / (0.2 * M25["d"])
    dry = tightening(Tq, 0.16, M25, head_r)
    contact = SP.difference(Point(xs, zs).buffer(rh, 64))
    joint = {"torque_N_m": Tq / 1000, "friction_range": CHOSEN["mu"], "head_bearing_area_mm2": round(A_bear, 2),
             "preload_N": {"min (mu 0.14)": round(lo[0], 0), "max (mu 0.10)": round(hi[0], 0),
                           "nominal (T = 0.2 d F)": round(nom, 0), "dry thread (mu 0.16), for reference": round(dry[0], 0)},
             "screw_vm_at_tightening_max_MPa": round(hi[3], 0), "screw_vm_over_Rp": round(hi[3] / ISO4762_M25["Rp"], 2),
             "head_bearing_at_max_preload_MPa": round(hi[0] / A_bear, 1), "bearing_allowable_MPa": BEARING_ALLOW,
             "thread_strip_capacity_N": round(math.pi * M25["d"] * opt["CHOSEN: M2.5 ISO 4762 12.9 in a counterbore d 4.8 x 2.6"]["thread_engagement_mm"] * 0.6 * 0.58 * SY, 0),
             "spacer_compression_at_max_preload_MPa": round(hi[0] / contact.area, 1),
             "cases": {}}
    for k, v in cases.items():
        Fx, Fy = v["Fx_per_side_N"], v["Fy_inward_per_side_N"]
        ng = preload_no_gap(contact, xs, Fx, Fy, x_r, lever)
        FA = v["S5_spacer_joint"]["pivot_on_rear_edge"]["screw_tension_N"]   # screw tension if the joint opened fully
        row = {"Fx_N": Fx, "Fy_N": Fy, "no_gap": ng,
               "margin_min_preload_over_needed": round(lo[0] / ng["preload_needed_N"], 2)}
        row["margin_if_dry_mu_0.16"] = round(dry[0] / ng["preload_needed_N"], 2)
        for tag, F in (("mu 0.10 (max preload)", hi[0]), ("mu 0.14 (min preload)", lo[0])):
            closed = F >= ng["preload_needed_N"]
            FS = F + CHOSEN["phi_n"] * FA if closed else F + FA     # open: upper bound (fully open, pivot)
            row[tag] = {"preload_N": round(F, 0), "interface_closed": bool(closed), "screw_force_N": round(FS, 0),
                        "screw_force_basis": "F_V + n Phi F_A (closed)" if closed else "upper bound F_V + F_A (fully open)",
                        "screw_sigma_over_Rp": round(FS / M25["As"] / ISO4762_M25["Rp"], 2),
                        "head_bearing_MPa": round(FS / A_bear, 1)}
        joint["cases"][k] = row
    old = SP.difference(Point(c_old).buffer(1.6, 64))
    joint["CAD_M3_position_for_comparison"] = {
        k: preload_no_gap(old, c_old[0], v["Fx_per_side_N"], v["Fy_inward_per_side_N"], x_r, lever)["preload_needed_N"]
        for k, v in cases.items()}
    joint["first_pass_rectangle_estimate"] = {k: v["S5_spacer_joint"]["preload_for_no_gapping_N"] for k, v in cases.items()}
    res["joint"] = joint

    # ---- 4. plate section through the counterbore (x = xs), forward force and moment of the top member (hand)
    zb, zt = S.D["window_z_C"][1], S._top_at(lane, xs)
    zt_h = S._top_at(head, xs)
    strips = [  # (thickness in y, z0, z1)
        (Y_LANE_OUT - Y_LANE_IN, zb, zs - rc), (Y_LANE_OUT - Y_LANE_IN, zs + rc, zt),
        (Y_LANE_IN - Y_FLOOR, zb, zs - rc), (Y_LANE_IN - Y_FLOOR, zs + rc, min(zt_h, zt)),
        (Y_FLOOR - Y_IN, zb, zs - rh), (Y_FLOOR - Y_IN, zs + rh, zt_h)]
    strips = [s for s in strips if s[2] > s[1]]
    A = sum(t * (b - a) for t, a, b in strips)
    zc = sum(t * (b - a) * 0.5 * (a + b) for t, a, b in strips) / A
    I = sum(t * ((b - zc) ** 3 - (a - zc) ** 3) / 3 for t, a, b in strips)
    cmax = max(max(abs(a - zc), abs(b - zc)) for _, a, b in strips)
    sec = {"x_C": xs, "area_mm2": round(A, 2), "z_centroid": round(zc, 3), "I_mm4": round(I, 1), "cases": {}}
    for k, v in cases.items():
        Fx = v["Fx_per_side_N"]
        M = Fx * (zc - S.SEAT_NOSLIDE_C[1])
        sec["cases"][k] = {"N_N": Fx, "M_Nmm": round(M, 0), "sigma_nominal_MPa": round(Fx / A + M * cmax / I, 1)}
    lane_only = 1.9 * (zt - zb - 3.0)
    sec["for_comparison"] = {"lane_only_with_CAD_hole_area_mm2 (lane FE model)": round(lane_only, 2),
                             "chord_at_post_nominal_MPa (S3, E40)": cases[list(cases)[0]]["S3_chord_at_post_nominal"]["sigma_MPa"]}
    # head -> lane hand-over in front of the counterbore (conservative: all Fx crosses the |y| 8.1 interface between
    # the counterbore and the head's front end; the lane rims and the interface behind the counterbore ignored)
    from shapely.geometry import box as _box
    patch = head.intersection(_box(xs + rc, zb, S.D["head_front_x_C"], 40.0)).difference(Point(xs, zs).buffer(rc, 64))
    sec["head_to_lane_front_patch"] = {"x_range": [round(xs + rc, 2), S.D["head_front_x_C"]], "area_mm2": round(patch.area, 2),
                                       "cases": {k: {"tau_mean_MPa": round(v["Fx_per_side_N"] / patch.area, 1),
                                                     "tau_x2_peak_MPa": round(2 * v["Fx_per_side_N"] / patch.area, 1),
                                                     "SF_on_shear_yield_0.58Sy": round(0.58 * SY / (2 * v["Fx_per_side_N"] / patch.area), 2)}
                                                 for k, v in cases.items()},
                                       "note": "peak taken as 2 x mean (assumed); the first pass spread the same force over x -4.2..9.45"}
    res["section_through_counterbore"] = sec
    res["chosen"] = CHOSEN
    OUT.write_text(json.dumps(res, indent=1, default=S._np), encoding="utf-8", newline="\n")
    print(json.dumps({k: res[k] for k in ("band_at_CAD_hole_C", "spacer_C", "x_scan_z24.045", "joint",
                                          "section_through_counterbore")}, indent=1, default=S._np))
    print(json.dumps(res["options_fit"], indent=1, default=S._np)[:4000])


if __name__ == "__main__":
    main()
