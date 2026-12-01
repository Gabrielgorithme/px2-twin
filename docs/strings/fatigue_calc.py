"""STR-05: strain-life numbers for the PX2 limbs (pultruded E-glass), from literature.

Run from the repository root:  python docs/strings/fatigue_calc.py [--twin]
Add --twin to also pull the strain demand and the bending-moment profile of the target build
from draw_force.

Every material number here is `assumed` (literature). Nothing is simulated except the --twin block.

Rework after audit STR-05.2:
  * the fifth pultruded material of [S97], EE (epoxy, Vf 54 %), is in every table (finding 1);
  * the unidirectional hand-layup materials L, A and B of the same appendix are evaluated;
  * nothing is rounded up: the headline is the median as computed;
  * the R = -1 block prints the strain bracket for 1e5 with the single 190 MPa coupon (finding 3);
  * --twin prints the peak moment per limb and a hand estimate of the root reactions.
  The clamp-zone geometry (finding 2) is in docs/strings/fatigue_clamp_zone.py.

Rework after audit STR-05.1:
  * the EE materials are evaluated from the raw coupon rows of the source appendix, not only from
    the published fit constants (finding 4); the fit is printed next to them;
  * one row per material in the headline (finding 3);
  * flexural-fatigue sources are added and compared as fractions of static strength (finding 2);
  * --twin prints where along the limb the peak strain is (finding 1).
"""
from __future__ import annotations

import math
import statistics
import sys

# --- Sources -----------------------------------------------------------------------------------
# [S97]  Mandell J.F., Samborsky D.D., "DOE/MSU Composite Material Fatigue Database: Test Methods,
#        Materials, and Analysis", SAND97-3002, Sandia National Laboratories, Dec 1997.
#        pdf p.116 table "Properties of Pultruded EE Blade Materials" (fit constants);
#        pdf p.143 material list (layups); pdf pp.157-158 = appendix pp.29-30 (raw coupon rows).
# [A12]  Samborsky D.D., Mandell J.F., Miller D., "The SNL/MSU/DOE Fatigue of Composite Materials
#        Database: Recent Trends", AIAA SDM 2012. Table 7(a), R = 0.1, aligned-strand UD laminates.
# [S02]  Mandell J.F., Samborsky D.D., Cairns D.S., "Fatigue of Composite Materials and Substructures
#        for Wind Turbine Blades", SAND2002-0771, 2002. Sec. 7 (time under load), p.21 (Miner 0.1).
# [L99]  Liao K., Schultheisz C.R., Hunston D.L., Int. J. Fatigue 21 (1999) 485-495. Pultruded
#        E-glass/vinyl ester (EXTREN 625), four-point bending fatigue.
# [B21]  Barcikowski M. et al., Materials 14(2):297 (2021). Pultruded glass/epoxy rebar, four-point
#        bending fatigue, R = 0.1.

# --- [S97] raw coupon rows, R = 0.1 tension-tension --------------------------------------------
# material: (resin, Vf %, layup as printed in the source, list of (max stress MPa, initial strain %, cycles))
# Layup shares from the material list, pdf p.143. Rows read from the page images (pdf pp.157-158).
# Material EE (pdf p.157 left, rows 1178-1203): an early run of the same pultruded blade, EPOXY, Vf 54 %.
# 13 mm wide tabbed coupons (the other four are 25 mm, untabbed). Initial strain was recorded on one
# coupon per level only (345: 1.14, 310: 1.07, 276: 0.93, 207: 0.653, 138: 0.43 %), so strain here is
# stress / mean modulus of the eight coupons with a recorded modulus (my arithmetic).
EE5_E = [28.8, 34.5, 30.7, 32.1, 29.2, 30.1, 32.8, 33.2]
EE5_MEASURED = {345: 1.14, 310: 1.07, 276: 0.93, 207: 0.653, 138: 0.43}
_EE5 = [(345, 570), (345, 402), (310, 1085), (310, 2033), (310, 1840), (276, 4076), (276, 2936), (276, 2377),
        (241, 10021), (241, 8786), (207, 4583), (207, 23385), (207, 58110),
        (172, 496094), (172, 287688), (172, 224138), (138, 1857630), (138, 3804099), (138, 4622485)]
