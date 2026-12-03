"""TRIG-03 rework 5 (SUP 2026-12-01 22:45): carry A7 through every check of the task.

A7 = insert 1.2 / rebate 0.45 / tip 0.75, ground from stock bought hardened. SUP's root radius 0.10 fails the
bond-lost root on the FE once the chamfer, heel-edge and tip-gap bands are swept (803 MPa vs 763.5 at 517 N); the
candidate carries root radius 0.12-0.13 (drawn 0.12) and a 7075 chamfer 0.11-0.13 (drawn 0.12). Ground from stock bought
hardened, nothing milled or heat treated in it; 7075 step-top chamfer and floor reliefs as A6
(`trig03_optA7_params.json`). Option A (A6, 1.0 / 0.35 / 0.65) is reported beside it from
`trig03_root_fe_tables.json` / `trig03_rework4_tables.json` (not recomputed here).

Fit sequence assumed by the bands (see trig03_rework5_A7.md section 4): the INSERT is ground first (tip 0.75-0.76
by micrometer reading, thickness 1.20-1.21), then the 7075 step is skimmed to the measured rebate and accepted by
feelers on the dry fit, so rebate - step d = 0..0.02 holds whatever the DTI's error. Bands:
  rebate 0.44 / 0.45 / 0.46 (thickness - tip, two micrometer readings), d 0 / 0.02, h_true = rebate - d;
  heel bond line b 0.02 / 0.05 / 0.08 (D12);
  7075 chamfer c 0.11 .. 0.13 (filed until the heel seats dry; upper bound seen beside a 0.13 feeler);
  insert shoulder-bottom edge e 0 .. 0.02 (as ground, burr stoned off the faces);
  root radius r 0.12 .. 0.13 (parallel-and-feeler gauge, section 4); FE at 0.08 / 0.10 / 0.12, chamfer swept 0.08 / 0.13.

Parts (loads `simulated`; every stress `assumed` (hand calc or 2D FE); steel grade `assumed`; nothing validated):
  geometry  R11 bore wall, R5 7075 behind the heel (from the section probe, not the 0.01 ray that reads 0 with the
            reliefs), lip, outline beyond R8, bonded lengths.
  flat      R9b on the shoulder flat with the heel bond line over every band (as trig03_rework4.flat_table).
  r9c       R9c bond alone at N_ns 956.0 / 983.8 (run max) / 985.3 and 823.8 / 847.7, three widths, both readings.
  fe        2D plane-strain FE of the root and tip (trig03_root_fe's mesh, springs and solver), per geometric
            variant, every combination of bond state, foundation, deep bond line, tip gap g = b + d, shoulder
            film, chamfer c and edge e; maxima per bond-line thickness and per variant; mesh convergence on the
            worst variant.

    python docs/trigger_v3/trig03_A7.py fast            (geometry, flat, R9c: under a minute)
    python docs/trigger_v3/trig03_A7.py fe [procs<=4]   (FE: 10-30 min on a loaded Winder)
Writes docs/trigger_v3/trig03_A7_tables.json (merged per part).
"""
import copy
import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PARAMS = "docs/trigger_v3/trig03_optA7_params.json"
OUT = HERE / "trig03_A7_tables.json"
MU = 0.30
N_NS = {"517": 823.8, "517_runmax": 847.7, "600": 956.0, "600_runmax": 983.8, "600_T12": 985.3}  # simulated
LIM = {"R9b": 250.0, "R9c": 10.0, "static_600": 1000.0, "fatigue_517_ground": 763.5, "R5": 1.0, "R11": 1.5}
REBATE = (0.44, 0.45, 0.46)
FIT = (0.0, 0.02)
B_BAND = (0.02, 0.05, 0.08)
C_CH = (0.11, 0.12, 0.13)
E_HEEL = (0.0, 0.01, 0.02)
R_SPEC = (0.12, 0.125, 0.13)
W_BEAR = (6.6, 6.5, 6.4)


def params():
    return json.loads((ROOT / PARAMS).read_text(encoding="utf-8"))


def with_step(p, **kw):
    q = copy.deepcopy(p)
    q["ns_blade_end_step"].update(kw)
    return q


