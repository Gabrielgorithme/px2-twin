"""CLAMP-BORE: the limb clamp's axle bore at the dry-fire load, with the axle as it really sits.

What changed from DRYFIRE-GAINS' clamp_ep.py (same clamp STEP as his CAD, same limb loads, cap, screws' ties and yield curve):
- the axle is 6.00 in the 6.05 bore (it was drawn 6.05, no clearance). The halves close face to face (CAD), so it is loose: it is
  drawn tilted across the clearance, touching the cap at the mouth and the clamp at the blind end, which is how the load seats it;
- its blind end is FREE. The old model held that end face to ground in x and y, and ground took 4674 N there (2267 N applied);
- it runs on to the middle of the cam (z -21.6, plane of symmetry between the two clamps) and is held there;
- its end round is a parameter: ISO 3096 table 3 allows 0.1 to 0.9 (radial) / 1.0 (axial) for this size; his CAD draws R0.5;
- cap and clamp are one body joined under the two screws, instead of two bodies with ties and a sliding split face (which let the cap rock);
- the mesh is fine along the whole arc where the axle's end presses, not in one ball.

    python -m docs.dryfire.clamp_bore.bore <shape>:<mesh>[:r<end round>][:el][:part] ...     -> bore.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.gains import cases as G
from docs.dryfire.gains import clamp_shift as S
from docs.dryfire.gains.clamp_ep import EP460
from docs.fe.crosscheck import bow_geom as BG
from docs.fe.crosscheck.fe_bow import _box_loc, clamp_split
from tools import fe
from tools.fe.memgate import wait_for_memory

HERE = Path(__file__).resolve().parent
OUT = HERE / "bore.json"
PX, PY = BG.PIN_LOC[:2]
RB, RP, Z_END, Z_MID, Z_MOUTH = 3.025, 3.0, -9.1, -21.6, -17.0
_Re, _Rf, _n = clamp_split("brace")
D = np.array([_n, _Re + _Rf]) / np.hypot(_n, _Re + _Rf)       # the way the axle's blind end pushes into the clamp (part x, y)
WHERE, PEAK_GB = "local", 2.5       # this PC, one solve at a time: Winder off limits from 12-23 15:55
MESH = {"t": 0.4, "a": 0.22, "b": 0.14, "c": 0.10}
# shapes: radial clearance of the axle, and a slight taper opening the bore's inner end (z where it starts, depth at z -9)
SHAPES = {"s31": {}, "fit": {"clr": 0.01}, "roll": {"roll": [-10.4, 0.05]}}
PRESS = 0.002          # the drawn axle bites 2 um at each end, so that contact holds the clamp from the first iteration (else it is a free body)
E = [-float(D[1]), float(D[0])]                               # across the push: the limb's load is balanced there
HOLD = [19.9, 4.6, 12.0]     # one node held along E only: stops the clamp from turning round the axle (frictionless); its force is reported


def build(gmsh, shape="s31", r_end=0.5, clr=None, roll=None):
    """clr: a closer bore is drawn as a thicker axle in the 6.05 bore (the same contact, no sliver of metal to mesh)."""
    occ = gmsh.model.occ
    rp = RB - clr if clr else RP
    part = occ.importShapes(str(G.step("clamp", "s31")))
    vols, _ = occ.fuse(part, [(3, occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8))])
    occ.translate(vols, 0, 0.1, 0)
    if roll:
        z0, dep = roll
        vols, _ = occ.cut(vols, [(3, occ.addCone(PX, PY, z0, 0, 0, -9.0 - z0, RB, RB + dep))])
    zc = Z_END - r_end
    pin = occ.addCylinder(0, 0, Z_MID, 0, 0, Z_END - Z_MID, rp)
    occ.synchronize()
    top = [t for d, t in gmsh.model.getEntitiesInBoundingBox(-3.1, -3.1, Z_END - 0.01, 3.1, 3.1, Z_END + 0.01, 1)]
    pin_v = occ.fillet([pin], top, [r_end], removeVolume=True)
    c = RB - rp + PRESS
    tilt = 2 * c / (zc - Z_MOUTH)                              # across the clearance between mouth and blind end
    occ.rotate(pin_v, 0, 0, Z_MOUTH, -D[1], D[0], 0, tilt)     # z axis leans towards +D
    occ.translate(pin_v, PX - c * D[0], PY - c * D[1], 0)
    # cap: joined to the clamp under the two screws (r 3.2, tight screws), 0.5 mm clear of it elsewhere (the faces part under this load)
    blk = occ.addBox(0.0, -13.5, -17.0, 20.0, 6.0, 8.0)
    gap, _ = occ.cut([(3, occ.addBox(-0.1, -8.0, -17.1, 20.2, 0.6, 8.2))], [(3, occ.addCylinder(x, -9.0, -13.0, 0, 3.0, 0, 3.2)) for x in (3.493, 16.507)])
    cut = [(3, occ.addCylinder(PX, PY, -17.5, 0, 0, 9.0, RB))] + gap
    ext, _ = occ.cut([(3, blk)], cut)
    vols, _ = occ.fuse(vols, ext)
    old, pin_v = pin_v, occ.copy(pin_v)                        # the axle after the clamp: body 0 is the clamp, body 1 the axle
    occ.remove(old, recursive=True)
    occ.affineTransform(list(vols) + list(pin_v), BG._occ_affine_4x4())
    occ.synchronize()


def ring(h, z, side, rho, tmin):
    """gmsh size: h within rho of the bore's line at part z, on the side the axle pushes (side +1 clamp, -1 cap)."""
    L = [" + ".join(f"({BG.R_CLAMP[i, j]:.9f})*({v}-({BG.T_CLAMP[j]:.6f}))" for j, v in enumerate("xyz")) for i in range(3)]
    x, y, zz = f"(({L[0]})-{PX})", f"(({L[1]})-({PY}))", f"({L[2]})"
    t = f"({side}*({D[0]:.6f}*{x}+{D[1]:.6f}*{y}))"
    return f"{h} + 0.3*Max(0, Sqrt((Sqrt({x}^2+{y}^2)-{RB})^2+({zz}-({z}))^2+Max(0,{tmin}-{t})^2)-{rho})"