_E5 = sum(EE5_E) / len(EE5_E)
EE_RAW = {
    "EE": ("epoxy", 54, "[M/+-45/0]s  65 % 0, 18 % +-45, 17 % mat", [(s_, s_ / _E5 / 10.0, n_) for s_, n_ in _EE5]),
    "EEAP": ("polyester", 49, "[M/+-45/0]s  70 % 0, 19 % +-45, 11 % mat", [
        (345, 1.15, 1958), (345, 1.20, 890), (345, 1.24, 573),
        (276, 0.90, 9912), (276, 1.04, 17575), (276, 1.03, 15403),
        (207, 0.74, 1596779), (207, 0.73, 2483304)]),
    "EEAV": ("vinyl ester", 48, "[M/+-45/0]s  71 % 0, 18 % +-45, 11 % mat", [
        (345, 1.30, 1836), (345, 1.31, 3260), (345, 1.29, 2811),
        (276, 1.01, 27047), (276, 1.01, 43424), (276, 1.00, 35462),
        (207, 0.79, 2414147), (207, 0.74, 1366767)]),
    "EEB": ("vinyl ester", 43, "[M/+-45/0]s  57 % 0, 26 % +-45, 17 % mat", [
        (345, 1.40, 504), (345, 1.44, 358),
        (276, 1.21, 8392), (276, 1.22, 11375), (276, 1.20, 12141),
        (207, 0.81, 365195), (207, 0.80, 462172)]),
    "EEC": ("vinyl ester", 49, "[M/+-45/0]s  65 % 0, 20 % +-45, 15 % mat", [
        (345, 1.35, 257), (345, 1.41, 149), (345, 1.49, 86),
        (276, 1.07, 5070), (276, 1.04, 2474), (276, 1.08, 3114),
        (207, 0.77, 285157), (207, 0.77, 141150), (207, 0.76, 159441),
        (172, 0.68, 1293553)]),
}
# Static rows of the same appendix pages: tensile failure strain %, modulus GPa, compressive strength MPa.
EE_STATIC = {
    "EE": ([2.23, 1.76, 1.78], EE5_E, [546, 550, 519]),
    "EEAP": ([1.80, 1.90, 1.80], [29.5, 27.8, 30.2], [716, 750, 721]),
    "EEAV": ([2.15, 2.10, 2.20], [29.0, 26.3, 26.6], [657, 666, 614]),
    "EEB": ([1.80, 1.90, 1.90], [27.8, 27.5, 27.5], [412, 449, 390]),
    "EEC": ([2.00, 1.70, 1.90], [27.4, 29.8, 27.9], [434, 436, 387]),
}
# Compression-compression R = 10 raw rows (max |stress| MPa, cycles). No strain was recorded;
# strain here = stress / mean static modulus (my arithmetic). True = run-out.
EE_RAW_R10 = {
    "EEAP": [(448, 6703, False), (448, 16229, False), (448, 18158, False),
             (396, 110507, False), (396, 140415, False), (396, 59096, False),
             (362, 696647, False), (362, 1445447, False)],
    "EEAV": [(448, 7498, False), (448, 5539, False), (448, 3169, False),
             (396, 93149, False), (396, 38280, False), (396, 72451, False),
             (345, 5000000, True)],
}
# --- [S97] unidirectional hand-layup industry laminates, pdf pp.151-153 (appendix pp.17-20) -----
# Not pultruded. Tabbed 25 mm coupons; the source reports grip trouble with tabbed UD coupons and says
# retests with tapered coupons gave similar results. Rows with a recorded initial strain only:
# (max stress MPa, initial strain %, cycles). Run-outs are counted as failures (conservative).
UD_RAW = {
    "L": ("polyester", 50, "[0]3, A260 woven warp UD fabric", [
        (410, 1.18, 2580), (406, 1.32, 593), (276, 0.87, 59081), (266, 0.97, 45848), (325, 0.91, 153402),
        (259, 0.93, 450000), (414, 1.10, 1651), (414, 1.09, 2814), (414, 1.03, 4755), (345, 0.92, 14578),
        (345, 0.91, 9731), (276, 0.74, 187213)]),
    "A": ("polyester", 30, "[0]5, 407 g/m2 UD fabric", [
        (279, 1.40, 17700), (189, 0.90, 1612585), (192, 0.85, 920132), (345, 1.63, 2080), (345, 1.44, 1244),
        (345, 1.35, 779), (276, 1.23, 19034), (276, 1.12, 38474), (190, 0.66, 18865901), (207, 0.72, 3000000),
        (276, 1.20, 21100)]),
    "B": ("vinyl ester", 30, "[0]5, 407 g/m2 UD fabric", [
        (328, 1.6, 2640), (256, 1.29, 38133), (332, 1.53, 2841), (372, 1.90, 415), (321, 1.6, 3008),
        (321, 1.4, 32640), (343, 2.12, 981), (229, 1.08, 16156), (237, 1.24, 206864), (229, 0.99, 671333),
        (190, 0.90, 2310849), (188, 0.79, 7475243), (187, 0.84, 2720584), (343, 1.64, 6085),
        # added after audit STR-05.3 finding 3: the three coupons with a recorded strain that were missing.
        # 111B (0.1 Hz, 7 cycles); 129B and 133B are run-outs ("25R"), counted as failures like the others.
        (387, 2.0, 7), (154, 0.76, 40000000), (152, 0.70, 37906456)]),
}
# modulus GPa of every coupon with one recorded, static tensile strain %, static compressive strength MPa
UD_STATIC = {
    "L": ([35.4, 30.9, 31.5, 29.0, 34.5, 32.4, 30.8, 36.6, 37.4, 31.9, 39.6, 39.4, 40.0, 43.3, 38.5, 39.1, 38.4],
          [2.40, 2.21, 2.20, 2.45, 1.75], [325, 332, 328, 351, 361, 444, 416]),
    "A": ([20.0, 22.3, 22.4, 19.9, 20.4, 21.0, 22.6, 22.0, 23.2, 22.8, 25.8, 25.8, 22.4, 24.0, 23.8, 28.9, 22.2],
          [2.83, 2.82, 2.64, 2.20, 2.30], [323, 319, 298]),
    "B": ([20.9, 18.6, 20.1, 21.4, 19.5, 19.2, 22.6, 16.3, 22.3, 21.4, 21.2, 22.8, 21.2, 19.2, 23.1, 20.8, 19.9, 22.6,
           22.3, 21.7, 22.4, 20.3, 20.9, 19.9, 24.4],
          [2.36, 2.73, 2.76, 2.77, 2.90, 2.79, 2.82, 2.29], [265, 283, 278, 303, 307]),
}

