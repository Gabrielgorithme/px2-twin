"""DRYFIRE-PARTS-CAD: the three spots the audits asked a second mesh for, as submodels of the drawn arm.

Each is a block of the CAD export round one spot; its cut faces take the displacement of the whole contact solve (tools.fe fix_field), so
the spot can be meshed three times finer than in that solve. Two densities each.

    python -m docs.dryfire.parts.drawn_sub [global case, default drawn]     -> drawn_sub.json"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import drawn as DR
from docs.dryfire.parts import geom as G
from docs.dryfire.parts import tens as T
from tools.fe.case import settings

CACHE = Path(settings()["cache"])

SPOTS = {"rear": ([-219.3, 12.7, 23.0], [-224.3, 6.0, -213.0, 19.0]), "pocket": ([-202.5, 3.25, 18.9], [-208.5, G.Y_SYM, -196.5, 9.0]),
         "front": ([-191.1, 21.95, 19.0], [-197.0, 15.5, -185.9, 25.5])}


def build(gmsh, box, sha=""):
    w = DR.wing(gmsh)
    occ = gmsh.model.occ
    x0, y0, x1, y1 = box
    w, _ = occ.intersect(w, [(3, occ.addBox(x0, y0, 0, x1 - x0, y1 - y0, 40))])
    occ.synchronize()
    G.tidy(gmsh, w)
    if len(w) != 1:
        raise RuntimeError(f"{len(w)} pieces")


def cuts(box):
    """The box planes the block really has a face on."""
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        build(gmsh, box)
        out = set()
        for _, t in gmsh.model.getEntities(2):
            b = gmsh.model.getBoundingBox(2, t)
            for i, a in enumerate("xy"):
                for v in (box[i], box[i + 2]):
                    if abs(b[i] - v) < 1e-4 and abs(b[i + 3] - v) < 1e-4:
                        out.add((a, v))
        return sorted(out)
    finally:
        gmsh.finalize()


def main(name="drawn"):
    from tools import fe
    key = json.loads((DR.HERE / "drawn.json").read_text(encoding="utf-8"))[name]["key"]
    g = dict(np.load(CACHE / key / "fields.npz"))
    sha = hashlib.sha256(DR.STEP.read_bytes()).hexdigest()[:16]
    out = DR.HERE / "drawn_sub.json"
    res = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for s, (at, box) in SPOTS.items():
        fix = [fe.fix(fe.plane(a, v), "y") if abs(v - G.Y_SYM) < 1e-9 else fe.fix_field(fe.plane(a, v), key) for a, v in cuts(box)]
        near = np.linalg.norm(g["nodes"] - at, axis=1) < 2.5
        near &= np.isin(np.arange(len(near)), np.unique(g["tets"][g["body"] == 0]))
        row = {"whole model": T.top(g["nodes"], g["vm"], near, 1)[0]}
        for h in (0.25, 0.12):
            c = dict(name=f"DPC_sub_{s}_{int(h * 100)}", material=T.case("x", **DR.CASES[name])["material"][0], fix=fix, loads=[], h=1.2,
                     refine=[dict(at=at, r=1.5, h=h)], curvature=0, peak_in={"ball": [*at, 2.5]}, converge=False, second_order_linear=1, high_order_optimize=0,
                     geometry={"py": "docs.dryfire.parts.drawn_sub:build", "cache_tag": "s1", "args": {"box": box, "sha": sha}})
            r = fe.solve(c, timeout_s=1800, quiet=True)
            f = np.load(CACHE / r["key"] / "fields.npz")
            m = np.linalg.norm(f["nodes"] - at, axis=1) < 2.5
            row[f"h {h}"] = [*T.top(f["nodes"], f["vm"], m, 1)[0], r["key"], r["n_nodes"], round(r["solve_s"])]
        res.setdefault(name, {})[s] = row
        print(name, s, row, flush=True)
    res["label"] = "simulated; submodels cut from docs/cad/DRYFIRE-PARTS-CAD/Tensioner_drawn.step, driven by the whole contact solve"
    out.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def wing_only(gmsh, sha=""):
    DR.wing(gmsh)


def slope(name="drawn"):
    """What the cable's climb adds: 100 N straight up on the seat, the arm alone, added stress by stress to the contact solve (linear).
    The climb: the cable's free span in his CAD, (-177.83, 44.47) at the knob to (-69.84, 95.38, z 21.217); groove at z 21."""
    from scipy.spatial import cKDTree
    from tools import fe
    key = json.loads((DR.HERE / "drawn.json").read_text(encoding="utf-8"))[name]["key"]
    g = np.load(CACHE / key / "fields.npz")
    c = T.case("x", **DR.CASES[name])
    F = [float(v) for v in G.F]
    sha = hashlib.sha256(DR.STEP.read_bytes()).hexdigest()[:16]
    r = fe.solve(dict(name="DPC_up100", material=c["material"][0], fix=c["fix"], loads=[fe.force(fe.plane("z", 19.0, body=0, ball=[*F, 19.0, 9.0]), [0, 0, 100.0])],
                      h=2.0, refine=[dict(at=at, r=2.0, h=0.4) for at, _ in SPOTS.values()], curvature=0, converge=False, second_order_linear=1, high_order_optimize=0,
                      peak_in={"box": [[-230, 5, 9], [-185, 25, 24]]},
                      geometry={"py": "docs.dryfire.parts.drawn_sub:wing_only", "cache_tag": "u1", "args": {"sha": sha}}), timeout_s=1800, quiet=True)
    u = np.load(CACHE / r["key"] / "fields.npz")

    def vm(s):
        x, y, z, a, b, d = s.T
        return np.sqrt(0.5 * ((x - y) ** 2 + (y - z) ** 2 + (z - x) ** 2) + 3 * (a * a + b * b + d * d))
    arm = np.isin(np.arange(len(g["nodes"])), np.unique(g["tets"][g["body"] == 0]))
    out = {"key": r["key"], "climb_deg": round(float(np.degrees(np.arctan2(0.217, np.hypot(107.99, 50.91)))), 3)}
    for s, (at, _) in SPOTS.items():
        i = np.flatnonzero(arm & (np.linalg.norm(g["nodes"] - at, axis=1) < 2.5))
        d, j = cKDTree(u["nodes"]).query(g["nodes"][i], k=4)
        w = 1 / np.maximum(d, 1e-6)
        add = np.einsum("ij,ijk->ik", w / w.sum(1, keepdims=True), u["stress"][j])
        base = g["stress"][i]
        out[s] = {f"{n:+d} N": round(float(vm(base + add * n / 100).max()), 1) for n in (0, 9, 15, -9, 88, -88)}
    print(out)
    p = DR.HERE / "drawn_sub.json"
    res = json.loads(p.read_text(encoding="utf-8"))
    res["cable climb"] = out
    p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


