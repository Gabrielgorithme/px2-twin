"""TRIG-NUT follow-up (Gabriel 12-03 17:05, option a): the final one-piece hardened-steel nut (C-open, no insert).

Geometry tn_geom.SteelNutT: riser line filled flush over the R1.05 scallop, riser fillet R1.0, concave R1.0 blend from the
riser line into the boss arc (replaces the scallop-fill top kink of C-open), R0.15 tip-end fillet. Same FE as
tn_compare.py (tn_fe.Problem: 2D plane strain, steel E 210 GPa nu 0.29, W 6.55 (conservative: the nut plate is
6.60-6.65), pin arc fixed where the pin pushes, string force balancing the moment, sear load = dowel Hertz patch at the
14 positions s -0.015..1.345 with friction +-mu 0.30, N_ns = TRIG-FIX run maxima 1039.6 / 895.8 N).

Every max is over the 14 positions x friction +-; cells farther than 0.35 mm from the Hertz patch centre (R9a covers the
contact) and 0.3 mm from the pin arc (fixed-arc artefact), except the "bore edge" rows, which keep every cell.
Thin sections: TRIG-CHK2's boxes (docs/trigger_chk2/chk2v2_sections_fe.py, frame B).
Convergence: L1 -> L2 on the whole nut; L1 -> L2 -> L3 with the mesh refined on the blend and the tip fillet only ("zoom",
only its blend and tip rows are read; "zoom_riser" likewise for the riser fillet). Tolerance spread: one-at-a-time runs (riser and blend R -0.10 at L1, tip R -0.05 at
L1 and L2, the drawn minus limits) and the
loaded-path tolerance-run maxima of N_ns from TRIG-CHK1 (docs/handoffs/TRIG-CHK1.md, linear: no contact in this model).

    python docs/trigger_nut/tn_final.py        -> docs/trigger_nut/tn_final.json   (4 workers, ~10 min)
Loads simulated (TRIG-FIX run maxima); stresses assumed (2D plane strain FE); nothing measured.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "tn_final.json"
CACHE = HERE.parents[1] / "audit_out" / "trigger_nut" / "fe"

REG = {   # local boxes (s0, z0, s1, z1)
    "riser fillet R1.0": (-2.95, -1.05, -1.80, 0.30),
    "scallop-fill blend R1.0 (riser line to boss arc)": (-3.30, -1.95, -2.60, -1.05),
    "upper wall above the blend (boss flank, second scallop)": (-4.80, -4.50, -2.20, -1.95),
    "catch face s > -1.8 (outside the Hertz exclusion)": (-1.80, -0.05, 1.50, 0.60),
    "tip end and R0.15 tip fillet": (0.90, 0.40, 1.50, 1.20),
    "nose body below z 0.6": (-4.00, 0.60, 1.50, 5.00),
}
REG_B = {  # frame B boxes (x0, z0, x1, z1), TRIG-CHK2 thin sections
    "thin: bore ligament (x -189.3..-187.3, z 14.8..17.2)": (-189.3, 14.8, -187.3, 17.2),
    "thin: under the catch tip (x -193.3..-191.1, z 10.9..12.9)": (-193.3, 10.9, -191.1, 12.9),
    "thin: closing relief zone A ligament (x -190.2..-187.8, z 8.3..10.0)": (-190.2, 8.3, -187.8, 10.0),
}
BORE = "bore edge, all cells within 0.3 mm of the pin arc (fixed-arc artefact included)"

JOBS = {   # key: (SteelNutT args (r_riser, r_blend, r_tip, mat, zoom), levels)
    "nominal": ((100, 100, 15, 4, False), (1, 2)),
    "zoom_blend_tip": ((100, 100, 15, 4, True), (1, 2, 3)),     # mesh refined on the blend and the tip fillet only
    "zoom_riser": ((100, 100, 15, 4, "riser"), (1, 2, 3)),     # mesh refined on the riser fillet only
    "riser_R0.90": ((90, 100, 15, 4, False), (1,)),
    "blend_R0.90": ((100, 90, 15, 4, False), (1,)),
    "tip_R0.10": ((100, 100, 10, 4, False), (1, 2)),
}


def scan(pb):
    import tn_fe as F
    import nut_geom as NG
    M3 = F.M3
    res = {}
    for Fl in (600, 517):
        scale = M3.N_NS[(Fl, 0.3)] / F.W
        for k, sc in enumerate(M3.S_TRAVEL):
            for fdir in (1, -1):
                lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, {}, "free")
                u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                f = scale * (pb.fn[k] + fdir * 0.3 * pb.ft[k])
                Rp = float(np.hypot(f[0::2].sum(), f[1::2].sum()) * F.W)       # pin reaction (N), = |sear + string|
                pr = res.setdefault(str(Fl), {}).setdefault("pin reaction R_N", {"max": 0.0})
                if Rp > pr["max"]:
                    pr.update(max=round(Rp, 1), s_c=sc, fdir=fdir)
                X, vm, s1, s3 = F.nut_stress(pb, u)
                XB = np.array([NG.to_B(*x) for x in X]) if k == 0 and fdir == 1 and Fl == 600 else XB
                rp = np.hypot(*(X - F.FN.PIV).T)
                far_pin = rp > F.FN.R_BORE + 0.3
                far_hz = np.hypot(X[:, 0] - sc, X[:, 1]) > 0.35
                masks = {}
                for name, (a0, b0, a1, b1) in REG.items():
                    masks[name] = far_pin & far_hz & (X[:, 0] >= a0) & (X[:, 0] <= a1) & (X[:, 1] >= b0) & (X[:, 1] <= b1)
                for name, (a0, b0, a1, b1) in REG_B.items():
                    inb = (XB[:, 0] >= a0) & (XB[:, 0] <= a1) & (XB[:, 1] >= b0) & (XB[:, 1] <= b1)
                    masks[name] = far_pin & far_hz & inb
                    masks[name + " | all cells"] = far_hz & inb
                masks[BORE] = ~far_pin
                for name, m in masks.items():
                    if not m.any():
                        continue
                    i = np.where(m)[0][np.argmax(s1[m])]
                    j = np.where(m)[0][np.argmax(vm[m])]
                    q = np.where(m)[0][np.argmin(s3[m])]
                    b = res.setdefault(str(Fl), {}).setdefault(name, {"s1": -1e9, "vm": -1e9, "s3": 1e9})
                    if s1[i] > b["s1"]:
                        b.update(s1=round(float(s1[i]), 1), s1_at=[round(float(v), 3) for v in X[i]], s1_s_c=sc,
                                 s1_fdir=fdir)
                    if vm[j] > b["vm"]:
                        b.update(vm=round(float(vm[j]), 1), vm_at=[round(float(v), 3) for v in X[j]], vm_s_c=sc)
                    if s3[q] < b["s3"]:
                        b.update(s3=round(float(s3[q]), 1), s3_at=[round(float(v), 3) for v in X[q]])
    return res


def run(job):
    key, args, level = job
    import tn_fe as F
    import tn_geom as TG
    geo = TG.SteelNutT(*args)
    pb = F.Problem(geo, level)
    return key, level, {"geometry": geo.name, "n_nodes": int(len(pb.M.Pu)), "h_min": F.P.LEVELS[level][0],
                        "stress": scan(pb)}


def tol_factors():
    """Loaded-path N_ns maxima over TRIG-CHK1's tolerance runs (D12 / wide / drawn Monte Carlo, docs/handoffs/TRIG-CHK1.md
    section 3, insert-tip and R9c rows: 912.1 N at 517 N, 1062.5 N at 600 N) over the nominal run maxima the FE uses.
    Linear model (no contact): every stress scales with N_ns."""
    import tn_fe as F
    hi = {517: 912.1, 600: 1062.5}
    return {str(Fl): {"N_ns_model": F.M3.N_NS[(Fl, 0.3)], "N_ns_tolerance_max": hi[Fl],
                      "factor": round(hi[Fl] / F.M3.N_NS[(Fl, 0.3)], 4)} for Fl in (517, 600)}


def main():
    tol = tol_factors()
    print(tol, flush=True)
    jobs = [(k, a, lv) for k, (a, lvs) in JOBS.items() for lv in lvs]
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (CACHE / f"{j[0]}_L{j[2]}.json").exists()]
    # L1 / L2 on 3 workers, then each L3 alone (memory)
    for batch, nw in (([j for j in todo if j[2] < 3], 3), ([j for j in todo if j[2] == 3], 1)):
        if not batch:
            continue
        with ProcessPoolExecutor(max_workers=nw, max_tasks_per_child=1) as ex:
            for key, level, r in ex.map(run, batch):
                (CACHE / f"{key}_L{level}.json").write_text(json.dumps(r) + "\n", encoding="utf-8", newline="\n")
    allres = [(j[0], j[2], json.loads((CACHE / f"{j[0]}_L{j[2]}.json").read_text())) for j in jobs]
    import tn_geom as TG
    cb, b1, b2 = TG.blend_points()
    ct, t1, t2 = TG.tip_points()
    out = {"doc": __doc__.split("\n\n")[0],
           "geometry_local": {"riser_line_s": TG.S_RISER, "riser_fillet_R": TG.R_RISER,
                              "blend": {"R": TG.R_BLEND, "centre": cb.round(4).tolist(), "t_riser": b1.round(4).tolist(),
                                        "t_boss": b2.round(4).tolist()},
                              "tip": {"R": TG.R_TIP, "centre": ct.round(4).tolist(), "t_chamfer": t1.round(4).tolist(),
                                      "t_corner": t2.round(4).tolist()}},
           "regions_local": REG, "regions_B": REG_B,
           "limits": {"hardened tool steel 58-61 HRC": "max principal <= 1000 MPa static at 600 N (Sut/2), <= 763.5 MPa "
                                                       "at 517 N (infinite-life Goodman); TRIG-03, Sut 2000 assumed"},
           "tolerance_N_ns": tol, "runs": {}}
    for key, level, r in allres:
        out["runs"][f"{key}_L{level}"] = r
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, r in out["runs"].items():
        print(k, r["n_nodes"])
        for Fl, st in r["stress"].items():
            for n, v in st.items():
                if "s1" not in v:
                    print(f"  {Fl} {n} {v}")
                    continue
                print(f"  {Fl} {n[:60]:60s} s1 {v['s1']:7.1f} @{v['s1_at']}  vm {v['vm']:7.1f} @{v['vm_at']}  s3 {v['s3']:7.1f}")


if __name__ == "__main__":
    main()
