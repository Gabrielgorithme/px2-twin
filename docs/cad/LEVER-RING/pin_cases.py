"""Contact solves of the crank pin, arm and mid arm eye, old against new, through the shared cache and Winder's queue.
usage: python docs/cad/LEVER-RING/pin_cases.py <kind>:<load>:<qa>:<qm>:<h at the loaded mouths> ...     MODE=mesh only counts nodes"""
import json, math, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
os.environ["PYTHONPATH"] = str(HERE)
import numpy as np
from tools import fe

PIN = dict(name="hardened dowel", E=210000., nu=.3, Sy=1300.)
P, G = np.array([-86.4, 0.]), [(128.538, 13.545), (134.688, 14.345)]       # hinge, hand bar's screws; crank hole at the origin (part frame, shifted)
LOAD = {"stop": (644.2, 166.18, 1), "kick": (2708., 11.82, -1)}             # N on the mid arm, its direction in the arm's frame, 1 pull / -1 push
PLASTIC = {"E": 71700., "nu": .33, "Sy": 460., "plastic": [[460., 0.], [480., .02], [530., .08]], "name": "7075-T6 plastic"}


def case(kind, load, qa=0., qm=0., hm=.25, hg=8., hb=1., plastic=False, scale=1., cu=3):
    F, a, s = LOAD[load]
    F *= scale / 2
    r = math.radians(a)
    c, sn = math.cos(r), math.sin(r)

    def rot(p):
        return p[0] * c + p[1] * sn, -p[0] * sn + p[1] * c
    p, g = rot(P), [rot(q) for q in G]
    m = np.mean(g, 0) - p
    e = np.array([-m[1], m[0]]) / np.hypot(*m)
    H = -(p[1] * s * F) / np.hypot(*m) * e                                  # the hand (kick: the body at the tip) balances the pin force about the hinge
    z, yp = [0, 0, 1], 6.5 - (7.5 if kind == "old" else 6.55)
    sh = s * .0505
    armb = {"body": 0, "box": [[-1.55 - qa, -1.55 - qa, -8.1], [1.55 + qa, 1.55 + qa, yp - .001 if qa else yp + .01]]}
    midb = {"body": 2, "box": [[-1.6 - qm + sh, -1.6 - qm, .051 if qm else .04], [1.6 + qm + sh, 1.6 + qm, 6.49]]}
    mat = PLASTIC if plastic else "7075-T6"
    return dict(name=f"leverring_{kind}_{load}_{'fine' if hm < .25 else 'mid'}{'_plastic' if plastic else ''}{f'_round{qa:g}'.replace('.', 'p') if qa or qm else ''}", geometry={"py": "lever_geo:build", "cache_tag": "geo_v1", "args": dict(kind=kind, angle=a, sign=s, qa=qa, qm=qm)},
                material=[mat, PIN, mat], allowable=460., h=hg, curvature=cu, converge=False, second_order_linear=False, high_order_optimize=0,
                straighten_bad=True, first_inc=.2,
                refine=[dict(at=[0, 0, z0], r=2.0, h=hb) for z0 in (-4., -1.5, 1., 4.)]
                + [dict(at=[s * 1.5, 0, yp - qa / 2], r=.9, h=hm), dict(at=[-s * 1.5, 0, .05 + qm / 2], r=.9, h=hm)],
                fix=[fe.fix(fe.cyl([p[0], p[1], 0], z, 1.525, body=0, tol=.02), "xyz"), fe.fix(fe.plane("z", 2.0, body=0, tol=.02), "z"),
                     fe.fix(fe.plane("z", 6.5, body=1), "yz"), fe.fix(fe.plane("z", 6.5, body=2), "z"), fe.fix(fe.plane("x", 16 + sh, body=2, tol=.01), "y")],
                loads=[fe.force(fe.plane("x", 16 + sh, body=2, tol=.01), [s * F, 0, 0])]
                + [fe.force(fe.cyl([q[0], q[1], 0], z, 1.25, body=0, tol=.02), [float(H[0] / 2), float(H[1] / 2), 0]) for q in g],
                contacts=[fe.contact(fe.cyl([0, 0, 0], z, 1.5, body=1, tol=.02), armb, mu=.1, k=4e5),
                          fe.contact(fe.cyl([0, 0, 0], z, 1.5, body=1, tol=.02), midb, mu=.1, k=4e5)])


def read(r, kind, qa, qm):
    f = r.fields()
    X, b, te, S, vm = f["nodes"], f["body"], f["tets"], f["stress"], f["vm"]
    n = [np.unique(te[b == i]) for i in range(3)]
    rr = np.hypot(X[:, 0], X[:, 1])

    def top(k):
        j = k[vm[k].argmax()]
        return round(float(vm[j])), X[j].round(2).tolist()
    a, p, m = n
    best = (0, 0)
    for y in np.arange(.4, 11, .5):                                         # pin bending: straight-line fit of the axial stress over a slice
        q = p[np.abs(6.5 - X[p, 2] - y) < .3]
        if len(q) > 12:
            c, *_ = np.linalg.lstsq(np.c_[X[q, :2], np.ones(len(q))], S[q, 2], rcond=None)
            best = max(best, (round(1.5 * float(np.hypot(*c[:2]))), round(float(y), 1)))
    out = {"nodes": len(X), "arm at the hole": top(a[rr[a] < 6]), "arm 1 mm off": top(a[(rr[a] > 2.5 + qa) & (rr[a] < 6)]), "mid arm at the hole": top(m[rr[m] < 6]),
           "mid arm 0.8 off": top(m[(rr[m] > 2.4) & (rr[m] < 6)]), "pin bending": best, "pin vM": top(p), "contact peak": round(float(np.nanmax(f["cpress"])))}
    if "peeq" in f:
        out["plastic strain"] = [round(float(np.nanmax(f["peeq"][k])), 5) for k in (a, m)]
    return out


if __name__ == "__main__":
    store = HERE / "pin_results.json"
    for arg in sys.argv[1:]:
        kind, load, qa, qm, hm, *o = arg.split(":")
        qa, qm = float(qa), float(qm)
        c = case(kind, load, qa, qm, float(hm), hb=max(1., 4 * float(hm)), plastic="plastic" in o)
        if os.environ.get("MODE") == "mesh":
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            c = normalise(c)
            k, _ = build_mesh(c, c["h"], c["refine"])
            print(arg, "nodes", len(k.nodes), [(k.nodes[np.unique(k.tets[k.body == i])].min(0).round(2).tolist(), k.nodes[np.unique(k.tets[k.body == i])].max(0).round(2).tolist()) for i in range(3)], flush=True)
            continue
        r = fe.solve(c, quiet=True)
        print(r.summary, flush=True)
        row = {"key": r["key"], **read(r, kind, qa, qm)}
        print(arg, json.dumps(row), flush=True)
        d = json.loads(store.read_text()) if store.exists() else {}
        d[arg] = row
        store.write_text(json.dumps(d, indent=1) + "\n", newline="\n")