ALL = {"front": G.F, "1 mm back": G.F + (G.C - G.F) / np.linalg.norm(G.C - G.F), "2 mm back": G.F + 2 * (G.C - G.F) / np.linalg.norm(G.C - G.F), "bend": G.C, "rear": G.L,
       "0.53 mm back, his CAD": DR.CAD_PLACE, "3.13 mm back": DR.CAD_PLACE + 2.6 * (G.C - G.F) / np.linalg.norm(G.C - G.F)}      # 2.6 more: BUILD_STRINGS' 2 mm of cable


def arm_alone(name, S, rng, up=0.0):
    """The arm alone, linear, the screw clamped at S: 5050 N in shear shared by the two clamped faces and the couple of the cable's height over
    the arm's middle (z 21 over 14) as two opposed pushes. up: the cable's vertical pull, N, on the back of the groove, 8.5 mm behind S."""
    from tools import fe
    c = T.case("x", **DR.CASES["drawn"])
    sha = hashlib.sha256(DR.STEP.read_bytes()).hexdigest()[:16]
    D = np.asarray(T.D, float)
    legs = [(G.L, G.C), (G.C, G.F)]

    def solid(p):
        """Not over the slot."""
        ok = np.ones(len(p), bool)
        for a, b in legs:
            s = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            ok &= np.linalg.norm(p - a - s[:, None] * (b - a), axis=1) > 5.55
        return ok
    loads, arm_ = [], {}
    for z, r0, r in ((19.0, 5.5, 5.0), (9.0, 7.5, 5.5)):
        for s in (1, -1):
            q = S + s * r0 * D
            p = q + rng.uniform(-r, r, (200000, 2))
            p = p[(np.linalg.norm(p - q, axis=1) < r) & solid(p)]
            arm_[z, s] = (p.mean(0) - S) @ D
            loads.append([z, s, q, r])
    lever = {z: arm_[z, 1] - arm_[z, -1] for z in (19.0, 9.0)}
    push = (5050.0 * (21 - 14) + up * 8.5) / sum(lever.values())             # tilts the arm the way the knob does: down ahead (towards the cam), up behind
    ls = [fe.force(fe.plane("z", z, body=0, ball=[float(q[0]), float(q[1]), z, r], centroid=True), [*(5050.0 / 4 * D), -s * push + up / 4]) for z, s, q, r in loads]
    r = fe.solve(dict(name="DPC_place_" + "".join(a for a in name.replace(" ", "_") if a not in ".,"), material=c["material"][0], fix=c["fix"], loads=ls, h=2.0,
                      refine=[dict(at=at, r=2.0, h=0.4) for at, _ in SPOTS.values()] + [dict(at=[*map(float, S), 14.0], r=12.0, h=1.2)],
                      curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, peak_in={"box": [[-230, 0, 9], [-185, 25, 24]]},
                      geometry={"py": "docs.dryfire.parts.drawn_sub:wing_only", "cache_tag": "u1", "args": {"sha": sha}}), timeout_s=1800, quiet=True)
    u = np.load(CACHE / r["key"] / "fields.npz")
    out = {"key": r["key"], "push_N": round(float(push)), "reactions": r["reactions"], **{s: T.top(u["nodes"], u["vm"], np.linalg.norm(u["nodes"] - at, axis=1) < 2.5, 1)[0] for s, (at, _) in SPOTS.items()},
           "arm below y 26": T.top(u["nodes"], u["vm"], (u["nodes"][:, 1] < 26) & (u["nodes"][:, 0] > -224), 3)}
    print(name, up, out, flush=True)
    return out


