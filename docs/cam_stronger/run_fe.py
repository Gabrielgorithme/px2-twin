"""CAM-STRONGER: today's cam against the trial shapes of shapes.py, same model, same loads, same mesh recipe.

Model: CAM-FLOOR's (docs/cam_floor/run_fe.py: FE-CAM's full wrapped string + cable loads, frictionless pin, 7075-T6,
linear, C3D10, CalculiX on Winder). Loads (simulated):
  shot: Tp 652.0 / Ts 1404.0 N, the 154 gr basis of FE-1212 and CAM-FLOOR (= BOLT-190's Ts; x 0.9606 = today's 190 gr shot);
  dry:  DRYFIRE-EA-LOAD's true peak on today's build, Tp 1470 / Ts 3005 N (EA 222.5, E 37), dry_fire_EA300_b directions.
Mesh: screen = h 0.2 mm in every hot zone (ZONES). mid = the same + balls r 0.45 / h 0.06 on each spot's screen peak and
on the peaks earlier studies found (KNOWN, the R0.5 roots a 0.2 mm mesh reads low). fine = the same + balls r 0.25 /
h 0.03 on each spot's mid peak. Spots are the hottest node in each zone, wherever the shape puts it, plus the part maximum.

  python docs/cam_stronger/run_fe.py screen|mid|fine shot|dry today,s1,s2
"""
from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.cam_stronger.shapes import step_of  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402
from docs.fe.cam import run_fe_cam as C  # noqa: E402
from docs.fe.cam.cam_geom import B_to_part, part_to_B  # noqa: E402
from docs.fe.cam.cam_loads import Z_B0  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT, CKPT = HERE / "fe_results.json", HERE / "fe_ckpt.json"
GEOM = "docs.fe.fe1212.cam1212_geom:build_leftcam1212_B"
LOADS = {
    "shot": ("shot_154gr_E35_p2_sized", dict(Tp_N=652.0011340348245, Ts_N=1403.9984819227923, axle_sim_N=1798.4764849188084)),
    "dry": ("dry_fire_EA300_b", dict(Tp_N=1470.0, Ts_N=3005.0, axle_sim_N=3900.0)),
}
FAT, SY = 338.0, 460.0                       # MPa, 7075-T6 (ledger #24)
K190 = 0.9606                                # Ts 1348.7 / 1404.0 N, today's 190 gr shot (MARGIN-SWEEP)
H1 = np.array([-8.1149, 21.3320])
POST = np.array([12.5805, 8.5594])
# hot zones, part frame boxes (x0, x1, y0, y1, z0, z1) refined in every shape
ZONES = {
    "window": (-2.8, 2.4, 10.8, 17.4, -0.7, 1.2),      # raised floor, its edges, the floor end, the ledge under it
    "h1_root": (-13.0, -2.8, 12.6, 15.6, -1.0, 0.1),   # H1 boss foot, hub side
    "hub": (-10.5, 2.0, 7.0, 12.6, -1.0, 0.1),         # hub step / blend, cable side
    "post": (8.2, 13.6, 3.6, 7.0, 0.0, 1.0),           # string-post foot, hub side
}

# converged peaks of the earlier studies on today's cam: post root and hub blend (FE-1212 trial 18), H1 root (CAM-H1-OVAL),
# R4.5 edge, floor round, ledge fill, floor end (CAM-FLOOR)
KNOWN = [[11.382, 4.357, 0.117], [-2.159, 12.045, -0.056], [-6.222, 13.181, -0.018], [-1.137, 14.847, 0.6],
         [-1.671, 14.753, 0.606], [-1.742, 15.636, -0.018], [-1.536, 16.161, 0.669]]


def load_case(tag: str) -> dict:
    base, vals = LOADS[tag]
    lc = copy.deepcopy(cam_loads.get_load_cases()[base])
    lc.update(vals)
    lc["label"] = f"simulated ({tag}: {base} cord directions, loads {vals})"
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    return lc


def masks(X: np.ndarray) -> dict[str, np.ndarray]:
    x, y, z = X.T
    d1, dp, da = np.hypot(x - H1[0], y - H1[1]), np.hypot(x - POST[0], y - POST[1]), np.hypot(x, y)
    a = np.degrees(np.arctan2(y, x))
    win = (x > -2.8) & (x < 2.4) & (y > 11.0) & (y < 17.4)
    t = (x + 1.60292) * 0.37127 + (y - 16.07035) * 0.928526       # along the lobe wall, + toward the track start
    return {
        "window_edge": win & (z > 0.55) & (z < 0.65) & (t < -0.2) & (x > -1.45),
        "floor_round": win & (z > 0.605) & (z < 1.2) & (t < -0.3),
        "floor_end": win & (z > 0.3) & (z < 1.2) & (t >= -0.3) & (t < 1.8),
        "window_under": win & (z < 0.3) & (z > -0.75),             # today: ledge fill; pad: the lower window edge
        "h1_root": (d1 > 7.6) & (d1 < 9.9) & (z > -0.75) & (z < 0.02) & (x < -2.8) & (y < 21),
        "hub": (da > 10.4) & (da < 13.0) & (z > -0.75) & (z < 0.02) & (a > 84) & (a < 160) & ~((d1 < 9.9)),
        "cable_grooves": (z > -3.7) & (z <= -0.75) & (y > 5) & (x < 2.5) & (x > -17),
        "post_root": (dp > 3.9) & (dp < 6.2) & (z > 0.05) & (z < 0.62),
        "post_groove": (dp < 4.1) & (z >= 0.62),
        "pad_ends": (z > -0.65) & (z < 0.02) & (((x < -15) & (y > 9) & (y < 24)) | ((y < 6.5) & (x < -8.5) & (y > 3))),
        "part_max": np.ones(len(x), bool),
    }


