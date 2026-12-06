"""MID-BR: the two bridge load cases bridge_study.py does not cover, per newton, on the coupled 2D model.

    python docs/carriage/MID-BR/bridge_stow_cases.py      # -> bridge_stow_cases_metrics.json

- L4 hand stowing: while the carriage is swung into (or out of) the stowed pose by hand, the front pin rides the
  curved slot about ARC_C and may press outward on its outer flank R19.1, i.e. straight on the bridge. 1 N radial,
  outward, spread over the slider flat (3.0 mm of arc), at 25, 40 and 55 deg from vertical (the grooved part of the
  flank is 22-57 deg), all on MidPlateV2 (bound: OutPlateV2 also has this flank, 2.0 thick).
- L3 handling: 1 N down on the stack front (MidPlateV2's lower front screw; the tie shares it with OutPlateV2).
  bridge_study.py has it at its two levels already; it is repeated here so both cases share one mesh pair.
Model: bridge_study.build / build_out / tie_matrix (MidPlateV2 + OutPlateV2 tied at the front screws, rear holes
held), groove 66.1 and as drawn, mesh h0 0.35 and 0.2 (two-density check). Labels: simulated per-N stresses
(plane-stress LST membrane); the force magnitudes are applied in the handoff (assumed).
"""

from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import shapely

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bridge_study as BS  # noqa: E402
import fe2d  # noqa: E402
import geom  # noqa: E402

OUT = HERE / "bridge_stow_cases_metrics.json"
ANGLES = (25.0, 40.0, 55.0)


def arc_flank_load(nodes, tris, ang_deg, F=1.0, R=geom.R_SLOT_OUT):
    cx, cz = geom.ARC_C
    a = math.radians(ang_deg)
    half = 0.5 * BS.FLAT / R

    def m(p, q):
        def ok(r):
            rr = np.hypot(r[:, 0] - cx, r[:, 1] - cz)
            th = np.arctan2(r[:, 0] - cx, r[:, 1] - cz)
            return (np.abs(rr - R) < 0.12) & (np.abs(th - a) < half)
        return ok(p) & ok(q)
    f, n_edges = fe2d.edge_load(nodes, tris, m, [F * math.sin(a), F * math.cos(a)])
    return f


def main():
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx)
    zone = BS.bridge_zone()
    res = {"task": "MID-BR", "doc": __doc__.split("\n\n")[1], "levels": {}}
    for h0 in (0.35, 0.2):
        so, no, to, tout = BS.build_out(geo, h0)
        Ko = fe2d.assemble(no, to, tout, BS.E, BS.NU)
        lvl = {}
        for gname, groove in (("as drawn", None), ("groove 66.1", g)):
            dom, nodes, tris, t = BS.build(geo, groove, h0)
            Km = fe2d.assemble(nodes, tris, t, BS.E, BS.NU)
            nm = len(nodes)
            ndof = 2 * (nm + len(no))
            K = sp.block_diag([Km, Ko]).tocsr() + BS.tie_matrix(nodes, no, nm, ndof)
            rh_m = BS.hole_nodes(nodes, BS.REAR_HOLES)
            rh_o = BS.hole_nodes(no, BS.REAR_HOLES) + nm
            sol = fe2d.Solver(K, np.concatenate([2 * rh_m, 2 * rh_m + 1, 2 * rh_o, 2 * rh_o + 1]))
            tn = np.zeros(nm)
            np.maximum.at(tn, tris.ravel(), np.repeat(t, 6))
            inz = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1]) & (tn > 0.5)
            r = {}
            for ang in ANGLES:
                f = np.zeros(ndof)
                f[:2 * nm] = arc_flank_load(nodes, tris, ang)
                assert abs(np.hypot(f[0::2].sum(), f[1::2].sum()) - 1.0) < 1e-6, "flank load not applied"
                pk = BS.peak(nodes, fe2d.stresses(nodes, tris, sol.solve(f)[:2 * nm], BS.E, BS.NU), inz)
                r[f"L4 arc flank {ang:.0f} deg, per N"] = dict(vm=round(pk["vm_MPa"], 3), p1=round(pk["p1_MPa"], 3),
                                                              at=pk["at_vm"])
            f = np.zeros(ndof)
            f[:2 * nm], _ = fe2d.edge_load(nodes, tris, lambda a, b: (np.hypot(a[:, 0] - 9.5, a[:, 1] - 0.97) < 1.75)
                                           & (np.hypot(b[:, 0] - 9.5, b[:, 1] - 0.97) < 1.75), [0.0, -1.0])
            pk = BS.peak(nodes, fe2d.stresses(nodes, tris, sol.solve(f)[:2 * nm], BS.E, BS.NU), inz)
            r["L3 stack front 1 N down, per N"] = dict(vm=round(pk["vm_MPa"], 3), p1=round(pk["p1_MPa"], 3),
                                                      at=pk["at_vm"])
            sol.free()
            del sol, K, Km
            gc.collect()
            lvl[gname] = r
            print(h0, gname, json.dumps(r), flush=True)
        res["levels"][str(h0)] = lvl
    res["peak_memory"] = fe2d.peak_memory_GB()
    res["labels"] = {"stress": "simulated (plane-stress LST membrane, per N)", "supports": "assumed (rear holes held, "
                     "front screws tied)"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("peak memory", res["peak_memory"])


if __name__ == "__main__":
    main()
