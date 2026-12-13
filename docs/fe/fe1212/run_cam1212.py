"""FE-1212 (coordinator 12-12 16:05/16:06): the cam's 154 gr shot peak on Gabriel's saved LeftCam of 12-12 16:06.

Geometry: docs/fe/inputs/LeftCam_2026-12-12_b.step (H1 post root R0.5, R11 hub step R0.5 all round, main post
root R0.5, cable groove extended to polar 81.7 deg), frame B by FE-CAM's transform (cam1212_geom.py).
Model: FE-CAM's (docs/fe/cam/run_fe_cam.py): full wrapped string loads, frictionless pin, 7075-T6 Sy 503 MPa,
linear. Loads: today's p2_sized 154 gr shot row (E35: Tp 652.0 / Ts 1404.0 / axle 1798.5 N); E40 row from the same
build with limbs_strings.E_GPa = 40 (Tp 728.1 / Ts 1570.3 / axle 2011.5 N), both run_build shot_dynamics, simulated.

Mesh: four torus tubes (h 0.08 mm) on the four spots, sized from the new faces (not FE-CAM's old arc limits):
  H1 post root R0.5 (d_H1 8.0-8.5, z -0.5..0), R11 hub step R0.5 (d_ax 11.0-11.5, z -0.5..0),
  main post root R0.5 (d_post 4.0-4.46, z 0.3..0.6), hub/groove wall under the step (d_ax 9.5-11, z -2.1..-0.5).
Two densities at every spot: pass 0 locates each spot's peak; pass 1 puts a ball r 0.18 h 0.06 at each, pass 2 the
same balls at h 0.03 (tools/fe's own rule: R = 6 h_peak, 2 h_peak then h_peak), plus a ball at a pass-1 peak that
moved more than R/2. Each spot is then checked by tools/fe check_convergence (refinement verified, 5 % rule).

  python docs/fe/fe1212/run_cam1212.py [E35|E40|both]
  skin fixes: PX2_CAM_VARIANT=open PX2_CAM_OUT=cam1212_open.json python docs/fe/fe1212/run_cam1212.py E35 (and =web)
  new STEP: PX2_CAM_STEP=docs/fe/inputs/<new>.step PX2_CAM_OUT=cam1212_<tag>.json python docs/fe/fe1212/run_cam1212.py E35
"""

from __future__ import annotations

import copy
import gc
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402
from docs.fe.cam import run_fe_cam as C  # noqa: E402
from docs.fe.cam.cam_geom import B_to_part, H1_C_PART, POST_C_PART, part_to_B  # noqa: E402
from docs.fe.cam.cam_loads import AXLE_B, H1_C_B, POST_C_B, Z_B0  # noqa: E402

