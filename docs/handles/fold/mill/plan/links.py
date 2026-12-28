"""HANDLE-MILL-PLAN: the links' set-screw holes with the thread's own notch, and how the hole should start at the pin's bore -> fe.json (CalculiX, Winder).
HANDLE-MILL-REST's solve (cross.py: its loads, holds, both holes 30 degrees off the link's line) with another hole:
  smooth     3.0 all through (REST's), here only to compare
  thread     M3 right down to the bore: 2.5 with V grooves, 60 degrees, 0.5 apart, 0.27 deep, root R0.05
  through    the same, the short link's FINAL one: M3 right down to the bore (tapped through, reamed after), so a stock flat screw goes to the floor of the pin's notch. The other hole 3.0 all the way ("thread" left a 0.2 thin lip there)
  tiny       "through" with an M2.5 (drill 2.05, pitch 0.45, start spot 2.7): the long links' FINAL one, tinyma36
  plainNN    the first N.N mm at the bore plain 3.2, thread beyond (can't be cut: the bore's side is only reached through the thread; never solved)
  dogNN      the first N.N mm at the bore only 2.5 (no thread there: a set screw with a 2 mm dog point reaches through), thread beyond. Until 12-28 the final one; a stock M3x4 or M3x5 dog is only 0.75 to 1.0 long (ISO 4028), so it could end before the notch
The V grooves are rings, four of them nearest the bore in the hole where the peak is (PEAK: long link at the bow end, short link at the handle end); farther out, and in the other hole, smooth 3.0.
  ...m       the thread's outer end as he will cut it: a spot 3.2 wide milled first, down to 2.8 from the bore, with a 45 degree edge. Without it the model ended in a 0.1 thin crest beside a 3.0 hole
  ...aNN     both holes NN degrees off the link's line instead of 30. With M3 and dog10 the best angle was 40 (36: 398 MPa, 40: 376, 44: 382; the peak moves from the hole's outer end to the pin's bore)
  ...bR      the edge of hole and bore rounded by R (hundredths of a mm)
Run: python links.py long:dog10 short:dog10 [--mesh] [--fine]"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "rest")]
import cross as C  # noqa: E402

S, occ, fe, F = C.S, C.S.occ, C.fe, C.F
OUT = HERE.parents[4] / "scratch/mill_plan"
PITCH, DEEP, ROOT = 0.5, 0.27, 0.05
CORE, MAJOR, START = 1.25, 1.5, 1.6                                # radii: tap drill, thread, start spot


def thread(kind):
    global PITCH, DEEP, CORE, MAJOR, START
    PITCH, DEEP, CORE, MAJOR, START = (0.45, 0.243, 1.025, 1.25, 1.35) if kind == "tiny" else (0.5, 0.27, 1.25, 1.5, 1.6)


HOW = "side30"
FAR, PEAK = 24.0, {"long": 0, "short": 1}
holes = lambda link: [(np.asarray(c), C.d2(a)) for c, a in C.holes(link, HOW)]      # pin, direction of its screw hole
SPOT = 6.8                                                         # from the pin's middle: where the 3.2 wide start spot ends


def split(how):
    """how without its aNN and m; the angle; is the outer end modelled"""
    how, _, a = how.partition("a")
    return how.removesuffix("m"), a or "30", how.endswith("m")


def parse(how):
    kind, _, b = how.partition("b")
    n = float(kind[-2:]) / 10 if kind[-1].isdigit() else 0.0
    return kind.rstrip("0123456789"), n, float(b or 0) / 100


def groove(s):
    """half section of one V groove at distance s along the hole: (radius, along)"""
    r0 = CORE
    t30, top = np.tan(np.radians(30)), r0 + DEEP
    c = top - ROOT                                                   # middle of the root's round
    a = np.radians(np.linspace(60, -60, 9))
    arc = [(c + ROOT * np.cos(q), s + ROOT * np.sin(q)) for q in a]
    x, z = arc[0]
    w = (z - s) + (x - (r0 - 0.1)) * t30
    return [(r0 - 0.1, s + w), *arc, (r0 - 0.1, s - w)]


def ring(p, w, y, s):
    d = np.array([w[0], 0.0, w[1]])
    o, side = np.array([p[0], y, p[1]]), np.array([0.0, 1.0, 0.0])
    t = [occ.addPoint(*(o + d * a + side * r)) for r, a in groove(s)]
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(t[i], t[(i + 1) % len(t)]) for i in range(len(t))])])
    return [e for e in occ.revolve([(2, f)], *o, *d, 2 * np.pi) if e[0] == 3]


def bar(p, w, y, r, a, b):
    return [(3, occ.addCylinder(p[0] + w[0] * a, y, p[1] + w[1] * a, w[0] * (b - a), 0, w[1] * (b - a), r))]


def bodies(link, how):
    p, q, y, h = C.layout(link)
    (base, _, mouth) = split(how)
    kind, n, brk = parse(base)
    thread(kind)
    f = OUT / f"link_{link}_{how}.step"
    if f.exists():
        return str(f)
    S.begin("link")
    a = C.long_link() if link == "long" else S.short_link(True)
    first = {"plain": 1.6, "dog": 1.25, "thread": 1.25, "through": 1.25, "tiny": 1.025, "smooth": 1.5}[kind]      # "thread": leaves a 0.2 thin lip in the other hole, its 1438 MPa there means nothing
    n = n or 1e-3
    for c, w in holes(link):
        a = S.cut(a, bar(c, w, y, first, 0, 4 + n + 1e-3))
    if brk:
        occ.synchronize()
        pick = []
        for _, t in gmsh.model.getBoundary(gmsh.model.getBoundary(a, oriented=False), combined=False, oriented=False):
            lo, hi = gmsh.model.getParametrizationBounds(1, t)
            m = np.array([gmsh.model.getValue(1, t, [lo[0] + (hi[0] - lo[0]) * k]) for k in (.2, .5, .8)])
            for c, w in holes(link):
                v = m[:, [0, 2]] - c
                along, across = v @ w, np.hypot(v @ [-w[1], w[0]], m[:, 1] - y)
                if np.allclose(across, first, atol=0.01) and np.allclose(np.hypot(*v.T), 4.0, atol=0.01) and along.min() > 0:
                    pick.append(t)
        assert len(pick) >= 2, pick
        a = [e for e in occ.fillet([a[0][1]], sorted(set(pick)), [brk], removeVolume=True) if e[0] == 3]
    for i, (c, w) in enumerate(holes(link)):
        if kind == "smooth" or i != PEAK[link]:
            a = S.cut(a, bar(c, w, y, MAJOR, 0 if kind in ("through", "tiny") else 4 + n, FAR))
            continue
        rows = [4 + n + 0.3 + PITCH * k for k in range(5 if kind in ("through", "tiny") else 4)]
        if mouth:
            rows = [r for r in rows if r < SPOT - 0.2]
            cone = (3, occ.addCone(c[0] + w[0] * (SPOT - 0.35), y, c[1] + w[1] * (SPOT - 0.35), 0.35 * w[0], 0, 0.35 * w[1], CORE, START))
            a = S.cut(a, bar(c, w, y, CORE, 4 + n - 0.1, SPOT), [cone], bar(c, w, y, START, SPOT, FAR))
        else:
            a = S.cut(a, bar(c, w, y, CORE, 4 + n - 0.1, rows[-1] + 0.4), bar(c, w, y, MAJOR, rows[-1] + 0.35, FAR))
        for s in rows:
            a = S.cut(a, ring(c, w, y, s))
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in a]
    k = a[int(np.argmax(v))]
    assert max(v) > 0.999 * sum(v), v
    occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
    occ.synchronize()
    gmsh.write(str(f))
    gmsh.finalize()
    print(link, how, "mm3", round(max(v), 1), flush=True)
    return str(f)


def case(link, how, z):
    far = 1.0 if link == "long" else z                               # long link's second mesh finer at the judged hole only: finer everywhere is over Winder's cap
    k = C.case(link, "side30", far)                                  # REST's loads and holds; its solid is replaced
    p, q, y, h = C.layout(link)
    kind, n, _ = parse(split(how)[0])
    k["geometry"], k["name"] = bodies(link, how), f"plan_link_{link}_{how}"
    (c, w), (c2, w2) = holes(link)[PEAK[link]], holes(link)[1 - PEAK[link]]
    k["refine"] = k["refine"][:4] + [{"at": C.v3(c2 + w2 * 4.0, y), "r": 2.0, "h": 0.35 * far},
                                     {"at": C.v3(c + w * 4.0, y), "r": 2.2, "h": 0.25 * z}, {"at": C.v3(c + w * 5.6, y), "r": 2.2, "h": 0.25 * z}]
    k["curvature"] = 14
    return k


def main():
    z = 0.72 if "--fine" in sys.argv else 1.0
    for a in [a for a in sys.argv[1:] if not a.startswith("--")]:
        link, how = a.split(":")
        global HOW
        HOW = "side" + split(how)[1]
        c = case(link, how, z)
        if "--mesh" in sys.argv:
            from tools.fe import mesh
            from tools.fe.case import normalise
            n = normalise(c)
            print(a, "nodes", len(mesh.build_mesh(n, n["h"], n["refine"])[0].nodes), flush=True)
            continue
        F.declare(250.0, 3.5)
        try:
            r = fe.solve(c, timeout_s=7200.0)
        except fe.FEError as err:
            print(a, "FAILED", str(err)[:1500], flush=True)
            continue
        f = HERE / "fe.json"
        out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        p, (hc, hw) = F.peaks(r, ("link",)), holes(link)[PEAK[link]]
        for t in p["link"]["MPa_at_x_y_z"]:                          # where it is: along that hole from the pin's middle, and beside its axis
            v = np.array([t[1], t[3]]) - hc
            t.append(f"along the hole {v @ np.asarray(hw):.1f}, beside {np.hypot(v @ [-hw[1], hw[0]], t[2] - C.layout(link)[2]):.1f}")
        out[f"link {link} {how}" + " fine" * (z < 1)] = row = {"key": r["key"], "nodes": r["n_nodes"], "pull_N": C.PULL[link], "peaks": p, "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