def case(shape="s31", mesh="a", r_end=0.5, ep=True, F=G.PIN, part=False):
    """part: the first solves let the cap touch the axle only up to z -11.4 (:part); the full length is right, its flank bears at the blind end too."""
    c = S.case("s31", "m1")
    h = MESH[mesh]
    c["name"] = f"CB_{shape}_{mesh}_r{int(round(r_end * 100)):03d}" + ("" if ep else "_el")
    c["geometry"] = {"py": "docs.dryfire.clamp_bore.bore:build", "args": {"shape": shape, "r_end": r_end, **SHAPES[shape]}, "cache_tag": "cb4_" + G.tag("clamp", "s31")}
    at = lambda p: BG.clamp_to_B(p).tolist()  # noqa: E731
    c["h"], c["high_order_optimize"] = 2.2, 1
    c["refine"] = [dict(at=at([12.0, -4.0, -4.0]), r=6.0, h=1.2), dict(at=at([PX, PY, -13.0]), r=5.0, h=0.9),
                   dict(at=at([19.5, -7.5, -17.0]), r=1.0, h=0.5), dict(at=at([S.HOT[0], S.HOT[1] + 0.1, S.HOT[2]]), r=1.4, h=max(0.3, 2 * h))]
    c["fields"] = [ring(h, Z_END - r_end - 0.15, 1, 0.45, 1.3), ring(0.35, Z_MOUTH, -1, 0.4, 1.3)]
    pin = {"box": _box_loc([5, -12, -17.8], [15, -3, Z_END - 0.03], 0.0), "body": 1}
    for k in (0, 1):
        c["contacts"][k].update(master=pin)
    c["contacts"][0]["slave"]["box"] = _box_loc([6.5, -7.6, -14.6], [13.5, -4.6, -8.99], 0.05)      # each half touches at its own end only
    c["contacts"] = c["contacts"][:2]
    if "roll" in SHAPES[shape]:                                 # the tapered wall is no longer on the bore's cylinder
        c["high_order_optimize"] = 0                           # gmsh hangs there on the taper
        c["contacts"][0]["slave"]["tol"] = 0.12
    c["contacts"][1]["slave"]["body"] = 0
    c["ties"] = []
    c["contacts"][1]["slave"]["box"] = _box_loc([6.5, -11.0, -17.01], [13.5, -7.9, -11.4 if part else -8.99], 0.05)
    c["fix"] = [fe.fix({"box": _box_loc([5, -12, Z_MID - 0.05], [15, -3, Z_MID + 0.05], 0.0), "body": 1}, "xyz"), c["fix"][2],
                {**fe.stabilize(at(HOLD), "x", body=0), "rect": [BG.clamp_vec_B([*E, 0]).tolist(), [0.0, 0.0, 1.0]]}]
    k0 = F / G.PIN
    for ld in c["loads"]:
        ld["force"] = [v * k0 for v in ld["force"]]
    c["material"] = [EP460, "steel"] if ep else ["7075-T6", "steel"]
    c["allowable"] = [460.0, 1300.0]
    c["first_inc"] = 0.1
    return c


def main():
    for a in sys.argv[1:]:
        q = a.split(":")
        r_end = next((float(x[1:]) for x in q[2:] if x[0] == "r" and x != "roll"), 0.5)
        c = case(q[0], q[1], r_end, "el" not in q, part="part" in q)
        if "mesh" in q:
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh
            import time
            t = time.time()
            m = build_mesh(normalise(c), c["h"], c["refine"])
            m = m[0] if isinstance(m, tuple) else m
            L = (m.nodes - BG.T_CLAMP) @ BG.R_CLAMP.T
            for b in range(2):
                n = np.unique(m.tets[m.body == b])
                print(b, len(n), L[n].min(0).round(3), L[n].max(0).round(3), flush=True)
            print("secs", time.time() - t)
            continue
        if not fe.is_cached(c, where=WHERE):
            print("gate", wait_for_memory(PEAK_GB), flush=True)
        r = fe.solve(c, where=WHERE, timeout_s=5400, quiet=True)
        print("DONE", a, r["key"], r["n_nodes"], r["solve_s"], r["mem_GB"], r.get("max_peeq"), r["max_disp"], r["reactions"], r["warnings"], flush=True)


if __name__ == "__main__":
    main()
