"""TRIG-NUT: the options compared on the nut body under the catch, glue at zero, 600 N and 517 N at mu 0.30.

    python docs/trigger_nut/tn_compare.py            -> docs/trigger_nut/tn_compare.json   (about 10 min, 4 workers)

Option B (thicker 7075 section) = TRIG-MFG's newD nut, pocket and contacts unchanged, with the bottom R8 periphery grown
1.0 mm (more than the midarm allows). Option C (one-piece hardened-steel nut, the steel carrying the catch load to the
pivot pin in one body; also the best case of route A, the long steel catch part, whose steel body carries the same
top-fibre path around the riser corner) = the nut outline in steel with the riser corner treated five ways (the last one opens the
R1.05 boss-flank scallop above the riser: a latch-zone outline change, probe only).
Every max is over the 14 sear positions x friction +-, cells farther than 0.35 mm from the Hertz patch centre and
0.3 mm from the pin arc (the R9a contact and the pin are checked elsewhere). Loads simulated (TRIG-FIX run maxima);
stresses assumed (2D plane strain FE, rigid contact); nothing measured.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "tn_compare.json"

REG = {   # local boxes (s0, z0, s1, z1)
    "riser corner": (-3.6, -1.0, -2.2, 0.6),
    "nose top, s < -0.4": (-2.2, -0.05, -0.4, 1.0),
    "nose body": (-4.0, 0.6, 1.5, 5.0),
    "tip end": (0.9, 0.4, 1.5, 1.2),
    "catch zone (outside the Hertz exclusion)": (-0.4, -0.05, 1.5, 0.6),
    "upper wall (boss flanks)": (-4.8, -4.5, -2.2, -1.0),
    "bore ligaments": (-9.0, -5.0, -3.0, 2.0),
}

JOBS = {
    "C_sharp": ("SteelNutF", (0, 0), (1,)),
    "C_relief_R0.30": ("SteelNut", (30, 15), (1,)),
    "C_fillet_R0.40": ("SteelNutF", (40, 15), (1, 2)),
    "C_recess_0.8_R0.8": ("SteelNutR", (80, -200, 30, 15), (1,)),
    "C_ellipse_1.2x0.4": ("SteelNutE", (120, 40, 15), (1, 2)),
    "C_open_scallop_R1.0": ("SteelNutO", (100, 143, 15), (1, 2)),
    "B_newD_ref": ("thick", (0,), (1,)),
    "B_newD_grown_1.0": ("thick", (100,), (1, 2)),
}


def scan(pb, excl_load=0.35):
    import tn_fe as F
    M3 = F.M3
    res = {}
    for Fl in (600, 517):
        scale = M3.N_NS[(Fl, 0.3)] / F.W
        for k, sc in enumerate(M3.S_TRAVEL):
            for fdir in (1, -1):
                lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, {}, "free")
                u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                X, vm, s1, s3 = F.nut_stress(pb, u)
                ok = (np.hypot(*(X - F.FN.PIV).T) > F.FN.R_BORE + 0.3) & (np.hypot(X[:, 0] - sc, X[:, 1]) > excl_load)
                for name, (a0, b0, a1, b1) in REG.items():
                    m = ok & (X[:, 0] >= a0) & (X[:, 0] <= a1) & (X[:, 1] >= b0) & (X[:, 1] <= b1)
                    if not m.any():
                        continue
                    i = np.where(m)[0][np.argmax(s1[m])]
                    j = np.where(m)[0][np.argmax(vm[m])]
                    b = res.setdefault(str(Fl), {}).setdefault(name, {"s1": -1e9, "vm": -1e9})
                    if s1[i] > b["s1"]:
                        b.update(s1=round(float(s1[i]), 1), s1_at=[round(float(v), 3) for v in X[i]], s1_s_c=sc,
                                 s1_fdir=fdir)
                    if vm[j] > b["vm"]:
                        b.update(vm=round(float(vm[j]), 1), vm_at=[round(float(v), 3) for v in X[j]])
    return res


def scan_thick(g, level):
    """newD (TRIG-MFG) with the periphery grown g/100 mm: 7075 max principal / von Mises over every gap set, cells
    farther than 0.1 and 0.3 mm from any contact node and 1.8 mm from the pivot (TRIG-MFG's lip-check rule)."""
    import tn_geom as TG
    if g:
        TG.Thick(g)
    import mfg_nut_fe as F
    import chk2v2_sections_fe as SF
    M3 = F.M3
    pb = F.Problem(F.GEOMS["newD"], level)
    M = pb.M
    sel = np.where(M.mats == 3)[0]
    X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    cn = np.array([M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
    dmin = np.min(np.hypot(X[:, None, 0] - cn[None, :, 0], X[:, None, 1] - cn[None, :, 1]), axis=1)
    ok = (np.hypot(*(X - F.FN.PIV).T) > 1.8) & (X[:, 1] > -1.0) & (X[:, 0] > -6.0)
    res = {}
    for Fl in (600, 517):
        scale = M3.N_NS[(Fl, 0.3)] / F.W
        for gsn, gs in F.gap_sets(F.GEOMS["newD"]).items():
            for k in (0, 6, 13):
                for fdir in (1, -1):
                    lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, gs, "free")
                    u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                    vm, smin, smax = SF.cell_stress(M, u, sel, 0.33)
                    for dl in (0.1, 0.3):
                        m = ok & (dmin > dl)
                        i = np.where(m)[0][np.argmax(smax[m])]
                        j = np.where(m)[0][np.argmax(vm[m])]
                        b = res.setdefault(str(Fl), {}).setdefault(f">{dl} mm from contact", {"s1": -1e9, "vm": -1e9})
                        if smax[i] > b["s1"]:
                            b.update(s1=round(float(smax[i]), 1), s1_at=[round(float(v), 3) for v in X[i]], gaps=gsn)
                        if vm[j] > b["vm"]:
                            b.update(vm=round(float(vm[j]), 1), vm_at=[round(float(v), 3) for v in X[j]])
    return res, round(float(F.NG.nut_outline_local().area), 3)


def run(job):
    key, (cls, args, level) = job
    if cls == "thick":
        res, area = scan_thick(args[0], level)
        return key, level, {"stress": res, "outline_area_mm2": area}
    import tn_fe as F
    import tn_geom as TG
    geo = getattr(TG, cls)(*args)
    pb = F.Problem(geo, level)
    out = {"geometry": geo.name, "n_nodes": int(len(pb.M.Pu)), "stress": scan(pb)}
    for attr in ("recess", "fillet"):
        if hasattr(geo, attr):
            out[attr] = getattr(geo, attr)
    return key, level, out


def main():
    jobs = [(k, (c, a, lv)) for k, (c, a, lvs) in JOBS.items() for lv in lvs]
    with ProcessPoolExecutor(max_workers=4, max_tasks_per_child=1) as ex:
        allres = list(ex.map(run, jobs))
    out = {"doc": __doc__.split("\n\n")[0], "regions_local": REG, "limits": {
        "7075-T6": "Sy 503 MPa (max principal and von Mises), assumed",
        "hardened tool steel 58-61 HRC": "max principal <= 1000 MPa static at 600 N (Sut/2, Sut 2000 assumed, TRIG-03), "
                                         "<= 763.5 MPa at 517 N (infinite-life Goodman, TRIG-03), assumed"},
        "runs": {}}
    for key, level, r in allres:
        out["runs"][f"{key}_L{level}"] = r
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, r in out["runs"].items():
        st = r["stress"]
        print(k, {F_: {n: (v["s1"], v["vm"]) for n, v in st[F_].items()} for F_ in st})


if __name__ == "__main__":
    main()
