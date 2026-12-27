"""MILL-REACH: depths that hold over a whole range of stick-outs, not only at the length that was calculated -> range.json (REACH.md's tables). `simulated`, inputs in reach.py.
Why: where the cutter's own frequency meets a multiple of the 1200 Hz tooth rate it rings, and the stress jumps without a howl. So every depth is tried at stick-outs 1 mm apart and with the cutter's frequency at 0.90, 0.95, 1.00, 1.05 and 1.10 of the computed one (the collet's tilt is assumed). A depth counts only if it and every smaller one stay under 800 MPa and within 0.15 mm of wall in all of them. The depths that REACH.md plans with (PLAN) are then tried again every 0.5 mm, so the frequencies tried lie about 2 % apart. finish: what a 0.1 pass leaves. test: the test cut, set within 1 mm. slot_and_test.py uses worst() for the slot.
Run: PYTHONPATH=scratch/pylib C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/range_table.py"""
import copy
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor, as_completed

import reach as R

FF = (0.9, 0.95, 1.0, 1.05, 1.1)
LS = range(10, 46)
ROWS = {"10 to 15": (10, 15), "15 to 20": (15, 20), "20 to 25": (20, 25), "25 to 31": (25, 31), "31 to 36": (31, 36), "36 to 45": (36, 45)}
FLUTES = {"8 to 12": (8, 10, 12), "13 to 16": (13, 15, 16), "17 to 20": (17, 19, 20), "21 to 26": (21, 23, 26)}
KINDS = {"slim neck, flutes 11": ("tip",), **{f"plain shank, flutes {c}": tuple(f"long{n}" for n in v) for c, v in FLUTES.items()}}
# mm deep in each row of ROWS; 0 = don't use. 10 to 15: the flutes' length, tried at the depths below it
PLAN = {
    0.2: {"slim neck, flutes 11": (11, 6, 6, 4, 0.5, 0), "8 to 12": (11, 6, 6, 4, 0.3, 0), "13 to 16": (11, 4, 4, 4, 0, 0), "17 to 20": (11, 4, 1, 0, 0, 0), "21 to 26": (11, 4, 0, 0, 0, 0)},
    0.1: {"slim neck, flutes 11": (11, 11, 11, 11, 0.5, 0), "8 to 12": (11, 11, 11, 11, 0.5, 0), "13 to 16": (11, 11, 11, 6, 0, 0), "17 to 20": (11, 8, 0, 0, 0, 0), "21 to 26": (11, 8, 0, 0, 0, 0)},
    4: {"slim neck, flutes 11": (0.7, 0.1, 0, 0, 0, 0), "8 to 12": (0.7, 0.1, 0, 0, 0, 0), "13 to 16": (0.7, 0, 0, 0, 0, 0), "17 to 20": (0.7, 0, 0, 0, 0, 0), "21 to 26": (0.7, 0, 0, 0, 0, 0)},
}
SMALL = {(3, 0.15): (6, 4, 3), (3, 0.075): (8, 8, 6), (3, 3): (0.7, 0, 0), (2, 0.1): (1.5, 0.5, 0), (2, 0.05): (3, 0.5, 0), (2, 2): (0, 0, 0)}   # rows 10 to 15, 15 to 20, 20 to 25
CACHE = R.HERE.parents[4] / "scratch/reach/range"
SRC = hashlib.sha256((R.HERE / "reach.py").read_bytes() + (R.HERE / "chatter_sim.py").read_bytes()).hexdigest()[:8]


def rung(D, L, kind, s, ff):
    """the tool with its own frequency moved by ff, stiffness kept"""
    t = copy.copy(R.tool(D, L, kind, tuple(sorted(R.SETS[s].items()))))
    t.f *= ff
    return t


def worst(D, Ls, kind, s, mat, ap, ae, fz, ffs=FF, stop=True):
    """the worst wall error, noise, stress, power and push over the stick-outs and frequencies; None where the flutes are shorter than the cut"""
    o = {"err": 0.0, "scatter": 0.0, "stress": 0.0, "power": 0.0, "peak": 0.0, "holds": True, "at": None}
    for L in Ls:
        for ff in ffs:
            t = rung(D, L, kind, s, ff)
            if ap > t.flute + 1e-6:
                return None
            c = R.cut(t, R.SETS[s], mat, ap, ae, fz)
            if c["stress"] > o["stress"]:
                o["at"] = [L, ff]
            for q in ("err", "scatter", "stress", "power", "peak"):
                o[q] = max(o[q], c[q])
            o["holds"] = bool(o["holds"] and c["stress"] <= R.S_WORK and c["power"] <= R.P_MAX and c["err"] + 3 * c["scatter"] <= 0.15)
            if stop and not o["holds"]:
                return o
    return o


