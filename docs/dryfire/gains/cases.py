"""DRYFIRE-GAINS-DRAFT: limb clamp, rear limb holder and Tensioner, old shape beside new, each in the model its row of
docs/dryfire/rejudge/table.md names, at the real cord's dry-fire peak (EA 313 kN: cable 3481 N, axle 4534 N, tip clamp
3753 N; docs/dryfire/ea_load/ea_load.json). Shapes are STEPs exported by SolidWorks from copies: "old" = his CAD of
12-22/12-23 (SHA-256 in docs/cad/DRYFIRE-GAINS/), others from scratch/dg, the picks from docs/cad/DRYFIRE-GAINS/.

- holder: FE-RISER's rear_holder_case (docs/fe/riser/run_fe_riser.py), linear, two densities at the slot corner;
- clamp:  BOW-CAD's 3-body contact model (docs/bow_cad/clamp_r05_fe.py), solved at the dry-fire load itself, elastic;
- slot:   TENSIONER-SLOT-NOSE's contact model of the knob slot at 3481 N, elastic;
- corner: TENSIONER-CORNER's linear model of the rear corner, per kN.

    python -m docs.dryfire.gains.cases <model>:<shape>[:2] ...   (:2 = second mesh density)     -> results.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
PART = {"holder": "RearLimbHolder", "clamp": "LimbClamp", "slot": "Tensioner", "corner": "Tensioner"}
LIM = {"holder": 276.0, "clamp": 460.0, "slot": 460.0, "corner": 460.0}
TS, PIN, CLAMP = 3481.1, 4534.5, 3752.9


def step(model, shape):
    n = f"{PART[model]}_{shape}.step"
    for d in (REPO / "docs/cad/DRYFIRE-GAINS", REPO / "scratch/dg"):
        if (d / n).exists():
            return d / n
    raise FileNotFoundError(n)


def tag(model, shape):
    return "dg_" + hashlib.sha256(step(model, shape).read_bytes()).hexdigest()[:12]


# ------------------------------------------------------------------ rear limb holder
def build_holder(gmsh, shape="old"):
    """Part frame -> frame B, left holder: s = -28 - x, n = y + 4, z_B = 23.4 - z (docs/fe/riser/loads.py's root frame)."""
    from docs.fe.riser.loads import B, N0, T0
    o = B(-28.0, 4.0, 23.4)
    M = [-T0[0], N0[0], 0, o[0], -T0[1], N0[1], 0, o[1], 0, 0, -1, o[2]]
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(step("holder", shape))), M)
    occ.synchronize()


def holder(shape, fine=False):
    from docs.fe.riser.run_fe_riser import load_cases, rear_holder_case
    lc = dict(load_cases()["dry_fire_EA300_E40"])
    k = CLAMP / lc["clamp_N_cam"]
    lc.update(rear_N=lc["rear_N"] * k, axial_N=lc["axial_N"] * k)
    c = rear_holder_case(lc)
    c.update(name=f"DG_holder_{shape}", geometry={"py": "docs.dryfire.gains.cases:build_holder", "args": {"shape": shape}, "cache_tag": tag("holder", shape)},
             refine=[dict(at=[-341.8, 58.8, z], r=2.5, h=0.3) for z in (30.6, 16.2)], h_peak=0.15)
    return c


def post_holder(r):
    f = r.fields()
    x, vm = np.asarray(f["nodes"]), np.asarray(f["vm"])
    from docs.fe.riser.loads import CLAMP_PT, N0, T0
    q = x[:, :2] - np.array(CLAMP_PT)
    P = np.c_[-28.0 - q @ np.array(T0[:2]), q @ np.array(N0[:2]) - 4.0, 23.4 - x[:, 2]]      # part frame
    reg = {"inner corner (x > 27, slot side)": (P[:, 0] > 27) & (P[:, 0] < 30.6) & (P[:, 1] < 0.5),
           "outer round": (P[:, 0] > 27) & (P[:, 1] > 0.5) | (P[:, 0] > 31.5), "rest": P[:, 0] <= 27}
    return {k: [round(float(vm[m].max()), 1), P[m][np.argmax(vm[m])].round(2).tolist()] for k, m in reg.items()}


# ------------------------------------------------------------------ limb clamp
def build_clamp(gmsh, shape="old"):
    from docs.bow_cad import clamp_r05_fe as C
    keep, C.STEP_R05 = C.STEP_R05, step("clamp", shape)
    try:
        C.limb_clamp_assembly_r05(gmsh)
    finally:
        C.STEP_R05 = keep


def clamp(shape, fine=False):
    from docs.bow_cad import clamp_r05_fe as C
    """h 0.12 mm in the blind bore's end (the row's mesh); the second density is a coarser 0.18 (0.08 not run, for time)."""
    c = C.case(PIN, 0.18 if fine else 0.12, False, f"DG_clamp_{shape}" + ("_h018" if fine else ""))
    c["geometry"] = {"py": "docs.dryfire.gains.cases:build_clamp", "args": {"shape": shape}, "cache_tag": tag("clamp", shape)}
    return c


