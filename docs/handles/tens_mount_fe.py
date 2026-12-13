"""HANDLES section 3: the Tensioner held by the riser only (no side-handle cheek, no M4x30 cross bolt), quick FE.

Same model as TENS-ROOT2 / DRY-FIX (docs/tens_root/root_fe.py: exact OCC half part, linear TET10, per kN of cable,
bearing + cable-height couple at the knob) on Gabriel's 12-13 pick T5 (wing and lower block 2.5 mm thicker, bottom
z 10.4), so the numbers compare one to one with DRY-FIX's T5 rows (support "clamp" = today's handle cheek).

Variants (support, plan radius r_rear of the root corner where the rear block meets the plate side y 10.5):
- M1: support "riser": the two riser M4 hole walls (r < 2.0 about x -241.6, y 5.3, z > 13.4; today's M4x12
  countersunk screws, to become fitted dowel + screw) fixed, and the top face under the riser lip
  (z 23, x < -236) held in z only (the riser presses on it); mirror plane. The y 10.5 cheek face is free.
  r_rear 2.0 (today, capped by the handle cheek).
- M2: support "riser", r_rear 4.0 (5.0 does not fillet in OCC): the side handles' front tips cut back (x -220.9 -> about -228, where the M4x30
  cross-bolt boss was), so the root corner is no longer capped by the cheek.
Level 0 = DRY-FIX's L0 rules; level 1 = 0.3 mm balls on the level-0 peaks (two-density check).

    python docs/handles/tens_mount_fe.py <variant> <level>   -> docs/handles/tens_mount_fe.jsonl
Waits for C:/PX2work/fe_cache/heavy_solve.lock (shared PC), holds it while solving.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TR = ROOT / "docs" / "tens_root"
sys.path.insert(0, str(TR))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
import geom_occ  # noqa: E402
import root2  # noqa: E402
import root_fe  # noqa: E402
from shapely.geometry import box  # noqa: E402

OUT = HERE / "tens_mount_fe.jsonl"
LOCK = Path("C:/PX2work/fe_cache/heavy_solve.lock")
CASES = [dict(name="c brace", knob=root2.KC, d=root2.DC["brace"]),
         dict(name="c leg2 brace", knob=root2.K2, d=root2.DC["brace"]),
         dict(name="b brace", knob=root2.KB, d=root2.DB["brace"])]
WL = {**root2.ROOT_FIX, "nose_r": [7.45, 7.45, 9.45]}
VARIANTS = {
    "M1": dict(z_wb=10.4, geom={**WL, "r_rear": 2.0}, support="riser"),
    "M2": dict(z_wb=10.4, geom={**WL, "r_rear": 4.0}, support="riser"),
    "M0": dict(z_wb=10.4, geom={**WL, "r_rear": 2.0}, support="clamp"),  # = DRY-FIX T5 (check only)
}

_orig_supports = root_fe.supports
_orig_closing = geom_occ._closing_local


def supports(mesh, kind):
    if kind != "riser":
        return _orig_supports(mesh, kind)
    X = mesh.nodes
    sym = np.where(X[:, 1] < -0.05 + 1e-4)[0]
    r2 = np.hypot(X[:, 0] + 241.6, X[:, 1] - 5.3)
    fx = np.where((r2 < 2.0) & (X[:, 2] > 13.4))[0]
    top = np.where((X[:, 2] > 23.0 - 0.02) & (X[:, 0] < -236.0))[0]
    dofs = np.unique(np.concatenate([(3 * fx[:, None] + np.arange(3)[None, :]).ravel(), 3 * sym + 1, 3 * top + 2]))
    return dofs, dict(n_fixed_nodes=int(len(fx)), n_sym_nodes=int(len(sym)), n_top_z_nodes=int(len(top)))


def closing(poly, r, where):
    # the r_rear corner box (-222, 10.4, -217, 13) widened for radii above today's 2.0 (cheek cut back)
    if r > 2.0 and tuple(round(v, 1) for v in where.bounds) == (-222.0, 10.4, -217.0, 13.0):
        where = box(-222.0 - r, 10.4, -217.0 + r, 13.0 + r)
    return _orig_closing(poly, r, where)


root_fe.supports = supports
geom_occ._closing_local = closing


def take_lock():
    while LOCK.exists():
        print("waiting for", LOCK.read_text(errors="replace").strip(), time.strftime("%H:%M:%S"), flush=True)
        time.sleep(30)
    LOCK.write_text(f"HANDLES, pid {os.getpid()}, {time.strftime('%Y-%m-%d %H:%M:%S')}\n", encoding="utf-8")


def main(name, level):
    v = VARIANTS[name]
    geom_occ.Z_WB = v["z_wb"]
    root_fe.Z_BOT = v["z_wb"]
    root_fe.Z_MID = 0.5 * (root_fe.Z_TOP + v["z_wb"])
    balls = []
    if level == 1:
        prev = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines()
                if json.loads(line)["job"]["tag"] == f"{name}|L0"][-1]
        pts = []
        for c in prev["cases"].values():
            for reg in ("root", "wing"):
                for p in c["regions"][reg][:2]:
                    if all(np.linalg.norm(np.array(p["at"]) - np.array(q)) > 1.5 for q in pts):
                        pts.append(p["at"])
        balls = [[*p, 3.0, 0.3] for p in pts]
    tag = f"{name}|L{level}"
    job = dict(tag=tag, variant=name, z_wb=v["z_wb"], level=level, geometry={"occ": v["geom"]}, knob=root2.KC,
               cases=CASES, h_root=0.6, balls=balls, support=v["support"], out=str(OUT))
    r = root_fe.run(job)
    r["mass_g_whole_7075"] = geom_occ.mass_g(v["geom"], rho=2.81e-3)
    with open(OUT, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(r) + "\n")
    for n, c in r["cases"].items():
        print(tag, n, r["n_tet"], r["secs"], {k: (p[0]["vm"], p[0]["at"]) for k, p in c["regions"].items() if p},
              flush=True)


if __name__ == "__main__":
    runs = [(a.split(":")[0], int(a.split(":")[1])) for a in sys.argv[1:]]
    take_lock()
    try:
        for n, lev in runs:
            main(n, lev)
    finally:
        if LOCK.exists() and "HANDLES" in LOCK.read_text(errors="replace"):
            LOCK.unlink()