# Fully reversed R = -1, EEAV raw rows (max stress MPa, cycles); strain = stress / mean modulus.
EEAV_RAW_RM1 = [(276, 1866), (276, 3412), (276, 2875), (207, 145367), (207, 231003), (207, 92539), (190, 74105)]

# --- [S97 p.116] published fit constants, kept for comparison with the raw rows ----------------
# name, b (R=0.1), eps at 1e6 %, static tensile strain %
EE_FIT = {"EEAP": (0.101, 0.82, 1.9), "EEAV": (0.100, 0.75, 2.1), "EEB": (0.100, 0.75, 2.2), "EEC": (0.100, 0.70, 2.0)}

# --- [A12 Table 7(a)] aligned-strand UD laminates, R = 0.1 -------------------------------------
# resin, UTS MPa, A MPa, B, eps at 1e6 %  (S = A N^B).  Source text: "Fiber contents are about 64-68% by volume for the AS laminates".
ALIGNED_STRAND = [
    ("AS-EP5", "epoxy", 1369, 1573, -0.072, 1.20),
    ("AS-VE4", "vinyl ester", 1340, 1952, -0.088, 1.23),
    ("AS-UP5", "polyester", 1382, 2153, -0.123, 0.79),
]

# --- Bending fatigue, as fractions of the static flexural strength -----------------------------
# [B21] Table 7: sigma_max = A N^n (HCF fit, > 1e4 cycles), Table 4: 4PB static flexural strength.
B21_A, B21_N, B21_STATIC = 4692.0, -0.231, 973.4
# [L99] Fig. 12, condition A (air). Load levels are the source's; log10(cycles) read off the figure
# by me at 400 dpi, about +-0.15 decade. At 30 % the text says all dry specimens exceeded 1e7.
L99_DRY = {85: [2.0, 2.3, 3.25, 3.55], 65: [2.65, 2.85, 3.0, 3.55], 45: [4.4, 4.85, 5.2, 5.25, 6.4], 30: [7.1, 7.2, 7.3]}

