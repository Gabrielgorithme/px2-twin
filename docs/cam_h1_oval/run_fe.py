"""CAM-H1-OVAL: the H1 cable-hook boss, round (Gabriel's LeftCam = FE-1212 trial 18) against the cable-layer oval
(CAD trial on a scratch copy, stadium stretched L = 4.0 mm toward part 82 deg), same model and same mesh recipe.

Model: FE-1212's cam model (docs/fe/fe1212/run_cam1212.py, FE-CAM's full wrapped string + cable loads, frictionless pin,
7075-T6, linear). Loads (simulated):
  shot: FE-1212's 154 gr basis, p2_sized E35 old tip, Tp 652.0 / Ts 1404.0 / axle 1798.5 N (the F1 basis of E37-SWITCH),
        cord directions of FE-CAM's shot_154gr_E35_p2_sized;
  dry:  DRY-LOADS b E35 EA 222.5 true peak, Tp 1389.96 / Ts 2749.17 / axle 3588.54 N, cord directions of
        dry_fire_EA300_b (as DRY-FIX).
Mesh, identical for both shapes: h 0.12 skins on the H1 root R0.5 (near side, toward the hub), on the far-side top
corner (where the oval's new R0.5 sits), on the R11 hub step R0.5, h 0.2 box on the H1 cable seat, coarse elsewhere.
Two densities: pass 0 (skins) and pass 1 (+ balls r 0.18 h 0.06 at each pass-0 spot); tools/fe check_convergence.

  python docs/cam_h1_oval/run_fe.py [shot|dry|all] [round,oval]    (Winder; results in docs/cam_h1_oval/fe_results.json)
"""
from __future__ import annotations

import copy
import gc
import json
import math
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402
from docs.fe.cam import run_fe_cam as C  # noqa: E402
from docs.fe.cam.cam_geom import B_to_part, H1_C_PART, part_to_B  # noqa: E402
from docs.fe.cam.cam_loads import AXLE_B, H1_C_B, POST_C_B, Z_B0  # noqa: E402
from docs.fe.fe1212.run_cam1212 import _sector  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / (os.environ.get("PX2_OUT") or "fe_results.json")
CKPT = HERE / (os.environ.get("PX2_CKPT") or "fe_ckpt.json")
WHERE = os.environ.get("PX2_FE_WHERE", "winder")
GEOM = "docs.fe.fe1212.cam1212_geom:build_leftcam1212_B"
L_OVAL = 4.0
U82 = np.array([math.cos(math.radians(82.0)), math.sin(math.radians(82.0))])
SHAPES = {
    "round": dict(step="docs/fe/inputs/LeftCam_2026-12-12_trial18.step", L=0.0),
    "oval": dict(step="docs/fe/inputs/LeftCam_H1oval_L4.step", L=L_OVAL),
}
LOADS = {
    "shot": ("shot_154gr_E35_p2_sized", dict(Tp_N=652.0011340348245, Ts_N=1403.9984819227923, axle_sim_N=1798.4764849188084)),
    "dry": ("dry_fire_EA300_b", dict(Tp_N=1389.96, Ts_N=2749.17, axle_sim_N=3588.54)),
}
H_IN = 0.12
R_BALL, H_BALL = 0.18, 0.06
SY = 503.0
# the oval STEP's string groove at part (-31.05, 0.11, 2.47) (R33 side, 30 mm from H1) gave 2 flat tets at h 2.5 on the
# first try; a local h 0.25 ball there, in both shapes' meshes so the recipe stays identical
SLIVER_BALL = {"at": part_to_B([-31.054, 0.106, 2.473]).tolist(), "r": 1.0, "h": 0.25}


def load_case(tag: str) -> dict:
    base, vals = LOADS[tag]
    lc = copy.deepcopy(cam_loads.get_load_cases()[base])
    lc.update(vals)
    lc["label"] = f"simulated ({tag}: {base} cord directions, loads {vals})"
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    return lc


