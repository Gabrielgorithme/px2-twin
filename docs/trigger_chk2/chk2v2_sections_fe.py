"""TRIG-CHK2 (second pass): stresses in the loaded thin 7075 sections found by chk2v2_thin.py, read from the two
whole-part FE models (level 2, nominal bond t 0.05, E_a 3, walls free; nut with the hook as an open gap):
  nut  : bore ligament (notch to bore), 7075 under the insert tip (tip floor backing)  -- chk2v2_peel_fullnut.FullNut
  trigger: 7075 backing wedge behind the release block back                             -- chk2v2_peel_block.Block
Plane-strain von Mises and the least principal stress per cell centre, at 600 N mu 0.30 (N_ns 1039.6 / N_st 380.4,
run maxima), worst over the load positions. Reported on all cells and without the cells within 0.3 mm of the bore (fixed pin arc) and 0.15 mm of the tip
bond end (bi-material corner).

    python docs/trigger_chk2/chk2v2_sections_fe.py   -> docs/trigger_chk2/chk2v2_sections_fe.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))
import chk2v2_peel_fullnut as FN  # noqa: E402
import chk2v2_peel_block as BL  # noqa: E402

OUT = HERE / "chk2v2_sections_fe.json"


def cell_stress(M, u, sel, nu):
    dof = M._dof[sel]
    a, b = M._a[sel], M._b[sel]
    dNx = (np.array([-1, 1, 1, -1.0]) / 4)[None, :] * (2 / a)[:, None]
    dNy = (np.array([-1, -1, 1, 1.0]) / 4)[None, :] * (2 / b)[:, None]
    B = np.zeros((len(sel), 3, 8))
    B[:, 0, 0::2], B[:, 1, 1::2], B[:, 2, 0::2], B[:, 2, 1::2] = dNx, dNy, dNy, dNx
    s = np.einsum("eij,ejk,ek->ei", M._Dm[sel], B, u[dof])
    sx, sy, txy = s[:, 0], s[:, 1], s[:, 2]
    sz = nu * (sx + sy)
    vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * txy ** 2)
    c, r = (sx + sy) / 2, np.sqrt(((sx - sy) / 2) ** 2 + txy ** 2)
    return vm, c - r, c + r


def boxes_report(M, us, scale, boxes, toB, nu=0.33, exclude=None):
    sel = np.where(M.mats == 3)[0]
    X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    XB = np.array([toB(x) for x in X])
    if exclude is not None:                        # drop cells at the pin arc / bond-end corners (BC singularities)
        keep = ~exclude(X, XB)
        sel, X, XB = sel[keep], X[keep], XB[keep]
    out = {}
    for name, (x0, z0, x1, z1) in boxes.items():
        m = (XB[:, 0] >= x0) & (XB[:, 0] <= x1) & (XB[:, 1] >= z0) & (XB[:, 1] <= z1)
        best = {"vm_max": 0.0, "vm_p95": 0.0, "s_min": 0.0, "s_max": 0.0}
        for u in us:
            vm, smin, smax = cell_stress(M, u, sel[m], nu)
            vm, smin, smax = vm * scale, smin * scale, smax * scale
            best["vm_max"] = max(best["vm_max"], float(vm.max()))
            best["vm_p95"] = max(best["vm_p95"], float(np.percentile(vm, 95)))
            best["s_min"] = min(best["s_min"], float(smin.min()))
            best["s_max"] = max(best["s_max"], float(smax.max()))
        out[name] = {k: round(v, 1) for k, v in best.items()} | {"cells": int(m.sum())}
    return out


def nut():
    P = FN.P
    M = FN.FullNut(0.05, 0.0, 3.0, "free", 2, 0.02, "gap")
    loads = []
    for sc in P.S_C:
        fn, _ = M.balanced(M.face_load(sc, "n"))
        ft, _ = M.balanced(M.face_load(sc, "t"))
        loads += [fn, ft]
    us = M.solve(loads)
    comb = [us[2 * i] + f * 0.30 * us[2 * i + 1] for i in range(len(P.S_C)) for f in (1, -1)]

    def toB(x):                                     # local (s, z) -> B
        return P.C_NS + x[0] * P.T_OUT - x[1] * P.D_NS
    boxes = {"bore_ligament (notch to bore, x -189.3..-187.3, z 14.8..17.2)": (-189.3, 14.8, -187.3, 17.2),
             "7075 under the insert tip (x -193.3..-191.1, z 10.9..12.9)": (-193.3, 10.9, -191.1, 12.9),
             "closing relief zone A ligament (x -190.2..-187.8, z 8.3..10.0)": (-190.2, 8.3, -187.8, 10.0)}
    def excl(X, XB):
        near_bore = np.hypot(*(XB - FN.PIV_B).T) < FN.R_BORE + 0.3
        near_corner = np.hypot(X[:, 0] - P.S_CH, X[:, 1] - P.Z_TIP) < 0.15
        return near_bore | near_corner
    return {"all_cells": boxes_report(M, comb, FN.H.N_NS[(600, 0.3)] / FN.H.W, boxes, toB),
            "excluding_pin_arc_0.3_and_tip_bond_end_0.15": boxes_report(M, comb, FN.H.N_NS[(600, 0.3)] / FN.H.W,
                                                                         boxes, toB, exclude=excl)}


def block():
    blade, body = BL.geometry()
    M = BL.Block(0.05, 3.0, 2, blade, body)
    M.assemble()
    arm = BL.FINGER - BL.T_PIV
    fdir = np.array([-arm[1], arm[0]]) / np.linalg.norm(arm)
    us = []
    for c, n_in in BL.contacts():
        f = M.point_load(c, n_in, 1.0 / BL.W_ROLL)
        ff = M.point_load(BL.FINGER, fdir, 1.0, half=0.3, solid=3)
        f = f - BL.moment_about_pivot(M, f) / BL.moment_about_pivot(M, ff) * ff
        us.append(M.solve(f))

    def toB(x):
        return BL.to_B(x[0], x[1])
    boxes = {"backing wedge behind the block back (x -197.3..-195.8, z -1.5..0.6)": (-197.3, -1.5, -195.8, 0.6),
             "pad corner (x -195.0..-194.0, z -3.2..-1.6)": (-195.0, -3.2, -194.0, -1.6)}
    return boxes_report(M, us, BL.N_ST[600], boxes, toB)


if __name__ == "__main__":
    res = {"doc": __doc__.split("\n\n")[0], "nut_600_mu0.30": nut(), "trigger_600": block()}
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))
