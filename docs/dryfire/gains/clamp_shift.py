"""DRYFIRE-GAINS session 2: the limb slot 0.10 mm further from the axle (Gabriel 12-23: "if there's an easy [fix] apply it").
LimbClamp `D3@Sketch1` 3.0 -> 3.1: the wall on the axle's side gets 0.1 mm thicker and so does the metal over the axle bore (2.18 -> 2.28);
slot width 5.10 and the far wall's 2.0 stay. Same elastic contact model and load as cases.py's clamp row, "g1" (his CAD before this
edit, cases.py's two solves read again; the finer mesh at the face is in clamp_ep.json, 473 MPa) beside "s31" on two meshes.

The model keeps the axle, its cap (ExtLimbClamp) and their contacts where they are and moves the clamp and the limb's loads by +0.1 mm
along the part's y, which is the same relative move.

    python -m docs.dryfire.gains.clamp_shift            -> clamp_shift.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.bow_cad import clamp_r05_fe as C
from docs.dryfire.gains import cases as G
from docs.fe.crosscheck import bow_geom as BG
from tools import fe

HERE = Path(__file__).resolve().parent
SHIFT = {"g1": 0.0, "s31": 0.1}
HOT = (10.66, -2.55, -9.78)
MESH = {"m1": (0.12, 0.25), "m2": (0.18, 0.15)}      # h at the bore's end round, h at the slot's face over the bore


def build(gmsh, shape="g1"):
    occ = gmsh.model.occ
    dy = SHIFT[shape]
    part = occ.importShapes(str(G.step("clamp", shape)))
    vols, _ = occ.fuse(part, [(3, occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8))])
    if dy:
        occ.translate(vols, 0, dy, 0)
    px, py, pr = BG.PIN_LOC
    z0, z1 = BG.Z_PIN_LOC
    pin = occ.addCylinder(px, py, z0, 0, 0, z1 - z0, pr)
    occ.synchronize()
    top = [t for d, t in gmsh.model.getEntitiesInBoundingBox(px - pr - 0.1, py - pr - 0.1, z1 - 0.01, px + pr + 0.1, py + pr + 0.1, z1 + 0.01, 1)]
    pin_v = occ.fillet([pin], top, [C.R_FILLET], removeVolume=True)
    blk = occ.addBox(0.0, -13.5, -17.0, 20.0, 6.0, 8.0)
    tools_ = [(3, occ.addCylinder(px, py, -17.5, 0, 0, 9.0, pr))] + [(3, occ.addCylinder(x, -14.0, -13.0, 0, 7.0, 0, 1.25)) for x in (3.493, 16.507)]
    ext, _ = occ.cut([(3, blk)], tools_)
    allv = list(vols) + list(pin_v) + list(ext)
    occ.affineTransform(allv, BG._occ_affine_4x4())
    occ.synchronize()


def case(shape, mesh):
    h_end, h_hot = MESH[mesh]
    c = C.case(G.PIN, h_end, False, f"DGG_clamp_{shape}_{mesh}")
    c["geometry"] = {"py": "docs.dryfire.gains.clamp_shift:build", "args": {"shape": shape}, "cache_tag": G.tag("clamp", shape)}
    c["refine"].append(dict(at=BG.clamp_to_B([HOT[0], HOT[1] + SHIFT[shape], HOT[2]]).tolist(), r=1.8, h=h_hot))
    v = BG.clamp_vec_B([0.0, SHIFT[shape], 0.0])
    for ld in c["loads"]:                              # the limb's push moves with the slot
        for s in [x for x in ld.values() if isinstance(x, dict) and "box" in x]:
            s["box"] = (np.asarray(s["box"], float) + (v if np.shape(s["box"]) == (2, 3) else np.tile(v, 2))).tolist()
    return c


def post(r, shape):
    f = r.fields()
    X, vm, body = f["nodes"], f["vm"], f["body"]
    n0 = np.unique(f["tets"][body == 0])
    A = (X[n0] - BG.T_CLAMP) @ BG.R_CLAMP.T            # measured from the axle (bore at y -7.743)
    S = A - np.array([0, SHIFT[shape], 0])             # measured from the slot: the part's own frame
    rr = np.hypot(A[:, 0] - 10.0, A[:, 1] + 7.75)
    v = vm[n0]
    s1 = np.linalg.eigvalsh(np.asarray(f["stress"][n0], float)[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3))[:, 2]
    near = (rr < 3.35) & (A[:, 1] > -7.3) & (A[:, 2] > -16.5)
    x, y, z = S.T
    wall = (x > 4) & (y > -5.7) & (y < -2.5)
    face = (np.abs(y + 2.55) < 0.02) & (x > 4) & (x < 17.4) & (z < -6) & (z > -12.4)
    stop = np.linalg.norm(A - [19.5, -7.5, -17.0], axis=1) < 1.5
    reg = {"bore end round and floor, tension": (near & (z > -9.52), s1), "bore wall, tension": (near & (z <= -9.52), s1),
           "wall by the slot, z -9..-7": (wall & (rr > 3.4) & (z > -9) & (z <= -7), v), "wall by the slot, z > -7": (wall & (z > -7) & (z < 14.8), v),
           "slot face over the bore": (face, v), "slot face over the bore, tension": (face, s1),
           "far wall and slot bottom (y > -2.5)": ((y > -2.5) & (z < 14.8), v),
           "rest of the clamp, more than 1.5 mm from the bore wall": ((rr > 4.525) & ~stop & (z < 14.8) & (A[:, 1] > -7.3), v)}
    return {k: [round(float(q[m].max()), 1), S[m][np.argmax(q[m])].round(2).tolist()] for k, (m, q) in reg.items()}


def main():
    out = HERE / "clamp_shift.json"
    d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for a in sys.argv[1:] or ["g1:h012", "g1:h018", "s31:m1", "s31:m2"]:
        shape, mesh = a.split(":")
        c = G.clamp("g1", mesh == "h018") if mesh in ("h012", "h018") else case(shape, mesh)     # g1: the solves cases.py already has
        r = fe.solve(c, where="winder", timeout_s=3600, quiet=True)
        ra = r.get("reaction_audit") or {}
        d[a] = dict(key=r["key"], label="simulated, elastic", n_nodes=r["n_nodes"], mem_GB=r.get("mem_GB"), h_mm=MESH.get(mesh, mesh), axle_N=G.PIN, yield_MPa=460,
                    equilibrium_error_pct=ra.get("equilibrium_error_pct"), warnings=r["warnings"], spots_MPa=post(r, shape))
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, json.dumps(d[a], default=float), flush=True)


if __name__ == "__main__":
    main()
