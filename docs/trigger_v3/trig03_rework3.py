"""TRIG-03 rework 3 (audit TRIG-03.3 F1-F4, SUP 2026-12-01 17:25): nut catch insert A5 = A4 with reliefs instead of
toleranced breaks at the shoulder.

What it computes (loads `simulated`, every stress an `assumed` hand calc, nothing validated):
  1. Shoulder bearing flat with the heel bond line b (D12 0.05 +- 0.03) over the accepted step band and the corner
     deburr limits; analytic, and measured on the generator's polygons with the insert lifted by b (F1).
  2. Beam on the bond-line foundation (the Winkler model of trig03_tip_root.py) with the true insert section t(s)
     from the generator (groove included) and the true gap to the 7075 under the back (floor reliefs: thicker line,
     not unsupported). Load N_ns swept over the contact path. Nominal tip 0.65 and thinnest tip the fit sequence
     allows (0.61).
  3. Axial drag: 1D shear-lag bar (steel EA(s) on the bond line's shear springs G_a W / line(s), shoulder bearing
     spring K_sh at the step face, inboard wall spring K_w at the inboard end), friction mu N_ns applied at the
     contact point, swept over the slide. Gives the axial force through the groove section (bond intact share; bond
     lost = all of it) and the residual bond shear with the walls sharing (R9c, second reading).
  4. Groove section (the "rebate root" of F2): back fibre peak = Kt [N/(W t_g) + 6 (M + N R/2) / (W t_g^2)], M the
     sagging moment at the groove from (2) at the same load position, N from (3); N R/2 = eccentricity of the net
     section. The friction acts at the face, which would put the back fibre in relative compression; that relief is
     not taken (conservative). Kt = 3.07, semicircular edge notch, semi-infinite plate (Peterson's, 3rd ed., chart
     2.?; the finite plate in bending is lower). Allowables: static 600 N <= Sut/2 = 1000; fatigue 517 N R = 0
     infinite life with the AS-MACHINED surface factor (groove engraved before hardening, not lapped): Shigley ka =
     4.51 Sut^-0.265 = 0.603, ke 0.814 -> Se 343.6, Goodman R 0 -> 586.5 MPa.
  5. Unnotched maximum anywhere on the insert with the axial term added (thinnest tip).
  6. R9c bond alone on the generated bonded surfaces, at both N_ns (956.0 legacy envelope; 985.3 TRIG-12 envelope).

    python docs/trigger_v3/trig03_rework3.py            (about 2 min)
Writes docs/trigger_v3/trig03_rework3_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trig03_tip_root as TR  # noqa: E402  (same constants, closed-form check, Kt functions)

W_BOND = (6.6, 6.5, 6.4)
W_BEAR = (6.6, 6.5)                      # step face / shoulder: insert back long edges and the nut's plate edges
                                         # deburred <= 0.05 (build spec) -> 6.5
E_ST, NU_A = 210e3, 0.38
N_NS = {517: 823.8, 600: 956.0}          # simulated, mu 0.30, legacy envelope (audit TRIG-03.3: merged 817.9 / 949.2)
N_NS_T12 = 985.3                         # simulated, 600 N mu 0.30, TRIG-12 envelope (SUP 14:55)
MU = 0.30
LIMIT_BEAR, LIMIT_BOND = 250.0, 10.0
SUT = 2000.0
STATIC = SUT / 2.0
KA_MACH = 4.51 * SUT ** -0.265
SE_MACH = 700.0 * KA_MACH * 0.814
FAT_MACH = 2.0 / (1.0 / SE_MACH + 1.0 / SUT)
FAT_GROUND = TR.FAT_INF                  # lapped surfaces (face, tip back): ka 0.83 -> 764
KT_GROOVE = 3.07
B_BAND = (0.02, 0.05, 0.08)              # heel bond line, D12
STEP_MEAS = (0.35, 0.37)                 # accepted step reading (DTI 0.01 graduations), approached from above
STEP_UNC = 0.01                          # one graduation: the true step may be 0.01 below the reading
FIT = (0.0, 0.02)                        # rebate - step after lapping (feeler check)
TIP_MIN = 0.61                           # micrometer check after lapping (= 1.00 - 0.37 - 0.02)
LINES = TR.LINES
CASES = ("drawn", "no_wedge", "soft3")
PARAMS = "docs/trigger_v3/trig03_optA5_params.json"


def _G_a(e_gpa):
    return e_gpa * 1e3 / (2 * (1 + NU_A))


def build(params):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"], **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    return G, p, L, nut, feats


def frame(L, p):
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t          # + = outboard (toward the catch edge)
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    return N, C, d, t, out_len


def sections(params, n=1461):
    """Insert thickness t(s) and the gap from its back to the 7075 below (None = no 7075 below), from the
    generated polygons (nominal, drawn seated)."""
    from shapely.geometry import LineString
    G, p, L, nut, feats = build(params)
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d, t, out_len = frame(L, p)
    s_in = p["ns_blade_len_in_mm"]
    s = np.linspace(-s_in, out_len, n)
    th = np.zeros_like(s)
    gap = np.full_like(s, np.nan)
    sub = np.zeros_like(s)
    for i, si in enumerate(s):
        q = C + t * si
        x = LineString([q + d * 0.5, q - d * 3.0]).intersection(blade)
        segs = [x] if x.geom_type == "LineString" else [g for g in getattr(x, "geoms", []) if g.geom_type == "LineString"]
        segs = [g for g in segs if g.length > 1e-6]
        if not segs:
            continue
        # face-side segment: the one nearest the face
        seg = min(segs, key=lambda g: float(np.dot(np.asarray(g.coords[0]) - q, -d)))
        a0, a1 = np.asarray(seg.coords[0]), np.asarray(seg.coords[-1])
        z0, z1 = sorted([float(np.dot(a0 - q, -d)), float(np.dot(a1 - q, -d))])
        th[i] = z1 - max(z0, 0.0)
        qb = q - d * (z1 + 1e-4)
        y = LineString([qb, qb - d * 10.0]).intersection(body)
        ys = [y] if y.geom_type == "LineString" else [g for g in getattr(y, "geoms", []) if g.geom_type == "LineString"]
        ys = [g for g in ys if g.length > 1e-6]
        if ys:
            zz = [min(float(np.dot(np.asarray(c) - qb, -d)) for c in g.coords) for g in ys]
            k = int(np.argmin(zz))
            gap[i] = zz[k] + 1e-4
            sub[i] = ys[k].length
    step = p["ns_blade_end_step"]
    s_sh = out_len - step["len_mm"]
    return {"G": G, "p": p, "L": L, "nut": nut, "feats": feats, "s": s, "th": th, "gap": gap, "sub": sub,
            "s_sh": s_sh, "out_len": out_len, "s_in": s_in, "step": step, "tb": float(p["ns_blade_t_mm"])}


def line_of(g, line_deep, fit, case):
    """Bond line per node: deep line + fit under the tip + the drawn gap (reliefs, groove)."""
    s = g["s"]
    tip = s >= g["s_sh"]
    gap = np.nan_to_num(g["gap"], nan=np.inf)
    line = line_deep + np.where(tip, fit, 0.0) + gap
    sup = np.isfinite(line) & (gap < 0.25)
    if case == "soft3":
        line = line * 3.0
    if case == "no_wedge":
        sup = sup & ~((s > 0.0) & (g["sub"] < 0.35))
    return np.where(sup, line, np.inf), sup


def bend(g, P, loads, E_a, line_deep, fit, case, th=None):
    """FD Euler-Bernoulli beam on a Winkler bond line (as trig03_tip_root.solve), section and line per node."""
    from scipy.linalg import cho_factor, cho_solve
    s = g["s"]
    h_ = s[1] - s[0]
    n = len(s)
    t = g["th"] if th is None else th
    EI = E_ST * TR.W * t ** 3 / 12.0
    line, sup = line_of(g, line_deep, fit, case)
    k = np.where(sup, TR._M(E_a) * TR.W / np.where(sup, line, 1.0), 0.0)
    D = np.zeros((n - 2, n))
    for i in range(1, n - 1):
        D[i - 1, i - 1:i + 2] = (1.0, -2.0, 1.0)
    D /= h_ * h_
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * h_
    K = D.T @ (EI[1:-1, None] * h_ * D) + np.diag(k * wts)
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in loads])
    B = np.zeros((n, len(js)))
    B[js, np.arange(len(js))] = P
    Wd = cho_solve(cho_factor(K), B)
    R = (k * wts)[:, None] * Wd
    Fn = R - B
    cf = np.cumsum(Fn[::-1], axis=0)[::-1]
    cfs = np.cumsum((Fn * s[:, None])[::-1], axis=0)[::-1]
    M = np.vstack([cfs[1:] - s[:-1, None] * cf[1:], np.zeros((1, len(js)))])
    return M, t


def shear_lag(g, F, loads, E_a, line_deep, fit, K_sh, K_w, th=None, direction=+1):
    """Axial bar on the bond line's shear springs. direction +1 = drag outboard (release, creep out): the shoulder
    spring acts, the inboard wall is not credited; -1 = drag inboard (creep in): the inboard wall acts, the shoulder
    is not credited. Returns axial force N(s) (tension +) per load position, the bond shear (MPa) per node, the wall
    force."""
    from scipy.linalg import solve
    s = g["s"]
    h_ = s[1] - s[0]
    n = len(s)
    t = g["th"] if th is None else th
    EA = E_ST * TR.W * t
    line, sup = line_of(g, line_deep, fit, "drawn")
    ks = np.where(sup, _G_a(E_a) * TR.W / np.where(sup, line, 1.0), 0.0)        # N/mm per mm
    wts = np.r_[0.5, np.ones(n - 2), 0.5] * h_
    K = np.diag(ks * wts)
    EAm = 0.5 * (EA[1:] + EA[:-1]) / h_
    for i in range(n - 1):
        K[i, i] += EAm[i]
        K[i + 1, i + 1] += EAm[i]
        K[i, i + 1] -= EAm[i]
        K[i + 1, i] -= EAm[i]
    i_sh = int(np.searchsorted(s, g["s_sh"]))
    if direction > 0 and K_sh > 0:
        K[i_sh, i_sh] += K_sh
    if direction < 0 and K_w > 0:
        K[0, 0] += K_w
    js = np.array([int(np.argmin(np.abs(s - sl))) for sl in loads])
    B = np.zeros((n, len(js)))
    B[js, np.arange(len(js))] = F * direction
    U = solve(K, B, assume_a="sym")
    Nax = EAm[:, None] * (U[1:] - U[:-1]) * direction           # tension + (section inboard of an outboard drag)
    tau = (ks[:, None] * U) / TR.W * direction                   # MPa, bond shear per node
    wall = (K_sh * U[i_sh] if direction > 0 else K_w * U[0]) * direction
    return Nax, tau, wall, i_sh


def flat_table():
    rows = []
    for meas in STEP_MEAS:
        h = meas - STEP_UNC
        for b in B_BAND:
            for c in (0.02, 0.03, 0.05):
                flat = h - b - 2 * c
                r = {"step_read": meas, "step_true_min": round(h, 3), "b": b, "corner_each": c, "flat": round(flat, 3)}
                for w in W_BEAR:
                    r[f"MPa_286.8N_w{w}"] = round(286.8 / (w * flat), 1) if flat > 0 else None
                    r[f"MPa_T12_295.6N_w{w}"] = round(MU * N_NS_T12 / (w * flat), 1) if flat > 0 else None
                rows.append(r)
    return rows


def flat_on_polygons(g, b, c_extra=0.0):
    """Bearing overlap measured on the generated outline: insert lifted by b toward the face; overlap of the 7075 just
    outboard of the step face and the insert just inboard of the shoulder, along the depth."""
    from shapely import affinity
    from shapely.geometry import LineString
    p, L = g["p"], g["L"]
    N, C, d, t, out_len = frame(L, p)
    blade = affinity.translate(L["_nut_blade"], *(d * b))
    body = g["nut"].difference(L["_nut_blade"])
    shp = L["_nut_step"]["shoulder_face_pt"]
    def zr(geom, s_off):
        q = shp + t * s_off
        x = LineString([q + d * 0.2, q - d * 2.0]).intersection(geom)
        segs = [x] if x.geom_type == "LineString" else [gg for gg in getattr(x, "geoms", []) if gg.geom_type == "LineString"]
        out = []
        for gg in segs:
            zz = sorted(float(np.dot(np.asarray(c) - C, -d)) for c in gg.coords)
            out.append((zz[0], zz[-1]))
        return out
    best = 0.0
    for e in (1e-4, 3e-4):
        ins = zr(blade, -e)
        al = zr(body, +e)
        for a0, a1 in ins:
            for b0, b1 in al:
                best = max(best, min(a1, b1) - max(a0, b0))
    return best


def main():
    out = {"provenance": ("N_ns simulated (true runs; 985.3 = TRIG-12 envelope); geometry from the generator (nominal, "
                          "drawn seated); every stress an assumed hand calc; nothing validated"),
           "allowables": {"static_600": STATIC, "fatigue_517_ground_lapped": round(FAT_GROUND, 1),
                          "ka_machined": round(KA_MACH, 3), "Se_machined": round(SE_MACH, 1),
                          "fatigue_517_machined": round(FAT_MACH, 1), "Kt_groove": KT_GROOVE,
                          "R9b": LIMIT_BEAR, "R9c": LIMIT_BOND}}
    print("allowables", out["allowables"])
    # 1. flat
    out["flat_analytic"] = flat_table()
    g = sections(json.loads((ROOT / PARAMS).read_text(encoding="utf-8")))
    out["flat_on_polygons"] = {f"b{b}": round(flat_on_polygons(g, b), 4) for b in (0.0, 0.02, 0.05, 0.08)}
    print("flat on polygons (drawn: step 0.35, corners 0.03):", out["flat_on_polygons"])
    for r in out["flat_analytic"]:
        if r["corner_each"] == 0.03 or r["b"] == 0.08:
            print("  flat", r)
    # geometry summary
    s, th, gap = g["s"], g["th"], g["gap"]
    gr = g["step"].get("groove_r_mm", 0.0)
    i_g = int(np.argmin(np.where((s > g["s_sh"]) & (s < g["s_sh"] + 2 * gr + 0.01), th, 9)))
    out["geometry"] = {"s_sh": round(g["s_sh"], 4), "out_len": round(g["out_len"], 4), "groove_r": gr,
                       "groove_s": round(float(s[i_g]), 4), "groove_t_drawn": round(float(th[i_g]), 4),
                       "relief_gap_max": round(float(np.nanmax(np.where(s < g["s_sh"], gap, np.nan))), 4)}
    print("geometry", out["geometry"])
    # 2-5 for nominal tip and thinnest tip
    loads = np.arange(-0.015, 1.345 + 1e-9, 0.01)
    variants = {"tip0.65": 0.0, "tip0.61": 0.04}
    out["tip"] = {}
    for vk, dt in variants.items():
        tip_mask = s >= g["s_sh"]
        thv = np.where(tip_mask, th - dt, th)
        res = {"by_load": {}}
        for F, P in {**N_NS, "600_T12": N_NS_T12}.items():
            drag = MU * P
            worst = {"groove_back_peak_bond_lost": 0.0, "groove_back_peak_bond_intact": 0.0, "unnotched_back_plus_axial": 0.0,
                     "unnotched_face": 0.0, "share_max": 0.0, "M_groove_max": 0.0}
            for case in CASES:
                for E_a, ln in LINES:
                    for fit in FIT:
                        M, t_ = bend(g, P, loads, E_a, ln, fit, case, th=thv)
                        Mg = M[i_g]                                          # sagging + at the groove
                        tt = np.where(t_ >= 0.4, t_, np.inf)            # excludes the end-break nodes only (groove 0.51 kept)
                        sig = M / (TR.W * tt[:, None] ** 2 / 6.0)
                        # axial share at the groove, bond intact: stiffest plausible shoulder gives the most
                        shares = []
                        for K_sh in (0.0, 2e4, 1e5, 1e6):
                            Nax, tau, wall, i_sh = shear_lag(g, drag, loads, E_a, ln, fit, K_sh, 0.0, th=thv)
                            shares.append(Nax[min(i_g, len(Nax) - 1)] / drag)
                        share = np.max(np.vstack(shares), axis=0)             # per load position
                        tg = float(t_[i_g])
                        for Nax_g, tag in ((share * drag, "groove_back_peak_bond_intact"), (np.full_like(Mg, drag), "groove_back_peak_bond_lost")):
                            nom = Nax_g / (TR.W * tg) + 6.0 * (np.maximum(Mg, 0.0) + Nax_g * gr / 2.0) / (TR.W * tg ** 2)
                            worst[tag] = max(worst[tag], float(KT_GROOVE * nom.max()))
                        back = sig.max() + drag / (TR.W * float(t_[tip_mask & (t_ >= 0.4)].min()))
                        worst["unnotched_back_plus_axial"] = max(worst["unnotched_back_plus_axial"], float(back))
                        worst["unnotched_face"] = max(worst["unnotched_face"], float(-sig.min()))
                        worst["share_max"] = max(worst["share_max"], float(share.max()))
                        worst["M_groove_max"] = max(worst["M_groove_max"], float(Mg.max()))
            res["by_load"][str(F)] = {k: round(v, 3 if k == "share_max" else 1) for k, v in worst.items()}
            res["groove_t"] = round(float(thv[i_g]), 4)
            print(f"  {vk} {F}: groove t {thv[i_g]:.3f}", res["by_load"][str(F)])
        out["tip"][vk] = res
    # rebate length x groove radius sweep (coarser grid, thinnest tip): why the rebate is 2.4 and the groove R 0.10
    out["rebate_groove_sweep"] = sweep()
    for r in out["rebate_groove_sweep"]:
        print("  sweep", r)
    # 6. R9c bond alone, and residual with the walls (lower-bound wall stiffness)
    out["R9c"] = r9c(g)
    for k, v in out["R9c"].items():
        print("  R9c", k, v)
    (HERE / "trig03_rework3_tables.json").write_text(json.dumps(out, indent=1, default=float) + "\n",
                                                     encoding="utf-8", newline="\n")


def sweep(lens=(2.2, 2.4, 2.6, 2.8, 3.0), radii=(0.10, 0.15), n=731):
    import copy
    base = json.loads((ROOT / PARAMS).read_text(encoding="utf-8"))
    loads = np.arange(-0.015, 1.345 + 1e-9, 0.02)
    rows = []
    for Ls in lens:
        for gr in radii:
            pr = copy.deepcopy(base)
            pr["ns_blade_end_step"].update({"len_mm": Ls, "groove_r_mm": gr})
            g = sections(pr, n=n)
            s, th = g["s"], g["th"]
            i_g = int(np.argmin(np.where((s > g["s_sh"]) & (s < g["s_sh"] + 2 * gr + 0.01), th, 9)))
            thv = np.where(s >= g["s_sh"], th - 0.04, th)
            row = {"rebate_len": Ls, "R": gr, "s_sh": round(g["s_sh"], 3), "t_g": round(float(thv[i_g]), 3)}
            for F, P in {**N_NS, "600_T12": N_NS_T12}.items():
                Mg = max(float(bend(g, P, loads, E_a, ln, fit, case, th=thv)[0][i_g].max())
                         for case in CASES for E_a, ln in LINES for fit in FIT)
                drag, tg = MU * P, float(thv[i_g])
                nom = drag / (TR.W * tg) + 6.0 * (max(Mg, 0.0) + drag * gr / 2.0) / (TR.W * tg ** 2)
                row[f"M_{F}"] = round(Mg, 1)
                row[f"peak_bond_lost_{F}"] = round(KT_GROOVE * nom, 0)
            row["pass"] = row["peak_bond_lost_517"] <= FAT_MACH and row["peak_bond_lost_600_T12"] <= STATIC
            rows.append(row)
    return rows


def r9c(g):
    """Bond-alone average on the bonded surfaces parallel to the face (7075 within 0.25 of the back: milled floor,
    step top, floor reliefs and the groove at their thicker lines) and, as a second reading, the residual bond shear
    with the shoulder / inboard wall carrying their share (shear-lag, lower-bound wall stiffness)."""
    s, gap = g["s"], g["gap"]
    h_ = s[1] - s[0]
    sup = np.isfinite(gap) & (gap < 0.25)
    seated = np.isfinite(gap) & (gap < 0.005)
    L_all = float(sup.sum() * h_)
    L_seat = float(seated.sum() * h_)
    out = {"bonded_len_all_mm": round(L_all, 3), "bonded_len_seated_only_mm": round(L_seat, 3),
           "max_line_extra_mm": round(float(np.nanmax(np.where(sup, gap, np.nan))), 3)}
    for nm, P in (("600_legacy_956.0", 956.0), ("600_T12_985.3", N_NS_T12), ("517_823.8", 823.8)):
        drag = MU * P
        out[f"bond_alone_{nm}"] = {f"w{w}": round(drag / (L_all * w), 2) for w in W_BOND}
    # residual with walls: wall spring = bearing through an epoxy film; lower bound film 0.10, E_a 2 GPa
    loads = np.arange(-0.015, 1.345 + 1e-9, 0.01)
    flat_min, wall_h = 0.20, 0.85 - 0.2
    res = {}
    for film, E_a_w in ((0.10, 2.0), (0.02, 3.0)):
        K_sh = E_a_w * 1e3 * TR.W * flat_min / film
        K_w = E_a_w * 1e3 * TR.W * wall_h / film
        worst = {"tau_peak": 0.0, "tau_avg": 0.0, "wall_share_min": 1.0}
        for E_a, ln in LINES:
            for fit in FIT:
                for direction in (+1, -1):
                    Nax, tau, wall, i_sh = shear_lag(g, MU * N_NS_T12, loads, E_a, ln, fit, K_sh, K_w, direction=direction)
                    worst["tau_peak"] = max(worst["tau_peak"], float(np.abs(tau).max()))
                    sup_ = np.abs(tau).sum(axis=0)
                    avg = (np.abs(tau) * h_).sum(axis=0) / L_all
                    worst["tau_avg"] = max(worst["tau_avg"], float(avg.max()))
                    worst["wall_share_min"] = min(worst["wall_share_min"], float((np.abs(wall) / (MU * N_NS_T12)).min()))
        res[f"film{film}_Ea{E_a_w}"] = {k: round(v, 3) for k, v in worst.items()}
        res[f"film{film}_Ea{E_a_w}"].update({"K_sh_N_per_mm": round(K_sh), "K_w_N_per_mm": round(K_w)})
    out["sensitivity_not_the_rule_elastic_shear_lag_T12_985.3"] = res
    return out


if __name__ == "__main__":
    main()
