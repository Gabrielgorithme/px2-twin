"""AXLE-PLAY: AXLE-BEND's joint in time (dyn.py) with the limb's real play in the clamp, for today's clamp and the one-piece one -> results.json

    python -m docs.axle_play.study [loads]     (loads: rebuild loads.json from LIMBCLAMP-ONE's histories in scratch/lc1)"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from docs.axle_bend import dyn as D
from docs.axle_bend import model as M
from docs.axle_bend import study as S
from docs.axle_play.joint import Pocket

HERE = Path(__file__).resolve().parent
E_AX = 230e3
# half clamp group: mass t, inertia t mm2, balance point from the cam's middle. One-piece: its solid (docs/limb_press/clamp_open.step), cap, 2 M3, pin
GROUP = {"today": (D.M_CL, D.I_CL, D.Z_CG), "one-piece": (15.57e-6, 1.96e-3, 18.5)}
ANG = {"dry fire": 230.2, "190 gr shot": 229.7}
TAG = {"dry fire": "dry_313", "190 gr shot": "shot_190_gr"}
WIN = {"dry fire": (5.0, 15.9), "190 gr shot": (5.0, 19.9)}


def loads():
    """LIMBCLAMP-ONE's histories of the axle's and the clamp's force, thinned to 0.01 ms."""
    out = {"label": "simulated (docs/limbclamp_one/shot.py), one side", "source": "scratch/lc1/h_*.npz"}
    for c, t in TAG.items():
        for k in ("old", "new"):
            r = np.load(M.REPO / f"scratch/lc1/h_{t}_{k}.npz")["rec"][::5]
            out[f"{c} {k}"] = dict(t_ms=[round(float(x), 3) for x in r[:, 0] * 1e3], axle=[round(float(x), 1) for x in r[:, 13]], clamp=[round(float(x), 1) for x in r[:, 14]])
    (HERE / "loads.json").write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")


def trace(case, src, scale=1.0):
    """src: 'axle_bend' (its own traces), or LIMBCLAMP-ONE's 'old' / 'new' clamp."""
    if src == "axle_bend":
        t = S.TR[S.CASES[case][1]]
        return {k: list(np.array(t[k]) * (1 if k == "t_ms" else scale)) for k in ("t_ms", "Fx", "Fy", "clamp")}, S.CASES[case][2]
    h = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))[f"{case} {src}"]
    a, F = math.radians(ANG[case]), scale * np.maximum(np.array(h["axle"]), 0)
    return dict(t_ms=h["t_ms"], Fx=list(F * math.cos(a)), Fy=list(F * math.sin(a)), clamp=list(scale * np.maximum(np.array(h["clamp"]), 0))), WIN[case]


def corners(case, o):
    """How far each corner of the clamp's inner face gets towards the cam, mm (positive: towards it), by its place from the axle (along the limb, across)."""
    st = S.ST[S.CASES[case][0]]
    tip, a = math.radians(st["tip_deg"]), math.radians(ANG.get(case, math.degrees(math.atan2(st["f_beam_N"][1], st["f_beam_N"][0]))))
    t, nn = np.array([math.cos(tip), math.sin(tip)]), np.array([-math.sin(tip), math.cos(tip)])
    b, f = np.array([-math.sin(a), math.cos(a)]), np.array([math.cos(a), math.sin(a)])
    w = o[:, 3:4] * b + o[:, 4:5] * f
    return {f"{i:g},{j:.1f}": round(float(-(o[:, 9] + w[:, 0] * (i * t - j * nn)[1] - w[:, 1] * (i * t - j * nn)[0]).min()), 3) for i, j in M.FACE}


def one(case, src, shape, mu=0.0, group="today", gap=0.05, cam=None, scale=1.0, pocket=None, **kw):
    full = case == "full draw"
    P = Pocket(shape, mu, dirs="full draw" if full else "brace", **(pocket or {})) if shape != "held" else None
    kw = {"E_ax": E_AX, "gap": gap, "cam": cam, "play": P, "group": GROUP.get(group, group) if isinstance(group, str) else group, **kw}
    if full:
        r = S.solve(case, **kw)
        return {k: r[k] for k in ("sigma_peak_MPa", "face_to_cam_mm", "edge_strain_pct_max", "edge_strain_pct_root", "end_push_N", "drift_pct")}
    t, win = trace(case, src, scale)
    r, o = D.run(S.ST[S.CASES[case][0]], t, *win, **kw)
    q = {k: r[k] for k in ("sigma_peak_MPa", "t_peak_ms", "F_peak_N", "face_to_cam_mm", "lean_peak_mrad", "slide_mm", "end_push_N", "cam_push_N", "edge_strain_pct_max")}
    q["corners_mm"] = corners(case, o)
    if P:
        q["limb_turn_deg"] = round(math.degrees(P.seen[0]), 2)
        q["couple_on_limb_Nmm"] = round(P.seen[4])
    return q