def seg_dist(x, y, L):
    """Distance in the part plane to the stadium axis segment H1 -> H1 + L u82 (L 0: to the H1 axis)."""
    p = np.c_[x - H1_C_PART[0], y - H1_C_PART[1]]
    t = np.clip(p @ U82, 0.0, L) if L > 0 else np.zeros(len(p))
    return np.hypot(p[:, 0] - t * U82[0], p[:, 1] - t * U82[1])


def masks(Xp: np.ndarray, L: float) -> dict[str, np.ndarray]:
    x, y, z = Xp[:, 0], Xp[:, 1], Xp[:, 2]
    d_h1 = np.hypot(x - H1_C_PART[0], y - H1_C_PART[1])
    a_h1 = np.degrees(np.arctan2(y - H1_C_PART[1], x - H1_C_PART[0]))
    d_ax = np.hypot(x, y)
    ds = seg_dist(x, y, L)
    far = (a_h1 > -15.0) & (a_h1 < 140.0)
    return {
        # FE-1212's h1_root_R05 mask (the R0.5 at the boss foot; the plate covers only the near side)
        "h1_root": (d_h1 > 7.95) & (d_h1 < 8.56) & (z > -0.56) & (z < 0.02) & ~far,
        # far side, z -0.6..0.6 at d 7.9..8.6: round = the plain R8 flange; oval = the new R0.5 corner on top of the
        # extension where the plate's R8 outline rises (tension side of the boss's bend)
        "h1_far_top": (d_h1 > 7.9) & (d_h1 < 8.6) & (z > -0.62) & (z < 0.62) & far,
        # the cable loop seat (groove floor rounds R1.49), whole loop
        "h1_seat": (ds > 6.3) & (ds < 8.05) & (z > -3.65) & (z < -0.55),
        # anything in the boss and the plate within 1 mm round it, below the string groove floor (hole wall included)
        "h1_boss_any": (ds < 9.0) & (z < 0.62),
        "hub_step_R05": (d_ax > 10.95) & (d_ax < 11.56) & (z > -0.56) & (z < 0.02),
        "part_max": np.ones(len(x), bool),
    }


def mesh_fields(L: float, slope: float = 1.30) -> list[str]:
    xp, yp = C._part_xy_exprs()
    c2 = part_to_B([H1_C_PART[0] + L_OVAL * U82[0], H1_C_PART[1] + L_OVAL * U82[1], 0.0])

    def skin(c_B, R_c, z_c_part, rho, h, pad, sec):
        dr = f"(Sqrt((x-({c_B[0]:.6f}))^2+(y-({c_B[1]:.6f}))^2)-{R_c:.4f})"
        dz = f"(z-({Z_B0 + z_c_part:.6f}))"
        d = f"Sqrt((Sqrt({dr}^2+{dz}^2)-{rho:.4f})^2+{sec})"
        return f"{h:.4f}+{slope:.3f}*Max(0,{d}-{pad:.4f})"

    def ring_box(c_B, d0, d1, z0, z1, h, sec):
        dd = f"Sqrt((x-({c_B[0]:.6f}))^2+(y-({c_B[1]:.6f}))^2)"
        d = (f"Sqrt(Max(0,({d0})-{dd})^2+Max(0,{dd}-({d1}))^2+Max(0,({Z_B0 + z0:.6f})-z)^2"
             f"+Max(0,z-({Z_B0 + z1:.6f}))^2+{sec})")
        return f"{h:.4f}+{slope:.3f}*Max(0,{d})"

    # the same field list for both shapes (the oval's second end is refined in the round model too, where it is air)
    return [
        f"1.10+0.5*Max(0,Sqrt((x-({H1_C_B[0]:.6f}))^2+(y-({H1_C_B[1]:.6f}))^2+(z-({Z_B0 - 1.5:.6f}))^2)-8.20)",
        f"1.10+0.5*Max(0,Sqrt((x-({c2[0]:.6f}))^2+(y-({c2[1]:.6f}))^2+(z-({Z_B0 - 1.5:.6f}))^2)-8.20)",
        f"1.05+0.5*Max(0,Sqrt((x-({POST_C_B[0]:.6f}))^2+(y-({POST_C_B[1]:.6f}))^2+(z-({Z_B0 + 1.5:.6f}))^2)-4.20)",
        # H1 root R0.5, near side (FE-1212's skin)
        skin(H1_C_B, 8.5, -0.5, 0.5, H_IN, 0.08, _sector(xp, yp, -13.0, -2.0, None, 17.5)),
        # far-side top corner: torus centre circle d 8.5, z +0.5 (the oval's Fillet_H1OvalTop_R05)
        skin(H1_C_B, 8.5, 0.5, 0.5, H_IN, 0.08, _sector(xp, yp, -16.5, 1.5, 19.0, 30.0)),
        # R11 hub step R0.5 (FE-1212's skin)
        skin(AXLE_B, 11.5, -0.5, 0.5, H_IN, 0.08, _sector(xp, yp, -12.0, 1.0, -6.0, None)),
        # the cable seat round H1 and round the oval's second end
        ring_box(H1_C_B, 6.2, 8.1, -3.7, -0.5, 0.20, _sector(xp, yp, -17.0, 1.0, 12.5, 34.0)),
        ring_box(c2, 6.2, 8.1, -3.7, -0.5, 0.20, _sector(xp, yp, -17.0, 1.0, 12.5, 34.0)),
    ]


