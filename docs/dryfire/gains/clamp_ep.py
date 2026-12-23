"""DRYFIRE-GAINS: the limb clamp's new shape (LimbClamp_g1.step, in his CAD) at the dry-fire load, elastic-plastic on his minimum yield:
how much permanent strain the limb slot's face over the axle bore keeps, and how deep. Same contact model as cases.py's clamp row,
mesh refined at that spot (h 0.25) instead of at the bore's end round. Solved on this PC (Winder off limits 12-23).

7075-T6 bilinear: yield 460 MPa (ledger #24, the plate's guaranteed minimum), same hardening slope as DRY-FIX's 503 -> 572 at 5 %.

    python -m docs.dryfire.gains.clamp_ep ep|el [mesh]     -> clamp_ep.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.dry_fix_fe import EP
from docs.dryfire.gains import cases as G
from docs.fe.crosscheck import bow_geom as BG
from tools import fe
from tools.fe.memgate import wait_for_memory

HERE = Path(__file__).resolve().parent
HOT = (10.66, -2.55, -9.78)
EP460 = {**EP, "name": "7075-T6-ep460", "Sy": 460.0, "plastic": [[460.0, 0.0], [529.0, 0.05]]}


def case(ep):
    c = G.clamp("g1")
    c["name"] = "DGG_clamp_g1_" + ("ep460" if ep else "el")
    at = lambda p: BG.clamp_to_B(p).tolist()  # noqa: E731
    c["refine"] = [dict(at=at([12.0, -4.0, -2.0]), r=9.0, h=1.1), dict(at=at([10.0, -7.743, -13.0]), r=5.5, h=0.85),
                   dict(at=at([12.1, -5.3, -9.25]), r=1.2, h=0.25), dict(at=at(HOT), r=1.8, h=0.25), dict(at=at([19.5, -7.5, -17.0]), r=1.0, h=0.5)]
    if ep:
        c["material"] = [EP460, "steel", EP460]
        c["first_inc"] = 0.4
    return c


def post(r):
    f = r.fields()
    X, vm, body = f["nodes"], f["vm"], f["body"]
    m0 = np.zeros(len(X), bool)
    m0[np.unique(f["tets"][body == 0])] = True
    L = (X - BG.T_CLAMP) @ BG.R_CLAMP.T
    pq = f.get("peeq")
    over = m0 & (L[:, 0] > 7) & (L[:, 0] < 15) & (L[:, 2] > -13) & (L[:, 2] < -7)
    out = {"by_depth": []}
    for a, b in ((-0.02, 0.02), (0.02, 0.15), (0.15, 0.3), (0.3, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 2.2)):
        m = over & (-2.55 - L[:, 1] > a) & (-2.55 - L[:, 1] <= b)
        row = dict(depth_mm=[a, b], n=int(m.sum()), vm=round(float(vm[m].max()), 1), at=L[m][np.argmax(vm[m])].round(2).tolist())
        if pq is not None:
            row.update(peeq_max=float(f"{pq[m].max():.3g}"), peeq_at=L[m][np.argmax(pq[m])].round(2).tolist())
        out["by_depth"].append(row)
    if pq is not None:
        s = over & (np.abs(L[:, 1] + 2.55) < 0.02) & (pq > 1e-6)
        out["face_yielded_box_xz"] = [L[s][:, [0, 2]].min(0).round(2).tolist(), L[s][:, [0, 2]].max(0).round(2).tolist()] if s.any() else None
        k = m0 & (np.abs(L[:, 1] + 2.55) >= 0.02)
        i = np.argmax(np.where(m0, pq, -1))
        out["whole_part"] = dict(peeq_max=float(f"{pq[i]:.3g}"), at=L[i].round(2).tolist(), n_over_1pct=int((pq[k] > 0.01).sum()))
    return out


def main():
    ep = sys.argv[1] == "ep"
    c = case(ep)
    print("gate", wait_for_memory(2.9), flush=True)
    r = fe.solve(c, where="local", timeout_s=6000, quiet=True)
    out = HERE / "clamp_ep.json"
    d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    d[c["name"]] = dict(key=r["key"], n_nodes=r["n_nodes"], label="simulated, one density", yield_MPa=460 if ep else None,
                        cable_N=G.TS, axle_N=G.PIN, equilibrium_ok=(r.get("reaction_audit") or {}).get("equilibrium_ok"), warnings=r["warnings"], **post(r))
    out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(d[c["name"]], default=float), flush=True)


if __name__ == "__main__":
    main()