N_TARGET = 1e5
LIFE_FACTOR = 10.0  # [S02 p.21]: Miner sum 0.1 instead of 1.0 == factor 10 on life at constant amplitude


def gmean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def levels(rows):
    """Collapse raw rows to one point per stress level: (mean strain %, log10 geometric-mean life, n, min, max)."""
    by = {}
    for s, e, n in rows:
        by.setdefault(s, []).append((e, n))
    out = []
    for s in sorted(by, reverse=True):
        es = [e for e, _ in by[s]]
        ns = [n for _, n in by[s]]
        out.append((sum(es) / len(es), math.log10(gmean(ns)), len(ns), min(ns), max(ns)))
    return out


def interp_eps(lv, n):
    """Strain at life n, straight lines in (log N, strain) between level means. Returns (eps, extrapolated)."""
    x = math.log10(n)
    pts = sorted((ln, e) for e, ln, *_ in lv)
    for (x0, e0), (x1, e1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return e0 + (e1 - e0) * (x - x0) / (x1 - x0), False
    (x0, e0), (x1, e1) = (pts[0], pts[1]) if x < pts[0][0] else (pts[-2], pts[-1])
    return e0 + (e1 - e0) * (x - x0) / (x1 - x0), True


def interp_life(lv, eps):
    pts = sorted((e, ln) for e, ln, *_ in lv)
    for (e0, x0), (e1, x1) in zip(pts, pts[1:]):
        if e0 <= eps <= e1:
            return 10 ** (x0 + (x1 - x0) * (eps - e0) / (e1 - e0)), False
    (e0, x0), (e1, x1) = (pts[0], pts[1]) if eps < pts[0][0] else (pts[-2], pts[-1])
    return 10 ** (x0 + (x1 - x0) * (eps - e0) / (e1 - e0)), True


def mean(xs):
    return sum(xs) / len(xs)


def regress(rows):
    """Least squares of log10 N on initial strain, all coupons. Returns (a, b, sd of log N): log N = a + b eps."""
    xs = [e for _, e, _ in rows]
    ys = [math.log10(n) for _, _, n in rows]
    mx, my = mean(xs), mean(ys)
    b = sum((x_ - mx) * (y_ - my) for x_, y_ in zip(xs, ys)) / sum((x_ - mx) ** 2 for x_ in xs)
    a = my - b * mx
    sd = math.sqrt(sum((y_ - a - b * x_) ** 2 for x_, y_ in zip(xs, ys)) / (len(xs) - 2))
    return a, b, sd


def ud_row(name):
    """Unidirectional hand-layup material from the regression: eps@1e5, flag, eps@1e6, flag, N@1.0 %, N@1.2 %, sd."""
    rows = UD_RAW[name][3]
    a, b, sd = regress(rows)
    nmax = max(n for *_, n in rows)
    nmin = min(n for *_, n in rows)
    e5, e6 = (5 - a) / b, (6 - a) / b
    return e5, not (nmin <= 1e5 <= nmax), e6, not (nmin <= 1e6 <= nmax), 10 ** (a + b * 1.0), 10 ** (a + b * 1.2), sd


def lin_eps(eps_ref: float, n_ref: float, b: float, n: float) -> float:
    """eps(N) on the linear MSU curve S/S0 = 1 - b log N anchored at (n_ref, eps_ref)."""
    s0 = eps_ref / (1.0 - b * math.log10(n_ref)) if n_ref > 1 else eps_ref
    return s0 * (1.0 - b * math.log10(n))


def lin_life(eps_ref: float, n_ref: float, b: float, eps: float) -> float:
    s0 = eps_ref / (1.0 - b * math.log10(n_ref)) if n_ref > 1 else eps_ref
    return 10 ** ((1.0 - eps / s0) / b)


def pow_eps(eps_1e6: float, B: float, n: float) -> float:
    return eps_1e6 * (n / 1e6) ** B


def pow_life(eps_1e6: float, B: float, eps: float) -> float:
    return 1e6 * (eps / eps_1e6) ** (1.0 / B)


def x(flag):
    return "x" if flag else " "


def tension_rows():
    """One row per material: name, resin, eps@1e5, eps@1e6, N@1.0 %, N@1.2 %, static tensile strain."""
    out = []
    for name, (resin, _vf, _layup, rows) in EE_RAW.items():
        lv = levels(rows)
        e5, x5 = interp_eps(lv, N_TARGET)
        e6, x6 = interp_eps(lv, N_TARGET * LIFE_FACTOR)
        n10, xa = interp_life(lv, 1.0)
        n12, xb = interp_life(lv, 1.2)
        st = mean(EE_STATIC[name][0])
        out.append((name, resin, e5, x5, e6, x6, n10, xa, n12, xb, st))
    for name, resin, _uts, _a, B, e6 in ALIGNED_STRAND:
        out.append((name, resin, pow_eps(e6, B, 1e5), False, e6, False, pow_life(e6, B, 1.0), False,
                    pow_life(e6, B, 1.2), False, float("nan")))
    e5, x5, e6, x6, n10, n12, _sd = ud_row("L")
    out.append(("L (UD)", UD_RAW["L"][0], e5, x5, e6, x6, n10, False, n12, False, mean(UD_STATIC["L"][1])))
    return out


N_EE = len(EE_RAW)


def l99_fraction(n):
    """Fraction of static flexural strength at life n, [L99] dry, from the median log-life per level."""
    pts = sorted((statistics.median(v), lvl) for lvl, v in L99_DRY.items())
    xx = math.log10(n)
    for (x0, f0), (x1, f1) in zip(pts, pts[1:]):
        if x0 <= xx <= x1:
            return (f0 + (f1 - f0) * (xx - x0) / (x1 - x0)) / 100.0
    raise ValueError(n)


def b21_fraction(n):
    return B21_A * n ** B21_N / B21_STATIC


def twin_block():
    from pathlib import Path

    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM

    cad = load_snapshot()
    for name in ("frozen_2026_11_29", "cad_baseline"):
        out, _ = SIM.run(load_preset(name), cad, {})
        eb, ef = out.brace.strain_pct, out.peak_strain_pct
        print(f"  {name:20s} brace {eb:.3f} %  full draw {ef:.3f} %  R = {eb / ef:.3f}  (simulated, bending only)")

    # Bending-moment profile along the free length at full draw, target build. Statics only:
    # M(s) = (axle - p(s)) x F, with the axle force F and the limb shape p(s) from the solved state.
    out, _ = SIM.run(load_preset("frozen_2026_11_29"), cad, {})
    p = max(out.points, key=lambda q: q.strain_pct)
    xy = np.array(p.limb_xy, dtype=float)
    ax = np.array(p.axle_xy, dtype=float)
    m = (ax[0] - xy[:, 0]) * p.Fy_N - (ax[1] - xy[:, 1]) * p.Fx_N
    seg = np.hypot(*np.diff(xy, axis=0).T)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    rel = np.abs(m) / np.abs(m).max()
    print(f"\n  Moment profile at full draw (simulated), frozen_2026_11_29, free length {s[-1]:.1f} mm:")
    print(f"    peak |M| at s = {s[int(np.argmax(rel))]:.1f} mm (s = 0 is the twin clamp point, B(-286.43, 72.74))")
    for frac in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0):
        sq = frac * s[-1]
        print(f"    s = {sq:6.1f} mm   M/Mmax = {float(np.interp(sq, s, rel)):.2f}   "
              f"strain = {float(np.interp(sq, s, rel)) * p.strain_pct:.2f} %")
    for thr in (0.9, 0.8):
        length = float(np.interp(-thr, -rel, s)) if rel[0] >= thr else 0.0
        print(f"    length above {thr:.0%} of the peak: {length:.0f} mm ({length / s[-1]:.0%} of the free length)")
    th0 = math.radians(cad.limb.clamp_angle_deg)
    f_ax = p.Fx_N * math.cos(th0) + p.Fy_N * math.sin(th0)
    f_sh = -p.Fx_N * math.sin(th0) + p.Fy_N * math.cos(th0)
    # Root reactions, hand statics (assumed): the CAD holds the limb between a flat on its compression face
    # (CylLimbRetainer, s about 10 to 21 mm) and the RearLimbHolder flat on its tension face at the root end
    # (s about -57 to -40 mm). See docs/strings/fatigue_clamp_zone.py.
    m_limb = float(np.abs(m).max()) / 2.0
    print(f"    peak |M| per limb {m_limb:.0f} N mm (simulated, two limbs per cam)")
    for arm in (60.0, 70.0, 78.0):
        print(f"      root couple arm {arm:.0f} mm -> reaction {m_limb / arm:.0f} N per limb on each support (assumed, hand statics; scales with E)")
    print(f"    axle force per cam {math.hypot(p.Fx_N, p.Fy_N):.0f} N; at the clamp: axial {f_ax:.0f} N, shear {f_sh:.0f} N "
          f"(two limbs share it)")