def loop_selector_oval() -> dict:
    """The cable loop's bearing face on the oval: the seat floor round the stadium's far centre C2 (same radii and z band
    as FE-CAM's h1_groove_selector round H1), kept to the far side by a ball (centre C2 + 2 mm along 82 deg, r 8.5) so
    the near arc's seat stays out. The straights take no pressure (their normal is square to the pull, the bearing
    weight is the cosine), so the whole loop force Ts lands on the far arc, as a cord round a stadium does (no friction)."""
    c2 = part_to_B([H1_C_PART[0] + L_OVAL * U82[0], H1_C_PART[1] + L_OVAL * U82[1], 0.0])
    cb = part_to_B([H1_C_PART[0] + (L_OVAL + 2.0) * U82[0], H1_C_PART[1] + (L_OVAL + 2.0) * U82[1], -2.1])
    return fe.cyl(c2.tolist(), cam_loads.Z_AXIS_B.tolist(), 8.0 - 0.78, tol=0.76, ball=[float(cb[0]), float(cb[1]), float(cb[2]), 8.5],
                  box=[[-200.0, -200.0, Z_B0 - 3.58], [200.0, 200.0, Z_B0 - 0.62]])


def make(name: str, shape: str, lc: dict, balls: list[dict]) -> tuple[dict, np.ndarray]:
    loads, tf = cam_loads.build_loads_list(lc, mode="full_wrapped")
    if SHAPES[shape]["L"] > 0:
        sel_round = cam_loads.h1_groove_selector()
        n = 0
        for ld in loads:
            if ld.get("on") == sel_round and "bearing" in ld:
                ld["on"] = loop_selector_oval()
                n += 1
        assert n == 1, f"expected one H1 loop bearing load, found {n}"
    p_anchor = part_to_B([H1_C_PART[0], H1_C_PART[1] - 8.15, -0.15]).tolist()
    big = 200.0
    zax = [0.0, 0.0, 1.0]
    case = dict(name=name, geometry={"py": GEOM, "args": {"step": SHAPES[shape]["step"]}}, material="7075-T6", h=2.5,
                h_peak=None, curvature=0, second_order_linear=1, high_order_optimize=0,
                refine=[{"at": p_anchor, "r": 0.08, "h": 0.08}, SLIVER_BALL] + balls, fields=mesh_fields(SHAPES[shape]["L"]),
                fix=cam_loads.build_fix_list(mode="frictionless_pin"), loads=loads,
                peak_in=[fe.cyl(H1_C_B.tolist(), zax, 8.25, tol=0.4,
                                box=[[-big, -big, Z_B0 - 0.6], [big, big, Z_B0 + 0.6]])],
                converge=False, tol_pct=5.0, first_inc=0.25, mesh_threads=1)
    return case, tf


