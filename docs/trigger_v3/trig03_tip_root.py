"""TRIG-03 rework 2 (audit TRIG-03.2 F2, F3): bending of the hardened nut insert at the root of its tip rebate, and the
outboard shoulder flat, with the support the generator actually draws.

Model (all `assumed`; loads `simulated`):
  * Insert = Euler-Bernoulli beam along the catch face, s from -s_in (inboard end) to out_len (outboard end), width
    6.6, thickness tb for s < s_sh and tb - h (the tip) beyond the shoulder s_sh. Steel E 210 GPa.
  * Foundation = the adhesive line on the floors (Winkler, constrained modulus M = E(1-nu)/((1+nu)(1-2nu)), nu 0.38),
    only where the generator's nut body has 7075 directly under the insert's back (the clipped step ends at the R_p
    periphery). Bond lines from D12 (0.05 +- 0.03) under the deep floor; under the tip the same line plus the
    rebate-minus-step fit (0.00 / +0.02). E_a 2 and 3 GPa (EA 9492 / DP460 class).
  * Support cases: "drawn" = foundation wherever 7075 is under the back; "no_wedge" = nothing under the insert where the
    7075 below it is thinner than 0.35 in the outboard half (the thin R_p wedge near the catch edge taken as not
    supporting; same rule for every variant); "soft3" = every line x3 (stand-in
    for the 7075 substrate compliance, which the Winkler model ignores).
  * Load N_ns (true runs, 517 / 600 N, mu 0.30 = the largest) as a point load swept over the contact path: latched
    s 0, creep -0.015..+0.018, release slide outward to s 1.345 (start of the catch-edge break).
  * Moment from statics of the discretised system (continuous across the section change). Sign: + = sagging = the
    insert's back in tension, which is the side of the rebate root fillet. Root nominal = M(s_sh) / (W t_tip^2 / 6).
  * Kt of the rebate root: stepped flat bar in bending with shoulder fillets (Pilkey & Pilkey, Peterson's Stress
    Concentration Factors 3rd ed., chart 3.4 / Young & Budynas, Roark 7th ed. table 17.1 case 17b curve fit). The
    insert step is one-sided; the two-sided chart is read two ways (D = tb, and D = t_tip + 2h) and the larger Kt kept.
  * Allowable, hardened 1095 / O1 class at ~HRC 58 (`assumed`): Sut 2000 MPa (hardness conversion, ASTM A370 / E140:
    HRC 58 ~ HB 600, Sut ~ 3.4 HB). Static at 600 N: peak (Kt x nominal; hardened steel is notch-sensitive, q ~ 1)
    <= Sut / 2 = 1000 MPa, the form of R9(d) (root bending SF >= 2 at 600 N). Fatigue at 517 N, one load cycle per
    shot, R = 0: Shigley (Budynas & Nisbett, 10th ed.) eq. 6-8 S'e = 700 MPa for Sut > 1400; ground surface
    ka = 1.58 Sut^-0.085 = 0.83 (table 6-2); kb = 1 (d_e 1.7 mm); reliability 99 % ke = 0.814 (table 6-5):
    Se = 472 MPa; S-N line from f Sut (f 0.77, fig. 6-18) at 1e3 to Se at 1e6: Sf(1e5) = 700 MPa; Goodman for
    R = 0: peak <= 2 / (1/Sf + 1/Sut) = 1037 MPa at 1e5 cycles, 764 MPa for infinite life.

    python docs/trigger_v3/trig03_tip_root.py [params.json ...]     (default: the chosen variant and the alternatives)
Writes docs/trigger_v3/trig03_tip_root_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent

W, E_ST, NU_A = 6.6, 210e3, 0.38
N_MAX = {517: 823.8, 600: 956.0}          # simulated, mu 0.30, true runs (r9c_runs.py; audit TRIG-03.2 reproduced)
DRAG_600 = 0.30 * 956.0                   # 286.8 N
SLIDE = (-0.015, 1.345)                   # creep inward .. end of the release slide
LIMIT_BEAR = 250.0
SUT = 2000.0
STATIC_600 = SUT / 2.0                    # 1000
SE = 700.0 * 1.58 * SUT ** -0.085 * 0.814
_a = (0.77 * SUT) ** 2 / SE
_b = -math.log10(0.77 * SUT / SE) / 3.0
SF_1E5 = _a * 1e5 ** _b
FAT_1E5 = 2.0 / (1.0 / SF_1E5 + 1.0 / SUT)
FAT_INF = 2.0 / (1.0 / SE + 1.0 / SUT)
LINES = [(3.0, 0.02), (3.0, 0.05), (2.0, 0.05), (2.0, 0.08)]   # (E_a GPa, deep bond line mm)
FITS = (0.0, 0.02)                         # rebate - step (fitted), added to the line under the tip


def _M(e_gpa):
    return e_gpa * 1e3 * (1 - NU_A) / ((1 + NU_A) * (1 - 2 * NU_A))


def kt_step_bending(D, d, r):
    """Stepped flat bar in bending, shoulder fillets (two-sided chart), Kt = C1 + C2 q + C3 q^2 + C4 q^3, q = 2h/D."""
    h = (D - d) / 2.0
    x = h / r
    if x <= 2.0:
        C1 = 1.006 + 1.008 * math.sqrt(x) - 0.044 * x
        C2 = -0.115 - 0.584 * math.sqrt(x) + 0.315 * x
        C3 = 0.245 - 1.006 * math.sqrt(x) - 0.257 * x
        C4 = -0.135 + 0.582 * math.sqrt(x) - 0.017 * x
    else:
        C1 = 1.020 + 1.009 * math.sqrt(x) - 0.048 * x
        C2 = -0.065 - 0.165 * math.sqrt(x) - 0.007 * x
        C3 = -3.459 + 1.266 * math.sqrt(x) - 0.016 * x
        C4 = 3.505 - 2.109 * math.sqrt(x) + 0.069 * x
    q = 2 * h / D
    return C1 + C2 * q + C3 * q ** 2 + C4 * q ** 3


def kt_root(tb, h, r):
    if r <= 0:
        return float("inf")
    t = tb - h
    return max(kt_step_bending(tb, t, r), kt_step_bending(t + 2 * h, t, r))


def geometry(params):
    """Insert outline and the 7075 under its back, from the generator (nominal)."""
    from shapely.geometry import LineString, Point
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"], **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])
    step = p.get("ns_blade_end_step") or {"len_mm": 0.0, "h_mm": 0.0}
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    s_in = p["ns_blade_len_in_mm"]
    s_sh = out_len - step["len_mm"]
    h = step["h_mm"]
    s = np.linspace(-s_in, out_len, 1461)
    under = np.zeros_like(s)
    for i, si in enumerate(s):
        back = tb if si < s_sh else tb - h
        q0 = C + t * si - d * (back + 2e-3)
        x = LineString([q0, q0 - d * 10]).intersection(body)
        segs = [x] if x.geom_type == "LineString" else list(getattr(x, "geoms", []))
        segs = [g for g in segs if g.length > 0 and Point(q0).distance(g) < 0.01]
        under[i] = segs[0].length + 2e-3 if segs else 0.0
    # largest radius of the nut outline in the 8 deg CCW of the catch face (the step must not stand beyond R_p:
    # audit TRIG-03.2 F1)
    phi = math.degrees(math.atan2(C[1] - N[1], C[0] - N[0]))
    zone = nut.intersection(G._sector(N, 20.0, phi - 1.0, phi + 8.0))
    r_out = max(float(np.linalg.norm(np.asarray(xy) - N)) for gg in getattr(zone, "geoms", [zone])
                for xy in gg.exterior.coords)
    return {"p": p, "tb": tb, "h": h, "s_in": s_in, "out_len": out_len, "s_sh": s_sh, "s": s, "under": under,
            "step": step, "body_r_max_near_tip": r_out}


def solve(g, P, s_loads, E_a, line_deep, fit, case):
    """Unit-load influence solved once per foundation case (linear in P), for every load position in s_loads."""
    from scipy.linalg import cho_factor, cho_solve
    s = g["s"]
    hgrid = s[1] - s[0]
    n = len(s)
    tip = s >= g["s_sh"]
    t = np.where(tip, g["tb"] - g["h"], g["tb"])
    EI = E_ST * W * t ** 3 / 12.0
    line = np.where(tip, line_deep + fit, line_deep)
    if case == "soft3":
        line = line * 3.0
    sup = g["under"] > 1e-3
    if case == "no_wedge":                      # outboard half (toward the catch edge), any section
        sup = sup & ~((s > 0.0) & (g["under"] < 0.35))
    k = np.where(sup, _M(E_a) * W / line, 0.0)
    D = np.zeros((n - 2, n))
    for i in range(1, n - 1):
        D[i - 1, i - 1:i + 2] = (1.0, -2.0, 1.0)
    D /= hgrid * hgrid
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * hgrid
    K = D.T @ (EI[1:-1, None] * hgrid * D) + np.diag(k * wts)
    s_loads = np.atleast_1d(np.asarray(s_loads, float))
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in s_loads])
    B = np.zeros((n, len(js)))
    B[js, np.arange(len(js))] = P
    Wd = cho_solve(cho_factor(K), B)                  # deflections, one column per load position
    R = (k * wts)[:, None] * Wd                       # foundation reaction, + = pushes the insert out (compression)
    Fn = R - B                                        # net upward force at each node
    cf = np.cumsum(Fn[::-1], axis=0)[::-1]
    cfs = np.cumsum((Fn * s[:, None])[::-1], axis=0)[::-1]
    M = np.vstack([cfs[1:] - s[:-1, None] * cf[1:], np.zeros((1, len(js)))])   # sagging + (back in tension)
    i_sh = min(int(np.searchsorted(s, g["s_sh"])), n - 1)
    sig_bond = (k[:, None] * Wd) / W
    return {"M_root": M[i_sh], "M": M, "t": t, "bond_comp": sig_bond.max(axis=0),
            "bond_tens": np.maximum(0.0, -sig_bond.min(axis=0)), "s_j": s[js]}


def check_closed_form():
    """Long uniform beam on a uniform foundation, load mid-length: M = P / (4 lambda); end load on a semi-infinite
    beam: M_max = 0.3224 P / lambda. Returns the FD/closed-form ratios."""
    s = np.linspace(-6.0, 6.0, 2401)
    g = {"s": s, "s_sh": 99.0, "tb": 0.65, "h": 0.0, "under": np.ones_like(s)}
    lam = (_M(3.0) * W / 0.05 / (4 * E_ST * W * 0.65 ** 3 / 12)) ** 0.25
    mid = solve(g, 956.0, [0.0], 3.0, 0.05, 0.0, "drawn")
    ratio_mid = mid["M"][int(np.argmin(np.abs(s))), 0] / (956.0 / (4 * lam))
    end = solve(g, 956.0, [6.0], 3.0, 0.05, 0.0, "drawn")
    ratio_end = -end["M"][:, 0].min() / (0.3224 * 956.0 / lam)
    return {"lambda_per_mm": round(lam, 4), "mid_load_FD_over_closed_form": round(float(ratio_mid), 4),
            "end_load_FD_over_closed_form": round(float(ratio_end), 4)}


def study(params, r_list=(0.0, 0.03, 0.05, 0.08, 0.10, 0.15), slide_step=0.01):
    g = geometry(params)
    tip_t = g["tb"] - g["h"]
    Z_tip, Z_deep = W * tip_t ** 2 / 6.0, W * g["tb"] ** 2 / 6.0
    loads = np.arange(SLIDE[0], SLIDE[1] + 1e-9, slide_step)
    rows = []
    for F, P in N_MAX.items():
        for case in ("drawn", "no_wedge", "soft3"):
            for E_a, ln in LINES:
                for fit in FITS:
                    r = solve(g, P, loads, E_a, ln, fit, case)
                    ia, ib = int(np.argmax(r["M_root"])), int(np.argmin(r["M_root"]))
                    sag, s_sag = max(0.0, float(r["M_root"][ia])), round(float(r["s_j"][ia]), 3)
                    hog, s_hog = max(0.0, -float(r["M_root"][ib])), round(float(r["s_j"][ib]), 3)
                    sig = r["M"] / (W * r["t"][:, None] ** 2 / 6.0)
                    back_max, face_max = float(sig.max()), float(-sig.min())
                    comp, tens = float(r["bond_comp"].max()), float(r["bond_tens"].max())
                    rows.append({"F": F, "N": P, "case": case, "E_a": E_a, "line": ln, "fit": fit,
                                 "root_sag_Nmm": round(sag, 1), "root_sag_nom_MPa": round(sag / Z_tip, 1),
                                 "s_load_root_sag": s_sag, "root_hog_nom_MPa": round(hog / Z_tip, 1),
                                 "s_load_root_hog": s_hog, "max_unnotched_back_MPa": round(back_max, 1),
                                 "max_unnotched_face_MPa": round(face_max, 1),
                                 "bond_comp_max_MPa": round(comp, 1), "bond_tension_max_MPa": round(tens, 1)})
    env = {}
    for F in N_MAX:
        rr = [r for r in rows if r["F"] == F]
        env[F] = {"root_sag_nom_MPa_max": max(r["root_sag_nom_MPa"] for r in rr),
                  "root_sag_nom_MPa_drawn_max": max(r["root_sag_nom_MPa"] for r in rr if r["case"] == "drawn"),
                  "unnotched_max_MPa": max(max(r["max_unnotched_back_MPa"], r["max_unnotched_face_MPa"]) for r in rr)}
    kt = []
    for ri in r_list:
        k_ = kt_root(g["tb"], g["h"], ri) if ri > 0 else None
        row = {"root_r": ri, "Kt": None if k_ is None else round(k_, 3)}
        if k_ is not None:
            row["peak_600_MPa"] = round(k_ * env[600]["root_sag_nom_MPa_max"], 0)
            row["peak_517_MPa"] = round(k_ * env[517]["root_sag_nom_MPa_max"], 0)
            row["peak_600_drawn_MPa"] = round(k_ * env[600]["root_sag_nom_MPa_drawn_max"], 0)
            row["static_600_ok"] = row["peak_600_MPa"] <= STATIC_600
            row["fatigue_517_1e5_ok"] = row["peak_517_MPa"] <= FAT_1E5
            row["fatigue_517_inf_ok"] = row["peak_517_MPa"] <= FAT_INF
        kt.append(row)
    return g, rows, env, kt


def shoulder(step):
    """Shoulder flat that bears all the drag if the bond lets go (R9b <= 250): h - max(step top break, root radius)
    - max(insert shoulder-bottom break, pocket root 0.03), at the top of every band. Bands (`assumed`, build spec):
    breaks as drawn +- 0.01; h as drawn +- 0.02 (D12 milled outline, the two surfaces in one finishing pass) and
    +- 0.04 (the two surfaces stacked independently)."""
    h0, r_i = step["h_mm"], float(step.get("root_r_mm", 0.0))
    top = max(float(step.get("top_break_mm", 0.0)) + 0.01, r_i)
    sb = step.get("shoulder_break_mm")
    bot = max((0.1 if sb is None else float(sb)) + 0.01, 0.03)
    rows = []
    for h in (h0 - 0.04, h0 - 0.02, h0, h0 + 0.02):
        flat = h - top - bot
        rows.append({"h": round(h, 3), "top_max": round(top, 3), "bottom_max": round(bot, 3), "flat_mm": round(flat, 3),
                     "MPa_all_drag_600": round(DRAG_600 / (W * flat), 1) if flat > 0 else None})
    return rows


def kt_sharp_bound(h, r):
    """Upper bound for a sharp notch of depth h and root radius r (Inglis, elliptical hole): 1 + 2 sqrt(h / r)."""
    return 1.0 + 2.0 * math.sqrt(h / r)


def main(files=None):
    files = files or ["docs/trigger_v3/trig03_optA4_params.json", "docs/trigger_v3/trig03_optA2_params.json",
                      "docs/trigger_v3/trig03_released_params.json"]
    out = {"provenance": "loads simulated (2D latch twin, TRIG-01 solver, true runs); every stress an assumed hand calc; "
                         "nothing validated",
           "allowable": {"Sut": SUT, "static_600_peak": STATIC_600, "Se_inf": round(SE, 1), "Sf_1e5": round(SF_1E5, 1),
                         "fatigue_R0_1e5_peak": round(FAT_1E5, 1), "fatigue_R0_inf_peak": round(FAT_INF, 1)},
           "closed_form_check": check_closed_form(), "variants": {}}
    print("allowable:", out["allowable"])
    print("closed-form check:", out["closed_form_check"])
    for f in files:
        params = json.loads((ROOT / f).read_text(encoding="utf-8"))
        g, rows, env, kt = study(params)
        st = g["step"]
        sh = shoulder(st)
        kb = kt_sharp_bound(st["h_mm"], 0.01)
        sharp = {"Kt_bound_r0.01": round(kb, 2), "peak_600_MPa": round(kb * env[600]["root_sag_nom_MPa_max"], 0),
                 "peak_517_MPa": round(kb * env[517]["root_sag_nom_MPa_max"], 0)}
        tipsup = [(round(float(si), 2), round(float(u), 3)) for si, u in zip(g["s"], g["under"])
                  if si >= g["s_sh"] and abs((si * 100) % 5) < 0.06]
        out["variants"][f] = {"params": params, "tb": g["tb"], "h": g["h"], "s_sh": round(g["s_sh"], 4),
                              "out_len": round(g["out_len"], 4), "under_tip_7075": tipsup,
                              "nut_r_max_near_tip": round(g["body_r_max_near_tip"], 4),
                              "envelope": env, "kt": kt, "sharp_root_bound": sharp, "shoulder": sh,
                              "rows": rows}
        print(f"\n== {f}: tb {g['tb']} h {g['h']} s_sh {g['s_sh']:.3f}; 7075 r max near the tip {g['body_r_max_near_tip']:.4f}")
        print("   7075 under the tip back (s, mm):", tipsup)
        for F in N_MAX:
            print(f"   {F} N envelope:", env[F])
        for r in rows:
            if r["case"] == "drawn" or (r["E_a"] == 2.0 and r["line"] == 0.08 and r["fit"] == 0.02):
                print(f"   {r['F']} {r['case']:8s} E_a {r['E_a']} line {r['line']}+{r['fit']}: root sag {r['root_sag_nom_MPa']:6.1f}"
                      f" (load at s {r['s_load_root_sag']}), hog {r['root_hog_nom_MPa']:6.1f}; unnotched back/face "
                      f"{r['max_unnotched_back_MPa']:.0f}/{r['max_unnotched_face_MPa']:.0f}; bond comp {r['bond_comp_max_MPa']:.0f} "
                      f"tension {r['bond_tension_max_MPa']:.1f}")
        for k_ in kt:
            print("   root", k_)
        print("   sharp-root bound", sharp)
        for s_ in sh:
            print("   shoulder", s_)
    (HERE / "trig03_tip_root_tables.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
