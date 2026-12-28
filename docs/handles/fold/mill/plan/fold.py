"""HANDLE-MILL-PLAN: the whole fold once with ALL final parts, and the left half's way off -> fold.json. simulated, exact meshes.
Test: grip_a/swing.py through easy_mill/check.py (47 positions, his bow's parts around it). Parts:
  halves and their walnut   halves.py, cut into the CAD's own triangles
  key, bow piece, M6        easy_mill's final solids
  what HANDLE-MILL-REST changed and adds metal: tongue corner R2.1, its neck 0.5 forward and both key slots longer (reserve.py), long links' notch corners R2.2, long pins 30 long, lever's neck R2.2; clamp heads 1.0 farther out (bones_1)
Changes that only take away (screw holes, shorter threads, middle wood 8.2 thick, 0.5 round the key) are left as drawn: careful side.
Run: python fold.py [fold] [bow] [slide]"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "easy_mill")]
import halves as Q  # noqa: E402

_s = importlib.util.spec_from_file_location("check_easy", HERE.parents[1] / "easy_mill/check.py")
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

import reserve as V  # noqa: E402

W, L, D, A = C.W, C.L, C.D, C.W.A
prism = lambda g, y0, y1, s=1: A.plate(g, y0, y1, s)


def closing(g, r):
    """metal a rounder hollow corner adds"""
    return g.buffer(r, 64).buffer(-r, 64).difference(g).buffer(-1e-3).buffer(1e-3)


def parts():
    N, o = C.parts(True), {}
    for s in ("left", "right"):
        for n, m in ((f"bone {s}", Q.bone(s)), (f"wood {s}", Q.wood(s))):
            old = N[n]
            N[n] = Q.to_fold(m, s)
            if n.startswith("bone"):                               # the CAD's own triangles, untouched, against grip_a's final ones: same place?
                cad = Q.to_fold(Q.solid("HandleBone" + s.capitalize()), s)
                o[f"{n}, CAD against the solved handle, mm3 apart"] = [round((cad - old).volume(), 1), round((old - cad).volume(), 1)]
    was = L.tongue()
    V.apply()
    add, less = L.tongue().difference(was).buffer(-1e-3).buffer(1e-3), was.difference(L.tongue()).buffer(-1e-3).buffer(1e-3)
    o["tongue: corner and neck add / take mm2"] = [round(add.area, 2), round(less.area, 2)]
    N["body middle"] = N["body middle"] + prism(add, -4.0, 4.0) - prism(less, -4.2, 4.2)
    N["key"] = N["key"] - prism(V.eye(), -5, 5)
    for d in np.arange(0.25, 1.51, 0.25):                          # middle wood: 1.5 of air in front of the key's eye
        N["core"] = N["core"] - N["key"].translate((-d * L.U[0], 0.0, -d * L.U[1]))
    ll, lv = closing(L.long_link(), 2.2), closing(L.lever(), 2.2)
    o["long link corners add mm2"], o["lever neck adds mm2"] = round(ll.area, 2), round(lv.area, 2)
    for n, s in (("long link left", 1), ("long link right", -1)):
        N[n] = N[n] + prism(ll, D["long_in"], D["long_out"], s)
    N["lever"] = N["lever"] + prism(lv, 9.4, 12.4)
    for n, c in (("pin B", L.B), ("pin B0", L.B0)):
        N[n] = N[n] + prism(L.circ(c, 4.0), 13.0, 15.0) + prism(L.circ(c, 4.0), 13.0, 15.0, -1)
    for k in (1, 2, 3):
        N[f"clamp screw {k}"] = N[f"clamp screw {k}"].translate([0, 1.0, 0])
    return N, o


def reserve(N):
    """key pushed 0.95 in beyond its drawn place, handle down and folded: what does it meet?"""
    out = {}
    for s in (0, 1):
        for d in (0.0, -0.5, -0.95):
            at = {n: m.transform(np.asarray(W.S.where(W.KIND[n], s, d))[:3, :4]) for n, m in N.items()}
            for a in ("key", "lever", "crank pin"):
                for b in at:
                    if a != b and {a, b} != {"lever", "crank pin"} and W.near(at[a], at[b], 0) and (v := (at[a] ^ at[b]).volume()) > 0.05:
                        out[f"way {s}, in {-d}: {a} / {b}"] = round(v, 2)
    return out


def neck(N):
    """only the one part that got metal where something moves past, the body's middle with its moved neck, against all moving parts through the whole fold (minutes; `fold` checks every pair and takes an hour or more)"""
    T, hit, gap = L.D["travel"], {}, {}
    for s, d in [(0, 0), (1, 0), (0, T), (1, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.r_[0.004, np.linspace(0, 1, 41)[1:-1], 0.996]]:
        for n, m in N.items():
            if W.KIND[n] == "bow" or n == "body middle":
                continue
            q = m.transform(np.asarray(W.S.where(W.KIND[n], s, d))[:3, :4])
            if W.near(q, N["body middle"], 3.0):
                g, v = q.min_gap(N["body middle"], 3.0), (q ^ N["body middle"]).volume()
                if v > hit.get(n, [0.02])[0]:
                    hit[n] = [round(v, 2), round(s, 3), round(d, 2)]
                if g < gap.get(n, [3.0])[0]:
                    gap[n] = [round(g, 3), round(s, 3), round(d, 2)]
    return {"overlap_mm3_at_way_at_pull": hit, "least_gap_mm_at_way_at_pull": gap}


def every_pair(N):
    """check.py's fold with meshes thinned within 0.004 mm (the knurl alone is 1.1 million triangles: untouched it did not finish in 80 min)"""
    import time
    t0, plain, k = time.time(), W.clashes, [0]

    def told(*a, **b):
        r = plain(*a, **b)
        k[0] += 1
        print("position", k[0], [round(float(q), 3) for q in a[1:3]], round(time.time() - t0), "s", r, flush=True)
        return r
    W.clashes = told
    try:
        return {"meshes_thinned_within_mm": 0.004} | C.fold({n: m.simplify(0.004) for n, m in N.items()})
    finally:
        W.clashes = plain


def bow(N):
    E, _ = W.his_bow()
    T = D["travel"]
    poses = [(0, 0.0), (0.0025, T), (0, T)] + [(float(s), min(T, max(L.lift(float(s)), T if s < 0.13 else 0) + 0.05)) for s in np.linspace(0, 1, 41)[1:-1]] + [(1, 0.0)]
    changed = {n: N[n] for n in ("bone left", "bone right", "wood left", "wood right", "key", "bow piece", "long link left", "long link right", "lever", "pin B", "pin B0", "clamp screw 1")}
    bad, gap = W.against_bow(changed, E, poses)
    bones = {n: N[n] for n in ("bone left", "bone right")}
    return {"overlaps_mm3": bad, "least_gaps_mm": gap, "handle_pushed_out_of_place_mm": {str(q): W.touches_when_off(bones, E, q) for q in (0.25, 0.45)}}


def slide(N):
    """folded: left long link, clamp screws, lever's button off; then the left half with walnut, lever, lever pin straight out"""
    E, _ = W.his_bow()
    move = [n for n in ("bone left", "wood left", "lever", "crank pin") if n in N]
    off = [n for n in N if "screw" in n.lower() or n == "long link left"]
    at = {n: m.transform(np.asarray(W.S.where(W.KIND[n], 1, 0))[:3, :4]) for n, m in N.items() if n not in off}
    rest = {n: m for n, m in at.items() if n not in move and n not in ("pin B",)} | E
    out = {"folded, moves": move, "off_first": off + ["pin B"], "stays, among others": ["lever pin", "spacers", "core", "key"]}
    worst = {}
    for k in range(61):
        for n in move:
            q = at[n].translate([0, 0.5 * k, 0])
            for r, m in rest.items():
                if W.near(q, m, 0) and (v := (q ^ m).volume()) > 0.05 and v > worst.get(f"{n} / {r}", [0])[0]:
                    worst[f"{n} / {r}"] = [round(v, 2), 0.5 * k]
    return out | {"worst_overlap_mm3_at_mm_out": worst}


if __name__ == "__main__":
    f = HERE / "fold.json"
    o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"label": "simulated, exact meshes"}
    N, o["parts"] = parts()
    print(json.dumps(o["parts"]), {n: round(m.volume()) for n, m in N.items()}, flush=True)
    C.MOVES |= {n: ("bow piece", "short link", "long link left", "long link right", "body left", "body middle", "body right", "cheek left", "cheek right", "M6 left", "M6 right", "M6 middle") for n in ("bone left", "bone right")}
    C.MOVES |= {"lever": ("bone left", "wood left", "long link left", "key"), "long link left": ("body left", "cheek left", "key"), "long link right": ("body right", "cheek right", "key"), "pin B": ("cheek left", "cheek right", "body left", "body right"), "pin B0": ("bone left", "bone right", "wood left", "wood right")}
    C.MOVES = {a: tuple(b for b in bs if b in N) for a, bs in C.MOVES.items() if a in N}
    for w in sys.argv[1:] or ("reserve", "neck", "bow", "slide", "fold"):
        o[w] = {"fold": every_pair, "bow": bow, "slide": slide, "reserve": reserve, "neck": neck}[w](N)
        print(w, json.dumps(o[w], indent=1), flush=True)
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
