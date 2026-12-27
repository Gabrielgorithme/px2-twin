"""MILL-REACH: the bow piece's slot in minutes and wall error, and what the test cut should show -> slot.json. Slot sizes from measure_slot.py (bow piece of easy_mill, commit da4a5423 and its next version). `simulated`, inputs in reach.py.
Run: PYTHONPATH=scratch/pylib C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/slot_and_test.py"""
import json
import math

import reach as R

W, D = 8.4, 4
WAYS = {"tilted, from behind (27.4 deep)": dict(L=30, deep=27.4, area=332.0, wall_len=16.4, arm_h=27.4, arm_l=16.4), "square, from below (13.9 deep)": dict(L=16, deep=13.9, area=314.0, wall_len=28.0, arm_h=13.9, arm_l=28.0)}
REAL = 0.6                                                         # share of the programmed feed kept on 2 mm loops (assumed)
AIR = 4000


def tool(L, s, kind="tip"):
    return R.tool(D, L, kind, tuple(sorted(R.SETS[s].items())))


def arm(w):
    """softest place of a 5 mm arm, as a plain cantilever without the bridge that joins the two (so too soft)"""
    return 3 * 71700 * w["arm_l"] * 5.0 ** 3 / 12 / w["arm_h"] ** 3


def rough(w, s):
    """loops of 2 mm radius, 0.2 left on each wall; on the inside of such a loop the cutter wraps twice as much as its step says"""
    p, t = R.SETS[s], tool(w["L"], s)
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


def walls(w, s):
    """both walls: 0.2 taken to 0.1, then three passes, in bands as high as the flutes"""
    p, t = R.SETS[s], tool(w["L"], s)
    band = min(11, t.flute)
    f = R.finish(t, p, "7075", band)
    c = R.cut(t, p, "7075", band, 0.1, R.FZ_SLOT * D, rpms=(24000,))
    n = math.ceil(w["deep"] / band)
    k = arm(w)
    return {"band": band, "left_after_pass": f["left_after_pass"], "bands": n, "min": round(2 * n * 4 * (w["wall_len"] + 10) / 1000 / REAL, 1), "push_N": R.r3(c["push"]), "peak_N": R.r3(c["peak"]), "arm_N_per_mm_at_least": R.r3(k), "arm_gives_at_most": R.r3(c["push"] / k)}


def test_cuts():
    o = {}
    for L in (20, 30):
        for s in R.SETS:
            p, t = R.SETS[s], tool(L, s)
            q = {"push_10N_at_tip_mm": R.r3(10 / t.k + 10 / p["k_machine"])}
            for nm, ae, aps, fz in (("side 0.2, 2000 mm/min", 0.2, (0.5, 1, 2, 4, 8, 11), 0.028), ("full width, 1000 mm/min", 4, (0.2, 0.4, 0.7, 1.0), 0.014)):
                q[nm] = {}
                for ap in aps:
                    c = R.cut(t, p, "6061", ap, ae, fz)
                    q[nm][str(ap)] = "sings, stop" if c["stress"] > 1.5 * R.S_WORK else {"wall_err": R.r3(c["err"]), "scatter": R.r3(c["scatter"]), "sings": bool(c["scatter"] >= 0.003)}
            q["finish 0.1, 11 high"] = R.finish(t, p, "6061", 11)["left_after_pass"]
            o[f"{L} out, {s}"] = q
    return o


if __name__ == "__main__":
    out = {"ways": {}, "test": test_cuts()}
    for n, w in WAYS.items():
        out["ways"][n] = {"geometry": w, **{s: {"rough": rough(w, s), "walls": walls(w, s)} for s in R.SETS}}
    (R.HERE / "slot.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
