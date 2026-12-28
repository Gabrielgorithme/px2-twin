"""MILL-REACH: how deep one simple recipe goes at each stick-out (side cut 0.05 D wide at 0.007 D per tooth, full width at 0.0035 D per tooth), read upward until it fails -> guide.json. `simulated`, inputs in reach.py.
quiet: every depth up to this one is stable and within 0.10 mm; holds: noise allowed, cutter under 800 MPa and wall within 0.15 mm.
Keys without a flute length: short flutes (2.75 D) and a slim neck. "flutes 11 / 16 / 20 / 26": 4 mm on a plain 4 mm shank with flutes that long (or as long as the reach less 2); there stops_at is the first depth refused, with its error, scatter and stress.
Exact lengths 5 mm apart: don't plan from them, the stress can jump in between. Use range_table.py.
Run: PYTHONPATH=scratch/pylib python docs/handles/fold/mill/reach/guide_table.py"""
import json
from concurrent.futures import ProcessPoolExecutor

import reach as R


def one(a):
    D, L, s, mat, w, kind = a
    p = R.SETS[s]
    t = R.tool(D, L, kind, tuple(sorted(p.items())))
    ae, fz = (D, R.FZ_SLOT * D) if w == "full" else (w * D, R.FZ_SIDE * D)
    quiet = holds = 0
    q_on, err, stop = True, {}, None
    for ap in R.APS:
        if ap > t.flute + 1e-6:
            break
        c = R.cut(t, p, mat, ap, ae, fz)
        if c["stress"] > R.S_WORK or c["power"] > R.P_MAX or c["err"] + 3 * c["scatter"] > 0.15:
            stop = [ap, R.r3(c["err"]), R.r3(c["scatter"]), R.r3(c["stress"])]
            break
        holds = ap
        q_on = q_on and c["scatter"] < R.SCATTER and c["err"] <= 0.10
        if q_on:
            quiet = ap
        err[str(ap)] = [R.r3(c["err"]), R.r3(c["scatter"]), R.r3(c["stress"])]
    return a, {"quiet": quiet, "holds": holds, "by_depth_err_scatter_stress": err, **({} if kind == "tip" else {"stops_at": stop})}


if __name__ == "__main__":
    jobs = [(D, L, s, m, w, "tip") for D in (4, 3, 2) for L in range(10, 46, 5) for s in R.SETS for m in (("7075", "6061") if D == 4 else ("7075",)) for w in ((0.05, 0.025, "full") if D == 4 else (0.05, "full"))]
    jobs += [(4, L, s, m, w, f"long{n}") for n in (11, 16, 20, 26) for L in range(10, 46, 5) for s in R.SETS for m in ("7075", "6061") for w in (0.05, 0.025, "full")]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for (D, L, s, m, w, kind), o in ex.map(one, jobs):
            out[f"D{D} {L} out {m} {w} {s}" + ("" if kind == "tip" else f" flutes {kind[4:]}")] = o
    (R.HERE / "guide.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for D in (4, 3, 2):
        for m in ("7075", "6061") if D == 4 else ("7075",):
            for w in (0.05, 0.025, "full") if D == 4 else (0.05, "full"):
                print(f"\nD{D} {m} width {w}: quiet/holds  nominal hard kind")
                for L in range(10, 46, 5):
                    print(L, *[f"{(o := out[f'D{D} {L} out {m} {w} {s}'])['quiet']}/{o['holds']}" for s in ("nominal", "hard", "kind")])
    for n in (11, 16, 20, 26):
        for m in ("7075", "6061"):
            for w in (0.05, 0.025, "full"):
                print(f"\nD4 {m} width {w}, plain shank, flutes {n}: quiet/holds, stress there, first refused; nominal hard kind")
                for L in range(10, 46, 5):
                    print(L, *[(f"{(o := out[f'D4 {L} out {m} {w} {s} flutes {n}'])['quiet']}/{o['holds']}", o["by_depth_err_scatter_stress"].get(str(o["holds"])), o["stops_at"]) for s in ("nominal", "hard", "kind")])
