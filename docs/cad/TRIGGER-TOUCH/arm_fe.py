"""TRIGGER-TOUCH: how far the mid arm's pocket wall comes toward the trigger when the lever is pulled, and the arm's stress. Linear, 1000 N per arm.
    python docs/cad/TRIGGER-TOUCH/arm_fe.py <name> <h at the elbow> ...      (name: a key of CUTS)      -> arm_fe.json"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
os.environ["PYTHONPATH"] = str(HERE)
import numpy as np  # noqa: E402

import arm_geo as G  # noqa: E402
import touch as T  # noqa: E402
from tools import fe  # noqa: E402

CUTS = {"today": dict(cuts=[]), "sharp": dict(cuts=T.ARM, screw=list(T.SCREW)), "new": dict(cuts=T.ARM, screw=list(T.SCREW), floor=T.FLOOR)}
SPOTS = {"toe": (-9.04, 32.68), "front": (-18.03, 6.53), "nose": (-42.06, 6.47)}     # where arm and trigger meet, part mm


def case(name, h):
    ez = [0, 0, 1]
    ref = [dict(at=[*G.to_solve(p), z], r=7., h=h) for p in ((-8.5, 33.5), (-4, 34.5), (-10.5, 28)) for z in (0.5, 4.5)] + [dict(at=[*G.to_solve((-39.5, 9.5)), z], r=5., h=h * .6) for z in (0.5, 4.)] + [dict(at=[*G.to_solve((-41, 8.3)), z], r=2.5, h=h * .3) for z in (0., 3.)]
    if name == "new":                                                # both densities share the arm's mesh; only the round along the scallop gets finer
        ref = [dict(q, h=q["h"] * .8 / h) for q in ref] + [dict(at=[x, y, .2], r=1.3, h=h * .18) for x, y in ((14.9, 5.1), (16.4, 6.0), (18.5, 7.0))]
    return dict(name=f"trigtouch_{name.replace('sharp', 'new')}_h{h:g}".replace(".", "p"), geometry={"py": "arm_geo:build", "cache_tag": f"v9_{name}" if name == "new" else f"v4_{name.replace('sharp', 'new')}", "args": CUTS[name]}, material="7075-T6",
                allowable=460., h=2.2, refine=ref, converge=False,
                high_order_optimize=0, straighten_bad=True,
                fix=[fe.fix(fe.cyl([0, 0, 0], ez, 2.55, tol=.02), "x", cyl=[[0, 0, 0], ez]), fe.fix(fe.cyl([125.4, 0, 0], ez, 1.55, tol=.02), "y"), fe.fix(fe.plane("z", 5.5, tol=.01), "z")],
                loads=[fe.force(fe.cyl([125.4, 0, 0], ez, 1.55, tol=.02), [1000., 0, 0])],
                peak_in={"box": [[8, -60, -2], [118, 60, 7]]})


def main():
    out = json.loads((HERE / "arm_fe.json").read_text()) if (HERE / "arm_fe.json").exists() else {}
    for name, h in zip(sys.argv[1::2], map(float, sys.argv[2::2])):
        r = fe.solve(case(name, h), quiet=True)
        print(r.summary, flush=True)
        f = r.fields()
        X, u, vm = f["nodes"], f["disp"], f["vm"]
        row = {"key": r["key"], "nodes": len(X), "peak_MPa_per_kN": round(float(r.peak_vm), 1), "peak_at": np.round(r.peak_at, 2).tolist()}
        far = (X[:, 0] > 8) & (X[:, 0] < 118)                         # clear of the two loaded holes
        spots = []
        for i in np.argsort(-vm * far):                              # highest places at least 1 mm apart
            if all(np.linalg.norm(X[i] - X[j]) > 1 for j in spots):
                spots.append(i)
            if len(spots) == 6:
                break
        row["highest_MPa_per_kN"] = [[round(float(vm[i])), *np.round(X[i], 1).tolist()] for i in spots]
        off = far & (np.linalg.norm(X - X[spots[0]], axis=1) > .5)
        row["peak_0.5_mm_off_the_first"] = round(float(vm[off].max()), 1)
        row["crank_out_mm_per_kN"] = round(float(u[np.hypot(X[:, 0] - 125.4, X[:, 1]) < 1.6][:, 0].mean()), 4)
        for k, p in SPOTS.items():
            q = G.to_solve(p)
            n = np.argsort(np.hypot(X[:, 0] - q[0], X[:, 1] - q[1]) + 1e3 * (X[:, 2] < 0))[:12]
            row[k] = {"u_mm_per_kN": np.round(u[n].mean(0), 4).tolist(), "local_vm": round(float(vm[np.linalg.norm(X[:, :2] - q, axis=1) < 6].max()), 1)}
        out[f"{name}:{h:g}"] = row
        print(name, h, json.dumps(row), flush=True)
        (HERE / "arm_fe.json").write_text(json.dumps(out, indent=1) + "\n", newline="\n")


if __name__ == "__main__":
    main()
