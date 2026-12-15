"""BOW-CAD: LimbClamp blind axle-bore corner with the machinable R0.5 (Gabriel's 0.5 mm corner-radius end mill).

Model: FE-BOW's self-equilibrating 3-body contact assembly (docs/fe/crosscheck/fe_bow.py clamp_assembly_case, audited),
with two geometry changes, both from the CAD:
- the clamp is Gabriel's LimbClamp.SLDPRT after BOW-CAD's `BlindBoreCornerR0.5` fillet (docs/fe/inputs/LimbClamp_R05.step,
  4474.24 mm3; FE-BOW used LimbClamp.step, 4473.85 mm3, sharp corner);
- the 6X25 pin carries its CAD end round R0.5 (Bearings/6X25.SLDPRT: torus r 2.5 -> 3.0 over 0.5 mm at each end).
  FE-BOW's plain pin end at z_loc -9.1 would cut 0.2 mm into the new fillet.
Loads (simulated): shot = FE-BOW / AS-SIZE-FE 154 gr E40 axle load 1985 N (conservative for the E37 design case);
dry fire = DRY-LOADS true peak C E40 EA 222.5, 4003.18 N (docs/dryfire/dry_loads.json, DRY-FIX 1.3), elastic-plastic
7075-T6 bilinear 503 -> 572 MPa at 5 % (DRY-FIX's curve). Two mesh densities at the corner (h 0.12 / 0.08 mm).

    python docs/bow_cad/clamp_r05_fe.py     -> docs/bow_cad/clamp_r05_fe.json (one line per case on stdout)
"""
from __future__ import annotations

import gc
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.fe.crosscheck import bow_geom as BG  # noqa: E402
from docs.fe.crosscheck import fe_bow as FB  # noqa: E402

STEP_R05 = REPO / "docs" / "fe" / "inputs" / "LimbClamp_R05.step"
OUT = HERE / os.environ.get("CLAMP_OUT", "clamp_r05_fe.json")  # a second process writes its own file
WHERE = os.environ.get("PX2_FE_WHERE", "winder")
R_FILLET = 0.5
F_SHOT = 1985.0      # N, 154 gr E40 axle load (FE-BOW, AS-SIZE-FE)
F_DRY = 4003.18      # N, dry fire C E40 EA 222.5 (DRY-LOADS, DRY-FIX 1.3)
from docs.dryfire.dry_fix_fe import EP  # noqa: E402  (7075-T6 bilinear 503 -> 572 MPa at 5 %, DRY-FIX's curve)


