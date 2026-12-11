"""LIMB-CROWN: compression face under the crown contact for each cached solve, LIMB-ROOT 5d's method
(docs/fe/limb_root/contact_strain.py): bending part = quadratic fit of the face strain 1.5-4 mm either side of the
contact; contact part = orthotropic half-plane term -(sqrt(E1/E2) - nu12) p / E1 on the FE pressure; verdict value =
their sum, minimum over the contact (it matched LIMB-ROOT's converged third mesh within 0.3 %). Also the cushion force
(*NODE PRINT of its held seat, .dat). Reads scratch/limb_root (does not solve)."""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "fe" / "limb_root"))
sys.path.insert(0, str(HERE.parents[2]))
import root2d as R  # noqa: E402
from tools.fe.ccx import read_frd  # noqa: E402


def cushion_force(inp: Path):
    """Total reaction on the cushion seat (N, per limb as modelled: 5.0 mm wide cushion), from the .dat."""
    dat = inp.with_suffix(".dat")
    if not dat.exists():
        return None
    txt = dat.read_text(errors="replace")
    blocks = re.findall(r"total force \(fx,fy,fz\) for set FIXU and time\s+([\d.E+-]+)\s*\n\s*\n?\s*([-\d.E+]+)\s+([-\d.E+]+)",
                        txt)
    if not blocks:
        return None
    t, fx, fy = blocks[-1]
    return [float(fx), float(fy)]


def decompose(**kw):
    c = R.root_case(**kw)
    frd = c["inp"].with_suffix(".frd")
    d, L, m, E1 = c["deck"], c["L"], c["m"], c["E1"]
    r = read_frd(frd, len(d.nodes))
    X = np.array(d.nodes)
    bot = L[0::2, 0]
    sb = X[bot - 1, 0]
    eps = R.strain_x(r["STRESS"][bot - 1], m, E1) * 100
    p = np.nan_to_num(r["CONTACT"][bot - 1, 3])
    del r
    on = p > 0.5
    lo, hi = float(sb[on].min()), float(sb[on].max())
    k = ((sb > lo - 4) & (sb < lo - 1.5)) | ((sb > hi + 1.5) & (sb < hi + 4))
    ebs = np.polyval(np.polyfit(sb[k], eps[k], 2), sb)
    beta = math.sqrt(E1 / m["E2"])
    hz = -(beta - m["nu12"]) * p / E1 * 100
    j = int(np.argmin(np.where(on, ebs + hz, 9)))
    i = int(np.argmin(np.where((sb > 8) & (sb < 25), eps, 9)))
    return dict(contact_s=[lo, hi], contact_len_mm=hi - lo, fe_min_pct=float(eps[i]), bending_pct=float(ebs[j]),
                contact_part_pct=float(hz[j]), comp_total_pct=float(ebs[j] + hz[j]), p_max_MPa=float(p.max()),
                cushion_F_N=cushion_force(c["inp"]) if kw.get("cushion") else None)
