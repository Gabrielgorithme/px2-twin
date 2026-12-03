"""TRIG-MFG: where the 7075 stress peaks sit around the new nut pocket, and what is a real notch stress.

The box statistics of mfg_nut_fe.py (vm max / p95 over a box, cells within 0.1 mm of a contact node dropped) mix two
things: rigid-contact edge singularities (an insert corner bearing on the end of a 7075 wall; mesh-dependent, not
judged, TRIG-CHK2 Decision P3-2) and true notch stresses at the new free radii (the R0.60 shoulder relief, the R0.625
pocket end), which an R0.6 arc on an h 0.01 mesh resolves. This script separates them: for the governing 600 N mu 0.30
cases it reports the max principal and von Mises along each free arc of the pocket, versus the distance from the nearest
contact node, on the common old+newD grid (identical mesh lines), and the same quantities for `old` in the same places.

    python docs/trigger_mfg/mfg_nut_hotspots.py 1      (or 2)   -> docs/trigger_mfg/mfg_nut_hotspots.json
Loads simulated (TRIG-FIX run maxima); stresses assumed (2D plane strain FE, rigid contact); nothing measured.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mfg_nut_fe as F  # noqa: E402

NG, M3 = F.NG, F.M3
OUT = HERE / "mfg_nut_hotspots.json"


def arcs_of(g):
    """Free arcs of the 7075 pocket (centre, radius, angular range in the local (s, z) plane, deg)."""
    if "c_e" in g:
        (cs, cz), r = NG.b_centre(g)
        rr = g["r_rel"]
        return {"pocket end R0.625": ((cs, cz), r, 90.0, 270.0),
                "shoulder relief R0.60": ((NG.S_SH - rr, g["z_deep"]), rr, 0.0, 180.0)}
    return {}


def run(level):
    import chk2v2_sections_fe as SF
    res = {}
    for gname in ("newD", "old"):
        g = F.GEOMS[gname]
        pb = F.Problem(g, level, F.GEOMS[F.COMMON[gname]])
        M = pb.M
        sel = np.where(M.mats == 3)[0]
        X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
        cn = np.array([M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
        dmin = np.min(np.hypot(X[:, None, 0] - cn[None, :, 0], X[:, None, 1] - cn[None, :, 1]), axis=1)
        XB = NG.C_NS + X[:, :1] * NG.T_OUT - X[:, 1:] * NG.D_NS
        near_bore = np.hypot(*(XB - NG.PIV_B).T) < F.FN.R_BORE + 0.3
        arcs = arcs_of(F.GEOMS["newD"])
        h = F.P.LEVELS[level][0]                  # h_min of the level (not the smallest grid gap)
        out = {"n_nodes": int(len(M.Pu)), "h_min": round(h, 4), "arcs": {}, "top_cells": []}
        masks = {}
        for name, (c, r, a0, a1) in arcs.items():
            d = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1])
            ang = np.degrees(np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0])) % 360
            band = (d > r) & (d < r + 2.5 * h + 0.005) & (ang >= a0 - 1) & (ang <= a1 + 1)
            masks[name] = band
        worst = {}
        scale = M3.N_NS[(600, 0.3)] / F.W
        gsets = F.gap_sets(g)
        for gsn, gs in gsets.items():
            for k, sc in enumerate(M3.S_TRAVEL):
                if k not in (0, len(M3.S_TRAVEL) // 2, len(M3.S_TRAVEL) - 1):
                    continue
                for fdir in (+1, -1):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, gs, "free")
                    u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                    vm, smin, smax = SF.cell_stress(M, u, sel, 0.33)
                    for name, band in masks.items():
                        for dlim in (0.0, 0.1, 0.2, 0.3):
                            m = band & (dmin > dlim) & ~near_bore
                            if not m.any():
                                continue
                            i = np.where(m)[0][np.argmax(smax[m])]
                            j = np.where(m)[0][np.argmax(vm[m])]
                            key = (name, dlim)
                            if key not in worst or smax[i] > worst[key]["s1_max"]:
                                worst[key] = {"s1_max": round(float(smax[i]), 1),
                                              "s1_at_local": [round(float(X[i, 0]), 3), round(float(X[i, 1]), 3)],
                                              "vm_max": round(float(vm[j]), 1),
                                              "case": [gsn, sc, fdir]}
                    allm = ~near_bore & (dmin > 0.1)
                    for i in np.argsort(-vm * allm)[:3]:
                        out["top_cells"].append({"vm": round(float(vm[i]), 1), "s1": round(float(smax[i]), 1),
                                                 "local": [round(float(X[i, 0]), 3), round(float(X[i, 1]), 3)],
                                                 "d_contact": round(float(dmin[i]), 3), "case": [gsn, sc, fdir]})
        for (name, dlim), v in worst.items():
            out["arcs"].setdefault(name, {})[f"cells_farther_than_{dlim}_from_contact"] = v
        out["top_cells"] = sorted(out["top_cells"], key=lambda r: -r["vm"])[:12]
        res[gname] = out
        print(gname, json.dumps(out["arcs"], indent=1))
    return res


def main(argv):
    level = int(argv[0]) if argv else 1
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    old[f"L{level}"] = run(level)
    old["doc"] = __doc__.split("\n\n")[0]
    OUT.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