def limb_clamp_assembly_r05(gmsh):
    """clamp_geom.limb_clamp_assembly with the R0.5 STEP and the pin's R0.5 end round."""
    occ = gmsh.model.occ
    part = occ.importShapes(str(STEP_R05))
    sp_ = occ.addBox(0.5, -2.6, 15.2, 19.0, 5.2, 6.8)
    clamp_vols, _ = occ.fuse(part, [(3, sp_)])
    px, py, pr = BG.PIN_LOC
    z0, z1 = BG.Z_PIN_LOC
    pin = occ.addCylinder(px, py, z0, 0, 0, z1 - z0, pr)
    occ.synchronize()
    top = [t for d, t in gmsh.model.getEntitiesInBoundingBox(px - pr - 0.1, py - pr - 0.1, z1 - 0.01,
                                                             px + pr + 0.1, py + pr + 0.1, z1 + 0.01, 1)]
    pin_v = occ.fillet([pin], top, [R_FILLET], removeVolume=True)
    ext_blk = occ.addBox(0.0, -13.5, -17.0, 20.0, 6.0, 8.0)
    ext_bore = occ.addCylinder(px, py, -17.5, 0, 0, 9.0, pr)
    ext_m3_1 = occ.addCylinder(3.493, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_m3_2 = occ.addCylinder(16.507, -14.0, -13.0, 0, 7.0, 0, 1.25)
    ext_vols, _ = occ.cut([(3, ext_blk)], [(3, ext_bore), (3, ext_m3_1), (3, ext_m3_2)])
    all_vols = clamp_vols + list(pin_v) + ext_vols
    occ.affineTransform(all_vols, BG._occ_affine_4x4())
    occ.synchronize()


def case(F, h_blind, ep, name, free_end=False):
    c = FB.clamp_assembly_case(F_clamp=F, converge=False, h_blind=h_blind, name=name)
    if free_end:
        # sensitivity: FE-BOW holds the pin's blind end (z_loc -9.1) in x and y (assumed). The real pin end is free in the
        # blind bore; it is held by the bore contact and, beyond z_loc -17, by the cam's bearing. Drop that support.
        c["fix"] = [fx for fx in c["fix"] if fx.get("dofs") != "xy"]
    c["geometry"] = {"py": "docs.bow_cad.clamp_r05_fe:limb_clamp_assembly_r05"}
    # the corner ball: the fillet runs z_loc -9.0 .. -9.5 around the bore; refine a 1.2 mm ball on the loaded side
    for r in c["refine"]:
        if r["h"] == h_blind:
            r["r"] = 1.2
            r["at"] = BG.clamp_to_B([12.1, -5.3, -9.25]).tolist()
    if ep:
        c["material"] = [EP, "steel", EP]
        c["first_inc"] = 0.2
    return c


def post(r):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    pq = f.get("peeq")
    body = f.get("body")
    m0 = np.zeros(len(X), bool)
    m0[np.unique(f["tets"][body == 0]) if body is not None else slice(None)] = True
    loc = (X - BG.T_CLAMP) @ BG.R_CLAMP.T
    rr = np.hypot(loc[:, 0] - 10.0, loc[:, 1] + 7.75)
    # the fillet surface and the material just behind it: z_loc -9.6 .. -8.9, radius 2.4 .. 3.6 from the bore axis
    corner = m0 & (loc[:, 2] > -9.6) & (loc[:, 2] < -8.9) & (rr > 2.4) & (rr < 3.6)
    ball = m0 & (np.linalg.norm(loc - np.array([12.1, -5.3, -9.25]), axis=1) < 1.5)
    wall = m0 & (loc[:, 0] > 4.0) & (loc[:, 0] < 20.0) & (loc[:, 1] > -5.6) & (loc[:, 1] < -2.5) & (loc[:, 2] > -7.0) & (loc[:, 2] < 14.8)
    out = {}
    for k, m in (("fillet_corner", corner), ("corner_ball_1p5", ball), ("wall", wall), ("clamp_body", m0)):
        i = int(np.argmax(np.where(m, vm, -1.0)))
        e = dict(vm_MPa=round(float(vm[i]), 1), at_loc=[round(float(v), 3) for v in loc[i]],
                 r_from_axis=round(float(rr[i]), 3), n=int(m.sum()))
        s = f["stress"][m]
        S = np.stack([np.stack([s[:, 0], s[:, 3], s[:, 5]], -1), np.stack([s[:, 3], s[:, 1], s[:, 4]], -1),
                      np.stack([s[:, 5], s[:, 4], s[:, 2]], -1)], 1)
        ev = np.linalg.eigvalsh(S)
        e["p1_max_MPa"] = round(float(ev[:, 2].max()), 1)    # max principal (fatigue, SWT at R = 0)
        e["p3_min_MPa"] = round(float(ev[:, 0].min()), 1)
        if pq is not None:
            j = int(np.argmax(np.where(m, pq, -1.0)))
            e["peeq_max"] = round(float(pq[j]), 5)
            mz = m & (pq > 0.002)
            e["n_peeq_gt_0p2pct"] = int(mz.sum())
        out[k] = e
    u = f.get("disp")
    if u is not None:
        out["max_disp_clamp_mm"] = round(float(np.max(np.linalg.norm(u[m0], axis=1))), 4)
    del f
    gc.collect()
    return out


JOBS = [("shot_h012", F_SHOT, 0.12, False), ("shot_h008", F_SHOT, 0.08, False),
        ("dry_C_E40_ep_h012", F_DRY, 0.12, True), ("dry_C_E40_ep_h008", F_DRY, 0.08, True),
        ("shot_h012_freeend", F_SHOT, 0.12, False), ("shot_h010", F_SHOT, 0.10, False)]


def main(only=None):
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    jobs = sorted(JOBS, key=lambda j: only.index(j[0]) if only and j[0] in only else 99)  # run in the order asked
    for slot, F, hb, ep in jobs:
        free_end = slot.endswith("_freeend")
        if only and slot not in only:
            continue
        if res.get(slot, {}).get("status") == "ok" and not os.environ.get("REPOST"):  # REPOST=1: re-post from cache
            print(slot, "done", flush=True)
            continue
        c = case(F, hb, ep, "bowcad_clamp_r05_" + slot, free_end=free_end)
        t0 = time.time()
        try:
            r = fe.solve(c, where=WHERE, timeout_s=float(os.environ.get("CLAMP_TIMEOUT", "2400")), quiet=True)
            e = dict(status="ok", key=r["key"], n_nodes=r["n_nodes"], F_axle_N=F, h_blind=hb, ep=ep,
                     peak_vm_in_wall_box=round(float(r["peak_vm"]), 1), mem_GB=r.get("mem_GB"),
                     eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"), post=post(r))
            del r
        except fe.FEError as exc:
            e = dict(status="error", error=str(exc)[:400])
        e["secs"] = round(time.time() - t0, 1)
        res[slot] = e
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(time.strftime("%H:%M:%S"), slot, json.dumps(e)[:600], flush=True)
        gc.collect()


if __name__ == "__main__":
    main(sys.argv[1:] or None)