# ---------------------------------------------------------------- fast part
def geometry(p):
    import trig03_bond_asbuilt as BA
    import trig03_rework4 as RW
    _, _, _, rel = BA.build({})
    geo, bond_seg = BA.rows(p, rel)
    g = RW.sections(p)
    heel = (g["s"] < g["s_sh"] - 0.05) & (g["s"] > -g["s_in"] + 0.1)   # the last 0.1 is the end chamfer and the wall-relief corner
    sub = g["sub"][heel]
    geo["R5_backing_heel_min_mm"] = round(float(sub[sub > 0].min()), 3)
    geo["R5_backing_heel_at_s"] = round(float(g["s"][heel][sub > 0][np.argmin(sub[sub > 0])]), 3)
    tip = (g["s"] >= g["s_sh"]) & (g["sub"] > 0)
    geo["7075_under_tip_min_mm"] = round(float(g["sub"][tip].min()), 3)
    geo["7075_under_tip_lt_1.0_from_s"] = round(float(g["s"][tip][g["sub"][tip] < 1.0].min()), 3) \
        if (g["sub"][tip] < 1.0).any() else None
    del geo["R5_backing_deep_min_mm"]           # the 0.01 ray of trig03_bond_asbuilt reads 0 next to the reliefs
    return g, geo, bond_seg


def flat_table():
    rows = []
    for reb in REBATE:
        for d in FIT:
            h = reb - d
            for b in B_BAND:
                for c in C_CH:
                    for e in E_HEEL:
                        for r in R_SPEC:
                            fouls = c < r - (b + d) - 1e-12
                            flat = min(h - c - b - e, h + d - r - e)
                            row = {"rebate": reb, "d": d, "h": round(h, 3), "b": b, "c": c, "e": e, "r": r,
                                   "flat": round(flat, 4), "fouls": fouls}
                            for nm, P in (("286.8", N_NS["600"]), ("295.1", N_NS["600_runmax"]),
                                          ("295.6", N_NS["600_T12"]), ("517_254.3", N_NS["517_runmax"])):
                                for w in W_BEAR:
                                    row[f"MPa_{nm}_w{w}"] = round(MU * P / (w * flat), 1)
                            rows.append(row)
    adm = [r for r in rows if not r["fouls"]]
    worst = min(adm, key=lambda r: r["flat"])
    nominal = [r for r in rows if r["rebate"] == 0.45 and r["d"] == 0.0 and r["b"] == 0.05 and r["c"] == 0.12
               and r["e"] == 0.01 and r["r"] == 0.12][0]
    by_b = {str(b): min([r for r in adm if r["b"] == b], key=lambda r: r["flat"]) for b in B_BAND}
    return {"n_cases": len(rows), "n_rejected_by_dry_fit": len(rows) - len(adm), "worst": worst,
            "worst_by_b": by_b, "nominal": nominal, "all_pass_R9b_295.6_w6.4": bool(
                max(r["MPa_295.6_w6.4"] for r in adm) <= LIM["R9b"])}


def fast():
    import trig03_rework4 as RW
    p = params()
    g, geo, bond_seg = geometry(p)
    out = {"geometry": geo, "R9c_segment_rule_trig03_bond_asbuilt": bond_seg}
    out["flat"] = flat_table()
    out["flat_on_polygons_drawn"] = {f"b{b}": round(RW.flat_on_polygons(g, b), 4) for b in (0.0, 0.02, 0.05, 0.08)}
    cases = tuple((r, c, g_) for r in (0.10, 0.12, 0.13) for c, g_ in ((0.08, 0.02), (r - 0.02, 0.02), (0.13, 0.02),
                                                                        (0.08, 0.04)))
    out["clearance_on_polygons"] = RW.clearance_on_polygons(p, cases)
    r9 = RW.r9c(g)
    # A7 reading (the one the tests hold): bonded = 7075 within the relief depth band (<= 0.05) under the back. The
    # rework 4 function credits any gap < 0.25; A7's end-back chamfer opens 0.05-0.2 over its last 0.2 mm, which is
    # not a bond line and is not credited here.
    h_ = g["s"][1] - g["s"][0]
    strict = np.isfinite(g["gap"]) & (g["gap"] <= 0.05 + 1e-6)
    L_strict = float(strict.sum() * h_)
    r9["bonded_len_strict_mm"] = round(L_strict, 3)
    r9["max_line_extra_strict_mm"] = round(float(np.nanmax(np.where(strict, g["gap"], np.nan))), 3)
    r9["bond_alone_strict"] = {nm: {f"w{w}": round(MU * P / (L_strict * w), 2) for w in W_BEAR}
                               for nm, P in N_NS.items()}
    # the runmax 517 row and the segment rule at every N_ns
    L_seg = bond_seg["600N_mu0.30"]["drag_N"] / (bond_seg["600N_mu0.30"]["w6.6"] * 6.6)
    r9["segment_rule"] = {nm: {f"w{w}": round(MU * P / (L_seg * w), 2) for w in W_BEAR} for nm, P in N_NS.items()}
    r9["segment_len_mm"] = round(L_seg, 4)
    out["R9c"] = r9
    return out


