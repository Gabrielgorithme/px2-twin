"""DRYFIRE-PARTS-CAD: the parts as drawn in his CAD (docs/cad/DRYFIRE-PARTS-CAD/Tensioner_drawn.step), solved with tens.py's contact model.

The arm is the CAD export itself, half of it, moved to frame B. The knob is tens.py's own (its groove needs a mesh edge where the load
ends) with the 0.3 mm edges added; `python -m docs.dryfire.parts.drawn knob` measures it against the export.

    python -m docs.dryfire.parts.drawn <case> ...     -> drawn.json"""
from __future__ import annotations

import contextlib
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.parts import geom as G
from docs.dryfire.parts import tens as T

HERE = Path(__file__).resolve().parent
CAD = G.REPO / "docs/cad/DRYFIRE-PARTS-CAD"
STEP = CAD / "Tensioner_drawn.step"
CAD_PLACE = np.array([-190.496, 38.499])       # the knob's axis in his CAD (snapshot 2026-12-25), 0.53 mm back from the slot's front end
# the two ends of the take-up slot; "cad": the shoulder against the slot's outer side wall at his CAD's place, where the cable pulls it
ENDS = {"front": G.F.copy(), "rear": G.L.copy(), "cad": CAD_PLACE + T.GAP * (T.sc.WALL_N - T.D)}


@contextlib.contextmanager
def at(end):
    """The screw at this end of the slot: tens.py builds everything about geom.F."""
    old = G.F
    G.F = ENDS[end]
    try:
        yield
    finally:
        G.F = old


def wing(gmsh, **_):
    occ = gmsh.model.occ
    w = occ.importShapes(str(STEP))
    occ.affineTransform(w, G.AFFINE)
    w, _ = occ.intersect(w, [(3, occ.addBox(-260, G.Y_SYM, 0, 90, 60, 40))])
    occ.synchronize()
    G.tidy(gmsh, w)
    if len(w) != 1:
        raise RuntimeError(f"{len(w)} pieces")
    return w


def edges03(gmsh, knob, s, zt, zs, r_top, r_foot, bore, c=0.3):
    """The knob's outer edges, 0.3 x 45 deg at the top and at the foot, as drawn."""
    occ = gmsh.model.occ
    k = s + (bore - T.M8["RS"]) * T.D
    o = 0.5
    cut = []
    for z, r, up in ((zt, r_top, 1), (zs, r_foot, -1)):
        ring, _ = occ.cut([(3, occ.addCylinder(k[0], k[1], z - up * c, 0, 0, up * (c + o), r + 1.0))],
                          [(3, occ.addCone(k[0], k[1], z - up * c, 0, 0, up * (c + o), r, r - c - o))])
        cut += ring
    knob, _ = occ.cut(knob, cut)
    return knob


def build(gmsh, end="front", sha="", **p):
    old_wing, old_joint = G.wing, T.joint

    def joint(gmsh, zt, zb, delta, **k):
        knob, steel = old_joint(gmsh, zt, zb, delta, **k)
        return edges03(gmsh, knob, G.F + T.GAP * T.D, zt, k["zs"], k["knob_r"], k["foot_r"], k["bore"]), steel
    try:
        G.wing, T.joint = wing, joint
        with at(end):
            T.build(gmsh, **p)
    finally:
        G.wing, T.joint = old_wing, old_joint


BASE = dict(T.CASES["w13"])
FINE = dict(h=0.32, hk=0.68, hr=0.25, hc=0.45, hm=0.2)
CASES = {"drawn": BASE, "drawn_fine": dict(BASE, **FINE), "drawn_5350": dict(BASE, **FINE, Ts=5350.0),
         "drawn_down": dict(BASE, slope=-1.0), "drawn_rear": dict(BASE, end="rear"), "drawn_rear_fine": dict(BASE, **FINE, end="rear"), "drawn_cad": dict(BASE, end="cad")}
# the arm's end alone, held at y 24, coarse enough for this PC: only to compare the slot's edge at the two places
TIP = dict(BASE, tip=True, root=False, hr=0.0, hm=0.0, h=0.55, hk=1.3)
CASES |= {"tip_front": TIP, "tip_cad": dict(TIP, end="cad"), "tip_cad_tight": dict(TIP, end="cad", delta=0.06), "tip_cad_tight_ep": dict(TIP, end="cad", delta=0.06, ep=True)}


