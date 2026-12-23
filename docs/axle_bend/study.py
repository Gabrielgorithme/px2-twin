"""AXLE-BEND: every case and variation -> results.json.      python -m docs.axle_bend.study"""
from __future__ import annotations

import json
import math

import numpy as np

from docs.axle_bend import dyn as D
from docs.axle_bend import model as M

ST = json.loads((M.REPO / "docs/fe/limb/fe_limb_results.json").read_text(encoding="utf-8"))["states"]
TR = json.loads((M.HERE / "traces.json").read_text(encoding="utf-8"))
CASES = {"rest": ("brace", None, None), "full draw": ("latched", None, None), "190 gr shot": ("shot_peak_154gr", "shot190", (5.0, 8.04)),
         "dry fire": ("dry_fire", "dry", (6.0, 7.4))}


def solve(case, **kw):
    st, tr, win = CASES[case]
    s = ST[st]
    if tr is None:                                            # held load: heavily damped until it stands still
        f = s["f_beam_N"]
        F = float(np.hypot(*f))
        t = {"t_ms": [0.0, 60.0], "Fx": [f[0]] * 2, "Fy": [f[1]] * 2, "clamp": [F] * 2}
        r, o = D.run(s, t, 0.0, 40.0, **{"damp": 0.7, "dt": 4e-6, **kw})
        k = -1
        r.update(M_peak_Nmm=round(float(o[k, 2])), sigma_peak_MPa=round(float(o[k, 2]) / (math.pi * kw.get("d", M.D_AX) ** 3 / 32), 1), t_peak_ms=None,
                 drift_pct=round(100 * abs(o[k, 2] / o[len(o) // 2, 2] - 1), 3))
        return r
    return D.run(s, TR[tr], *win, **kw)[0]


def main():
    out = {"label": "simulated (beam and rod model) on assumed G12, needle length, damping", "section_30x5": {k: round(v, 1) for k, v in M.SEC.items()}}
    out["hand_check"] = {}
    for c, (st, F, a) in {"190 gr shot": ("shot_peak_154gr", 1814.5, 229.7), "dry fire": ("dry_fire", 4534.5, 230.2)}.items():
        r = M.joint(ST[st], F, a, limb=False)
        out["hand_check"][c] = dict(model_no_limb_stiffness=r, hand_M_Nmm=round(F / 2 * (21.6 - 6.0 / 4)))
    out["static_large_turns_shot"] = M.joint(ST["shot_peak_154gr"], 1814.5, 229.7)
    out["today"] = {c: solve(c) for c in CASES}
    for k, v in out["today"].items():
        print(k, v, flush=True)
    var = {"G12 2800": dict(G12=2800.0), "G12 4800": dict(G12=4800.0), "limb E 35": dict(E=35e3), "limb E 40": dict(E=40e3), "root held at s -20": dict(s_root=-20.0), "root held at s 22": dict(s_root=22.0),
           "no damping": dict(damp=0.0), "damping 10 %": dict(damp=0.1), "needles 5.5 mm": dict(needle=5.5), "needles' load at their ends": dict(needle=10.0),
           "bore clearance 0.01": dict(clr=0.01), "bore clearance 0.04": dict(clr=0.04), "bed half as stiff": dict(kbed=23e3), "no end stop": dict(stop=False),
           "no load softening": dict(soft=False), "load +10 %": dict(scale=1.1), "no limb": dict(limb=False), "step halved": dict(dt=5e-7)}
    out["variations"] = {}
    for n, kw in var.items():
        out["variations"][n] = {}
        for c in ("full draw", "190 gr shot", "dry fire"):
            if c == "full draw" and ("damp" in kw or "dt" in kw or n == "no limb"):
                continue
            r = solve(c, **kw)
            out["variations"][n][c] = {k: r[k] for k in ("sigma_peak_MPa", "lean_peak_mrad", "face_to_cam_mm", "edge_strain_pct_root", "edge_strain_pct_max", "end_push_N")}
        print(n, {c: (r["sigma_peak_MPa"], r["face_to_cam_mm"], r["edge_strain_pct_root"]) for c, r in out["variations"][n].items()}, flush=True)
    opt = {"HSS axle, E 230": dict(E_ax=230e3), "8 mm axle": dict(d=8.0), "clamps tied, 1e6 N mm/rad": dict(tie=1e6), "clamps tied, 4e6 N mm/rad": dict(tie=4e6)}
    out["options"] = {n: {c: solve(c, **kw) for c in CASES} for n, kw in opt.items()}
    for n, r in out["options"].items():
        print(n, {c: (q["sigma_peak_MPa"], q["face_to_cam_mm"], q["lean_peak_mrad"]) for c, q in r.items()})
    (M.HERE / "results.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
