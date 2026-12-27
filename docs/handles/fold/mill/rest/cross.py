"""HANDLE-MILL-REST: the links with their set-screw holes, which no earlier solve had -> fe.json (CalculiX on Winder).
The link alone; each pin presses on its half of the bore (cosine), no help from screw or glue; pulled along its own line by the largest knock, or pushed (:push). Forces: option 6 loads.py with grip_a's raised toe (`pull.py`), folded: long 1950 N pull, 2016 push each; short 3670 pull, 3568 push.
Rows with pull_N 1700 and 3111 were solved with the lower toe of option 6 (a mistake, found 12-27): the solve is linear, so their stresses scale with the force.
The hole is the M3's full 3.0; the thread's own notch is not in it. Holes: none | drawn | sideN (both screws of a link parallel, N degrees off its line; no number: 45).
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/cross.py long:drawn short:side155 short:side155:push ... [--fine]"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[4]), str(HERE.parents[1] / "grip_a")]
import grip_a as GA  # noqa: E402,F401  first: the raised handle's sizes
import bodies as S  # noqa: E402
from links import A0, B0, A, B, D  # noqa: E402
from tools import fe  # noqa: E402

_s = importlib.util.spec_from_file_location("fe_option6", HERE.parents[1] / "option6" / "fe.py")
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

OUT = HERE.parents[4] / "scratch/rest"
PULL, PUSH = {"long": 1950.0, "short": 3670.0}, {"long": 2016.0, "short": 3568.0}
deg = lambda p, q: math.degrees(math.atan2(*(np.asarray(p) - q)[::-1]))
d2 = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
v3 = lambda p, y: [float(p[0]), float(y), float(p[1])]


def layout(link):
    """bow pin, handle pin, y of the middle, half thickness"""
    return (B0, B, (D["long_in"] + D["long_out"]) / 2, 2.5) if link == "long" else (A0, A, 0.0, 4.0)


def holes(link, how):
    """[(pin, direction)]"""
    p, q, _, _ = layout(link)
    t = deg(p, q)
    if how == "none":
        return []
    if how == "drawn":
        return [(p, 123.4), (q, 33.0)] if link == "long" else [(p, t + 1.5), (q, t + 181.5)]
    s = float(how[4:] or 45)
    return [(p, t + s), (q, t + s)]


def bodies(link, how):
    p, q, y, h = layout(link)
    f = OUT / f"cross_{link}_{how}.step"
    S.begin("cross")
    a = S.long_link(True) if link == "long" else S.short_link(True)
    a = S.cut(a, *[S.grub(c, w, y, 9, 24.0) for c, w in holes(link, how)])
    S.occ.synchronize()
    b = a
    assert len(b) == 1, len(b)
    S.occ.remove([e for e in S.occ.getEntities(3) if e not in b], recursive=True)
    S.occ.synchronize()
    gmsh.write(str(f))
    gmsh.finalize()
    return str(f)


def case(link, how, z, push=False):
    p, q, y, h = layout(link)
    u = d2(deg(p, q))
    N = -PUSH[link] if push else PULL[link]
    bore = lambda c: fe.cyl(v3(c, y), [0, 1, 0], 4.0, tol=0.05)
    loads = [fe.bearing(bore(p), (N * np.array(v3(u, 0))).tolist()), fe.bearing(bore(q), (-N * np.array(v3(u, 0))).tolist())]
    m, w = (np.asarray(p) + q) / 2, d2(deg(p, q) + 90)
    fix = fe.stabilize_321(v3(m, y + h), v3(m + u * 4.0, y + h), v3(m + w * 4.0, y + h))
    ref = [{"at": v3(np.asarray(c), y + s * h * .6), "r": 5.5, "h": 0.55 * z} for c in (p, q) for s in (1, -1)]
    ref += [{"at": v3(np.asarray(c) + d2(w1) * r, y), "r": 2.0, "h": 0.3 * z} for c, w1 in holes(link, how) for r in (4.0, 6.0)]
    return dict(name=f"rest_cross_{link}_{how}" + "_push" * push, geometry=bodies(link, how), material="7075-T6", fix=fix, loads=loads, h=1.8 * z, curvature=10, refine=ref, converge=False, high_order_optimize=0, straighten_bad=True)


def main():
    z = 0.72 if "--fine" in sys.argv else 1.0
    for a in [a for a in sys.argv[1:] if not a.startswith("--")]:
        link, how, *way = a.split(":")
        c = case(link, how, z, bool(way))
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            n = normalise(c)
            m, _ = mesh.build_mesh(n, n["h"], n["refine"])
            print(a, "nodes", len(m.nodes), flush=True)
            continue
        try:
            F.declare(200.0, 2.5)
            r = fe.solve(c, timeout_s=3000.0)
        except fe.FEError as err:
            print(a, "FAILED", str(err)[:1500], flush=True)
            continue
        f = HERE / "fe.json"
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        out[f"{link} link, holes {how}" + " push" * bool(way) + ", raised toe" + " fine" * (z < 1)] = row = {"key": r["key"], "nodes": r["n_nodes"], ("push_N" if way else "pull_N"): (PUSH if way else PULL)[link], "peaks": F.peaks(r, ("link",)), "warnings": [str(w)[:260] for w in (r.warnings or [])]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