RULE = 4750 / 4421.7                    # dry fire of the lighter clamp brought up to rule 28's 4750 N
NOW, ONE = dict(group="today"), dict(group="one-piece")
FINAL = dict(shape="opened 0.10", gap=-0.05, **ONE)       # axle 26.3 in the 26.2 between the two bore floors
GAPS = {"26.2": 0.0, "26.3": -0.05, "26.4": -0.10}


def main():
    out = {"label": "simulated (beam and rod model, dyn.py; the pocket's turn from press.py)", "note": "face_to_cam_mm: how far the clamp gets towards the cam, 0.40 there; the cam is left out of its way unless said"}
    todo = {}
    for c in ("dry fire", "190 gr shot"):
        todo[f"AXLE-BEND again, stiff joint|{c}"] = (c, "axle_bend", dict(shape=None, **NOW))
        for src, g, shapes in (("axle_bend", NOW, ("held", "today")), ("old", NOW, ("held", "today")), ("new", ONE, ("held", "one-piece", "opened 0.05", "opened 0.10")), ("axle_bend", ONE, ("held", "opened 0.10"))):
            for sh in shapes:
                for mu in (0.0, 0.15) if sh != "held" else (0.0,):
                    todo[f"axle 26.1|{g['group']} clamp, loads {src}|{sh}|mu {mu}|{c}"] = (c, src, dict(shape=sh, mu=mu, **g))
        for n, gap in GAPS.items():
            for src, sc in (("new", 1.0), ("new", RULE), ("axle_bend", 1.0)):
                if sc == 1.0 or c == "dry fire":
                    for sh in ("opened 0.05", "opened 0.10"):
                        todo[f"axle {n}|one-piece clamp, loads {src}{' at 4750 N' if sc > 1 else ''}|{sh}|mu 0.0|{c}"] = (c, src, dict(shape=sh, gap=gap, scale=sc, **ONE))
        todo[f"axle 26.3|today clamp, loads axle_bend|today|mu 0.0|{c}"] = (c, "axle_bend", dict(shape="today", gap=-0.05, **NOW))
        todo[f"axle 26.3|today clamp, loads old|today|mu 0.0|{c}"] = (c, "old", dict(shape="today", gap=-0.05, **NOW))
        todo[f"axle 26.3|one-piece clamp, loads new|opened 0.10|mu 0.15|{c}"] = (c, "new", dict(mu=0.15, **FINAL))
        todo[f"axle 26.0|one-piece clamp, loads new|opened 0.10|mu 0.0|{c}"] = (c, "new", dict(shape="opened 0.10", gap=0.1, **ONE))
    for sh, g in (("held", NOW), ("today", NOW), ("one-piece", ONE), ("opened 0.05", ONE), ("opened 0.10", ONE)):
        for mu in (0.0, 0.15) if sh != "held" else (0.0,):
            todo[f"axle 26.1|{sh}|mu {mu}|full draw"] = ("full draw", None, dict(shape=sh, mu=mu, **g))
    for n, gap in GAPS.items():
        todo[f"axle {n}|opened 0.10|mu 0.0|full draw"] = ("full draw", None, dict(shape="opened 0.10", gap=gap, **ONE))
    var = {"bed half as stiff": dict(kbed=23e3), "bore clearance 0.04": dict(clr=0.04), "both": dict(kbed=23e3, clr=0.04), "bore clearance 0.01": dict(clr=0.01), "no damping": dict(damp=0.0), "damping 10 %": dict(damp=0.1),
           "G12 2800": dict(G12=2800.0), "G12 4800": dict(G12=4800.0), "limb E 35": dict(E=35e3), "root held at s -20": dict(s_root=-20.0), "no load softening": dict(soft=False), "load +10 %": dict(scale=1.1),
           "pocket turns 25 % more": dict(pocket=dict(wider=1.25)), "pocket turns 25 % less": dict(pocket=dict(wider=0.75)), "no side play": dict(pocket=dict(side_play=0.0)), "4 mrad play about the limb's length": dict(pocket=dict(x_play=0.004)),
           "joint springs 3 to 4 times softer": dict(pocket=dict(kx=2e6, kz=3e4)), "step halved": dict(dt=5e-7), "clamp group 15 % heavier": dict(group=tuple(1.15 * q if i < 2 else q for i, q in enumerate(GROUP["one-piece"])))}
    for n, kw in var.items():
        for c in ("dry fire", "190 gr shot"):
            todo[f"final, {n}|{c}"] = (c, "new", {**FINAL, **kw})
    f = HERE / "results.json"                                 # delete it to solve everything again
    out["cases"] = json.loads(f.read_text(encoding="utf-8"))["cases"] if f.exists() else {}
    for n, (c, src, kw) in todo.items():
        if n in out["cases"]:
            continue
        r = out["cases"][n] = one(c, src, **kw)
        print(n, r["sigma_peak_MPa"], r["face_to_cam_mm"], r["edge_strain_pct_max"], r["end_push_N"], r.get("couple_on_limb_Nmm"), flush=True)
        f.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if "loads" in sys.argv:
        loads()
    main()
