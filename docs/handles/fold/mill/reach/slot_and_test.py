"""MILL-REACH: the bow piece's slot in minutes and wall error, and what the test cut should show -> slot.json. Slot sizes from measure_slot.py (bow piece of easy_mill, commits da4a5423 and 9c01dc41). `simulated`, inputs in reach.py.
Every number is the worst over the stick-outs in the way's "out" list (test cut: 1 mm either side) and over the cutter's frequency 10 % lower to 10 % higher (range_table.py).
Run: PYTHONPATH=scratch/pylib C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/slot_and_test.py"""
import json
import math
from concurrent.futures import ProcessPoolExecutor

import range_table as T
import reach as R

W, D = 8.4, 4
WAYS = {"square, from the rear (30.2 deep, drawing of 12-27 17:54)": dict(out=(30.7, 31, 31.5), deep=30.2, area=386.0, wall_len=14.0, arm_h=30.2, arm_l=14.0), "the same, set 32 out": dict(out=(31.5, 32, 32.5), deep=30.2, area=386.0, wall_len=14.0, arm_h=30.2, arm_l=14.0), "tilted, from behind (27.4 deep)": dict(out=(28, 29, 30), deep=27.4, area=332.0, wall_len=16.4, arm_h=27.4, arm_l=16.4), "square, from below (13.9 deep)": dict(out=(15, 16, 17), deep=13.9, area=314.0, wall_len=28.0, arm_h=13.9, arm_l=28.0)}
REAL = 0.6                                                         # share of the programmed feed kept on 2 mm loops (assumed)
AIR = 4000
PUSH_QUIET = 32.0                                                  # N, a rigid cutter's mean push at 0.1 x 11 in 7075 (checked separately): nothing pushes an arm harder in finishing


def arm(w):
    """softest place of a 5 mm arm, as a plain cantilever without the bridge that joins the two (so too soft)"""
    return 3 * 71700 * w["arm_l"] * 5.0 ** 3 / 12 / w["arm_h"] ** 3


def rough(w, s, kind="tip"):
    """loops of 2 mm radius, 0.2 left on each wall; on the inside of such a loop the cutter wraps twice as much as its step says"""
    r = (W - 0.4 - D) / 2
    best = None
    for wrap in (0.1, 0.2, 0.4):
        for ap in R.APS:
            c = T.worst(D, w["out"], kind, s, "7075", ap, wrap, R.FZ_SIDE * D)
            if c is None or not c["holds"]:
                break
            step = wrap * r / (r + D / 2)
            feed = R.FZ_SIDE * D * R.FLUTES * R.RPM
            loop = math.pi * r / feed + math.pi * r / AIR
            layers = math.ceil(w["deep"] / ap)
            mins = layers * (w["area"] / w["deep"] / step) * loop / REAL
            if best is None or mins < best["min"]:
                best = {"side": wrap, "step": round(step, 3), "ap": ap, "layers": layers, "min": round(mins, 1), "wall_err": R.r3(c["err"]), "scatter": R.r3(c["scatter"]), "stress_MPa": R.r3(c["stress"]), "peak_N": R.r3(c["peak"])}
    return best


def walls(w, s, kind="tip"):
    """both walls: passes of 0.1 until 0.1 is left, then two passes, in the highest band that doesn't sing in the first and stays under 800 MPa"""
    for band in (11, 8, 6, 4, 2, 1, 0.5):
        c = T.worst(D, w["out"], kind, s, "7075", band, 0.1, R.FZ_SIDE * D)
        if c is None or not c["holds"]:
            continue
        f = [R.finish(T.rung(D, L, kind, s, ff), R.SETS[s], "7075", band, passes=2) for L in w["out"] for ff in (0.9, 1.0, 1.1)]
        if not any(q["sings"] for q in f):
            n, k = math.ceil(w["deep"] / band), arm(w)
            return {"band": band, "left_after_pass": [max(q["left_after_pass"][i] for q in f) for i in (0, 1)], "second_sings": bool(any(q["scatter"][1] >= R.SCATTER for q in f)), "stress_MPa": R.r3(c["stress"]), "bands": n, "min": round(2 * n * 4 * (w["wall_len"] + 10) / 2000 / REAL, 1), "arm_N_per_mm_at_least": R.r3(k), "arm_gives_at_most": R.r3(PUSH_QUIET / k)}
    return None


def test_cut(a):
    """6061, set within 1 mm; [wall error, scatter, stress] at the exact setting and at worst, for every depth up to the first that doesn't hold"""
    L, s, kind = a
    p = R.SETS[s]
    k = R.tool(D, L, kind, tuple(sorted(p.items()))).k
    q = {"push_10N_at_tip_mm": R.r3(10 / k + 10 / p["k_machine"])}
    for nm, ae, aps in (("side 0.2, 2000 mm/min", 0.2, (0.5, 1, 2, 4, 6, 8, 11)), ("full width, 1000 mm/min", 4, (0.1, 0.2, 0.3, 0.5, 0.7)), ("finish 0.1, 2000 mm/min", 0.1, (4, 8, 11))):
        q[nm] = {}
        for ap in aps:
            c = T.worst(D, (L - 1, L - 0.5, L, L + 0.5, L + 1), kind, s, "6061", ap, ae, T.fz_of(D, ae), stop=False)
            if c is None:
                break
            e = R.cut(T.rung(D, L, kind, s, 1.0), p, "6061", ap, ae, T.fz_of(D, ae))
            q[nm][str(ap)] = {"holds": c["holds"], "exact": [R.r3(e[x]) for x in ("err", "scatter", "stress")], "worst": [R.r3(c[x]) for x in ("err", "scatter", "stress")]}
            if not c["holds"]:
                break
    return a, q


def slot(a):
    n, s, kind = a
    return a, {"rough": rough(WAYS[n], s, kind), "walls": walls(WAYS[n], s, kind)}


if __name__ == "__main__":
    names = list(WAYS)
    js = [(n, s, "tip") for n in names for s in R.SETS] + [(names[0], s, f"long{f}") for f in (8, 10, 12, 16, 20) for s in ("nominal", "hard")] + [(names[1], "nominal", f"long{f}") for f in (8, 10, 12)] + [(names[3], s, "long12") for s in ("nominal", "hard")]
    ts = [(L, s, f"long{f}") for L in (20, 30) for f in (10, 12) for s in R.SETS] + [(L, "nominal", f"long{f}") for L in (20, 30) for f in (13, 15, 16, 17, 19, 20, 21, 23, 26)] + [(L, s, "tip") for L in (20, 30) for s in R.SETS]
    out = {"ways": {n: {"geometry": w} for n, w in WAYS.items()}, "test": {}}
    with ProcessPoolExecutor(4) as ex:
        a, b = [ex.submit(slot, j) for j in js], [ex.submit(test_cut, j) for j in ts]
        for f in b:
            (L, s, kind), o = f.result()
            out["test"][f"{L} out, {s}, {kind}"] = o
            print(L, s, kind, o, flush=True)
        for f in a:
            (n, s, kind), o = f.result()
            out["ways"][n][f"{s}, {kind}"] = o
            print(n, s, kind, o, flush=True)
    (R.HERE / "slot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
