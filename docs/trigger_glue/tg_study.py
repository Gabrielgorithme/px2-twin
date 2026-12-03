"""TRIG-GLUE: the three bonded joints, every load case, the tolerance spread, L1 -> L2, and the bond-lost case.

    python docs/trigger_glue/tg_study.py      -> docs/trigger_glue/tg_study.json   (about 15 min, 4 workers)

Per joint:
  * bonded, nominal adhesive (t_b 0.10 mm, E_a 3.0 GPa) at mesh L1 and L2;
  * tolerance / adhesive spread at L1: t_b 0.05 / 0.10 / 0.20 mm x E_a 1.6 / 3.0 GPa (EA 9466 1.72, Araldite 2015-1 1.6 GPa datasheets; 3.0 = TRIG-CHK2 value; toughened
    epoxies; the bond line is the joint's tolerance: the metal parts are bonded, so there is no gap set);
  * every case: 600 N and 517 N at mu 0.30 (N_ns = TRIG-FIX run maxima 1039.6 / 895.8 N), the 14 sear positions,
    friction both ways;
  * bond lost (L1): adhesive debonded, compression-only and frictionless at every interface; sear positions first
    and last, friction both ways, 600 N; reports whether metal still captures the steel piece.
Bond: sigma_n > 0 = tension (peel); values "ends_excl" drop cells within one bond thickness of a face end.
Metals: max principal / von Mises, cells > 0.35 mm from the Hertz patch centre and > 0.3 mm from the pin arc
(TRIG-NUT exclusions); "excl" also drops cells within 0.1 mm of a joint corner (square in the mesh, R0.6-R1.1 drawn).
Loads simulated; stresses assumed (2D plane strain, linear elastic adhesive); nothing measured.
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "tg_study.json"
NAMES = ("G1_cap", "G2_long_lap", "G3_steel_to_pin")
SPREAD = [(tb, Ea) for tb in (0.05, 0.10, 0.20) for Ea in (1.6, 3.0)]
LIMITS = {"7075": 503.0, "steel_600": 1000.0, "steel_517": 763.5}


def _upd(d, key, val, info):
    if key not in d or val > d[key]:
        d[key] = round(float(val), 1)
        d[key + "_at"] = info


def bonded(job):
    import tg_fe as F
    import tg_geom as G
    name, level, tb, Ea = job
    t0 = time.time()
    pb = F.Problem(G.joint(name), level, tb, Ea)
    res = {"n_nodes": int(len(pb.M.Pu)), "faces": {}, "metal": {}}
    for Fl in (600, 517):
        scale = F.M3.N_NS[(Fl, 0.3)] / F.W
        for k, sc in enumerate(F.M3.S_TRAVEL):
            for fdir in (1, -1):
                u = pb.u(k, scale, 0.3, fdir)
                info = [sc, fdir]
                for f, r in pb.bond_faces(u, tb).items():
                    d = res["faces"].setdefault(str(Fl), {}).setdefault(f, {"length_mm": r.get("length_mm")})
                    for tag in ("all", "ends_excl"):
                        if tag in r:
                            _upd(d, f"{tag}_sn_max", r[tag]["sn_max"], info + [r[tag]["sn_max_at"]])
                            _upd(d, f"{tag}_comp_max", -r[tag]["sn_min"], info)
                            _upd(d, f"{tag}_tau_max", r[tag]["tau_absmax"], info)
                    if "F_n_N" in r:
                        _upd(d, "F_n_tension_N", r["F_n_N"], info)
                        _upd(d, "F_t_abs_N", abs(r["F_t_N"]), info)
                        _upd(d, "tension_area_frac", r["tension_area_frac"], info)
                for mat, mname in ((1, "steel"), (3, "7075")):
                    X, s1, vm, ok, ok2 = pb.metal(u, mat, sc)
                    d = res["metal"].setdefault(str(Fl), {}).setdefault(mname, {})
                    for tag, m in (("all", ok), ("excl", ok2)):
                        i = np.where(m)[0][np.argmax(s1[m])]
                        j = np.where(m)[0][np.argmax(vm[m])]
                        _upd(d, f"{tag}_s1", s1[i], info + [[round(float(v), 3) for v in X[i]]])
                        _upd(d, f"{tag}_vm", vm[j], info + [[round(float(v), 3) for v in X[j]]])
    res["seconds"] = round(time.time() - t0, 1)
    return ("bonded", name, level, tb, Ea), res


def lost(job):
    import tg_fe as F
    import tg_geom as G
    name, level = job
    pb = F.Problem(G.joint(name), level, 0.10, 3.0)
    scale = F.M3.N_NS[(600, 0.3)] / F.W
    rows = []
    for k in (0, 13):
        sc = F.M3.S_TRAVEL[k]
        for fdir in (1, -1):
            u, nit, ncomp = pb.solve_lost(k, scale, 0.3, fdir)
            us, ua = pb.rigid_motion(u)
            rel = us - ua
            row = {"s_c": sc, "fdir": fdir, "iterations": nit, "compressed_bond_cells": ncomp,
                   "n_bond_cells": int(len(pb.bsel)),
                   "steel_minus_7075_at_catch_mm": [round(float(v), 5) for v in rel]}
            for mat, mname in ((1, "steel"), (3, "7075")):
                X, s1, vm, ok, ok2 = pb.metal(u, mat, sc)
                i = np.where(ok2)[0][np.argmax(s1[ok2])]
                row[mname + "_s1_excl"] = round(float(s1[i]), 1)
                row[mname + "_s1_at"] = [round(float(v), 3) for v in X[i]]
            # which bond faces stay in compression (where a glue line would never peel)
            sn = pb.lost_sigma
            comp = {}
            for f in np.unique(pb.bface):
                m = pb.bface == f
                snn = np.where(pb.bkind[m] == "z", sn[m, 1], sn[m, 0])
                comp[f] = {"frac_in_contact": round(float((snn < -1e-3).mean()), 3),
                           "max_bearing_MPa": round(float(-snn.min()), 1)}
            row["faces"] = comp
            rows.append(row)
    return ("lost", name, level), rows


def run(job):
    return bonded(job[1:]) if job[0] == "bonded" else lost(job[1:])


def main():
    jobs = []
    for n in NAMES:
        jobs.append(("lost", n, 1))
        jobs.append(("bonded", n, 2, 0.10, 3.0))
        jobs += [("bonded", n, 1, tb, Ea) for tb, Ea in SPREAD]
    with ProcessPoolExecutor(max_workers=4, max_tasks_per_child=1) as ex:
        allres = list(ex.map(run, jobs))
    out = {"doc": __doc__.split("\n\n")[0], "limits_MPa": LIMITS, "bonded": {}, "lost": {}}
    for key, r in allres:
        if key[0] == "bonded":
            _, n, lv, tb, Ea = key
            out["bonded"].setdefault(n, {})[f"L{lv}_tb{tb:.2f}_Ea{Ea:.1f}"] = r
        else:
            out["lost"][key[1]] = r
    import tg_geom as G
    out["joints"] = {n: {"rects_local": G.JOINTS[n][0], "label": G.JOINTS[n][1]} for n in NAMES}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("written", OUT)


if __name__ == "__main__":
    main()