def fz_of(D, ae):
    return (R.FZ_SLOT if ae == D else R.FZ_SIDE) * D


def canon(kind, L):
    """flutes longer than the reach less 2 are the same cutter as shorter ones"""
    return kind if kind == "tip" else f"long{min(int(kind[4:]), L - 2)}"


def cached(name, f):
    p = CACHE / f"{SRC}_{name}.json"
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(f()), encoding="utf-8", newline="\n")
    return json.loads(p.read_text(encoding="utf-8"))


def ladder(a):
    """one stick-out, read upward to cap: {depth: [err, scatter, stress]} for every depth that holds, and the first refused"""
    D, kind, s, mat, ae, L, cap = a

    def go():
        o = {"holds": 0, "by_depth_err_scatter_stress": {}, "stops_at": None}
        for ap in R.APS:
            w = worst(D, (L,), kind, s, mat, ap, ae, fz_of(D, ae)) if ap <= cap else None
            if w is None:
                break
            v = [R.r3(w["err"]), R.r3(w["scatter"]), R.r3(w["stress"])]
            if not w["holds"]:
                o["stops_at"] = [ap, *v]
                break
            o["holds"] = ap
            o["by_depth_err_scatter_stress"][str(ap)] = v
        return o
    return a, cached("_".join(map(str, a[:6])) + ("" if cap == 99 else f"_to{cap}"), go)


def finish(a):
    """0.1 to take off, in one pass and again at the same setting: what the wall keeps, at most"""
    kind, band, L = a

    def go():
        q = []
        for ff in (0.9, 1.0, 1.1):
            t = rung(4, L, kind, "nominal", ff)
            q.append(R.finish(t, R.NOM, "7075", min(band, t.flute), passes=2))
        return {"left": None if any(f["left_after_pass"] is None for f in q) else [max(f["left_after_pass"][i] for f in q) for i in (0, 1)], "sings": [any(f.get("scatter", [9, 9])[i] >= R.SCATTER for f in q) for i in (0, 1)]}
    return a, cached(f"finish_{kind}_{band}_{L}", go)


def full_jobs():
    j = []
    for L in LS:
        for w in (0.05, 0.025, 1):                                 # 0.2 wide, 0.1 wide, full width on a 4
            j += [(4, canon(f"long{n}", L), "nominal", "7075", w * 4, L) for c in FLUTES.values() for n in c]
            j += [(4, "tip", s, "7075", w * 4, L) for s in ("nominal", "hard")]
            j += [(4, "tip", "nominal", "6061", w * 4, L)]
        j += [(4, canon(f"long{n}", L), "hard", "7075", 0.2, L) for n in FLUTES["8 to 12"]]
        for w in (0.0125, 0.1):
            j += [(4, "tip", "nominal", m, w * 4, L) for m in ("7075", "6061")]
        for D in (3, 2):
            j += [(D, "tip", s, "7075", round(w * D, 4), L) for w in (0.05, 0.025, 1) for s in ("nominal", "hard") if L <= 36]
    for L in (19, 20, 21, 29, 30, 31):                             # test cut in 6061
        j += [(4, canon(f"long{n}", L), "nominal", "6061", w, L) for w in (0.2, 0.1, 4) for c in FLUTES.values() for n in c]
        j += [(4, f"long{n}", s, "6061", w, L) for n in (10, 12) for s in ("hard", "kind") for w in (0.2, 4)]
    return [(*a, 99) for a in dict.fromkeys(j)]


def cells():
    """(table key, D, kinds, width, row, plan depth)"""
    for ae, t in PLAN.items():
        for c, depths in t.items():
            k = KINDS[c if c in KINDS else f"plain shank, flutes {c}"]
            for row, ap in zip(ROWS, depths):
                yield f"D4 {c}, {ae} wide, {row} out", 4, k, ae, row, ap
    for (D, ae), depths in SMALL.items():
        for row, ap in zip(ROWS, depths):
            yield f"D{D} slim neck, {ae} wide, {row} out", D, ("tip",), ae, row, ap