OUT = Path(__file__).resolve().parent / (os.environ.get("PX2_CAM_OUT") or "cam1212.json")
GEOM = "docs.fe.fe1212.cam1212_geom:build_leftcam1212_B"
# another LeftCam STEP (same part frame): PX2_CAM_STEP=docs/fe/inputs/<new>.step; it enters the case, so the cache key
CAM_STEP = os.environ.get("PX2_CAM_STEP") or None
# FE-only skin fixes on the b STEP (coordinator 17:08): PX2_CAM_VARIANT=open | web (cam1212_skin_geom.py)
CAM_VARIANT = os.environ.get("PX2_CAM_VARIANT") or None
R22_C1, R22_C2 = (-0.361, 13.251), (7.960, -10.530)  # Fillet10's two vertical R2.2 corner rounds (part frame)
# session 6: PX2_CAM_TRIAL="cx,cy,R" (part frame) = the SolidWorks trial's new corner-1 round; adds its masks and mesh tubes
TRIAL = tuple(float(v) for v in os.environ["PX2_CAM_TRIAL"].split(",")) if os.environ.get("PX2_CAM_TRIAL") else None
# session 7: optional 4th value of PX2_CAM_TRIAL = the raised floor's top z (default 0.4, trial 1); the floor/lobe round
# then has R = 0.6 - top (it ends at the groove edge z 0.6), and its mask / tube follow it
TRIAL_TOP = TRIAL[3] if TRIAL and len(TRIAL) > 3 else 0.4
# optional 5th value: that round's radius when it is not 0.6 - top (trial 3: z 0.4 with R0.3, the round's top at z 0.7)
TRIAL_RF = TRIAL[4] if TRIAL and len(TRIAL) > 4 else 0.6 - TRIAL_TOP
TRIAL_N25, TRIAL_P25 = (0.9285235117199617, -0.37127360286348143), (-0.6866853389699643, 18.361781511028245)  # lobe wall plane (CAD)
SY = 503.0
# session 8: PX2_FE_WHERE=winder (Winder back 12-12 22:56, coordinator); the record carries where
WHERE = os.environ.get("PX2_FE_WHERE", "local")
TIMEOUT = 7200 if WHERE == "winder" else 1800
HP = 0.030
R_BALL = 6.0 * HP
LOADS = {  # simulated, run_build('p2_sized') shot_dynamics 154 gr row; E40 with limbs_strings.E_GPa = 40
    "E35": dict(Tp_N=652.0011340348245, Ts_N=1403.9984819227923, axle_sim_N=1798.4764849188084),
    "E40": dict(Tp_N=728.1483865639245, Ts_N=1570.261579398693, axle_sim_N=2011.514462228329),
}


def spot_masks(X_part: np.ndarray) -> dict[str, np.ndarray]:
    """Node masks (part frame) of the spots on the final 12-12 shape (string-side floor at z 0.1, roots R0.5)."""
    x, y, z = X_part[:, 0], X_part[:, 1], X_part[:, 2]
    d_h1 = np.hypot(x - H1_C_PART[0], y - H1_C_PART[1])
    d_po = np.hypot(x - POST_C_PART[0], y - POST_C_PART[1])
    d_ax = np.hypot(x, y)
    ang = np.degrees(np.arctan2(y, x))
    extra = {}
    v = CAM_VARIANT or ""
    if v.startswith("c") and "_" in v and v.split("_", 1)[0][1:].isdigit():
        # session 5: corner 1's real surfaces below the floor-only fill's z 0.5 steps (those are FE artefacts of
        # filling z 0..0.5 only; the CAD edit rounds the whole height): the new round's bottom edge, the blend under it
        extra["r22_corner1_real"] = (np.hypot(x - R22_C1[0], y - R22_C1[1]) < 3.0) & (z > -0.62) & (z < 0.3)
    if TRIAL:
        # session 6: the SolidWorks trial (LeftCam_TRIAL): the new corner round's surface below the raised floor's top,
        # and the R0.2 round where the z 0.4 floor meets the lobe wall (line 25 of Fillet10's old tangent plane)
        (cx, cy), rr = TRIAL[:2], TRIAL[2]
        dc = np.hypot(x - cx, y - cy)
        extra["corner1_new"] = (np.abs(dc - rr) < 0.3) & (z > -0.62) & (z < TRIAL_TOP + 0.02) & (x > -1.5) & (x < 4.0) & (y > 11.0) & (y < 18.0)
        s25 = TRIAL_N25[0] * (x - TRIAL_P25[0]) + TRIAL_N25[1] * (y - TRIAL_P25[1])
        extra["floor_lobe_R02"] = (s25 > -0.05) & (s25 < 0.6) & (z > TRIAL_TOP - 0.05) & (z < TRIAL_TOP + TRIAL_RF + 0.05) & (y > 12.5) & (y < 17.8)
    return extra | {
        "h1_root_R05": (d_h1 > 7.95) & (d_h1 < 8.56) & (z > -0.56) & (z < 0.02),
        "hub_step_R05": (d_ax > 10.95) & (d_ax < 11.56) & (z > -0.56) & (z < 0.02),
        "post_root_R05": (d_po > 3.95) & (d_po < 4.56) & (z > 0.08) & (z < 0.63),
        # FE-CAM's cam_post_lug row with its floor moved from z 0.3 to 0.1 (below the floor, x > 4, y > -2)
        "post_lug": (z < 0.08) & (d_ax > 5.3) & (x > 4.0) & (y > -2.0) & ~((d_ax > 10.95) & (z > -0.56)),
        # the 0.7 mm lip over the hub's cable groove (z -0.6..0.1, over the groove r 9.5..11), step fillet excluded
        "groove_lip_07": (d_ax > 9.3) & (d_ax < 10.95) & (z > -0.62) & (z < 0.12),
        # the hub wall under the step where Cut-Revolve3 extended the groove (polar 81.7..~172 deg, off the cable wrap)
        "groove_wall_ext": (d_ax > 9.4) & (d_ax < 11.05) & (z > -2.2) & (z < -0.6) & (ang > 75.0) & (ang < 172.0),
        # the skin region / Fillet10's R2.2 corner rounds, all material within 3 mm of each corner axis (z -0.6..0.7)
        "r22_corner1": (np.hypot(x - R22_C1[0], y - R22_C1[1]) < 3.0) & (z > -0.62) & (z < 0.72),
        "r22_corner2": (np.hypot(x - R22_C2[0], y - R22_C2[1]) < 3.0) & (z > -0.62) & (z < 0.72),
    }


