"""LIMBCLAMP-ONE: strength of the one-piece clamp beside today's, in the project's own contact model of this joint.

Model, loads' places and yield curve: docs/dryfire/clamp_bore/bore.py (loose tilted axle to the cam's middle, cap joined under its screws), as
docs/dryfire/settle/parts_fe.py used it at 4750 N. Only the clamp's solid changes; today's clamp has its spacer drawn as solid metal there,
which flatters it (the real one is plastic). The limb's push is spread over the flats of the pocket, 25 mm wide.
Today's dry-fire solves are read back from the cache (parts_fe.json's keys).

    python -m docs.limbclamp_one.joint new:dry:t new:dry:s new:shot:t old:shot:t      -> joint.json
dry: 4750 N on the axle, elastic-plastic, yield 460. shot: 1815 N (AXLE-BEND's 190 gr load), elastic. Meshes t / s: 0.40 / 0.28 mm at the
axle's end, 0.6 / 0.4 mm round the new end. bore.HOLD, one node on the far wall's outer corner, balances the model (117 N in the new dry fire): the metal
within 2 mm of it is left out, its stress (561 MPa) belongs to that support and not to the clamp. Simulated."""
from __future__ import annotations

import json
import os
import sys

import numpy as np

from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.clamp_bore import post as P
from docs.fe.crosscheck import bow_geom as BG
from docs.fe.crosscheck.fe_bow import _box_loc
from docs.limbclamp_one.clamp import HERE, clamp
from tools import fe
from tools.fe.memgate import wait_for_memory

B.MESH.update(s=0.28, u=0.31)
LOADS = {"dry": 4750.0, "shot": 1815.0}
OLD = {"t": "d4b41547a7c5951e", "s": "e3d47bc4971118e8"}
OUT = HERE / "joint.json"
LEADS = {"lead": (15.0, 20.0)}
WHERE = os.environ.get("LC_WHERE", "winder")


def build(gmsh, W=2.0, r_end=0.5, lead=None):
    """bore.build with the new clamp in place of today's and its spacer."""
    occ = gmsh.model.occ
    vols = clamp(occ, W, lead=lead)
    occ.translate(vols, 0, 0.1, 0)
    D, PX, PY, RB = B.D, B.PX, B.PY, B.RB
    pin = occ.addCylinder(0, 0, B.Z_MID, 0, 0, B.Z_END - B.Z_MID, B.RP)
    occ.synchronize()
    top = [t for _, t in gmsh.model.getEntitiesInBoundingBox(-3.1, -3.1, B.Z_END - 0.01, 3.1, 3.1, B.Z_END + 0.01, 1)]
    pin_v = occ.fillet([pin], top, [r_end], removeVolume=True)
    c = RB - B.RP + B.PRESS
    occ.rotate(pin_v, 0, 0, B.Z_MOUTH, -D[1], D[0], 0, 2 * c / (B.Z_END - r_end - B.Z_MOUTH))
    occ.translate(pin_v, PX - c * D[0], PY - c * D[1], 0)
    blk = occ.addBox(0, -13.5, -17, 20, 6, 8)
    gap, _ = occ.cut([(3, occ.addBox(-0.1, -8, -17.1, 20.2, 0.6, 8.2))], [(3, occ.addCylinder(x, -9, -13, 0, 3, 0, 3.2)) for x in (3.493, 16.507)])
    cap, _ = occ.cut([(3, blk)], [(3, occ.addCylinder(PX, PY, -17.5, 0, 0, 9, RB))] + gap)
    vols, _ = occ.fuse(vols, cap)
    old, pin_v = pin_v, occ.copy(pin_v)
    occ.remove(old, recursive=True)
    occ.affineTransform(list(vols) + list(pin_v), BG._occ_affine_4x4())
    occ.synchronize()