# ---------------------------------------------------------------- FE part
FE_VARIANTS = {
    "A7 nominal: rebate 0.45 (tip 0.75), r 0.10": {"h_mm": 0.45, "root_r_mm": 0.10},
    "A7 thinnest tip: rebate 0.46 (tip 0.74), r 0.10": {"h_mm": 0.46, "root_r_mm": 0.10},
    "A7 tip 0.74, r 0.08 (sensitivity, below the spec band)": {"h_mm": 0.46, "root_r_mm": 0.08},
    "A7 tip 0.74, r 0.12": {"h_mm": 0.46, "root_r_mm": 0.12},
    "A7 nominal tip 0.75, r 0.12": {"h_mm": 0.45, "root_r_mm": 0.12},
}
FE_LOADS = (-0.015, 0.3, 0.6, 0.94, 1.2, 1.345)


def fe_variant(job):
    """Root FE on one geometric variant (as trig03_root_fe.run, with the chamfer c and edge e swept in the shoulder
    band and the maxima kept per combination). Unit N_ns, scaled (proportional load)."""
    name, over, h_root, combos_only = job
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(HERE))
    import trig03_root_fe as FE
    p = with_step(params(), **over)
    g, loc = FE.local_insert(p)
    st = g["step"]
    r = float(st["root_r_mm"])
    tb, reb = g["tb"], float(st["h_mm"])
    s_sh = g["s_sh"]
    rc = (s_sh + r, tb - reb + r)
    P, tri, nb = FE.mesh(loc, rc[0], rc[1], h_root, r_arc=r)
    K0, B, D, A = FE.assemble(P, tri)
    dist = np.linalg.norm(P - np.array(rc), axis=1)
    near_root = dist < r + 0.12
    combos = []
    for m in ("lost", "intact"):
        for case in ("drawn", "no_wedge"):
            for ea, ln in ((3.0, 0.02), (2.0, 0.08)):
                for gt in (0.02, 0.10):
                    for k in (3e3 / 0.05, 1e7):
                        for c in (0.08, 0.13):
                            if c < r - gt - 1e-12:
                                continue                    # root radius fouls the chamfer: rejected by the dry fit
                            for e in (0.0, 0.02):
                                combos.append((m, case, ea, ln, gt, k, c, e))
    if combos_only:
        combos = [c_ for c_ in combos if c_ in combos_only]
    rows = []
    tipping = set()
    for (mode, case, E_a, ln, g_tip, k_sh, c, e) in combos:
        band = (tb - reb + g_tip + c, tb - e)
        best = {"root": 0.0, "tip_away": 0.0, "elsewhere": 0.0, "where_root": None, "shoulder_N_per_kN": None}
        for s_c in FE_LOADS:
            u, shf, it = FE.solve_case(P, tri, K0, g, s_c, 1000.0, mode, case, E_a, ln, 0.0, band, k_sh)
            if np.abs(u).max() > 0.5 or it >= 19:
                # no equilibrium without the bond (the heel lifts, the insert tips): either the solution runs away,
                # or the compression-only active set does not settle within trig03_root_fe.solve_case's 20
                # iterations (it = 19: last pass, no break). Neither is a stress result; recorded, not used.
                tipping.add((mode, case, s_c, "runaway" if np.abs(u).max() > 0.5 else "active set not settled"))
                continue
            s1e, s1n = FE.stresses(P, tri, B, D, A, u)
            patch = np.abs(P[:, 0] - s_c) <= 0.25
            away = ~patch & ~near_root & (P[:, 0] > s_sh)
            v = float(s1n[near_root].max())
            if v > best["root"]:
                i = int(np.argmax(np.where(near_root, s1n, -1e9)))
                best["where_root"] = {"s": round(float(P[i, 0]), 4), "z": round(float(P[i, 1]), 4),
                                      "on_root_radius": bool(abs(dist[i] - r) < 0.003), "s_c": s_c}
                best["shoulder_N_per_kN"] = round(shf, 1)
            best["root"] = max(best["root"], v)
            best["tip_away"] = max(best["tip_away"], float(s1n[away].max()))
            best["elsewhere"] = max(best["elsewhere"], float(s1n[~patch & ~near_root].max()))
        rows.append({"mode": mode, "case": case, "E_a": E_a, "line": ln, "g_tip": g_tip, "k_sh": k_sh, "c": c,
                     "e": e, "band": [round(band[0], 3), round(band[1], 3)],
                     **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in best.items()}})
    print(f"  {name} h {h_root}: {len(P)} nodes, {len(rows)} combos", flush=True)
    return {"name": name, "over": over, "h_root": h_root, "nodes": int(len(P)), "rows": rows,
            "tipping_no_bond": sorted(tipping)}