def places():
    """The screw clamped at the slot's two ends, its bend, his CAD's place and in between: arm_alone. Only the three far spots are read, as a
    ratio to the front end, times the finest submodel."""
    rng = np.random.default_rng(0)
    out = {name: arm_alone(name, S, rng) for name, S in ALL.items()}
    p = DR.HERE / "drawn_sub.json"
    res = json.loads(p.read_text(encoding="utf-8"))
    fine = {s: res["drawn"][s]["h 0.12"][0] for s in SPOTS}
    out["scaled_MPa"] = {n: {s: round(fine[s] * out[n][s][0] / out["front"][s][0]) for s in SPOTS} for n in ALL}
    print(out["scaled_MPa"])
    res["places in the take-up slot"] = out
    p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


# the vertical pull each contact solve really had (its support's reaction, sign turned), and the real cable's
UP = {"drawn": -29.9, "drawn_fine": 19.6}


def real_pull():
    """His CAD's knob place and the cable's own vertical pull, 9 N up (climb 0.104 deg): arm_alone at each place and pull, as a ratio to
    arm_alone at the front end with the pull the contact solve had, times that solve's finest submodel. Two contact solves, so two answers."""
    p = DR.HERE / "drawn_sub.json"
    res = json.loads(p.read_text(encoding="utf-8"))
    out = {}
    for g, up0 in UP.items():
        ref = arm_alone("front", G.F, np.random.default_rng(0), up0)
        for n in ("front", "0.53 mm back, his CAD", "1 mm back", "2 mm back", "3.13 mm back"):
            for up in (9.0, 0.0, -29.9, -88.0) if ALL[n][0] > -191.0 or n == "1 mm back" else (9.0, -29.9):
                a = arm_alone(n, ALL[n], np.random.default_rng(0), up)
                out.setdefault(n, {}).setdefault(f"{up:+g} N", {})[g] = {s: round(res[g][s]["h 0.12"][0] * a[s][0] / ref[s][0], 1) for s in SPOTS}
    out["note"] = real_pull.__doc__
    print(json.dumps(out, indent=1))
    res["real pull"] = out
    p.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    {"slope": slope, "places": places, "real_pull": real_pull}[sys.argv[1]]() if sys.argv[1:] in (["slope"], ["places"], ["real_pull"]) else main(*sys.argv[1:])
