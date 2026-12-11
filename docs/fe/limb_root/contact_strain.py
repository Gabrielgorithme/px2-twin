"""LIMB-ROOT rework (12-11): the compression-face fibre strain under the crown contact, decomposed.
For each cached root solve (CAD crown full / rear stop on meshes d1, d2, d2r2; plain R 40 full / rear stop d1, d2):
  - FE minimum of the compression-face fibre strain and where it sits relative to the contact;
  - bending part: quadratic fit of the face strain 1.5-4 mm either side of the contact, evaluated there;
  - contact part = FE - bending, against the orthotropic half-plane (Hertz) estimate
    d eps = -(sqrt(E1/E2) - nu12) p / E1 (surface sig_s = -sqrt(E1/E2) p under a surface pressure p, Lekhnitskii);
  - Richardson extrapolation of the contact part over the CAD-crown mesh sequence (h 0.10 / 0.05 / 0.025 mm).
Writes results.json["contact_strain"]. Reads the .frd files in scratch/limb_root (does not solve).
Run: PYTHONPATH=. python docs/fe/limb_root/contact_strain.py"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import root2d as R  # noqa: E402
from tools.fe.ccx import read_frd  # noqa: E402

CASES = [("cad", s, d, r) for s in ("full", "rear_stop") for d, r in ((1, 1), (2, 1), (2, 2))] + \
        [("r40", s, 1, 1) for s in ("full", "rear_stop")] + [("r40", "full", 2, 1)]


def one(geo, state, dens, ref):
    c = R.root_case(state, dens=dens, ref=ref, geo=geo)
    frd = c["inp"].with_suffix(".frd")
    sta = c["inp"].with_suffix(".sta")
    done = sta.exists() and sta.read_text().strip() and abs(float(sta.read_text().split()[-2]) - 1.0) < 1e-9
    if not frd.exists() or not done:  # only finished solves (the .frd grows during the solve)
        return None
    d, L, m, E1 = c["deck"], c["L"], c["m"], c["E1"]
    r = read_frd(frd, len(d.nodes))
    X = np.array(d.nodes)
    bot = L[0::2, 0]
    sb, Sb = X[bot - 1, 0], r["STRESS"][bot - 1]
    eps = R.strain_x(Sb, m, E1) * 100
    p = np.nan_to_num(r["CONTACT"][bot - 1, 3])
    del r
    on = p > 0.5
    lo, hi = float(sb[on].min()), float(sb[on].max())
    i = int(np.argmin(np.where((sb > 10) & (sb < 25), eps, 9)))
    k = ((sb > lo - 4) & (sb < lo - 1.5)) | ((sb > hi + 1.5) & (sb < hi + 4))
    eb = float(np.polyval(np.polyfit(sb[k], eps[k], 2), sb[i]))
    beta = math.sqrt(E1 / m["E2"])
    hz = -(beta - m["nu12"]) * p / E1 * 100  # contact part at every node
    # Hertz-style total: bending fit + orthotropic half-plane term from the FE pressure, its minimum over the contact
    ebs = np.polyval(np.polyfit(sb[k], eps[k], 2), sb)
    j = int(np.argmin(np.where(on, ebs + hz, 9)))
    return dict(geo=geo, state=state, dens=dens, ref=ref, h_contact_mm=0.10 / dens / ref, contact_s=[lo, hi],
                fe_min_pct=float(eps[i]), fe_min_s=float(sb[i]), p_at_min_MPa=float(p[i]), p_max_MPa=float(p.max()),
                bending_pct=eb, contact_part_pct=float(eps[i] - eb),
                hertz_total_min_pct=float(ebs[j] + hz[j]), hertz_part_at_min_pct=float(hz[j]), hertz_s=float(sb[j]),
                beta=beta)


def main():
    rows = [o for o in (one(*cs) for cs in CASES) if o]
    out = dict(rows=rows, richardson={})
    for st in ("full", "rear_stop"):
        seq = sorted((o for o in rows if o["geo"] == "cad" and o["state"] == st), key=lambda o: -o["h_contact_mm"])
        if len(seq) == 3:
            e = [o["fe_min_pct"] for o in seq]
            d1, d2 = e[1] - e[0], e[2] - e[1]
            order = math.log(d1 / d2) / math.log(2) if d1 * d2 > 0 and abs(d2) < abs(d1) else None
            ext = e[2] + d2 / (2 ** order - 1) if order else None
            out["richardson"][st] = dict(fe_min_pct=e, observed_order=order, extrapolated_pct=ext)
    for o in rows:
        print(f"{o['geo']} {o['state']:9s} d{o['dens']}r{o['ref']} h {o['h_contact_mm']:.3f}: FE {o['fe_min_pct']:.4f} @ "
              f"{o['fe_min_s']:.3f} (contact {o['contact_s'][0]:.2f}..{o['contact_s'][1]:.2f}, p {o['p_at_min_MPa']:.1f}/"
              f"{o['p_max_MPa']:.1f}) = bending {o['bending_pct']:.4f} + contact {o['contact_part_pct']:+.4f}; "
              f"Hertz total {o['hertz_total_min_pct']:.4f} (part {o['hertz_part_at_min_pct']:+.4f})")
    print(json.dumps(out["richardson"], indent=1))
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    res["contact_strain"] = out
    (HERE / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
