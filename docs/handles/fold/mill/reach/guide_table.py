"""MILL-REACH: how deep one simple recipe goes at each stick-out (side cut 0.05 D wide at 0.007 D per tooth, full width at 0.0035 D per tooth), read upward until it fails -> guide.json. `simulated`, inputs in reach.py.
quiet: every depth up to this one is stable and within 0.10 mm; holds: noise allowed, cutter under 800 MPa and wall within 0.15 mm.
Run: PYTHONPATH=scratch/pylib python docs/handles/fold/mill/reach/guide_table.py"""
import json
from concurrent.futures import ProcessPoolExecutor

import reach as R


def one(a):
    D, L, s, mat, w = a
    p = R.SETS[s]
    t = R.tool(D, L, "tip", tuple(sorted(p.items())))
    ae, fz = (D, R.FZ_SLOT * D) if w == "full" else (w * D, R.FZ_SIDE * D)
    quiet = holds = 0
    q_on, err = True, {}
    for ap in R.APS:
        if ap > t.flute + 1e-6:
            break
        c = R.cut(t, p, mat, ap, ae, fz)
        if c["stress"] > R.S_WORK or c["power"] > R.P_MAX or c["err"] + 3 * c["scatter"] > 0.15:
            break
        holds = ap
        q_on = q_on and c["scatter"] < R.SCATTER and c["err"] <= 0.10
        if q_on:
            quiet = ap
        err[str(ap)] = [R.r3(c["err"]), R.r3(c["scatter"]), R.r3(c["stress"])]
    return a, {"quiet": quiet, "holds": holds, "by_depth_err_scatter_stress": err}


if __name__ == "__main__":
    jobs = [(D, L, s, m, w) for D in (4, 3, 2) for L in range(10, 46, 5) for s in R.SETS for m in (("7075", "6061") if D == 4 else ("7075",)) for w in ((0.05, 0.025, "full") if D == 4 else (0.05, "full"))]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for (D, L, s, m, w), o in ex.map(one, jobs):
            out[f"D{D} {L} out {m} {w} {s}"] = o
    (R.HERE / "guide.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for D in (4, 3, 2):
        for m in ("7075", "6061") if D == 4 else ("7075",):
            for w in (0.05, 0.025, "full") if D == 4 else (0.05, "full"):
                print(f"\nD{D} {m} width {w}: quiet/holds  nominal hard kind")
                for L in range(10, 46, 5):
                    print(L, *[f"{(o := out[f'D{D} {L} out {m} {w} {s}'])['quiet']}/{o['holds']}" for s in ("nominal", "hard", "kind")])
