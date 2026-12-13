"""DRY-FIX: FE screens of Gabriel's two named post options (oval post, steel post: core and whole pin) and the H1 steel
insert on FE-1212's trial-7 cam, elastic, p0 mesh (FE-1212's pass-0 mesh fields, trial 7's spot tubes) plus h 0.06
balls on the oval's new far end. Two load sets, both with the cord directions at the dry-fire peak pose (DRY-PAST b):
  dry  = DRY-LOADS b E35 unstopped peak, Tp 1389.96 / Ts 2749.17 N (simulated)
  stop = DRY-LOADS stop pair b E35, Tp 1119 / Ts 1574 N (simulated, stop_study2)
Baseline (no change) at both, same mesh rules, so each option reads as a ratio to it on the same mesh.

  python docs/dryfire/dry_fix_screens.py            -> docs/dryfire/dry_fix_screens.json (+ checkpoint)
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

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
os.environ.setdefault("PX2_CAM_STEP", "docs/dryfire/LeftCam_2026-12-12_trial7.step")
os.environ.setdefault("PX2_CAM_TRIAL", "3.214034,15.996704,4.5,0.6,0.3")

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.dryfire import run_cam1212_base as RC  # noqa: E402
from docs.dryfire import dry_fix_variants_geom as VG  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402

OUT = HERE / "dry_fix_screens.json"
CKPT = HERE / "dry_fix_screens_ckpt.json"
WHERE = os.environ.get("PX2_FE_WHERE", "winder")
LOADS = {"dry": dict(Tp_N=1389.96, Ts_N=2749.17), "stop": dict(Tp_N=1119.0, Ts_N=1574.0)}
VARIANTS = {  # name: (geometry args or None for the baseline STEP, materials, steel radius about the main post)
    "base": (None, None, 0.0),
    "oval32": ({"variant": "oval", "L": 3.2}, None, 0.0),
    "core4": ({"variant": "core", "d": 4.0}, ["7075-T6", "steel"], 2.0),
    "steelpost": ({"variant": "steelpost"}, ["7075-T6", "steel"], 4.52),
    "h1insert": ({"variant": "h1insert"}, ["7075-T6", "steel"], 0.0),
}
RES: dict = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def lc_of(tag):
    lc = copy.deepcopy(cam_loads.get_load_cases()["dry_fire_EA300_b"])
    lc.update(LOADS[tag])
    lc["label"] = f"simulated (DRY-FIX screen {tag}, cord directions at the dry-fire peak pose)"
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    return lc


def post_masks(Xp, var, r_steel):
    x, y, z = Xp[:, 0], Xp[:, 1], Xp[:, 2]
    cx, cy = VG.MAIN
    L = (VARIANTS[var][0] or {}).get("L", 0.0) if (VARIANTS[var][0] or {}).get("variant") == "oval" else 0.0
    a = math.radians(VG.AWAY_DEG)
    u = np.array([math.cos(a), math.sin(a)])
    t = np.clip((x - cx) * u[0] + (y - cy) * u[1], 0.0, L)
    dseg = np.hypot(x - (cx + t * u[0]), y - (cy + t * u[1]))
    al = np.hypot(x - cx, y - cy) > r_steel + 0.02 if r_steel > 0 else np.ones(len(x), bool)
    out = {
        "post_root_any": (dseg > 3.95) & (dseg < 4.6) & (z > 0.08) & (z < 0.7) & al,
        "post_zone_al": (dseg < 6.5) & al,
    }
    if (VARIANTS[var][0] or {}).get("variant") == "h1insert":
        dh = np.hypot(x - VG.H1[0], y - VG.H1[1])
        out["h1_bore_al"] = (dh > 3.5) & (dh < 5.0)
    return out


def post_of(var):
    r_steel = VARIANTS[var][2]

    def f(r):
        out = RC.spots(r)
        fl = r.fields()
        Xp = RC.B_to_part(fl["nodes"])
        if VARIANTS[var][0] and VARIANTS[var][0].get("variant") == "h1insert":
            dh = np.hypot(Xp[:, 0] - VG.H1[0], Xp[:, 1] - VG.H1[1])
            for k in list(out):  # spot values on the bore interface are averaged with the steel: say where they are
                out[k]["d_H1_bore"] = round(float(np.hypot(*(np.array(out[k]["at_part"][:2]) - np.array(VG.H1)))), 3)
        for k, m in post_masks(Xp, var, r_steel).items():
            if m.any():
                idx = np.nonzero(m)[0]
                j = int(idx[np.argmax(fl["vm"][idx])])
                out[k] = dict(vm_MPa=round(float(fl["vm"][j]), 2), at_part=[round(float(v), 3) for v in Xp[j]],
                              at_B=[round(float(v), 4) for v in fl["nodes"][j]], n_nodes=int(len(idx)))
        del fl
        gc.collect()
        return out
    return f


def p1_balls():
    """cam_lin_p1's balls (dry_fix_fe.py): h 2*HP within R_BALL of each p0 spot of the dry-fire solve."""
    fx = json.loads((HERE / "dry_fix_fe.json").read_text(encoding="utf-8"))
    return [dict(at=v["at_B"], r=RC.R_BALL, h=2 * RC.HP) for v in fx["cam_lin_p0"]["post"].values()]