def halves(row):
    a, b = ROWS[row]
    return [x / 2 if x % 2 else x // 2 for x in range(2 * a, 2 * b + 1)]


def check_jobs():
    j = []
    for _, D, kinds, ae, row, ap in cells():
        if ap:
            j += [(D, canon(k, L) if D == 4 else k, "nominal", m, ae, L, ap) for k in kinds for L in halves(row) for m in ("7075", "6061") if m == "7075" or (L == int(L) and D == 4)]
    return list(dict.fromkeys(j))


def canon(kind, L):
    """flutes longer than the reach less 2 are the same cutter as shorter ones"""
    n = L - 2
    return kind if kind == "tip" or int(kind[4:]) <= n else f"long{n if n % 1 else int(n)}"


def run(f, js, ex):
    out = {}
    for i, q in enumerate(as_completed([ex.submit(f, a) for a in js])):
        a, o = q.result()
        out[a] = o
        if i % 100 == 0:
            print(f.__name__, i, len(js), flush=True)
    return out


if __name__ == "__main__":
    fin = [(k, b, L) for k, bs in (("tip", (4, 11)), ("long12", (4, 11)), ("long10", (4, 10))) for b in bs for L in range(13, 32)]
    with ProcessPoolExecutor(4) as ex:
        full, chk, fi = run(ladder, full_jobs(), ex), run(ladder, check_jobs(), ex), run(finish, fin, ex)
    rows, bad = {}, []
    for key, D, kinds, ae, row, ap in cells():
        a, b = ROWS[row]

        def lim(s, m="7075"):
            q = [full.get((D, canon(k, L), s, m, ae, L, 99)) for k in kinds for L in range(a, b + 1)]
            return None if None in q else min(x["holds"] for x in q)
        o = {"plan": ap, "limit": lim("nominal"), "limit_unlucky": lim("hard"), "limit_6061": lim("nominal", "6061") if kinds == ("tip",) else None}
        if ap:
            for m in ("7075", "6061") if D == 4 else ("7075",):
                e = [0, 0, 0]
                for k in kinds:
                    for L in halves(row):
                        q = chk.get((D, canon(k, L) if D == 4 else k, "nominal", m, ae, L, ap))
                        if q is None:
                            continue
                        if q["stops_at"]:
                            bad.append((key, m, k, L, q["stops_at"]))
                            o["limit"] = min(o["limit"], q["holds"])
                        if any(v[1] >= R.SCATTER for v in q["by_depth_err_scatter_stress"].values()):
                            o.setdefault("sings_at", []).append([m, k, L, [d for d, v in q["by_depth_err_scatter_stress"].items() if v[1] >= R.SCATTER]])
                        e = [max(e[i], *(v[i] for v in q["by_depth_err_scatter_stress"].values()), 0) for i in range(3)]
                o[f"{m}_worst_err_scatter_stress"] = e
        rows[key] = o
        print(key, o, flush=True)
    print("REFUSED", len(bad), *bad, sep="\n")
    hold = {}
    for m in ("7075", "6061"):
        for g in (0.05, 0.02):
            for row, (a, b) in ROWS.items():
                best = None
                for ae in (0.05, 0.1, 0.2, 0.4):
                    v = [full[(4, "tip", "nominal", m, ae, L, 99)]["by_depth_err_scatter_stress"] for L in range(a, b + 1)]
                    for ap in R.APS:
                        q = [x.get(str(ap)) for x in v if not (ap > 8 and x is v[0])]
                        if all(x and x[0] <= g and x[1] < R.SCATTER for x in q) and (best is None or ap * ae > best[0] * best[1] + 1e-9):
                            best = [ap, ae]
                hold[f"{m} {g} {row}"] = best
    print(hold)
    left = {f"{k} {b} high {row}": {"left": None if any(fi[(k, b, L)]["left"] is None for L in Ls) else [max(fi[(k, b, L)]["left"][i] for L in Ls) for i in (0, 1)], "sings": [any(fi[(k, b, L)]["sings"][i] for L in Ls) for i in (0, 1)]} for k, b in dict.fromkeys(f[:2] for f in fin) for row, (a, c) in list(ROWS.items())[:4] for Ls in [range(max(a, 13), c + 1)]}
    for k, v in left.items():
        print(k, v)
    out = {"rows": rows, "refused": bad, "holds_wall_slim_neck_depth_x_width": hold, "finishing_0.1_leaves": left, "ladders": {"D{} {} {} {} {} wide {} out".format(*a[:6]): o for a, o in full.items()}}
    txt = json.dumps(out, separators=(",", ":")).replace('},"D', '},\n"D')
    (R.HERE / "range.json").write_text(txt + "\n", encoding="utf-8", newline="\n")