def summarise(res):
    rows = res["rows"]
    out = {"nodes": res["nodes"], "h_root": res["h_root"]}
    for mode in ("lost", "intact"):
        sub = [r for r in rows if r["mode"] == mode]
        if not sub:
            continue
        wr = max(sub, key=lambda r: r["root"])
        wt = max(sub, key=lambda r: r["tip_away"])
        out[f"root_{mode}_per_kN"] = wr["root"]
        out[f"root_{mode}_worst_combo"] = {k: wr[k] for k in ("case", "E_a", "line", "g_tip", "k_sh", "c", "e",
                                                              "band", "where_root", "shoulder_N_per_kN")}
        out[f"tip_away_{mode}_per_kN"] = wt["tip_away"]
        out[f"tip_away_{mode}_worst_combo"] = {k: wt[k] for k in ("case", "E_a", "line", "g_tip", "c", "e")}
        out[f"elsewhere_{mode}_per_kN"] = max(r["elsewhere"] for r in sub)
        # bond-line sensitivity: worst root per deep line and per tip gap
        out[f"root_{mode}_by_deep_line"] = {str(ln): max(r["root"] for r in sub if r["line"] == ln)
                                            for ln in (0.02, 0.08)}
        out[f"root_{mode}_by_g_tip"] = {str(gt): max(r["root"] for r in sub if r["g_tip"] == gt) for gt in (0.02, 0.10)}
        out[f"root_{mode}_by_c"] = {str(c): max((r["root"] for r in sub if r["c"] == c), default=None)
                                    for c in (0.08, 0.13)}
    out["MPa"] = {}
    for key, Pn in N_NS.items():
        f = Pn / 1000.0
        out["MPa"][key] = {k: round(out[f"{k}_per_kN"] * f, 1) for k in ("root_lost", "root_intact",
                                                                          "tip_away_lost", "tip_away_intact",
                                                                          "elsewhere_lost", "elsewhere_intact")
                           if f"{k}_per_kN" in out}
    m517, m600 = out["MPa"]["517_runmax"], out["MPa"]["600_runmax"]
    worst517 = max(m517.values())
    worst600 = max(m600.values())
    out["verdict"] = {"worst_517_runmax": worst517, "limit_517": LIM["fatigue_517_ground"],
                      "margin_517_pct": round(100 * (1 - worst517 / LIM["fatigue_517_ground"]), 1),
                      "worst_600_runmax": worst600, "limit_600": LIM["static_600"],
                      "margin_600_pct": round(100 * (1 - worst600 / LIM["static_600"]), 1),
                      "pass": bool(worst517 <= LIM["fatigue_517_ground"] and worst600 <= LIM["static_600"])}
    out["tipping_no_bond"] = res["tipping_no_bond"]
    return out


def fe(procs=4):
    jobs = [(n, o, 0.002, None) for n, o in FE_VARIANTS.items()]
    with mp.get_context("spawn").Pool(min(int(procs), 4)) as pool:
        res = pool.map(fe_variant, jobs)
    out = {"variants": {r["name"]: summarise(r) for r in res}, "raw_rows": {r["name"]: r["rows"] for r in res}}
    # mesh convergence on the variant with the highest root stress, on its worst combinations only
    worst_name = max(out["variants"], key=lambda k: out["variants"][k]["root_lost_per_kN"])
    vr = [r for r in res if r["name"] == worst_name][0]
    keys = set()
    for mode in ("lost", "intact"):
        for fld in ("root", "tip_away"):
            w_ = max((r for r in vr["rows"] if r["mode"] == mode), key=lambda r: r[fld])
            keys.add((w_["mode"], w_["case"], w_["E_a"], w_["line"], w_["g_tip"], w_["k_sh"], w_["c"], w_["e"]))
    conv_jobs = [(worst_name, FE_VARIANTS[worst_name], h, tuple(keys)) for h in (0.004, 0.001)]
    with mp.get_context("spawn").Pool(min(int(procs), 2)) as pool:
        cres = pool.map(fe_variant, conv_jobs)
    conv = []
    for h, rr in sorted([(0.004, cres[0]), (0.002, vr), (0.001, cres[1])], key=lambda x: -x[0]):
        sel = [r for r in rr["rows"] if (r["mode"], r["case"], r["E_a"], r["line"], r["g_tip"], r["k_sh"], r["c"],
                                         r["e"]) in keys]
        conv.append({"h_root": h, "nodes": rr["nodes"],
                     "root_lost_per_kN": max(r["root"] for r in sel if r["mode"] == "lost"),
                     "root_intact_per_kN": max(r["root"] for r in sel if r["mode"] == "intact"),
                     "tip_away_intact_per_kN": max(r["tip_away"] for r in sel if r["mode"] == "intact"),
                     "tip_away_lost_per_kN": max(r["tip_away"] for r in sel if r["mode"] == "lost")})
    out["convergence"] = {"variant": worst_name, "levels": conv}
    return out