def _sector(xp: str, yp: str, x0: float, x1: float, y0: float | None, y1: float | None) -> str:
    t = [f"Max(0,({x0})-{xp})^2", f"Max(0,{xp}-({x1}))^2"]
    if y0 is not None:
        t.append(f"Max(0,({y0})-{yp})^2")
    if y1 is not None:
        t.append(f"Max(0,{yp}-({y1}))^2")
    return "+".join(t)


def mesh_fields(h_in: float = 0.12, slope: float = 1.30) -> list[str]:
    """Skins of h_in on each R0.5 fillet (distance to the fillet's torus surface), a h 0.12 box on the 0.7 mm lip and
    the groove wall under the step, FE-CAM's coarse post bands. Sizes grow by `slope` away from each skin."""
    xp, yp = C._part_xy_exprs()

    def skin(c_B, R_c, z_c_part, rho, h, pad, sec):
        dr = f"(Sqrt((x-({c_B[0]:.6f}))^2+(y-({c_B[1]:.6f}))^2)-{R_c:.4f})"
        dz = f"(z-({Z_B0 + z_c_part:.6f}))"
        d = f"Sqrt((Sqrt({dr}^2+{dz}^2)-{rho:.4f})^2+{sec})"
        return f"{h:.4f}+{slope:.3f}*Max(0,{d}-{pad:.4f})"

    def ring_box(c_B, d0, d1, z0, z1, h, sec):
        dd = f"Sqrt((x-({c_B[0]:.6f}))^2+(y-({c_B[1]:.6f}))^2)"
        zz = "z"
        d = (f"Sqrt(Max(0,({d0})-{dd})^2+Max(0,{dd}-({d1}))^2+Max(0,({Z_B0 + z0:.6f})-{zz})^2"
             f"+Max(0,{zz}-({Z_B0 + z1:.6f}))^2+{sec})")
        return f"{h:.4f}+{slope:.3f}*Max(0,{d})"

    return [
        # FE-CAM's coarse bands around the two posts (unchanged)
        f"1.10+0.5*Max(0,Sqrt((x-({H1_C_B[0]:.6f}))^2+(y-({H1_C_B[1]:.6f}))^2+(z-({Z_B0 - 1.5:.6f}))^2)-8.20)",
        f"1.05+0.5*Max(0,Sqrt((x-({POST_C_B[0]:.6f}))^2+(y-({POST_C_B[1]:.6f}))^2+(z-({Z_B0 + 1.5:.6f}))^2)-4.20)",
        # H1 post root R0.5: torus centre circle d_H1 8.5, z -0.5 (loaded side, toward the hub)
        skin(H1_C_B, 8.5, -0.5, 0.5, h_in, 0.08, _sector(xp, yp, -13.0, -2.0, None, 17.5)),
        # R11 hub step R0.5: d_ax 11.5, z -0.5 (the side under the H1 post and the cable wrap)
        skin(AXLE_B, 11.5, -0.5, 0.5, h_in, 0.08, _sector(xp, yp, -12.0, 1.0, -6.0, None)),
        # main post root R0.5: d_post 4.5, z 0.6 (string side floor z 0.1)
        skin(POST_C_B, 4.5, 0.6, 0.5, h_in, 0.08, _sector(xp, yp, 7.0, 16.5, None, 8.0)),
        # R0.5 roots round the R7.5 hub on the string side (d_ax 8.0, z 0.6), on the post/lug side, coarser
        skin(AXLE_B, 8.0, 0.6, 0.5, 0.15, 0.06, _sector(xp, yp, 1.0, 13.0, -7.0, 9.0)),
        # the 0.7 mm lip over the cable groove (r 9.5..11, z -0.6..0.1), h 0.2 (the groove wall below grows from it)
        ring_box(AXLE_B, 9.5, 11.0, -0.6, 0.1, 0.25, _sector(xp, yp, -12.0, 3.0, -6.0, None)),
    ] + _trial_tubes(xp, yp, slope) + ([] if not (CAM_VARIANT or os.environ.get("PX2_CAM_R22")) else [
        # h 0.12 balls r 0.8 at the two R2.2 hot spots read on b pass 2: corner 1's round at the skin top edge
        # (-2.32, 12.24, 0.1), 791 MPa; corner 2 (5.81, -10.08, 0.1), 263 MPa on a 0.54 mm mesh
        f"{hb:.2f}+{slope:.3f}*Max(0,Sqrt((x-({part_to_B(p)[0]:.6f}))^2+(y-({part_to_B(p)[1]:.6f}))^2"
        f"+(z-({part_to_B(p)[2]:.6f}))^2)-0.80)" for p, hb in (([-2.32, 12.24, 0.1], 0.12), ([5.81, -10.08, 0.1], C2_H))]
    ) + _corner1_tube(xp, yp, slope)
    # (corner 2 at h 0.08: at 0.12 gmsh left flat tets on the 0.006 mm window ledge at part (5.0, -9.56, 0.55))