def spots(r, L: float) -> dict:
    f = r.fields()
    Xp = B_to_part(f["nodes"])
    out = {}
    for k, m in masks(Xp, L).items():
        idx = np.nonzero(m)[0]
        if len(idx) == 0:
            continue
        j = int(idx[np.argmax(f["vm"][idx])])
        out[k] = dict(vm_MPa=round(float(f["vm"][j]), 2), at_B=[round(float(v), 4) for v in f["nodes"][j]],
                      at_part=[round(float(v), 3) for v in Xp[j]], n_nodes=int(len(idx)))
        sx = f["stress"][j]
        sig = np.array([[sx[0], sx[3], sx[5]], [sx[3], sx[1], sx[4]], [sx[5], sx[4], sx[2]]])
        ev = np.linalg.eigvalsh(sig)
        out[k]["s1_MPa"], out[k]["s3_MPa"] = round(float(ev[-1]), 2), round(float(ev[0]), 2)
    del f
    gc.collect()
    return out


def run(shape: str, tag: str) -> dict:
    lc = load_case(tag)
    L = SHAPES[shape]["L"]
    base = f"camh1oval_{shape}_{tag}"
    c0, tf = make(base + "_p0", shape, lc, [])
    r0 = fe.checkpoint_solve(CKPT, base + "_p0", c0, where=WHERE, timeout_s=7200, quiet=True)
    s0 = spots(r0, L)
    print(time.strftime("%H:%M:%S"), f"[{shape} {tag}] p0 {r0['key']} n {r0['n_nodes']} "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s0.items()), flush=True)
    names = ["h1_root", "h1_far_top", "h1_seat", "hub_step_R05"]
    balls = [dict(at=s0[k]["at_B"], r=R_BALL, h=H_BALL) for k in names if k in s0]
    if s0["h1_boss_any"]["vm_MPa"] > max(s0[k]["vm_MPa"] for k in names if k in s0) + 1.0:
        balls.append(dict(at=s0["h1_boss_any"]["at_B"], r=R_BALL, h=H_BALL))
    c1, _ = make(base + "_p1", shape, lc, balls)
    r1 = fe.checkpoint_solve(CKPT, base + "_p1", c1, where=WHERE, timeout_s=7200, quiet=True)
    s1 = spots(r1, L)
    print(time.strftime("%H:%M:%S"), f"[{shape} {tag}] p1 {r1['key']} n {r1['n_nodes']} "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s1.items()), flush=True)
    conv = {}
    for k in names + ["h1_boss_any"]:
        if k not in s1:
            continue
        try:
            cc = fe.check_convergence(r0, r1, at=s1[k]["at_B"], radius_mm=0.5, spot_radius_mm=0.15)
            conv[k] = dict(converged=bool(cc["converged"]), change_pct=round(cc["change_pct"], 3),
                           vm_coarse_MPa=round(cc["vm_coarse_MPa"], 2), vm_fine_MPa=round(cc["vm_fine_MPa"], 2),
                           h_local_mm=[round(cc["coarse_local"]["edge_at_peak_mm"], 4),
                                       round(cc["fine_local"]["edge_at_peak_mm"], 4)])
        except fe.FEError as e:
            conv[k] = dict(converged=False, error=str(e))
    eq = C.check_equilibrium(r1, tf, lc, c1["loads"], fix_mode="frictionless_pin")
    return dict(shape=shape, tag=tag, loads=LOADS[tag][1], keys=[r0["key"], r1["key"]], where=[r0.get("where"), r1.get("where")],
                n_nodes=[r0["n_nodes"], r1["n_nodes"]], mem_GB=[r0.get("mem_GB"), r1.get("mem_GB")],
                spots_p0=s0, spots_p1=s1, convergence=conv, equilibrium=eq, label="simulated")


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    tags = ["shot", "dry"] if which == "all" else [which]
    shapes = sys.argv[2].split(",") if len(sys.argv) > 2 else ["round", "oval"]
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res.update(task="CAM-H1-OVAL", label="simulated", sy_MPa=SY, shapes=SHAPES, L_oval_mm=L_OVAL)
    for tag in tags:
        for shape in shapes:
            res[f"{shape}_{tag}"] = run(shape, tag)
            OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(time.strftime("%H:%M:%S"), "done", flush=True)


if __name__ == "__main__":
    main()
