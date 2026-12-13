"""DRY-FIX: LimbClamp (FE-BOW's self-equilibrating 3-body contact assembly) elastic-plastic at the true dry-fire peak.

Load: FE-BOW's case scales with the axle load (F_clamp 1985 N = AS-SIZE-FE's 154 gr E40 axle load; DRY-LOADS tables.py
convention). Dry fire b E35 EA 222.5: axle 3588.54 N; C E40: 4003.18 N (simulated, docs/dryfire/dry_loads.json).
Material: 7075-T6 bilinear 503 -> 572 MPa at 5 % plastic (as dry_fix_fe.py), steel pin elastic.
Two blind-corner mesh sizes (h 0.25 and 0.18) for the plastic zone. Runs on Winder (about 1.6-3 GB; coordinator 12-13: nothing over 1 GB on this PC until 07:30).

  python docs/dryfire/dry_fix_clamp.py        -> docs/dryfire/dry_fix_clamp.json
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
from docs.fe.crosscheck import fe_bow as FB  # noqa: E402
from docs.fe.crosscheck import bow_geom as BG  # noqa: E402
from docs.dryfire.dry_fix_fe import EP, reached_fraction  # noqa: E402

OUT = HERE / "dry_fix_clamp.json"
WHERE = os.environ.get("PX2_FE_WHERE", "winder")  # coordinator 12-13 01:05: solves over 1 GB go to Winder
AXLE = {"b_E35": 3588.54, "C_E40": 4003.18}


def post(r):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    pq = f.get("peeq")
    body = f.get("body")  # per element
    m0 = np.zeros(len(X), bool)
    m0[np.unique(f["tets"][body == 0]) if body is not None else slice(None)] = True
    loc = (X - BG.T_CLAMP) @ BG.R_CLAMP.T  # p_loc = (p_B - T) R^T
    blind = m0 & (np.linalg.norm(loc - np.array([12.1, -5.3, -9.0]), axis=1) < 1.5)
    wall = m0 & (loc[:, 0] > 4.0) & (loc[:, 0] < 20.0) & (loc[:, 1] > -5.6) & (loc[:, 1] < -2.5) & (loc[:, 2] > -7.0) & (loc[:, 2] < 14.8)
    out = {}
    for k, m in (("wall", wall), ("blind_corner_1p5mm", blind), ("clamp_body", m0)):
        i = int(np.argmax(np.where(m, vm, -1.0)))
        e = dict(vm_MPa=round(float(vm[i]), 1), at_loc=[round(float(v), 2) for v in loc[i]])
        if pq is not None:
            j = int(np.argmax(np.where(m, pq, -1.0)))
            e["peeq_max"] = round(float(pq[j]), 5)
            e["peeq_at_loc"] = [round(float(v), 2) for v in loc[j]]
            # plastic zone extent: farthest node with PEEQ > 0.2 % from the PEEQ peak
            mz = m & (pq > 0.002)
            e["n_nodes_peeq_gt_0p2pct"] = int(mz.sum())
            e["zone_radius_mm"] = round(float(np.max(np.linalg.norm(loc[mz] - loc[j], axis=1))) if mz.any() else 0.0, 3)
        out[k] = e
    u = f.get("disp")
    if u is not None:
        out["max_disp_clamp_mm"] = round(float(np.max(np.linalg.norm(u[m0], axis=1))), 4)
    del f
    gc.collect()
    return out


def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    jobs = [("b_E35", 0.25), ("b_E35", 0.18), ("C_E40", 0.25)]
    for tag, hb in jobs:
        slot = f"clamp_ep_{tag}_hb{int(round(hb * 100)):03d}"
        c = FB.clamp_assembly_case(F_clamp=AXLE[tag], converge=False, h_blind=hb, name="dryfix_" + slot)
        c["material"] = [EP, "steel", EP]
        c["first_inc"] = 0.2
        t0 = time.time()
        try:
            r = fe.solve(c, where=WHERE, timeout_s=5400.0, quiet=True)
            e = dict(status="ok", key=r["key"], n_nodes=r["n_nodes"], axle_N=AXLE[tag], h_blind=hb,
                     peak_vm=round(float(r["peak_vm"]), 1), max_peeq=r.get("max_peeq"), mem_GB=r.get("mem_GB"),
                     solve_s=r.get("solve_s"), eq_err_pct=(r.get("reaction_audit") or {}).get("equilibrium_error_pct"),
                     post=post(r))
            del r
        except fe.FEError as exc:
            e = dict(status="no convergence", error=str(exc)[:300], fraction_reached=reached_fraction(str(exc)))
        e["secs"] = round(time.time() - t0, 1)
        res[slot] = e
        OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(time.strftime("%H:%M:%S"), slot, json.dumps(e)[:400], flush=True)
        gc.collect()


if __name__ == "__main__":
    main()