def _trial_tubes(xp: str, yp: str, slope: float) -> list[str]:
    """Session 6, PX2_CAM_TRIAL only: h 2*HP within R_BALL of the new corner round's cable-side bottom edge (z 0) over the
    arc, and h 2*HP within R_BALL of the z 0.4 floor's R0.2 round at the lobe wall (offset 0.2 from the wall, z 0.6)."""
    if not TRIAL:
        return []
    (cx, cy), rr = TRIAL[:2], TRIAL[2]
    cb = part_to_B([cx, cy, 0.0])
    d1 = (f"Sqrt((Sqrt((x-({cb[0]:.6f}))^2+(y-({cb[1]:.6f}))^2)-{rr:.4f})^2+(z-({Z_B0:.6f}))^2"
          f"+{_sector(xp, yp, -1.5, 4.0, 11.0, 18.0)})")
    n, p = TRIAL_N25, TRIAL_P25
    s25 = f"({n[0]:.8f}*({xp}-({p[0]:.6f}))+({n[1]:.8f})*({yp}-({p[1]:.6f})))"
    d2 = f"Sqrt(({s25}-{TRIAL_RF:g})^2+(z-({Z_B0 + TRIAL_TOP + TRIAL_RF:.6f}))^2+{_sector(xp, yp, -3.2, -0.6, 12.5, 17.8)})"
    return [f"{2 * HP:.4f}+{slope:.3f}*Max(0,{d}-{R_BALL:.4f})" for d in (d1, d2)]


