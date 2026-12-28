"""HANDLE-EASY-CAD: the long link with its handle-end hole as it will be tapped: M2.5 thread from the pin's bore out to OPEN mm from the pin's middle, 3.0 wide beyond, so an ordinary M2.5 hand tap (9 of thread, 2.8 shank) gets through -> link_open.json (CalculiX, the solve PC).
Loads, holds and the thread's notches as HANDLE-MILL-PLAN's links.py (1950 N pull, both holes 36 degrees off the arm); here the notches are in the handle-end hole, the bow-end one is smooth 2.5 (its own peak with the notches: 368 / 362 MPa, plan/fe.json).
Run: python docs/cad/HANDLE-EASY-CAD/link_open.py [--fine] [--mesh]"""
import importlib.util
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("plan_links", HERE.parents[2] / "docs/handles/fold/mill/plan/links.py")
P = importlib.util.module_from_spec(_s)                           # not "links": grip_a has a module of that name
_s.loader.exec_module(P)

C, S, occ, fe, F = P.C, P.S, P.occ, P.fe, P.F
OPEN, R_OPEN = 10.5, 1.5
P.HOW = "side36"
P.PEAK = {"long": 1}                                               # refine at the handle end
END = P.holes("long")


def bodies(link, how):
    p, q, y, h = C.layout("long")
    P.thread("tiny")
    f = P.OUT / f"link_long_open{OPEN * 10:.0f}.step"
    S.begin("link")
    a = C.long_link()
    (c0, w0), (c, w) = END
    a = S.cut(a, P.bar(c0, w0, y, P.MAJOR, 0, P.FAR))
    rows = [4.3 + P.PITCH * k for k in range(5)]
    k = R_OPEN - P.MAJOR
    cone = (3, occ.addCone(c[0] + w[0] * (OPEN - k), y, c[1] + w[1] * (OPEN - k), k * w[0], 0, k * w[1], P.MAJOR, R_OPEN))
    a = S.cut(a, P.bar(c, w, y, P.CORE, 0, rows[-1] + 0.4), P.bar(c, w, y, P.MAJOR, rows[-1] + 0.35, OPEN - k / 2), [cone], P.bar(c, w, y, R_OPEN, OPEN, P.FAR))
    for s in rows:
        a = S.cut(a, P.ring(c, w, y, s))
    occ.synchronize()
    v = [occ.getMass(3, e[1]) for e in a]
    k = a[int(np.argmax(v))]
    assert max(v) > 0.999 * sum(v), v
    occ.remove([e for e in occ.getEntities(3) if e != k], recursive=True)
    occ.synchronize()
    gmsh.write(str(f))
    gmsh.finalize()
    print("mm3", round(max(v), 1), flush=True)
    return str(f)


P.bodies = bodies


def main():
    z = 0.72 if "--fine" in sys.argv else 1.0
    c = P.case("long", "tinyma36", z)
    c["name"] = "easycad_link_open"
    y, (pc, w) = C.layout("long")[2], END[1]
    c["refine"] += [{"at": C.v3(pc + w * OPEN, y), "r": 2.4, "h": 0.35 * z}]
    if "--mesh" in sys.argv:
        from tools.fe import mesh
        from tools.fe.case import normalise
        n = normalise(c)
        print("nodes", len(mesh.build_mesh(n, n["h"], n["refine"])[0].nodes), flush=True)
        return
    F.declare(250.0, 3.5)
    r = fe.solve(c, timeout_s=7200.0)
    fld = r.fields()
    p = F.peaks(r, ("link",))
    row = {"key": r["key"], "nodes": r["n_nodes"], "pull_N": C.PULL["long"], "peaks": p, "warnings": [str(x)[:200] for x in (r.warnings or [])]}
    X, vm = np.asarray(fld["nodes"]), np.asarray(fld["vm"])
    v = X - np.array(C.v3(pc, y))
    along = v[:, [0, 2]] @ w
    near = np.hypot(v[:, [0, 2]] @ [-w[1], w[0]], v[:, 1])
    for n, (lo, hi) in {"thread at the bore": (3.2, 7.0), "smooth stretch": (7.0, OPEN - 0.5), "step to 3.0": (OPEN - 0.5, OPEN + 0.5), "3.0 part to the mouth": (OPEN + 0.5, 20)}.items():
        m = (along > lo) & (along <= hi) & (near < 2.2)
        i = np.flatnonzero(m)[np.argmax(vm[m])]
        row[n] = {"MPa": round(float(vm[i]), 1), "u": round(float(vm[i]) / 460, 2), "at": X[i].round(2).tolist()}
    f = HERE / "link_open.json"
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    out["handle end opened to 3.0 beyond %.1f%s" % (OPEN, " fine" * (z < 1))] = row
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
