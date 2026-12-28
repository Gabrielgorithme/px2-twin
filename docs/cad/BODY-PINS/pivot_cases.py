"""Contact solves of the lever pivot in the arm's hub, today's through hole against a closed one.
    python docs/cad/BODY-PINS/pivot_cases.py old:kick:0:0.3 closed:kick:0:0.3 ...      kind:load:round of the mouth:element at the mouth      MODE=mesh counts nodes"""
import json, math, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
os.environ["PYTHONPATH"] = str(HERE)
import numpy as np
from pivot_geo import BAR, TURN, rot
from tools import fe

PIN = dict(name="hardened dowel", E=210000., nu=.3, Sy=1300.)
LOAD = {"stop": (644.2, 166.18, 1), "kick": (2708., 11.82, -1)}     # N of the mid arm on the crank, both arms, its direction in the arm's frame (LEVER-RING)
KIND = {"old": (0., 16.5), "closed": (1.0, 15.7)}
PLASTIC = {"E": 71700., "nu": .33, "Sy": 460., "plastic": [[460., 0.], [480., .02], [530., .08]], "name": "7075-T6 plastic"}


def forces(load):
    F, a, s = LOAD[load]
    a = math.radians(a) + TURN
    f = np.array([s * F / 2 * math.cos(a), s * F / 2 * math.sin(a)])
    c, m = np.array(rot((86.4, 0))), np.hypot(*np.mean(BAR, 0))
    H = np.array([0, -(c[0] * f[1] - c[1] * f[0]) / m])               # hand (kick: the body at the tip) balances the moment about the hinge
    return f, H


def case(kind, load, q, hm, plastic=False):
    f, H = forces(load)
    net = f + H
    push = math.atan2(net[1], net[0])
    fl, pe = KIND[kind]
    d = -np.array([math.cos(push), math.sin(push)])                   # side of the arm's hole that is loaded
    sh = .029 * -d
    zm = -6.1 - q / 2
    arm = {"body": 0, "box": [[sh[0] - 1.55 - q, sh[1] - 1.55 - q, -10.45 + (fl + .04 if fl else 0)], [sh[0] + 1.55 + q, sh[1] + 1.55 + q, -6.101 if q else -6.09]]}
    plate = {"body": 2, "box": [[-1.55, -1.55, -6.01], [1.55, 1.55, 3.01]]}
    c = np.array(rot((86.4, 0))) + sh
    z = [0, 0, 1]
    mat = PLASTIC if plastic else "7075-T6"
    return dict(name=f"bodypins_pivot_{kind}_{load}_{str(hm).replace('.', 'p')}{'_plastic' if plastic else ''}" + (f"_q{q:g}".replace(".", "p") if q else ""),
                geometry={"py": "pivot_geo:build", "cache_tag": "v1", "args": dict(floor=fl, pin_end=pe, q=q, push=push)},
                material=[mat, PIN, mat], allowable=460., h=8., curvature=3, converge=False, second_order_linear=False, high_order_optimize=0, straighten_bad=True, first_inc=.2,
                refine=[dict(at=[0, 0, z0], r=2.0, h=max(.8, 3 * hm)) for z0 in (-9., -7., -5., -2.)]
                + [dict(at=[float(d[0] * 1.5), float(d[1] * 1.5), zm], r=.9, h=hm)],
                fix=[fe.fix(fe.cyl([0, 0, 0], z, 9.0, body=2, tol=.02), "xyz"), fe.fix(fe.plane("z", 6.5, body=1), "z"),
                     fe.fix(fe.plane("z", 2.0, body=0, tol=.02), "z")] + [fe.fix(fe.cyl([*(np.array(rot(b)) + sh), 0], z, 1.25, body=0, tol=.02), "y") for b in BAR],
                loads=[fe.force(fe.cyl([*c, 0], z, 1.5, body=0, tol=.02), [float(f[0]), float(f[1]), 0])],
                contacts=[fe.contact(fe.cyl([*(sh * .12), 0], z, 1.5, body=1, tol=.02), arm, mu=.1, k=4e5),
                          fe.contact(fe.cyl([*(sh * .12), 0], z, 1.5, body=1, tol=.02), plate, mu=.1, k=4e5)])


def read(r, q):
    f = r.fields()
    X, b, te, S, vm = f["nodes"], f["body"], f["tets"], f["stress"], f["vm"]
    a, p, m = [np.unique(te[b == i]) for i in range(3)]
    rr = np.hypot(X[:, 0], X[:, 1])

    def top(k):
        j = k[vm[k].argmax()]
        return round(float(vm[j])), X[j].round(2).tolist()
    best = (0, 0)
    for z in np.arange(-9.5, 3, .25):
        k = p[np.abs(X[p, 2] - z) < .3]
        if len(k) > 12:
            c, *_ = np.linalg.lstsq(np.c_[X[k, :2], np.ones(len(k))], S[k, 2], rcond=None)
            best = max(best, (round(1.5 * float(np.hypot(*c[:2]))), round(float(6.5 - z), 2)))
    hub = a[rr[a] < 6]
    out = {"nodes": len(X), "arm at the hole": top(hub), "arm 1 mm off the hole": top(hub[rr[hub] > 2.55]), "arm floor": top(hub[(X[hub, 2] < -9.39)]),
           "pin bending, at |y|": best, "plate at its hole": top(m[rr[m] < 5]), "contact peak": round(float(np.nanmax(f["cpress"])))}
    if "peeq" in f:
        out["plastic strain in the arm"] = round(float(np.nanmax(f["peeq"][a])), 5)
    return out


if __name__ == "__main__":
    store = HERE / "pivot_results.json"
    for arg in sys.argv[1:]:
        kind, load, q, hm, *o = arg.split(":")
        c = case(kind, load, float(q), float(hm), "plastic" in o)
        if os.environ.get("MODE") == "mesh":
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            c = normalise(c)
            k, _ = build_mesh(c, c["h"], c["refine"])
            print(arg, forces(load), "nodes", len(k.nodes), [(k.nodes[np.unique(k.tets[k.body == i])].min(0).round(2).tolist(), k.nodes[np.unique(k.tets[k.body == i])].max(0).round(2).tolist()) for i in range(3)], flush=True)
            continue
        r = fe.solve(c, quiet=True)
        print(r.summary, flush=True)
        row = {"key": r["key"], **read(r, float(q))}
        print(arg, json.dumps(row), flush=True)
        d = json.loads(store.read_text()) if store.exists() else {}
        d[arg] = row
        store.write_text(json.dumps(d, indent=1) + "\n", newline="\n")