def post_clamp(r):
    """Largest tension (first principal stress) in the round and on the bore wall, and von Mises in the wall by the slot."""
    from docs.fe.crosscheck import bow_geom as BG
    f = r.fields()
    X, vm, body = f["nodes"], f["vm"], f["body"]
    n0 = np.unique(f["tets"][body == 0])
    L = (X[n0] - BG.T_CLAMP) @ BG.R_CLAMP.T
    rr = np.hypot(L[:, 0] - 10.0, L[:, 1] + 7.75)
    s1 = np.linalg.eigvalsh(np.asarray(f["stress"][n0], float)[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3))[:, 2]
    near = (rr < 3.35) & (L[:, 1] > -7.3) & (L[:, 2] > -16.5)
    reg = {"round and floor, tension (z > -9.52)": (near & (L[:, 2] > -9.52), s1), "bore wall, tension (z < -9.52)": (near & (L[:, 2] <= -9.52), s1),
           "round and pin-end edge, von Mises (mostly compression)": (near, vm[n0]),
           "wall by the limb slot, von Mises": ((L[:, 0] > 4) & (L[:, 1] > -5.6) & (L[:, 1] < -2.5) & (L[:, 2] > -7) & (L[:, 2] < 14.8), vm[n0]),
           "wall by the limb slot, z -9..-7, von Mises": ((rr > 3.4) & (L[:, 0] > 4) & (L[:, 1] > -5.6) & (L[:, 1] < -2.5) & (L[:, 2] > -9) & (L[:, 2] <= -7), vm[n0])}
    web = (np.abs(L[:, 1] + 2.55) < 0.02) & (L[:, 0] > 4) & (L[:, 0] < 17.4) & (L[:, 2] < -6) & (L[:, 2] > -12.4)
    reg["limb slot's face over the bore, tension"], reg["limb slot's face over the bore, von Mises"] = (web, s1), (web, vm[n0])
    return {k: [round(float(v[m].max()), 1), L[m][np.argmax(v[m])].round(2).tolist()] for k, (m, v) in reg.items()}


# ------------------------------------------------------------------ Tensioner
def build_slot(gmsh, shape="old", **kw):
    from docs.tens_resolve.slot_contact import cases as sc
    keep, sc.SAVED = sc.SAVED, step("slot", shape)
    try:
        sc.build(gmsh, **kw)
    finally:
        sc.SAVED = keep


def slot(shape, fine=False):
    from docs.tens_resolve.slot_contact import cases as sc
    from docs.tens_resolve.slot_nose.cases import HOT2
    c = sc.case(f"DG_slot_{shape}" + ("_fine" if fine else ""), Ts=TS, h=0.4, hot=sc.HOT if fine else None, **sc.LOW)
    if fine:
        c["refine"].append(HOT2)
    c["geometry"].update(py="docs.dryfire.gains.cases:build_slot", cache_tag=tag("slot", shape))
    c["geometry"]["args"]["shape"] = shape
    return c


def post_slot(r):
    from docs.tens_resolve.slot_contact import cases as sc
    from docs.tens_resolve.slot_nose.cases import extra
    g = sc.increments(r)[-1][1]
    p = sc.post(g, r["case"] if "case" in r else CASE["slot"])
    return {**p["spots"], **extra(g), "screw": p.get("screw")}


def build_corner(gmsh, shape="old"):
    from docs.tens_resolve.geom import AFFINE
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(step("corner", shape))), AFFINE)
    occ.synchronize()


def corner(shape, fine=False):
    """fine: the converged two-density pass of TENSIONER-CORNER; else its one-mesh screen."""
    from docs.tens_resolve import cases as old
    c = old.case("root", json.loads((REPO / "docs/tens_resolve/patches.json").read_text(encoding="utf-8")))
    c["name"] = f"DG_corner_{shape}" + ("_fine" if fine else "")
    c["geometry"] = {"py": "docs.dryfire.gains.cases:build_corner", "args": {"shape": shape}, "cache_tag": tag("corner", shape)}
    if not fine:
        c["converge"] = False
        c["refine"] = c["refine"][2:] + [dict(at=[-219.2, y, 17.7], r=2.5, h=0.25) for y in (11.8, -11.9)]
    return c


def post_corner(r):
    from docs.tens_resolve.corner.cases import spots
    return {k: [round(v[0] * TS / 1000, 1), v[1]] for k, v in spots(r).items()}


CASE = {}


def main():
    from tools import fe
    out = HERE / "results.json"
    for a in sys.argv[1:]:
        m, shape, *f = a.split(":")
        c = CASE[m] = globals()[m](shape, bool(f))
        r = fe.solve(c, timeout_s=7200, quiet=True)
        ra = r.get("reaction_audit") or {}
        row = dict(key=r["key"], step_sha256=hashlib.sha256(step(m, shape).read_bytes()).hexdigest(), n_nodes=r["n_nodes"], limit_MPa=LIM[m],
                   solver_peak=r["peak_vm"], converged=r.get("converged"), change_pct=r.get("change_pct"), equilibrium_ok=ra.get("equilibrium_ok"),
                   warnings=r["warnings"], spots_MPa=globals()["post_" + m](r))
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[a] = row
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, json.dumps(row, default=float), flush=True)


if __name__ == "__main__":
    main()