def _corner1_tube(xp: str, yp: str, slope: float) -> list[str]:
    """Session 5, "c<RR>_..." variants only: h 2*HP (as the screen's balls at b's spots) within R_BALL of the new
    corner-1 round's cable-side bottom edge (circle C', R', z 0), over part x -2.6..0.2, y 11.0..15.0 (the arc's
    middle, where b's and blend2_web2's maxima sat)."""
    v = CAM_VARIANT or ""
    head = v.split("_", 1)[0]
    if not (v.startswith("c") and "_" in v and head[1:].isdigit()):
        return []
    from docs.fe.fe1212.cam1212_skin_geom import corner1_circle
    rp = int(head[1:]) / 10.0
    cp, _ = corner1_circle(rp)
    cb = part_to_B([cp[0], cp[1], 0.0])
    d = (f"Sqrt((Sqrt((x-({cb[0]:.6f}))^2+(y-({cb[1]:.6f}))^2)-{rp:.4f})^2+(z-({Z_B0:.6f}))^2"
         f"+{_sector(xp, yp, -2.6, 0.2, 11.0, 15.0)})")
    return [f"{2 * HP:.4f}+{slope:.3f}*Max(0,{d}-{R_BALL:.4f})"]


def peak_in_sel() -> list[dict]:
    zax = [0.0, 0.0, 1.0]
    big = 200.0
    return [
        fe.cyl(H1_C_B.tolist(), zax, 8.25, tol=0.32, box=[[-big, -big, Z_B0 - 0.56], [big, big, Z_B0 + 0.02]]),
        fe.cyl(AXLE_B.tolist(), zax, 11.25, tol=0.32, box=[[-big, -big, Z_B0 - 0.56], [big, big, Z_B0 + 0.02]]),
        fe.cyl(POST_C_B.tolist(), zax, 4.25, tol=0.32, box=[[-big, -big, Z_B0 + 0.08], [big, big, Z_B0 + 0.63]]),
        fe.cyl(AXLE_B.tolist(), zax, 10.2, tol=0.85, box=[[-big, -big, Z_B0 - 2.2], [big, big, Z_B0 + 0.12]]),
    ]


def load_case(tag: str) -> dict:
    lcs = cam_loads.get_load_cases()
    lc = copy.deepcopy(lcs["shot_154gr_E35_p2_sized"])  # FE-CAM's brace-pose cord directions
    lc.update(LOADS[tag])
    lc["label"] = f"simulated (p2_sized 154 gr shot peak, limb {tag}, run_build shot_dynamics on main after TWIN-FIX4)"
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    return lc


# Gabriel's R0.2 window-corner faces next to the 0.1 mm z 0.5..0.6 band (0.07 / 0.22 mm2 faces): flat tets at default size
# mesh tuning for "open" (session 4): PX2_CAM_C2H = corner-2 ball h (default 0.08); the ledge ball only with PX2_CAM_SLIVER=1
C2_H = float(os.environ.get("PX2_CAM_C2H") or 0.08)
SLIVER_BALLS: list[dict] = ([{"at": part_to_B([4.99, -9.56, 0.55]).tolist(), "r": 0.4, "h": 0.04}]
                             if CAM_VARIANT == "open" and os.environ.get("PX2_CAM_SLIVER", "0") != "0" else [])  # the 0.006 mm window ledge: flat tets in "open" only


def make(name: str, lc: dict, balls: list[dict]) -> tuple[dict, np.ndarray]:
    loads, tf = cam_loads.build_loads_list(lc, mode="full_wrapped")
    p_anchor = part_to_B([H1_C_PART[0], H1_C_PART[1] - 8.15, -0.15]).tolist()
    if CAM_VARIANT:
        args = {"variant": CAM_VARIANT}
        if CAM_VARIANT == "open":  # session 4: the ledge filled in the FE geometry (+0.013 mm3) instead of refined
            args["ledge_pad"] = True
        geometry = {"py": "docs.fe.fe1212.cam1212_skin_geom:build_leftcam1212_skinfix_B", "args": args}
    else:
        geometry = {"py": GEOM, "args": {"step": CAM_STEP}} if CAM_STEP else {"py": GEOM}
    case = dict(name=name, geometry=geometry, material="7075-T6", h=2.5, h_peak=None, curvature=int(os.environ.get("PX2_CAM_CURV") or 0),
                second_order_linear=1, high_order_optimize=0,
                refine=[{"at": p_anchor, "r": 0.08, "h": 0.08}] + SLIVER_BALLS + balls, fields=mesh_fields(),
                fix=cam_loads.build_fix_list(mode="frictionless_pin"), loads=loads, peak_in=peak_in_sel(),
                converge=False, tol_pct=5.0, first_inc=0.25, mesh_threads=1)
    return case, tf


