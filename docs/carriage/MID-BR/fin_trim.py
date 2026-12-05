"""MID-BR: trim the knife-edge fin the groove leaves on the slot flank, and its effect on the bridge (2D coupled).

    python docs/carriage/MID-BR/fin_trim.py      # -> fin_trim.json

The groove's upper edge meets the curved slot's outer flank R19.1 at a shallow angle near B (-7.9, 17.7): the
full-depth material left between groove and slot (|y| 3.5-6.2) tapers to a knife edge there (machining: a thin
fin; stress: the 3D peak sits on its tip). Trim: the fin is removed wherever it is thinner than FIN_MIN, so the
groove opens into the slot over that length and the remaining fin ends with a blunt wall.
Check: coupled 2D model (bridge_study: MidPlateV2 + OutPlateV2 tied at the front screws, rear holes held), L1 at the
two governing stroke points, share 1.0 (the coupled stress does not depend on the share), h0 0.35 and 0.2.
Labels: simulated (membrane); trim geometry: design.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import shapely
from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bridge_study as BS  # noqa: E402
import fe2d  # noqa: E402
import geom  # noqa: E402

FIN_MIN = 1.0


def fin_region(geo, groove_inner):
    mat = unary_union([geom.front_section(geo, y, -60) for y in (3.95, 5.0, 5.85)])
    left = mat.difference(groove_inner)
    air = box(-60, -20, 30, 40).difference(mat)
    thin = left.difference(left.buffer(-FIN_MIN / 2).buffer(FIN_MIN / 2 + 0.01))   # parts narrower than FIN_MIN
    near = groove_inner.buffer(0.05).intersection(air.buffer(FIN_MIN + 0.05))
    fin = thin.intersection(near.buffer(FIN_MIN)).intersection(box(-30, 5, 8, 23.0))
    return unary_union([g for g in getattr(fin, "geoms", [fin]) if g.area > 0.01]).buffer(0)


def main():
    geo, plate, cx = geom.load_all()
    g = geom.groove_polys(geo, plate, cx)
    fin = fin_region(geo, g["inner"])
    g_trim = {"inner": g["inner"].union(fin).buffer(0), "outer": g["outer"]}
    loads = [p for p in BS.stroke_loads(1.0) if abs(p["string_x_B"] + 130.14) < 0.05 or abs(p["string_x_B"] + 138.64) < 0.05]
    zone = BS.bridge_zone()
    res = {"task": "MID-BR", "fin_min_mm": FIN_MIN, "fin_area_mm2": round(fin.area, 2),
           "fin_bounds_B": [round(v, 2) for v in fin.bounds], "levels": {}}
    for h0 in (0.35, 0.2):
        so, no, to, tout = BS.build_out(geo, h0)
        Ko = fe2d.assemble(no, to, tout, BS.E, BS.NU)
        lv = {}
        for name, gg in (("groove 66.1", g), ("groove 66.1 + fin trimmed", g_trim)):
            dom, nodes, tris, t = BS.build(geo, gg, h0)
            Km = fe2d.assemble(nodes, tris, t, BS.E, BS.NU)
            nm = len(nodes)
            ndof = 2 * (nm + len(no))
            K = sp.block_diag([Km, Ko]).tocsr() + BS.tie_matrix(nodes, no, nm, ndof)
            rh_m, rh_o = BS.hole_nodes(nodes, BS.REAR_HOLES), BS.hole_nodes(no, BS.REAR_HOLES) + nm
            sol = fe2d.Solver(K, np.concatenate([2 * rh_m, 2 * rh_m + 1, 2 * rh_o, 2 * rh_o + 1]))
            tn = np.zeros(nm)
            np.maximum.at(tn, tris.ravel(), np.repeat(t, 6))
            inz = shapely.contains_xy(zone, nodes[:, 0], nodes[:, 1]) & (tn > 0.5)
            best = None
            for p in loads:
                f = np.zeros(ndof)
                f[:2 * nm] = (BS.flank_load(nodes, tris, p["xF"], BS.Z_FLANK[p["flank_front"]], p["f_front"])
                              + BS.flank_load(nodes, tris, p["xR"], BS.Z_FLANK[p["flank_rear"]], p["f_rear"]))
                pk = BS.peak(nodes, fe2d.stresses(nodes, tris, sol.solve(f)[:2 * nm], BS.E, BS.NU), inz)
                if best is None or pk["vm_MPa"] > best["vm_MPa"]:
                    best = dict(pk, string_x_B=p["string_x_B"])
            sol.free()
            lv[name] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in best.items()}
            print(h0, name, lv[name], flush=True)
        res["levels"][str(h0)] = lv
    for h in res["levels"]:
        a, b = res["levels"][h]["groove 66.1"]["vm_MPa"], res["levels"][h]["groove 66.1 + fin trimmed"]["vm_MPa"]
        res["levels"][h]["trim_over_groove"] = round(b / a, 3)
    res["fin_outline_B"] = [[round(x, 2), round(z, 2)] for x, z in
                            (fin.geoms[0] if hasattr(fin, "geoms") else fin).simplify(0.05).exterior.coords]
    res["labels"] = {"stress": "simulated (2D membrane, coupled stack)", "trim": "design"}
    (HERE / "fin_trim.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k != "fin_outline_B"}, indent=1))


if __name__ == "__main__":
    main()
