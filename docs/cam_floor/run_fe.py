"""CAM-FLOOR: the cam's floor end, today's LeftCam (FE-1212 trial 18, Gabriel's file sha d5ce3f0b) against the ramped
floor end (CAD trial on a Winder copy: R0.2 step foot -> 30 deg ramp + R0.5 foot, `Cut_FloorRamp_R05`), same model, same
loads, same mesh recipe.

Model: CAM-H1-OVAL's (FE-1212's cam model, docs/fe/fe1212/run_cam1212.py: FE-CAM's full wrapped string + cable loads,
frictionless pin, 7075-T6, linear, C3D10). Loads (simulated), the same two bases as CAM-H1-OVAL:
  shot: FE-1212's 154 gr basis, Tp 652.0 / Ts 1404.0 / axle 1798.5 N (scaled afterwards to the 190 gr design case);
  dry:  DRY-LOADS b E35 EA 222.5 true peak, Tp 1389.96 / Ts 2749.17 / axle 3588.54 N.
Mesh, identical for both shapes: a graded box of h H_BOX round the floor end, the R4.5 window corner and the floor/lobe
R0.5 (part x -2.6..-0.5, y 14.2..17.2, z -0.7..1.2), coarse elsewhere. Two densities: pass 0 (the box) and pass 1
(+ balls r R_BALL, h H_BALL at each pass-0 spot); with PX2_PASS2=1 a pass 2 (+ balls r 0.1, h 0.0125 at each
pass-1 spot). tools/fe check_convergence at every spot, pass 0 -> 1 and pass 1 -> 2.

  python docs/cam_floor/run_fe.py [shot|dry|all] [today,ramp]     (Winder; results in docs/cam_floor/fe_results.json)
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
from docs.fe.cam.cam_geom import B_to_part, part_to_B  # noqa: E402
from docs.fe.cam.cam_loads import H1_C_B, Z_B0  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / (os.environ.get("PX2_OUT") or "fe_results.json")
CKPT = HERE / (os.environ.get("PX2_CKPT") or "fe_ckpt.json")
WHERE = os.environ.get("PX2_FE_WHERE", "winder")
GEOM = "docs.fe.fe1212.cam1212_geom:build_leftcam1212_B"
SHAPES = {
    "today": dict(step="docs/fe/inputs/LeftCam_2026-12-12_trial18.step"),
    # first trial (rejected on pass 0, see the handoff): ramp cut back into the 0.6 floor, foot at today's step
    "ramp_v1": dict(step="docs/fe/inputs/LeftCam_FLOOR_ramp30.step"),
    # the shape kept: today's 0.6 floor end unchanged, 30 deg ramp down + R0.5 foot, drop pocket 0.480 mm shorter
    "ramp": dict(step="docs/fe/inputs/LeftCam_FLOOR_rampdown.step"),
}
LOADS = {
    "shot": ("shot_154gr_E35_p2_sized", dict(Tp_N=652.0011340348245, Ts_N=1403.9984819227923, axle_sim_N=1798.4764849188084)),
    "dry": ("dry_fire_EA300_b", dict(Tp_N=1389.96, Ts_N=2749.17, axle_sim_N=3588.54)),
}
H_BOX = float(os.environ.get("PX2_HBOX", "0.06"))
R_BALL, H_BALL = 0.2, float(os.environ.get("PX2_HBALL", "0.025"))
R_BALL2, H_BALL2 = float(os.environ.get("PX2_RBALL2", "0.1")), float(os.environ.get("PX2_HBALL2", "0.0125"))
PASS2 = os.environ.get("PX2_PASS2") == "1"
PASS2_TAGS = os.environ.get("PX2_PASS2_TAGS", "shot,dry").split(",")
SY = 503.0
# wall frame of the floor end (part): O = the drop step's foot on the lobe wall (Sketch_FloorDrop corner), T along the
# lobe wall toward the track start P0, S square to it toward the window
O_W = np.array([-1.60292, 16.07035])
T_W = np.array([0.371270, 0.928526])
T_W = T_W / np.linalg.norm(T_W)
S_W = np.array([T_W[1], -T_W[0]])
BOX = dict(x=(-2.6, -0.5), y=(14.2, 17.2), z=(-0.7, 1.2))


def load_case(tag: str) -> dict:
    base, vals = LOADS[tag]
    lc = copy.deepcopy(cam_loads.get_load_cases()[base])
    lc.update(vals)
    lc["label"] = f"simulated ({tag}: {base} cord directions, loads {vals})"
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    return lc


def masks(Xp: np.ndarray) -> dict[str, np.ndarray]:
    x, y, z = Xp[:, 0], Xp[:, 1], Xp[:, 2]
    rel = np.c_[x - O_W[0], y - O_W[1]]
    t, s = rel @ T_W, rel @ S_W
    d45 = np.hypot(x + 1.137, y - 14.850)
    return {
        # the floor end: step (today) or ramp + R0.5 foot (ramp), the drop floor to the tip, the round's end, z >= 0.3
        "floor_end": (t > -0.4) & (t < 1.8) & (s > -0.05) & (s < 0.9) & (z > 0.3) & (z < 1.2),
        # the window outline's top edge between the R4.5 corner and the floor end (unchanged by the edit)
        "window_edge": (t > -0.9) & (t <= -0.4) & (s > 0.3) & (s < 1.0) & (z > 0.3) & (z < 0.65),
        # FE-1212's corner1_new: the R4.5 window corner's top edge, 2 mm from the floor end
        "r45_top_edge": (np.hypot(d45, z - 0.6) < 0.35),
        # the floor/lobe R0.5 round before the floor end (FE-1212's floor_lobe spot at t ~ -1.05)
        "floor_lobe_R05": (t > -2.6) & (t <= -0.75) & (s > -0.05) & (s < 0.6) & (z > 0.55) & (z < 1.15),
        # the ledge fill and its rounds under the window edge (cable side, z < 0.3)
        "under_fill": (t > -1.0) & (t < 1.5) & (s > -1.2) & (s < 0.6) & (z <= 0.3) & (z > -0.7),
        # anything in the box
        "zone_any": (x > BOX["x"][0]) & (x < BOX["x"][1]) & (y > BOX["y"][0]) & (y < BOX["y"][1]) & (z > BOX["z"][0]) & (z < BOX["z"][1]),
        "part_max": np.ones(len(x), bool),
    }


def mesh_fields(slope: float = 1.30) -> list[str]:
    xp, yp = C._part_xy_exprs()
    zp = f"(z-({Z_B0:.6f}))"
    d = (f"Sqrt(Max(0,({BOX['x'][0]})-{xp})^2+Max(0,{xp}-({BOX['x'][1]}))^2+Max(0,({BOX['y'][0]})-{yp})^2"
         f"+Max(0,{yp}-({BOX['y'][1]}))^2+Max(0,({BOX['z'][0]})-{zp})^2+Max(0,{zp}-({BOX['z'][1]}))^2)")
    return [
        f"{H_BOX:.4f}+{slope:.3f}*{d}",
        # H1 boss and the cable layer: as CAM-H1-OVAL's coarse band
        f"1.10+0.5*Max(0,Sqrt((x-({H1_C_B[0]:.6f}))^2+(y-({H1_C_B[1]:.6f}))^2+(z-({Z_B0 - 1.5:.6f}))^2)-8.20)",
    ]


def make(name: str, shape: str, lc: dict, balls: list[dict]) -> tuple[dict, np.ndarray]:
    loads, tf = cam_loads.build_loads_list(lc, mode="full_wrapped")
    case = dict(name=name, geometry={"py": GEOM, "args": {"step": SHAPES[shape]["step"]}}, material="7075-T6", h=2.5,
                h_peak=None, curvature=0, second_order_linear=1, high_order_optimize=0,
                refine=balls, fields=mesh_fields(),
                fix=cam_loads.build_fix_list(mode="frictionless_pin"), loads=loads,
                converge=False, tol_pct=5.0, first_inc=0.25, mesh_threads=1)
    return case, tf


def spots(r) -> dict:
    f = r.fields()
    Xp = B_to_part(f["nodes"])
    out = {}
    for k, m in masks(Xp).items():
        idx = np.nonzero(m)[0]
        if len(idx) == 0:
            continue
        j = int(idx[np.argmax(f["vm"][idx])])
        out[k] = dict(vm_MPa=round(float(f["vm"][j]), 2), at_B=[round(float(v), 4) for v in f["nodes"][j]],
                      at_part=[round(float(v), 3) for v in Xp[j]], n_nodes=int(len(idx)))
        rel = Xp[j, :2] - O_W
        out[k]["t_s_mm"] = [round(float(rel @ T_W), 3), round(float(rel @ S_W), 3)]
        sx = f["stress"][j]
        sig = np.array([[sx[0], sx[3], sx[5]], [sx[3], sx[1], sx[4]], [sx[5], sx[4], sx[2]]])
        ev = np.linalg.eigvalsh(sig)
        out[k]["s1_MPa"], out[k]["s3_MPa"] = round(float(ev[-1]), 2), round(float(ev[0]), 2)
    del f
    gc.collect()
    return out


def solve_retry(slot: str, shape: str, lc: dict, balls: list[dict]) -> tuple:
    """checkpoint_solve; if gmsh leaves flat tets (a mesh sliver, e.g. at the ledge fill's R0.1 corner under the
    floor, which neither edit touches), retry once with every ball radius x 0.9 (recorded in the result)."""
    c, _ = make(slot, shape, lc, balls)
    try:
        return fe.checkpoint_solve(CKPT, slot, c, where=WHERE, timeout_s=7200, quiet=True), c, 1.0
    except fe.FEError as e:
        if "flat element" not in str(e):
            raise
        print(time.strftime("%H:%M:%S"), f"[{slot}] {e}; retry with balls r x 0.9", flush=True)
        b2 = [dict(b, r=round(b["r"] * 0.9, 4)) for b in balls]
        c, _ = make(slot + "_r09", shape, lc, b2)
        return fe.checkpoint_solve(CKPT, slot + "_r09", c, where=WHERE, timeout_s=7200, quiet=True), c, 0.9


NAMES = ["floor_end", "window_edge", "r45_top_edge", "floor_lobe_R05", "under_fill"]


def run(shape: str, tag: str) -> dict:
    lc = load_case(tag)
    base = f"camfloor_{shape}_{tag}"
    c0, tf = make(base + "_p0", shape, lc, [])
    r0 = fe.checkpoint_solve(CKPT, base + "_p0", c0, where=WHERE, timeout_s=7200, quiet=True)
    s0 = spots(r0)
    print(time.strftime("%H:%M:%S"), f"[{shape} {tag}] p0 {r0['key']} n {r0['n_nodes']} "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s0.items()), flush=True)
    keys = [k for k in NAMES if k in s0]
    if s0["zone_any"]["vm_MPa"] > max(s0[k]["vm_MPa"] for k in keys) + 1.0:
        keys.append("zone_any")
    # PX2_NOBALL "shape:spot,...": spots left without a refinement ball (the ramp's ledge-fill ball at the R0.4 end corner
    # A, cable side, made gmsh leave flat tets twice; that corner is not touched by the edit)
    skip = {x.split(":")[1] for x in os.environ.get("PX2_NOBALL", "").split(",") if x.startswith(shape + ":")}
    keys = [k for k in keys if k not in skip]
    balls = [dict(at=s0[k]["at_B"], r=R_BALL, h=H_BALL) for k in keys]
    r1, c1, f1 = solve_retry(base + "_p1", shape, lc, balls)
    s1 = spots(r1)
    print(time.strftime("%H:%M:%S"), f"[{shape} {tag}] p1 {r1['key']} n {r1['n_nodes']} "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s1.items()), flush=True)
    def conv_of(ra, rb, sb):
        conv = {}
        for k in NAMES + ["zone_any", "part_max"]:
            if k not in sb:
                continue
            try:
                cc = fe.check_convergence(ra, rb, at=sb[k]["at_B"], radius_mm=0.3, spot_radius_mm=0.1)
                conv[k] = dict(converged=bool(cc["converged"]), change_pct=round(cc["change_pct"], 3),
                               vm_coarse_MPa=round(cc["vm_coarse_MPa"], 2), vm_fine_MPa=round(cc["vm_fine_MPa"], 2),
                               h_local_mm=[round(cc["coarse_local"]["edge_at_peak_mm"], 4),
                                           round(cc["fine_local"]["edge_at_peak_mm"], 4)])
            except fe.FEError as e:
                conv[k] = dict(converged=False, error=str(e))
        return conv

    conv01 = conv_of(r0, r1, s1)
    extra = {}
    rl, cl = r1, c1
    if PASS2 and tag in PASS2_TAGS:
        k2 = [k for k in NAMES if k in s1 and k not in skip]
        if s1["zone_any"]["vm_MPa"] > max(s1[k]["vm_MPa"] for k in k2) + 1.0:
            k2.append("zone_any")
        balls2 = balls + [dict(at=s1[k]["at_B"], r=R_BALL2, h=H_BALL2) for k in k2]
        r2, c2, f2 = solve_retry(base + "_p2", shape, lc, balls2)
        s2 = spots(r2)
        print(time.strftime("%H:%M:%S"), f"[{shape} {tag}] p2 {r2['key']} n {r2['n_nodes']} "
              + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s2.items()), flush=True)
        extra = dict(key_p2=r2["key"], n_nodes_p2=r2["n_nodes"], mem_GB_p2=r2.get("mem_GB"), spots_p2=s2,
                     ball2=dict(r=R_BALL2, h=H_BALL2), ball_r_factor_p2=f2, convergence_12=conv_of(r1, r2, s2))
        rl, cl = r2, c2
    eq = C.check_equilibrium(rl, tf, lc, cl["loads"], fix_mode="frictionless_pin")
    return dict(shape=shape, tag=tag, loads=LOADS[tag][1], keys=[r0["key"], r1["key"]], where=[r0.get("where"), r1.get("where")],
                n_nodes=[r0["n_nodes"], r1["n_nodes"]], mem_GB=[r0.get("mem_GB"), r1.get("mem_GB")],
                h_box_mm=H_BOX, ball=dict(r=R_BALL, h=H_BALL), ball_r_factor_p1=f1, no_ball=sorted(skip),
                spots_p0=s0, spots_p1=s1, convergence=conv01, equilibrium=eq, label="simulated", **extra)


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    tags = ["shot", "dry"] if which == "all" else [which]
    shapes = sys.argv[2].split(",") if len(sys.argv) > 2 else ["today", "ramp"]
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res.update(task="CAM-FLOOR", label="simulated", sy_MPa=SY, shapes=SHAPES)
    for tag in tags:
        for shape in shapes:
            res[f"{shape}_{tag}"] = run(shape, tag)
            OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(time.strftime("%H:%M:%S"), "done", flush=True)


if __name__ == "__main__":
    main()
