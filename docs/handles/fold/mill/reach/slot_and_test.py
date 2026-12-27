"""MILL-REACH: the bow piece's slot in minutes and wall error, and what the test cut should show -> slot.json. Slot sizes from measure_slot.py (bow piece of easy_mill, commits da4a5423 and 9c01dc41). `simulated`, inputs in reach.py.
Run: PYTHONPATH=scratch/pylib C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/slot_and_test.py"""
import json
import math

import reach as R

W, D = 8.4, 4
WAYS = {"square, from the rear (30.2 deep, drawing of 12-27 17:54)": dict(L=32, deep=30.2, area=386.0, wall_len=14.0, arm_h=30.2, arm_l=14.0), "tilted, from behind (27.4 deep)": dict(L=30, deep=27.4, area=332.0, wall_len=16.4, arm_h=27.4, arm_l=16.4), "square, from below (13.9 deep)": dict(L=16, deep=13.9, area=314.0, wall_len=28.0, arm_h=13.9, arm_l=28.0)}
REAL = 0.6                                                         # share of the programmed feed kept on 2 mm loops (assumed)
AIR = 4000
PUSH_QUIET = 32.0                                                  # N, a rigid cutter's mean push at 0.1 x 11 in 7075 (checked separately): nothing pushes an arm harder in finishing


def tool(L, s, kind="tip"):
    return R.tool(D, L, kind, tuple(sorted(R.SETS[s].items())))


def arm(w):
    """softest place of a 5 mm arm, as a plain cantilever without the bridge that joins the two (so too soft)"""
    return 3 * 71700 * w["arm_l"] * 5.0 ** 3 / 12 / w["arm_h"] ** 3


def rough(w, s, kind="tip"):
    """loops of 2 mm radius, 0.2 left on each wall; on the inside of such a loop the cutter wraps twice as much as its step says"""
    p, t = R.SETS[s], tool(w["L"], s, kind)
    r = (W - 0.4 - D) / 2
    best = None
    for wrap in (0.1, 0.2, 0.4):
        for ap in R.APS:
            if ap > t.flute:
                break
            c = R.cut(t, p, "7075", ap, wrap, R.FZ_SIDE * D)
            if c["stress"] > R.S_WORK or c["err"] + 3 * c["scatter"] > 0.15 or c["power"] > R.P_MAX:
                break
            step = wrap * r / (r + D / 2)
            loop = math.pi * r / c["feed"] + math.pi * r / AIR
            layers = math.ceil(w["deep"] / ap)
            mins = layers * (w["area"] / w["deep"] / step) * loop / REAL
            if best is None or mins < best["min"]:
                best = {"side": wrap, "step": round(step, 3), "ap": ap, "layers": layers, "min": round(mins, 1), "wall_err": R.r3(c["err"]), "stress_MPa": R.r3(c["stress"]), "peak_N": R.r3(c["peak"])}
    return best


def walls(w, s, left_by_rough):
    """both walls: passes of 0.1 until 0.1 is left, then three passes, in the highest band that doesn't sing"""
    p, t = R.SETS[s], tool(w["L"], s)
    for band in (11, 8, 6, 4, 2, 1):
        f = R.finish(t, p, "7075", band)
        if not f["sings"]:
            break
    c = R.cut(t, p, "7075", band, 0.1, R.FZ_SIDE * D)
    n = math.ceil(w["deep"] / band)
    passes = math.ceil((0.2 + left_by_rough - 0.1) / 0.1) + 3
    k = arm(w)
    return {"band": band, **{q: f.get(q) for q in ("left_after_pass", "scatter", "over", "sings")}, "bands": n, "passes": passes, "min": round(2 * n * passes * (w["wall_len"] + 10) / 2000 / REAL, 1), "push_N": c["push"] and R.r3(c["push"]), "arm_N_per_mm_at_least": R.r3(k), "arm_gives_at_most": R.r3(PUSH_QUIET / k)}


def test_cuts(kind="tip"):
    """stress_MPa beside every cut; over_800: don't make this one"""
    o = {}
    for L in (20, 30):
        for s in R.SETS:
            p, t = R.SETS[s], tool(L, s, kind)
            q = {"push_10N_at_tip_mm": R.r3(10 / t.k + 10 / p["k_machine"])}
            for nm, ae, aps, fz in (("side 0.2, 2000 mm/min", 0.2, (0.5, 1, 2, 4, 8, 11), 0.028), ("full width, 1000 mm/min", 4, (0.2, 0.4, 0.7, 1.0), 0.014)):
                q[nm] = {}
                for ap in aps:
                    c = R.cut(t, p, "6061", ap, ae, fz)
                    q[nm][str(ap)] = "sings, stop" if c["stress"] > 1.5 * R.S_WORK and c["scatter"] >= R.SCATTER else {"wall_err": R.r3(c["err"]), "scatter": R.r3(c["scatter"]), "sings": bool(c["scatter"] >= R.SCATTER), "stress_MPa": R.r3(c["stress"]), "over_800": bool(c["stress"] > R.S_WORK)}
            q["finish 0.1, 11 high"] = R.finish(t, p, "6061", 11)
            q["finish stress_MPa"] = R.r3(R.cut(t, p, "6061", 11, 0.1, 0.028)["stress"])
            o[f"{L} out, {s}"] = q
    return o


if __name__ == "__main__":
    out = {"ways": {}, "test": test_cuts(), "test, plain shank, flutes 26": test_cuts("long26"), "test, plain shank, flutes 16": test_cuts("long16")}
    for n, w in WAYS.items():
        out["ways"][n] = {"geometry": w, **{s: {"rough": (r := rough(w, s)), "walls": walls(w, s, r["wall_err"])} for s in R.SETS}, "rough, plain 4 mm shank": {f"flutes {n}": {s: rough(w, s, f"long{n}") for s in R.SETS} for n in (8, 11, 16, 20, 26)}}
    (R.HERE / "slot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