def case(name, slope=0.0, end="front", **kw):
    """slope: the cable climbs this many degrees from the knob to the cam."""
    from tools import fe
    with at(end):
        c = T.case(name, **kw)
        S = G.F + T.GAP * T.D
    zs, zb = G.Z_TOP + 1.0, G.Z_BOT - 1.4
    c["geometry"] = {"py": "docs.dryfire.parts.drawn:build", "cache_tag": "d1", "args": dict(c["geometry"]["args"], end=end, sha=hashlib.sha256(STEP.read_bytes()).hexdigest()[:16])}
    # the four spots the audits asked for: root's front edge, rear corner's top edge, pocket corner
    if kw["hc"] < 0.7:
        c["refine"] += [dict(at=[-219.5, 12.5, 23.0], r=1.6, h=0.3), dict(at=[-190.9, 22.2, 18.1], r=1.2, h=kw["hr"])]
    if end == "rear":
        fr = [S[0] + 10 * T.D[0], S[1] + 10 * T.D[1], 14.2]
        q = c["contacts"][1]
        c["contacts"][1] = fe.contact(q["slave"] if "slave" in q else q["a"], {"box": [[-260, 0, zb + 0.55], [-170, 60, zs - 0.55]], "ball": [*fr, 9.4], "body": 0, "centroid": True}, mu=0.2, k=T.sc.KC)
    if end == "cad":                                             # the wall ahead is no cylinder round the shoulder: all of the slot's wall near it
        q = c["contacts"][1]
        c["contacts"][1] = fe.contact(q["slave"], {"box": [[-260, 0, zb + 0.55], [-170, 60, zs - 0.55]], "ball": [S[0], S[1], 14.0, 7.4], "body": 0, "centroid": True}, mu=0.2, k=T.sc.KC)
    if slope:
        K = S + (kw["bore"] - T.M8["RS"]) * T.D
        g = K - 8.0 * T.D
        c["loads"].append(fe.force({"box": [[-260, 0, kw["zg"] - 1.1], [-170, 60, kw["zg"] + 1.1]], "ball": [g[0], g[1], kw["zg"], 7.0], "body": 1, "centroid": True}, [0, 0, kw.get("Ts", 5050.0) * float(np.sin(np.radians(slope)))]))
    return c


def solve(names):
    from tools import fe
    out = HERE / "drawn.json"
    for n in names:
        kw = CASES[n]
        end = kw.get("end", "front")
        r = fe.solve(case("DPC_" + n, **kw), where="local" if kw.get("tip") else "winder", timeout_s=7200, quiet=True)
        t, g = T.sc.increments(r)[-1]
        with at(end):
            p = T.post(g, kw["zt"], G.Z_BOT - 1.4, kw["ls"], *list(T.M8.values())[:2], kw["zg"], kw["bore"], G.Z_TOP + 1.0)
        X, vm = g["nodes"], g["vm"]
        nb = np.isin(np.arange(len(X)), np.unique(g["tets"][g["body"] == 0]))
        for k, q, rad in (("asked: root's front edge", (-190.9, 22.2, 18.1), 2.5), ("asked: rear corner, top edge", (-219.5, 12.5, 23.0), 2.5), ("asked: pocket corner", (-202.7, 3.4, 18.9), 2.0)):
            p["spots_MPa"][k] = T.top(X, vm, nb & (np.linalg.norm(X - q, axis=1) < rad), 1)
        p["spots_MPa"]["arm, anywhere"] = T.top(X, vm, nb, 6)
        ra = r["reaction_audit"]
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[n] = dict(case=kw, key=r["key"], label="simulated", load_fraction=t, equilibrium_error_pct=ra.get("equilibrium_error_pct"), reactions=r["reactions"], warnings=r["warnings"], solve_s=r["solve_s"], **p)
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, r["key"], round(r["solve_s"]), "s", r["n_nodes"], t, r["reactions"], r["warnings"])
        for k, v in p["spots_MPa"].items():
            print("   ", k, v)
        print("   ", p["screw_sections"][-1], flush=True)


def knob():
    """tens.py's knob with the 0.3 edges, on its own axis, as STEP: compare.py measures it against the export."""
    import gmsh
    kw = CASES["drawn"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    k, steel = T.joint(gmsh, 24.0, 9.0, 0.0, zs=19.0, wash=(12.0, 2.0), **{a: kw[a] for a in ("knob_r", "bore", "kc", "ls", "zg", "m8", "kr", "foot_r")})
    occ.remove(steel, recursive=True)
    k = edges03(gmsh, k, G.F + T.GAP * T.D, 24.0, 19.0, 9.0, 8.0, kw["bore"])
    q = G.F + (T.GAP + kw["bore"] - T.M8["RS"]) * T.D
    occ.translate(k, -q[0], -q[1], -19.0)
    occ.synchronize()
    G.tidy(gmsh, k)
    gmsh.write(str(G.REPO / "scratch/knob_model.step"))
    gmsh.finalize()


if __name__ == "__main__":
    knob() if sys.argv[1] == "knob" else solve(sys.argv[1:])
