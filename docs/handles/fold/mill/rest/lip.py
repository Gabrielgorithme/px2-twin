"""HANDLE-MILL-REST: the hollow corner of the middle's tongue, where its highest stress sits, with larger rounds -> fe.json (CalculiX on Winder).
HANDLE-EASY-MILL's tongue_down solve as it is (its loads, contacts, holds; its key and script read from commit EASY); changed: the round of that corner and of the key's edge that goes in it.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/lip.py 1.6,1.6 [2.1,2.1 ...] [--fine] [--gap]     (tongue's round, key's round)"""
import hashlib
import json
import subprocess
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FOLD, ROOT = HERE.parents[1], HERE.parents[4]
EASY = "a36096c7"
GROOVE = ('K["bar1"][1] + 0.6, 6)', 'K["bar1"][1] + 1.8, 6)')      # HANDLE-EASY-MILL's last change to the key (its groove runs past the round at the first bar's foot), made after that commit
sys.path.insert(0, str(ROOT))


def module(name):
    """a script of HANDLE-EASY-MILL, run as if it lay in its own folder"""
    p = "docs/handles/fold/easy_mill/" + name + ".py"
    m = types.ModuleType(name)
    m.__file__ = str(FOLD / "easy_mill" / (name + ".py"))
    sys.modules[name] = m
    src = subprocess.run(["git", "show", f"{EASY}:{p}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    if name == "easy":
        assert src.count(GROOVE[0]) == 1
        src = src.replace(*GROOVE)
    exec(compile(src, p, "exec"), m.__dict__)
    return m


E = module("easy")
E.OUT = ROOT / "scratch/rest"
E.OUT.mkdir(parents=True, exist_ok=True)
L, D = E.L, E.D


def shape(lip, bar):
    D["lip_root_r"], E.KEY["bar2_low_r"] = lip, bar
    for f in (L._tongue, L.bow_mid):
        f.cache_clear()


def gap():
    """locked: overlap and least gap between the second bar and the tongue; least gap between corner and corner; length of slope both share"""
    from shapely.ops import nearest_points
    bar, t = E.to_key(E.bar2()), L.tongue()
    a, b = L.B + 0 * L.U, None
    loc = lambda p: (np.asarray(p) - L.B) @ np.stack([L.U, L.V], 1)
    pts = [p for ls in [bar.exterior] for p in (ls.interpolate(s).coords[0] for s in np.arange(0, ls.length, 0.02))]
    from shapely.geometry import Point
    uv = np.array([[*loc(p), Point(p).distance(t) * (-1 if t.contains(Point(p)) else 1)] for p in pts])
    low = uv[(uv[:, 1] < 10.4) & (uv[:, 0] < 25.5)]
    touch = low[low[:, 2] < 0.03]
    corner = low[(low[:, 0] < touch[:, 0].min() if len(touch) else 99)]
    return {"overlap_mm2": round(bar.intersection(t).area, 4), "least_gap_mm": round(float(low[:, 2].min()), 3), "slopes_touch_from_u": round(float(touch[:, 0].min()), 2), "to_u": round(float(touch[:, 0].max()), 2),
            "corner_gap_least_mm": round(float(corner[corner[:, 0] < touch[:, 0].min() - 0.3][:, 2].min()), 3)}


def main():
    fine = "--fine" in sys.argv
    pairs = [tuple(float(q) for q in a.split(",")) for a in sys.argv[1:] if not a.startswith("--")]
    for p in pairs:
        shape(*p)
        print(p, gap(), flush=True)
    if "--gap" in sys.argv:
        return
    from tools import fe
    from shapely.geometry import box
    for lip, bar in pairs:
        shape(lip, bar)
        if not getattr(E, "built", None) == bar:
            E.built = bar
            E.write("key")
            (E.OUT / "bow.brep").exists() or E.write("bow")
        S = module("solve")
        S.G.W = S.F.W = E.OUT / ("fe_" + hashlib.sha256((E.OUT / "key.brep").read_bytes() + str(lip).encode()).hexdigest()[:8])
        S.F.W.mkdir(exist_ok=True)
        c = S.tongue(S.G.FINE if fine else 1.0) | {"high_order_optimize": 0, "straighten_bad": True}
        c["name"] = f"rest_tongue_lip{lip}_bar{bar}".replace(".", "p")
        S.F.declare(3300.0 if fine else 1500.0, 9.0 if fine else 6.5)
        r = fe.solve(c, timeout_s=5400.0)
        f = HERE / "fe.json"
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k = f"tongue_down lip {lip} key {bar} crown R60" + " fine" * fine
        out[k] = {"easy_mill": EASY + " + groove", "key": r["key"], "nodes": r["n_nodes"], "max_disp_mm": round(float(r["max_disp"]), 3), "contact_MPa": r.get("peak_cpress") and round(r["peak_cpress"]),
                  "reactions_N": {a: np.round(v).tolist() for a, v in r["reactions"].items()}, "warnings": [str(w)[:260] for w in (r.warnings or [])], "parts": S.F.peaks(r, S.G.PART["tongue"])}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(k, json.dumps(out[k]), flush=True)


if __name__ == "__main__":
    main()