def fields(h: float, slope: float = 0.9) -> list[str]:
    xp, yp = C._part_xy_exprs()
    zp = f"(z-({Z_B0:.6f}))"
    out = []
    for x0, x1, y0, y1, z0, z1 in ZONES.values():
        d = (f"Sqrt(Max(0,({x0})-{xp})^2+Max(0,{xp}-({x1}))^2+Max(0,({y0})-{yp})^2+Max(0,{yp}-({y1}))^2"
             f"+Max(0,({z0})-{zp})^2+Max(0,{zp}-({z1}))^2)")
        out.append(f"{h:.4f}+{slope:.3f}*{d}")
    return out


def make(name: str, shape: str, lc: dict, h: float, balls: list[dict]):
    loads, tf = cam_loads.build_loads_list(lc, mode="full_wrapped")
    return dict(name=name, geometry={"py": GEOM, "args": {"step": step_of(shape)}}, material="7075-T6", h=2.0, h_peak=None,
                curvature=0, second_order_linear=1, high_order_optimize=0, refine=balls, fields=fields(h),
                fix=cam_loads.build_fix_list(mode="frictionless_pin"), loads=loads, converge=False, tol_pct=5.0,
                first_inc=0.25, mesh_threads=1), tf


def spots(r) -> dict:
    f = r.fields()
    X = B_to_part(f["nodes"])
    out = {}
    for k, m in masks(X).items():
        i = np.nonzero(m)[0]
        if not len(i):
            continue
        j = int(i[np.argmax(f["vm"][i])])
        s = f["stress"][j]
        ev = np.linalg.eigvalsh(np.array([[s[0], s[3], s[5]], [s[3], s[1], s[4]], [s[5], s[4], s[2]]]))
        out[k] = dict(vm_MPa=round(float(f["vm"][j]), 1), at_part=[round(float(v), 3) for v in X[j]],
                      at_B=[round(float(v), 4) for v in f["nodes"][j]], s1_MPa=round(float(ev[-1]), 1), s3_MPa=round(float(ev[0]), 1))
    return out


def _balls(P, r, h):
    out = []
    for p in P:
        if all(np.linalg.norm(np.array(p) - q) > 0.5 * r for q in out):
            out.append(np.array(p, float))
    return [dict(at=part_to_B(p).tolist(), r=r, h=h) for p in out]


def solve(level: str, tag: str, shape: str, res: dict) -> None:
    lc = load_case(tag)
    balls = []
    if level != "screen":
        src = res[f"{shape}_shot_screen"]["spots"]                       # peak places from the shot screen, both loads
        P = [v["at_part"] for k, v in src.items() if v["vm_MPa"] > 0.45 * src["window_edge"]["vm_MPa"]] + KNOWN
        balls = _balls(P, 0.45, 0.06)
    if level == "fine":
        src = res[f"{shape}_{tag}_mid"]["spots"]
        balls += _balls([v["at_part"] for k, v in src.items() if v["vm_MPa"] > 0.45 * src["part_max"]["vm_MPa"]], 0.25, 0.03)
    c, tf = make(f"camstr_{shape}_{tag}_{'scr' if level == 'screen' else level}", shape, lc, 0.2, balls)
    t0 = time.time()
    r = fe.checkpoint_solve(CKPT, c["name"], c, where="winder", timeout_s=7200, quiet=True)
    sp = spots(r)
    eq = C.check_equilibrium(r, tf, lc, c["loads"], fix_mode="frictionless_pin")
    k = K190 / FAT if tag == "shot" else 1 / SY
    for v in sp.values():
        v["u"] = round(v["vm_MPa"] * k, 3)
    res[f"{shape}_{tag}_{level}"] = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r.get("mem_GB"), spots=sp, equilibrium=eq, label="simulated")
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(time.strftime("%H:%M:%S"), f"[{shape} {tag} {level}] n {r['n_nodes']} {time.time() - t0:.0f}s "
          + ", ".join(f"{a} {v['vm_MPa']}/{v['u']} {v['at_part']}" for a, v in sp.items()), flush=True)


def main() -> None:
    level, tag, shapes = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    for s in shapes:
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        solve(level, tag, s, res)


if __name__ == "__main__":
    main()