def spots(r) -> dict:
    f = r.fields()
    Xp = B_to_part(f["nodes"])
    out = {}
    for k, m in spot_masks(Xp).items():
        idx = np.nonzero(m)[0]
        j = int(idx[np.argmax(f["vm"][idx])])
        out[k] = dict(vm_MPa=round(float(f["vm"][j]), 2), at_B=[round(float(v), 4) for v in f["nodes"][j]],
                      at_part=[round(float(v), 3) for v in Xp[j]], n_nodes=int(len(idx)))
    del f
    gc.collect()
    return out


def run(tag: str) -> dict:
    lc = load_case(tag)
    base = f"fe1212_cam1212_154gr_{tag}" + (f"_{CAM_VARIANT}" if CAM_VARIANT else "")
    c0, tf = make(base + "_p0", lc, [])
    r0 = fe.solve(c0, where=WHERE, timeout_s=TIMEOUT)
    s0 = spots(r0)
    print(f"[{tag}] pass 0 {r0['key']} nodes {r0['n_nodes']} mem {r0['mem_GB']} GB: "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s0.items()), flush=True)
    if os.environ.get("PX2_CAM_PASSES") == "0":  # session 12: pass 0 only, a like-for-like screen against trial 7's pass 0
        res = dict(tag=tag, loads=LOADS[tag], keys=[r0["key"]], n_nodes=[r0["n_nodes"]], mem_GB=[r0["mem_GB"]],
                   spots_pass0=s0, label="simulated, pass 0 only (coarse screen)")
        print(json.dumps(res, default=float), flush=True)
        return res
    b1 = [dict(at=v["at_B"], r=R_BALL, h=2 * HP) for v in s0.values()]
    c1, _ = make(base + "_p1", lc, b1)
    r1 = fe.solve(c1, where=WHERE, timeout_s=TIMEOUT)
    s1 = spots(r1)
    print(f"[{tag}] pass 1 {r1['key']} nodes {r1['n_nodes']} mem {r1['mem_GB']} GB: "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s1.items()), flush=True)
    if os.environ.get("PX2_CAM_PASSES") == "1":  # session 8: pass 2 of the full model is not run (coordinator 22:30)
        res = dict(tag=tag, loads=LOADS[tag], keys=[r0["key"], r1["key"]], n_nodes=[r0["n_nodes"], r1["n_nodes"]],
                   mem_GB=[r0["mem_GB"], r1["mem_GB"]], spots_pass0=s0, spots_pass1=s1,
                   label="simulated, passes 0-1 only (pass 1 = h 0.06 balls at the pass-0 spots; not converged)")
        return res
    b2 = [dict(at=v["at_B"], r=R_BALL, h=HP) for v in s0.values()]
    for k in s0:
        if np.linalg.norm(np.array(s1[k]["at_B"]) - np.array(s0[k]["at_B"])) > R_BALL / 2:
            b2.append(dict(at=s1[k]["at_B"], r=R_BALL, h=HP))
    c2, _ = make(base + "_p2", lc, b2)
    r2 = fe.solve(c2, where=WHERE, timeout_s=TIMEOUT)
    s2 = spots(r2)
    print(f"[{tag}] pass 2 {r2['key']} nodes {r2['n_nodes']} mem {r2['mem_GB']} GB: "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s2.items()), flush=True)
    conv = {}
    for k in s2:
        try:
            cc = fe.check_convergence(r1, r2, at=s2[k]["at_B"], radius_mm=max(R_BALL, 0.5), spot_radius_mm=0.15)
            conv[k] = dict(converged=cc["converged"], change_pct=round(cc["change_pct"], 3),
                           vm_coarse_MPa=round(cc["vm_coarse_MPa"], 2), vm_fine_MPa=round(cc["vm_fine_MPa"], 2),
                           h_local_mm=[round(cc["coarse_local"]["edge_at_peak_mm"], 4),
                                       round(cc["fine_local"]["edge_at_peak_mm"], 4)])
        except fe.FEError as e:
            conv[k] = dict(converged=False, error=str(e))
        conv[k]["margin_on_503"] = round(SY / s2[k]["vm_MPa"], 4)
    eq = C.check_equilibrium(r2, tf, lc, c2["loads"], fix_mode="frictionless_pin")
    res = dict(tag=tag, loads=LOADS[tag], keys=[r0["key"], r1["key"], r2["key"]],
               where=[r0.get("where"), r1.get("where"), r2.get("where")],
               n_nodes=[r0["n_nodes"], r1["n_nodes"], r2["n_nodes"]], mem_GB=[r0["mem_GB"], r1["mem_GB"], r2["mem_GB"]],
               peak_in_peak_MPa=round(float(r2["peak_vm"]), 2), unmasked_peak=r2.get("unmasked_peak"),
               spots_pass0=s0, spots_pass1=s1, spots_pass2=s2, convergence=conv, equilibrium=eq, label="simulated")
    print(f"[{tag}] " + json.dumps({k: (s2[k]['vm_MPa'], conv[k].get('change_pct'), conv[k]['converged'],
                                        conv[k]['margin_on_503']) for k in s2}), flush=True)
    return res