def main():
    print("ALL MATERIAL VALUES: assumed (literature). Strain in %, life in cycles. 'x' = extrapolated beyond the tested levels.\n")

    print("[S97] EE pultruded blade skins, R = 0.1, raw coupon rows collapsed per stress level")
    print("      (mean initial strain, geometric-mean life, n, min-max life):")
    for name, (resin, vf, layup, rows) in EE_RAW.items():
        print(f"  {name}  {resin}, Vf {vf} %, {layup}")
        for e, ln, n, lo, hi in levels(rows):
            print(f"     {e:5.2f} %   N = {10 ** ln:10.3g}   n = {n}   {lo:,} to {hi:,}  (max/min {hi / lo:.1f})")
    print("  EE: strain = stress / mean modulus %.1f GPa (%.1f to %.1f, 8 coupons); measured on one coupon per level: " % (_E5, min(EE5_E), max(EE5_E))
          + ", ".join(f"{s_} MPa {e_} %" for s_, e_ in EE5_MEASURED.items()))
    print("  EE coupons are 13 mm wide and tabbed; the other four are 25 mm, untabbed.")
    ratios = {name: [hi / lo for _e, _ln, n, lo, hi in levels(r[3]) if n > 1] for name, r in EE_RAW.items()}
    print("  Scatter, longest / shortest life within one stress level: "
          + "; ".join(f"{k} {min(v):.1f} to {max(v):.1f}" for k, v in ratios.items()))

    print("\n[S97] unidirectional hand-layup laminates (not pultruded), R = 0.1, regression of log N on initial strain, all coupons:")
    for name, (resin, vf, layup, urows) in UD_RAW.items():
        e_, et_, uc_ = UD_STATIC[name]
        e5, x5, e6, x6, n10, n12, sd = ud_row(name)
        print(f"  {name}  {resin}, Vf {vf} %, {layup}; E {mean(e_):.1f} GPa ({min(e_)} to {max(e_)}); static eps_t {mean(et_):.2f} %; "
              f"static eps_c = {mean(uc_):.0f} MPa / E = {mean(uc_) / mean(e_) / 10:.2f} % ({min(uc_) / mean(e_) / 10:.2f} to {max(uc_) / mean(e_) / 10:.2f})")
        print(f"       n = {len(urows)}  eps@1e5 {e5:.2f}{x(x5)}  eps@1e6 {e6:.2f}{x(x6)}  N@1.0 % {n10:.3g}  N@1.2 % {n12:.3g}  sd(log N) {sd:.2f} (factor {10 ** sd:.1f})")

    print(f"\nTension face, one row per material. eps@1e6 is the limit for 1e5 with factor {LIFE_FACTOR:.0f} on life.")
    print(f"{'material':8s} {'resin':12s} {'eps@1e5':>8s} {'eps@1e6':>8s} {'N@1.0%':>10s} {'N@1.2%':>10s} {'eps1e5/static':>14s}")
    rows = tension_rows()
    for name, resin, e5, x5, e6, x6, n10, xa, n12, xb, st in rows:
        ratio = f"{e5 / st:.2f}" if st == st else "  - "
        print(f"{name:8s} {resin:12s} {e5:7.2f}{x(x5)} {e6:7.2f}{x(x6)} {n10:9.3g}{x(xa)} {n12:9.3g}{x(xb)} {ratio:>14s}")
    e5s = sorted(r[2] for r in rows)
    e6s = sorted(r[4] for r in rows)
    print(f"  {len(rows)} rows (5 pultruded EE, 3 aligned-strand, L): eps@1e5 median {statistics.median(e5s):.3f}, range {e5s[0]:.2f} to {e5s[-1]:.2f}")
    print(f"  {len(rows)} rows: eps@1e6 median {statistics.median(e6s):.3f}, range {e6s[0]:.2f} to {e6s[-1]:.2f}   <- headline, not rounded up")
    no_l = [r[4] for r in rows[:-1]]
    with_ab = e6s + [ud_row("A")[2], ud_row("B")[2]]
    print(f"  sensitivity of the median to the choice of rows: without L ({len(no_l)} rows) {statistics.median(no_l):.3f}; "
          f"with A and B ({len(with_ab)} rows) {statistics.median(with_ab):.3f}; "
          f"pultruded only ({N_EE} rows) {statistics.median(r[4] for r in rows[:N_EE]):.3f}; "
          f"audit-1 selection (7 rows, no EE, no L) {statistics.median(no_l[1:]):.3f}")
    ee5 = sorted(r[2] for r in rows[:N_EE])
    ee6 = sorted(r[4] for r in rows[:N_EE])
    n10 = sorted(r[6] for r in rows[:N_EE])
    n12 = sorted(r[8] for r in rows[:N_EE])
    print(f"  pultruded EE series only (5): eps@1e5 {ee5[0]:.2f} to {ee5[-1]:.2f}, eps@1e6 {ee6[0]:.2f} to {ee6[-1]:.2f}, "
          f"N@1.0% {n10[0]:.2g} to {n10[-1]:.2g}, N@1.2% {n12[0]:.2g} to {n12[-1]:.2g}")

    print("\nPublished fit [S97 p.116] next to the raw rows (EE materials):")
    print(f"{'material':8s} {'raw eps@1e5':>11s} {'fit, anchor 1e6':>16s} {'fit, anchor static':>19s} {'raw N@1.0%':>11s} {'fit N@1.0% (two anchors)':>26s}")
    for name, (b, e6, et) in EE_FIT.items():
        lv = levels(EE_RAW[name][3])
        print(f"{name:8s} {interp_eps(lv, 1e5)[0]:11.2f} {lin_eps(e6, 1e6, b, 1e5):16.2f} {lin_eps(et, 1, b, 1e5):19.2f} "
              f"{interp_life(lv, 1.0)[0]:11.3g} {lin_life(e6, 1e6, b, 1.0):12.3g} {lin_life(et, 1, b, 1.0):12.3g}")

    print("\nAligned-strand laminates [A12]: Vf 64-68 % (source). Modulus implied by the fit, A * 1e6^B / strain at 1e6")
    print("(my arithmetic; PX2 assumes 35 GPa, range 30 to 40; EEAP/EEAV/EEB/EEC are 27 to 29, EE is 31.4, L is 35.8):")
    for name, _resin, _uts, a, B, e6 in ALIGNED_STRAND:
        s6 = a * 1e6 ** B
        print(f"  {name}: {s6:.0f} MPa / {e6:.2f} % = {s6 / e6 / 10:.1f} GPa")

    print("\nCompression face, axial R = 10 coupons [S97], strain = stress / mean modulus (my arithmetic):")
    for name, r10 in EE_RAW_R10.items():
        e_gpa = mean(EE_STATIC[name][1])
        ucs = mean(EE_STATIC[name][2])
        by = {}
        for s, n, ro in r10:
            by.setdefault(s, []).append((n, ro))
        for s in sorted(by, reverse=True):
            ns = [n for n, _ in by[s]]
            ro = any(r for _, r in by[s])
            print(f"  {name}  {s / e_gpa / 10:.2f} %  ({s / ucs:.2f} of static)   N = {gmean(ns):.3g}{' run-out' if ro else ''}   n = {len(ns)}")
    print("  static compressive strain = strength / modulus:")
    for name, (_et, e, uc) in EE_STATIC.items():
        ec = mean(uc) / mean(e) / 10
        print(f"    {name}  {ec:.2f} %   x 0.55 (EEAP and EEAV ratio at about 1e5) = {0.55 * ec:.2f} %,  x 0.50 (about 1e6) = {0.50 * ec:.2f} %")

    e_av = mean(EE_STATIC["EEAV"][1])
    print("\nFully reversed R = -1, EEAV raw rows (strain = stress / mean modulus):")
    by = {}
    for s, n in EEAV_RAW_RM1:
        by.setdefault(s, []).append(n)
    for s in sorted(by, reverse=True):
        print(f"  {s} MPa  {s / e_av / 10:.2f} %   N = {gmean(by[s]):.3g}   n = {len(by[s])}   " + " / ".join(f"{n:,}" for n in by[s]))
    two = [(s / e_av / 10, math.log10(gmean(ns)), len(ns), min(ns), max(ns)) for s, ns in by.items() if len(ns) > 1]
    print(f"  strain for 1e5: {interp_eps(two, 1e5)[0]:.2f} % from the two three-coupon levels; the single 190 MPa coupon failed at "
          f"{by[190][0]:,} cycles at {190 / e_av / 10:.2f} %, so the value is not above about {190 / e_av / 10:.2f} %.")

    print("\nBending fatigue, fraction of static flexural strength at a given life:")
    print(f"{'source':44s} {'1e5':>6s} {'1e6':>6s}")
    print(f"{'[B21] glass/epoxy rebar, 4PB, R=0.1':44s} {b21_fraction(1e5):6.2f} {b21_fraction(1e6):6.2f}   "
          f"({B21_A * 1e5 ** B21_N:.0f} and {B21_A * 1e6 ** B21_N:.0f} MPa of {B21_STATIC:.0f})")
    print(f"{'[L99] pultruded VE roving+mat, 4PB, dry':44s} {l99_fraction(1e5):6.2f} {l99_fraction(1e6):6.2f}   "
          f"(median lives per level: " + ", ".join(f"{k} % -> 1e{statistics.median(v):.2f}" for k, v in L99_DRY.items()) + ")")
    r5 = [r[2] / r[10] for r in rows[:N_EE]]
    r6 = [r[4] / r[10] for r in rows[:N_EE]]
    print(f"{'[S97] EE axial tension, strain / static strain':44s} {min(r5):.2f}-{max(r5):.2f} {min(r6):.2f}-{max(r6):.2f}")
    print("\n  Bending-basis strain for an assumed static flexural failure strain eps_f of the strip:")
    print(f"  {'eps_f %':>8s} {'1e5 mean (B21 .. L99)':>24s} {'1e6 = limit with factor 10 (B21 .. L99)':>42s}")
    for ef in (2.0, 2.5, 3.0):
        print(f"  {ef:8.1f} {b21_fraction(1e5) * ef:11.2f} .. {l99_fraction(1e5) * ef:.2f} {b21_fraction(1e6) * ef:29.2f} .. {l99_fraction(1e6) * ef:.2f}")

    print("\nJig (clamped cantilever, t = 5 mm, small-deflection estimate eps = 3 t d / (2 L^2)):")
    for L in (100.0, 120.0):
        print(f"  L = {L:.0f} mm: " + ", ".join(f"{e:.1f} % -> d = {e / 100 * 2 * L * L / (3 * 5):.1f} mm" for e in (0.8, 1.0, 1.2)))
    print(f"  root radius of curvature at 1.0 %: t / (2 eps) = {5 / (2 * 0.01):.0f} mm")

    if "--twin" in sys.argv:
        print("\nTwin demand:")
        twin_block()


if __name__ == "__main__":
    main()
