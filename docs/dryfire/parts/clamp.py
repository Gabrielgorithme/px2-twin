"""DRYFIRE-PARTS: the easy ways against the cam axle's dent at the mouth of the limb clamp cap's bore, dry fire, axle 4750 N.

CLAMP-BORE's elastic-plastic contact model as DRYFIRE-SETTLE ran it (docs/dryfire/clamp_bore/bore.py, "part" contact); only the cap's bore
changes: rm = round at its mouth (z -17, the cam's side), cap = extra thickness outside, slot = limb slot further from the axle.
Simulated on assumed loads.

    python -m docs.dryfire.parts.clamp <shape>:<mesh> ...      -> clamp.json      (mesh t 0.40, s 0.28 mm)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.clamp_bore import post as P
from docs.fe.crosscheck import bow_geom as BG

HERE = Path(__file__).resolve().parent
AXLE_N = 4750.0
SHAPES = {"now": {}, "r05": dict(rm=0.5), "r10": dict(rm=1.0), "r15": dict(rm=1.5), "r20": dict(rm=2.0), "cap1": dict(cap=1.0), "r10cap1": dict(rm=1.0, cap=1.0), "slot01": dict(slot=0.1)}


def build(gmsh, rm=0.0, cap=0.0, slot=0.0, r_end=0.5):
    """bore.build with a rounded mouth: the cut that makes the cap's bore gets a flare; nothing else moves."""
    occ = gmsh.model.occ
    box, cyl = occ.addBox, occ.addCylinder

    def add_box(x, y, z, dx, dy, dz, *a):
        if (x, y, z, dy) == (0.0, -13.5, -17.0, 6.0):            # the cap
            t = box(x, y - cap, z, dx, dy + cap + slot, dz, *a)      # slot: the part above has moved up by this
            if rm:
                r0 = B.RB
                q = cyl(B.PX, B.PY, -17.0, 0, 0, rm, r0 + rm)
                keep, _ = occ.cut([(3, q)], [(3, occ.addTorus(B.PX, B.PY, -17.0 + rm, r0 + rm, rm)), ])
                # what is left of the disc: the part inside the round's circle (the flare) and the ring outside; keep the inner piece
                inner = min(keep, key=lambda e: np.hypot(*(np.array(gmsh_box(gmsh, e))[[0, 3]] - B.PX)))
                occ.remove([e for e in keep if e != inner], recursive=True)
                out, _ = occ.cut([(3, t)], [inner])
                return out[0][1]
            return t
        return box(x, y, z, dx, dy, dz, *a)
    occ.addBox = add_box
    try:
        if slot:
            tr = occ.translate
            occ.translate = lambda e, x, y, z: tr(e, x, y + slot if (x, z) == (0, 0) and abs(y - 0.1) < 1e-9 else y, z)
        B.build(gmsh, "s31", r_end)
    finally:
        occ.addBox = box
        if slot:
            occ.translate = tr


def gmsh_box(gmsh, e):
    gmsh.model.occ.synchronize()
    return gmsh.model.getBoundingBox(*e)


def case(shape, mesh):
    kw = SHAPES[shape]
    B.MESH.update(s=0.28)
    c = B.case("s31", mesh, F=AXLE_N, part=True)
    c["name"] = f"DP_clamp_{shape}_{mesh}"
    c["geometry"] = {"py": "docs.dryfire.parts.clamp:build", "args": kw, "cache_tag": "dp_clamp2_" + B.G.tag("clamp", "s31")}
    if kw.get("rm"):
        c["contacts"][1]["slave"]["tol"] = 0.25                  # takes in the part of the round the axle can reach
    if kw.get("slot"):
        v = BG.clamp_vec_B([0.0, kw["slot"], 0.0])
        for ld in c["loads"]:
            for s in [x for x in ld.values() if isinstance(x, dict) and "box" in x]:
                s["box"] = (np.asarray(s["box"], float) + v).tolist()
    return c


def mouth(r):
    """The metal under the axle at the mouth only (part y < -8.6). Above it lies the edge of the model's glued patch under each M3 screw
    (cap and clamp are one piece there, 0.5 mm apart beside it): a notch the real bolted joint does not have."""
    f = r.fields()
    L = (f["nodes"] - BG.T_CLAMP) @ BG.R_CLAMP.T
    n = np.unique(f["tets"][f["body"] == 0])
    rr = np.hypot(L[n, 0] - B.PX, L[n, 1] - B.PY)
    z = P.zone(f, L, 0, n[(rr < B.RB + 0.003) & (L[n, 1] < -7.99)], lambda c: c[:, 1] < -8.6)
    return {k: z[k] for k in ("worst_in_tension", "deepest_tension_over_0p1pct_mm", "deepest_over_0p1pct_mm", "volume_over_0p1pct_mm3", "volume_over_1pct_mm3", "node_peak_pct")}


def main():
    from tools import fe
    out = HERE / "clamp.json"
    for a in sys.argv[1:]:
        shape, mesh = a.split(":")
        r = fe.solve(case(shape, mesh), where="winder", timeout_s=7200, quiet=True)
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[a] = dict(key=r["key"], shape=SHAPES[shape], label="simulated, elastic-plastic", n_nodes=r["n_nodes"], axle_N=AXLE_N,
                    equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], warnings=r["warnings"], mouth=mouth(r), **P.post(r))
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        c = d[a]["cap_bore"]
        print("DONE", a, r["key"], r["n_nodes"], round(r["solve_s"]), "s | cap, tension", c["worst_in_tension"], "deep", c["deepest_over_0p1pct_mm"], "over 1 %", c["volume_over_1pct_mm3"],
              "node", c["node_peak_pct"], "| bore end", d[a]["clamp_bore"]["volume_over_1pct_mm3"], "| MOUTH", d[a]["mouth"], "| slot face", d[a]["slot_face_over_bore"], flush=True)


if __name__ == "__main__":
    main()