def fe_add(names, procs=2, h_root=0.002):
    """Run the named FE variants only (every combination, at mesh h_root) and merge them into the tables."""
    jobs = [(n, FE_VARIANTS[n], h_root, None) for n in names]
    with mp.get_context("spawn").Pool(min(int(procs), 4)) as pool:
        res = pool.map(fe_variant, jobs)
    return {r["name"]: (summarise(r), r["rows"]) for r in res}


def conv(name, levels=(0.004, 0.002, 0.001, 0.0005), procs=2):
    """Mesh convergence on one variant: its worst combinations at 0.002 (root and tip, both bond states), at every
    level."""
    vr = fe_variant((name, FE_VARIANTS[name], 0.002, None))
    keys = set()
    for mode in ("lost", "intact"):
        for fld in ("root", "tip_away"):
            w_ = max((r for r in vr["rows"] if r["mode"] == mode), key=lambda r: r[fld])
            keys.add((w_["mode"], w_["case"], w_["E_a"], w_["line"], w_["g_tip"], w_["k_sh"], w_["c"], w_["e"]))
    jobs = [(name, FE_VARIANTS[name], h, tuple(keys)) for h in levels]
    with mp.get_context("spawn").Pool(min(int(procs), 4)) as pool:
        res = pool.map(fe_variant, jobs)
    out = []
    for rr in res:
        out.append({"h_root": rr["h_root"], "nodes": rr["nodes"],
                    **{f"{fld}_{m}_per_kN": max(r[fld] for r in rr["rows"] if r["mode"] == m)
                       for fld in ("root", "tip_away") for m in ("lost", "intact")},
                    "where_root_lost": max((r for r in rr["rows"] if r["mode"] == "lost"),
                                           key=lambda r: r["root"])["where_root"]})
    return {"variant": name, "combos": sorted(keys), "levels": out}


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "fast"
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    old["provenance"] = ("N_ns simulated (legacy true runs 823.8/956.0; TRIG-12 run maximum 847.7/983.8; envelope "
                         "985.3); geometry from the generator (A7 params, nominal); every stress assumed (hand calc "
                         "or 2D FE); insert steel grade assumed; nothing validated")
    old["limits"] = LIM
    if part == "fast":
        old["fast"] = fast()
        print(json.dumps({k: old["fast"][k] for k in ("geometry",)}, indent=1, default=str))
        print("flat worst", old["fast"]["flat"]["worst"])
        print("R9c", {k: v for k, v in old["fast"]["R9c"].items() if "sensitivity" not in k})
    elif part == "fe_add":
        for n, (summ, rows) in fe_add(sys.argv[2].split("|"), int(sys.argv[3]) if len(sys.argv) > 3 else 2).items():
            old["fe"]["variants"][n] = summ
            old["fe"]["raw_rows"][n] = rows
            print(n, summ["MPa"]["517_runmax"], summ["MPa"]["600_runmax"], summ["verdict"])
    elif part == "fe_fine":
        # the 0.002 mesh is not converged at the root (convergence_by_variant): every combination again at 0.001
        names = sys.argv[2].split("|")
        fine = old["fe"].setdefault("variants_h0.001", {})
        raw = old["fe"].setdefault("raw_rows_h0.001", {})
        for n, (summ, rows) in fe_add(names, int(sys.argv[3]) if len(sys.argv) > 3 else 2, 0.001).items():
            fine[n] = summ
            raw[n] = rows
            print(n, summ["MPa"]["517_runmax"], summ["MPa"]["600_runmax"], summ["verdict"], flush=True)
    elif part == "conv":
        c_ = conv(sys.argv[2], procs=int(sys.argv[3]) if len(sys.argv) > 3 else 2)
        old["fe"].setdefault("convergence_by_variant", {})[sys.argv[2]] = c_
        for lv in c_["levels"]:
            print(lv)
    elif part == "fe":
        old["fe"] = fe(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
        for k, v in old["fe"]["variants"].items():
            print(k, v["MPa"]["517_runmax"], v["MPa"]["600_runmax"], v["verdict"])
        print("convergence", old["fe"]["convergence"])
    OUT.write_text(json.dumps(old, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