def case(shape, load, mesh):
    F = LOADS[load]
    c = B.case("s31", mesh, ep=load == "dry", F=F, part=True)
    c["name"] = f"LCO_{shape}_{load}_{mesh}"
    if shape != "old":
        c["geometry"] = {"py": "docs.limbclamp_one.joint:build", "args": {"W": 2.0} | ({"lead": list(LEADS[shape])} if shape in LEADS else {}), "cache_tag": "lco3"}
        c["loads"][0]["on"]["box"] = _box_loc([17.5, -3.2, -12.45], [20.0, -2.4, 12.5], 0.1)     # the pocket's flat ends at z 12.55
    h = {"t": 0.6, "s": 0.4}[mesh]
    for y in (-2.6, 2.6):
        for x in (4.0, 10.0, 17.0):
            c["refine"].append(dict(at=BG.clamp_to_B([x, y + 0.1, 13.2]).tolist(), r=2.6, h=h))
    return c


def post(r):
    f = r.fields()
    S = (f["nodes"] - BG.T_CLAMP) @ BG.R_CLAMP.T - np.array([0, 0.1, 0])
    n0 = np.unique(f["tets"][f["body"] == 0])
    S, v = S[n0], f["vm"][n0]
    q = f["peeq"][n0] if "peeq" in f else np.zeros(len(n0))
    s1 = np.linalg.eigvalsh(P.tensors(f["stress"][n0]))[:, 2]
    x, y, z = S.T
    A = np.hypot(x - 10, y + 7.843)
    reg = {"new end: wall and rounds": (z > 12.5) & (x > 4), "same, by the pocket floor's sharp corner": (z > 12.5) & (x <= 4) & (z < 18.2),
           "axle-side wall, z -7..12.5": (z > -7) & (z <= 12.5) & (y < -2.5) & (x > 4), "axle-side wall by the bore, z -9..-7": (z > -9) & (z <= -7) & (y < -2.5) & (x > 4) & (A > 3.4),
           "pocket face over the bore": (abs(y + 2.55) < 0.02) & (x > 4) & (x < 17.4) & (z < -6) & (z > -12.4),
           "far wall": (y > 2.5) & (z > -12) & (z <= 12.5) & (x > 4)}
    away = np.linalg.norm(S - np.array(B.HOLD) + np.array([0, 0.1, 0]), axis=1) > 2.0
    out = {}
    for k, m in reg.items():
        m = m & away
        i, j = np.argmax(np.where(m, v, -1)), np.argmax(np.where(m, s1, -1e9))
        out[k] = dict(vm_MPa=round(float(v[i]), 1), at=S[i].round(1).tolist(), tension_MPa=round(float(s1[j]), 1), tension_at=S[j].round(1).tolist(), peeq_pct=round(100 * float(q[m].max()), 3))
    if "peeq" in f:
        b = P.post(r)
        out["bore"] = {k: b["clamp_bore"][k] for k in ("volume_over_0p1pct_mm3", "volume_over_1pct_mm3", "deepest_over_1pct_mm")}
        out["pocket face over the bore"]["peeq_element_pct"] = b["slot_face_over_bore"].get("peeq_element_pct")
    return out


def main():
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated", "yield_MPa": 460}
    for a in sys.argv[1:]:
        shape, load, mesh = a.split(":")
        if (shape, load) == ("old", "dry"):
            r = fe.load(OLD[mesh])
        else:
            c = case(shape, load, mesh)
            where = next((w for w in ("local", "winder") if fe.is_cached(c, where=w)), WHERE)
            if where == "local" and not fe.is_cached(c, where="local"):
                print("gate", wait_for_memory(2.0, hold_s=20), flush=True)
            r = fe.solve(c, where=where, timeout_s=5400, quiet=True)
            d = json.loads(OUT.read_text(encoding="utf-8"))
        d[a] = dict(key=r["key"], n_nodes=r["n_nodes"], axle_N=LOADS[load], equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], solve_s=r["solve_s"], spots=post(r))
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, json.dumps(d[a], default=float), flush=True)


if __name__ == "__main__":
    main()