def mass_props() -> dict:
    import gmsh
    from docs.fe.cam.cam_geom import build_leftcam_B
    from docs.fe.fe1212.cam1212_geom import build_leftcam1212_B
    out = {}
    for tag, b in (("old_LeftCam.step", build_leftcam_B), ("new_" + (Path(CAM_STEP).stem if CAM_STEP else "LeftCam_2026-12-12_b"), build_leftcam1212_B)):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            b(gmsh, step=CAM_STEP) if b is build_leftcam1212_B and CAM_STEP else b(gmsh)
            v = gmsh.model.getEntities(3)[0][1]
            vol = float(gmsh.model.occ.getMass(3, v))
            com = np.array(gmsh.model.occ.getCenterOfMass(3, v), float)
            I = np.array(gmsh.model.occ.getMatrixOfInertia(3, v), float).reshape(3, 3)
        finally:
            gmsh.finalize()
        d = float(np.hypot(com[0] - AXLE_B[0], com[1] - AXLE_B[1]))
        rho = 2.81e-3
        out[tag] = dict(volume_mm3=round(vol, 3), mass_g=round(vol * rho, 4),
                        com_part_mm=[round(float(c), 4) for c in B_to_part(com)],
                        com_from_axle_mm=round(d, 4), Izz_com_g_mm2=round(float(I[2, 2]) * rho, 2),
                        Izz_axle_g_mm2=round((float(I[2, 2]) + vol * d * d) * rho, 2))
    return out


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "E35"
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res.update(task="FE-1212", what=("cam 154 gr shot on Gabriel's saved LeftCam 12-12 16:06 (four R0.5/groove spots)"
                                     if not CAM_STEP else f"cam 154 gr shot on {Path(CAM_STEP).name}"
                                     + (f" (PX2_CAM_TRIAL={os.environ.get('PX2_CAM_TRIAL')})" if TRIAL else "")),
               step=CAM_STEP or "docs/fe/inputs/LeftCam_2026-12-12_b.step", sy_MPa=SY, label="simulated")
    if "mass" not in res:
        res["mass"] = mass_props()
        print(json.dumps(res["mass"]), flush=True)
    for tag in (["E35", "E40"] if which == "both" else [which]):
        res[tag] = run(tag)
        OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