def make(var, tag, mesh="p0"):
    gargs, mats, _ = VARIANTS[var]
    c, _ = RC.make(f"dryfix_scr_{var}_{tag}" + ("" if mesh == "p0" else "_" + mesh), lc_of(tag),
                   [] if mesh == "p0" else p1_balls())
    if gargs:
        c["geometry"] = {"py": "docs.dryfire.dry_fix_variants_geom:build", "args": gargs}
        if mats:
            st, n = VG.steel_bodies(**gargs)
            c["material"] = ["steel" if i in st else "7075-T6" for i in range(n)]
        if gargs.get("variant") == "oval":
            a = math.radians(VG.AWAY_DEG)
            far = [VG.MAIN[0] + (gargs["L"] + 4.0) * math.cos(a), VG.MAIN[1] + (gargs["L"] + 4.0) * math.sin(a)]
            for s in (-1.0, 0.0, 1.0):  # far end and the two straight sides' ends, at the floor z 0.6
                b = math.radians(VG.AWAY_DEG + 90.0 * s)
                p = [VG.MAIN[0] + gargs["L"] * math.cos(a) + 4.0 * math.cos(b) if s else far[0],
                     VG.MAIN[1] + gargs["L"] * math.sin(a) + 4.0 * math.sin(b) if s else far[1], 0.6]
                c["refine"] = c["refine"] + [{"at": RC.part_to_B(p).tolist(), "r": 1.2, "h": 0.06}]
    return c


def main(which):
    for item in which:
        mesh, _, var = item.rpartition(":")   # "p1:base" = the p1 mesh (cam_lin_p1's balls), else p0
        mesh = mesh or "p0"
        for tag in (("dry", "stop") if mesh == "p0" else ("stop",)):
            slot = f"{var}_{tag}" + ("" if mesh == "p0" else "_" + mesh)
            if slot in RES and RES[slot].get("status") == "ok":
                continue
            t0 = time.time()
            try:
                r = fe.checkpoint_solve(CKPT, slot, make(var, tag, mesh), where=WHERE, timeout_s=900.0, quiet=True)
            except fe.FEError as exc:
                RES[slot] = dict(status="error", error=str(exc)[:400])
                print(f"[{slot}] ERROR {str(exc)[:300]}", flush=True)
                OUT.write_text(json.dumps(RES, indent=1) + "\n", encoding="utf-8", newline="\n")
                continue
            RES[slot] = dict(status="ok", key=r["key"], n_nodes=r["n_nodes"], loads=LOADS[tag], post=post_of(var)(r),
                             eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"))
            OUT.write_text(json.dumps(RES, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"[{slot}] {r['key']} nodes {r['n_nodes']} ({time.time() - t0:.0f} s) "
                  + " ".join(f"{k}={v['vm_MPa']}" for k, v in RES[slot]["post"].items()), flush=True)
            del r
            gc.collect()


if __name__ == "__main__":
    print(time.strftime("%H:%M:%S"), "start", flush=True)
    main(sys.argv[1:] or list(VARIANTS))
    print(time.strftime("%H:%M:%S"), "done", flush=True)
