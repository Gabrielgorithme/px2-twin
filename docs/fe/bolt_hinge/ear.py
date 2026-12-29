"""BOLT-HINGE: the bracket's ear (EAR-AND-NECK's shape) under a push on the hinge at the arm's middle, 5.0 mm out of the ear's face.

    python -m docs.fe.bolt_hinge.ear give <d>:<h> ...                       how much the ear gives, 100 N in x and in z -> give.json
    python -m docs.fe.bolt_hinge.ear hold <d>:<x N>:<z N>:<h> ...           stress in the ear with a steel screw in its hole -> hold.json; <h>t: held by a thread
`d` the pin's diameter (its hole in the ear). Bonded stub of 5052 for the ear's give only (linear; its own bending is not used). Holds: ear.py's two countersinks,
no block under the plate (a little softer than real).
hold, <h>t: the screw's thread holds on both sides and against tilting (one mesh through steel and ear at the mean thread diameter).
hold, <h>: a smooth pin, or a thread with play: a plain steel cylinder of diameter d (thread's mean: M2 1.740, M3 2.675; a pin its own), no gap, one-way contact, friction 0.15: only one side
of the hole pushes, where a real thread holds on both: high side. The hole's own rim is a contact edge, read 0.3 mm off it. mm, N, MPa, part frame (x forward, z up). Simulated, elastic."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.fe.fewer_screws import ear as E
from tools import fe

HERE = Path(__file__).resolve().parent
HX, HZ = E.HINGE


def build(gmsh, d, tip=1.5):
    o = gmsh.model.occ
    b = E.shape(gmsh, -5.0, 0.0)
    o.fuse(b, [(3, o.addCylinder(HX, -7.5, HZ, 0, 7.5 + tip, 0, d / 2))])
    o.synchronize()


def case(d, h, F):
    hold = [fe.fix({"box": [[x - 3.25, y - 3.25, 0.84], [x + 3.25, y + 3.25, 2.49]], "body": 0, "cyl": [[x, y, 0], [0, 0, 1], 2.4], "tol": 0.82}, "xyz") for x, y in ((0.0, 0.0), (E.X2, 0.0))]
    return dict(name=f"HINGE_give_{d:g}_{'x' if F[0] else 'z'}".replace(".", "p"), geometry={"py": "docs.fe.bolt_hinge.ear:build", "args": {"d": d}, "cache_tag": "v1"},
                material=dict(name="5052-H32", E=70300.0, nu=0.33, Sy=E.SY), h=1.6, curvature=10, converge=False, high_order_optimize=0, straighten_bad=True, fix=hold,
                loads=[fe.force({"box": [[HX - d, -1.55, HZ - d], [HX + d, 1.55, HZ + d]], "cyl": [[HX, 0, HZ], [0, 1, 0], d / 2], "tol": 0.05}, list(F))],
                refine=[dict(at=[HX, y, HZ], r=3.5, h=h) for y in (-6.25, -4, 0)] + [dict(at=[x, -4.5, 2.5], r=3.5, h=h * 1.4) for x in np.arange(-4.5, E.FRONT, 2.5)])


def at_face(f):
    """Move and turn of the stub's cross-section at the ear's outer face y -5 (least squares over the nodes within 0.6 mm)."""
    X, u = f["nodes"], f["disp"]
    k = (np.hypot(X[:, 0] - HX, X[:, 2] - HZ) < 1.05) & (np.abs(X[:, 1] + 5) < 0.6)
    G = np.zeros((3 * k.sum(), 6))
    p = X[k] - (HX, -5.0, HZ)
    for a in range(3):
        G[a::3, a] = 1
    G[0::3, 4], G[0::3, 5] = p[:, 2], -p[:, 1]
    G[1::3, 3], G[1::3, 5] = -p[:, 2], p[:, 0]
    G[2::3, 3], G[2::3, 4] = p[:, 1], -p[:, 0]
    return np.linalg.lstsq(G, u[k].ravel(), rcond=None)[0]                 # ux uy uz, turns about x y z


def build_hold(gmsh, d, hole, thread=False):
    o = gmsh.model.occ
    b = E.shape(gmsh, -5.0, 0.0)
    if hole > 1.6:
        b, _ = o.cut(b, [(3, o.addCylinder(HX, -9, HZ, 0, 5, 0, hole / 2))])
    pin = [(3, o.addCylinder(HX, -8.0, HZ, 0, 9.5, 0, hole / 2))]
    if thread:                                                       # one mesh through both: the thread holds on both sides
        o.fragment(b, pin)
    o.synchronize()


def hold_case(d, F, h, thread=False):
    c = case(d, h, (1.0, 0, 0))
    ring = {"cyl": [[HX, 0, HZ], [0, 1, 0], d / 2], "tol": 0.05}
    inside = {"box": [[HX - d, -7.55, HZ - d], [HX + d, -4.95, HZ + d]]}
    out = {"box": [[HX - d, -1.55, HZ - d], [HX + d, 1.55, HZ + d]]}
    c.update(name=f"HINGE_hold_{d:g}_{F[0]:g}_{F[1]:g}_{h:g}".replace(".", "p").replace("-", "m"), geometry={"py": "docs.fe.bolt_hinge.ear:build_hold", "args": {"d": d, "hole": d}, "cache_tag": "v1"},
             material=[c["material"], "steel"], loads=[fe.force(ring | out | {"body": 1}, [F[0], 0.0, F[1]])],
             contacts=[fe.contact(ring | inside | {"body": 0}, ring | {"body": 1}, 0.15)],
             fix=c["fix"] + [fe.stabilize([HX, -8.0, HZ], "y", body=1)])
    if thread:
        c.update(name=c["name"].replace("hold", "thread"), contacts=[], fix=c["fix"][:2])
        c["geometry"]["args"]["thread"] = True
    c["refine"] = [dict(at=[HX, y, HZ], r=2.6, h=h) for y in (-7, -5.5)] + [dict(at=[E.SPRING[0], y, E.SPRING[1]], r=1.8, h=h) for y in (-7, -5.5)] + [dict(at=[x, -4.5, 2.5], r=3.5, h=0.8) for x in np.arange(-4.5, E.FRONT, 2.5)]
    return c


def hold(args):
    p = HERE / "hold.json"
    for a in args:
        *v, h = a.split(":")
        d, fx, fz = map(float, v)
        r = fe.solve(hold_case(d, (fx, fz), float(h.rstrip("t")), h.endswith("t")), where="local", quiet=True, timeout_s=1500)
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        n = np.unique(f["tets"][f["body"] == 0])
        q = X[n]
        rh, rs = np.hypot(q[:, 0] - HX, q[:, 2] - HZ), np.hypot(q[:, 0] - E.SPRING[0], q[:, 2] - E.SPRING[1])
        heads = np.min([np.hypot(q[:, 0] - x, q[:, 1]) for x in (0, E.X2)], 0)
        up = q[:, 2] > 5.0
        zones = {"hinge hole, its edge": rh < d / 2 + 0.02, "hinge hole, 0.3 off": up & (rh > d / 2 + 0.3), "spring hole's rim": rs < 0.62, "bend and plate, 0.5 off the heads": ~up & ((heads > 3.7) | (q[:, 2] > 2.6))}
        row = dict(key=r["key"], label="simulated, elastic", nodes=int(len(X)))
        for w, m in zones.items():
            i = n[m][np.argmax(vm[n[m]])]
            row[w] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / E.SY), 2), at=X[i].round(2).tolist())
        s = f["disp"][np.unique(f["tets"][f["body"] == 1])]
        sx = X[np.unique(f["tets"][f["body"] == 1])]
        row["screw_moves_at_arm_um"] = (s[np.abs(sx[:, 1]) < 0.6].mean(0) * 1e3).round(1).tolist()
        row["warnings"] = r["warnings"][:3]
        out = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        out[a] = row
        p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row), flush=True)


def give(args):
    out = json.loads((HERE / "give.json").read_text(encoding="utf-8")) if (HERE / "give.json").exists() else {}
    for a in args:
        d, h = map(float, a.split(":"))
        row = {}
        for w, F in (("x", (100.0, 0, 0)), ("z", (0, 0, 100.0))):
            r = fe.solve(case(d, h, F), where="local", quiet=True, timeout_s=1500)
            f = r.fields()
            g = at_face(f)
            tip = g[:3] + np.cross(g[3:], (0, 5.0, 0))
            row[w] = dict(key=r["key"], face_move_um=(g[:3] * 1e3).round(2).tolist(), face_turn_mrad=(g[3:] * 1e3).round(3).tolist(), arm_place_um_per_100N=(tip * 1e3).round(2).tolist(), nodes=len(f["nodes"]))
        out[a] = row
        print(a, row, flush=True)
        (HERE / "give.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"give": give, "hold": hold}[sys.argv[1]](sys.argv[2:])
