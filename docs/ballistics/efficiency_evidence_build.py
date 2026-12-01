"""Build docs/ballistics/efficiency_evidence.csv (task BAL-06, rework after audit BAL-06.1).

Every input below is transcribed from a named source (see the markdown
document, section "Sources"). Nothing here is measured by PX2; every row is
`assumed` (advertised or literature figures). Rows that come from a test report
carry the source's own measurement, labelled as such in `source_kind`.

Run from the repository root:
    python docs/ballistics/efficiency_evidence_build.py
It rewrites the CSV and prints every row, then the statistics quoted in the
document (pooled, per class, per prod style). Units: N, mm, g, m/s, J.

First submission (archived): docs/ballistics/_archive/efficiency_evidence_build.audit1.py.txt
"""
from __future__ import annotations

import csv
import math
import os
import statistics

LBF = 4.4482216152605      # N per lbf
INCH = 25.4                # mm per in
FTLB = 1.3558179483314     # J per ft.lbf
GR = 0.06479891            # g per grain
FPS = 0.3048               # m/s per ft/s

F_LINEAR = 0.50            # stated curve shape: linear from zero at brace

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "efficiency_evidence.csv")

# PX2 reference (simulated stored energy, STR-01 / draw_force; bolt assumed).
PX2_F, PX2_L, PX2_E, PX2_BOLT_GR = 517.01, 145.6, 19.762, 154


def ke(m_g: float, v_mps: float) -> float:
    return 0.5 * m_g / 1000.0 * v_mps ** 2


rows: list[dict] = []


def add(**kw):
    base = dict(
        id="", group="", bolt_class="", name="", bow_type="", sources="", source_kind="",
        peak_force_N="", stroke_mm="", fill_factor="", stored_J="", stored_how="",
        bolt_g="", speed_mps="", bolt_KE_J="", eta="", eta_alt="", eta_alt_how="",
        bolt_g_per_J_stored="", bolt_gr_per_lbf="", effective_mass_g="",
        usable="", distinct_bow="", provenance="assumed", notes="",
    )
    base.update(kw)
    rows.append(base)


def r(x, n=3):
    return "" if x == "" or x is None else round(x, n)


def bolt_class(gr_per_lbf):
    return "pistol-class (< 3 gr/lbf)" if gr_per_lbf < 3.0 else "heavy (> 5 gr/lbf)"


# ---------------------------------------------------------------------------
# A. Adam Archery force-draw sheets (S4: 17 in riser, S5: 21 in riser).
# Read from each sheet: peak force (lb), stored energy (ft.lb), arrow KE (ft.lb),
# "dynamic efficiency" (%), arrow mass (gr). Every sheet prints "Draw Length:
# 31 INCHES" and "Brace Height: 8.00 INCHES". The curve is tabulated 13..32 in
# (force at each inch, lb), transcribed below from the comparison table at the
# end of each PDF (each curve's last point equals the sheet's peak force).
# The sheet's stored energy is the area to 32 in, the last tabulated point;
# the arrow was shot from 31 in. Audit BAL-06.1 finding 2.
ADAM = [
    # riser, rating lb, peak lb (32 in), stored ft.lb (to 32 in, printed), KE ft.lb, eff % printed, arrow gr
    ("17", 35, 46.9, 49.07, 34.36, 70.03, 462),
    ("17", 40, 52.3, 55.47, 37.04, 66.78, 462),
    ("17", 45, 57.6, 60.90, 42.29, 69.43, 462),
    ("17", 50, 61.8, 65.53, 44.39, 67.74, 462),
    ("17", 55, 73.5, 78.30, 45.06, 57.54, 460),
    ("17", 60, 76.6, 81.38, 47.23, 58.03, 460),
    ("17", 65, 80.6, 85.51, 49.45, 57.83, 460),
    ("21", 35, 44.8, 47.28, 32.88, 69.55, 462),
    ("21", 40, 50.1, 53.21, 35.50, 66.72, 462),
    ("21", 45, 55.0, 58.55, 38.62, 65.96, 462),
    ("21", 50, 59.0, 62.92, 40.64, 64.59, 462),
    ("21", 55, 70.3, 75.47, 44.39, 58.83, 462),
    ("21", 60, 73.1, 78.55, 46.12, 58.71, 462),
    ("21", 65, 76.8, 82.73, 46.99, 56.80, 462),
]
ADAM_CURVES = [  # lb at 13, 14, ..., 32 in; same order as ADAM
    [13.6, 15.8, 17.8, 19.6, 21.3, 22.7, 24.1, 25.4, 26.7, 28, 29.5, 30.9, 32.5, 34.2, 35.9, 37.8, 39.8, 42, 44.3, 46.9],
    [15.6, 18.2, 20.5, 22.4, 24.3, 25.9, 27.5, 28.9, 30.4, 31.8, 33.3, 35, 36.7, 38.5, 40.4, 42.5, 44.7, 47.1, 49.6, 52.3],
    [17.2, 19.9, 22.4, 24.6, 26.6, 28.4, 30.1, 31.7, 33.3, 34.9, 36.6, 38.4, 40.3, 42.3, 44.4, 46.7, 49.1, 51.7, 54.6, 57.6],
    [18.5, 21.5, 24.1, 26.6, 28.7, 30.6, 32.5, 34.2, 35.8, 37.5, 39.4, 41.3, 43.3, 45.5, 47.8, 50.3, 52.8, 55.6, 58.6, 61.8],
    [22.5, 26.1, 29.1, 31.8, 34.4, 36.7, 38.8, 40.8, 42.8, 44.8, 47.1, 49.4, 51.8, 54.3, 57.1, 59.9, 62.9, 66.1, 69.7, 73.5],
    [23, 26.7, 30, 32.9, 35.5, 38, 40.3, 42.5, 44.6, 46.6, 49, 51.4, 53.8, 56.6, 59.4, 62.4, 65.6, 69, 72.7, 76.6],
    [24.2, 28.1, 31.4, 34.6, 37.3, 39.8, 42.3, 44.6, 46.8, 49, 51.4, 54, 56.6, 59.4, 62.4, 65.7, 69, 72.5, 76.4, 80.6],
    [11.7, 14.3, 16.6, 18.6, 20.4, 22, 23.5, 24.8, 26.1, 27.4, 28.8, 30.2, 31.7, 33.3, 34.9, 36.6, 38.5, 40.5, 42.6, 44.8],
    [13.1, 16.3, 18.9, 21.1, 23.2, 25, 26.4, 28.1, 29.5, 31, 32.4, 34, 35.7, 37.4, 39.2, 41.1, 43.1, 45.3, 47.6, 50.1],
    [14.8, 18.1, 20.9, 23.3, 25.5, 27.4, 29.2, 30.9, 32.4, 34, 35.7, 37.4, 39.1, 41.1, 43.1, 45.2, 47.4, 49.8, 52.3, 55],
    [15.9, 19.4, 22.4, 25.1, 27.4, 29.6, 31.5, 33.3, 34.9, 36.6, 38.3, 40.2, 42.2, 44.2, 46.2, 48.6, 50.9, 53.4, 55.9, 59],
    [19.8, 23.6, 27.4, 30.4, 33.1, 35.6, 37.9, 39.9, 41.9, 43.8, 45.9, 48.1, 50.4, 52.8, 55.3, 58, 60.8, 63.7, 66.9, 70.3],
    [20.5, 24.9, 28.4, 31.5, 34.4, 36.9, 39.4, 41.6, 43.7, 45.7, 47.9, 50.2, 52.4, 55, 57.6, 60.3, 63.2, 66.3, 69.6, 73.1],
    [22.1, 26.4, 30.1, 33.4, 36.3, 39.1, 41.5, 43.8, 46.1, 48.1, 50.4, 52.7, 55.2, 57.8, 60.5, 63.4, 66.4, 69.6, 73.1, 76.8],
]
ADAM_BRACE_IN, ADAM_FIRST_IN, ADAM_SHOT_IN = 8.0, 13, 31


def adam_energy_ftlb(curve, to_in):
    """Area under the sheet's curve from brace, ft.lb. Linear from zero at the
    8 in brace to the 13 in point, trapezoid between tabulated inches."""
    e = 0.5 * curve[0] * (ADAM_FIRST_IN - ADAM_BRACE_IN)
    for j in range(to_in - ADAM_FIRST_IN):
        e += 0.5 * (curve[j] + curve[j + 1])
    return e / 12.0


fills31, adam_check = [], []
for (riser, rating, pk, se, k, eff, gr), curve in zip(ADAM, ADAM_CURVES):
    assert abs(curve[-1] - pk) < 1e-9, (riser, rating)
    e32 = adam_energy_ftlb(curve, 32)
    e31 = adam_energy_ftlb(curve, ADAM_SHOT_IN)
    adam_check.append((riser, rating, e32, se, e31))
    F31 = curve[ADAM_SHOT_IN - ADAM_FIRST_IN] * LBF
    L31 = (ADAM_SHOT_IN - ADAM_BRACE_IN) * INCH
    E = e31 * FTLB
    K = k * FTLB
    m = gr * GR
    v = math.sqrt(2 * K / (m / 1000.0))
    f = E / (F31 * L31 / 1000.0)
    fills31.append(f)
    hand = rating >= 55
    g_lbf = gr / curve[ADAM_SHOT_IN - ADAM_FIRST_IN]
    add(
        id=f"ADAM-{riser}-{rating}", group="A recurve hand bow, measured curve",
        bolt_class=bolt_class(g_lbf),
        name=f"ILF {riser} in riser, 3k carbon limbs {rating} lb (Adam Archery sheet)",
        bow_type="recurve hand bow (ILF, carbon limbs), brace 8 in, shot from 31 in",
        sources="S4" if riser == "17" else "S5",
        source_kind="vendor test sheet (the source's measurement)",
        peak_force_N=r(F31, 1), stroke_mm=r(L31, 1), fill_factor=r(f, 3),
        stored_J=r(E, 2),
        stored_how="computed: area under the sheet's tabulated curve from brace 8 in to the 31 in shot draw",
        bolt_g=r(m, 2), speed_mps=r(v, 2), bolt_KE_J=r(K, 2),
        eta=r(K / E, 3), eta_alt=r(eff / 100.0, 3),
        eta_alt_how="sheet's printed efficiency: KE over the area to 32 in (not the shot draw)",
        bolt_g_per_J_stored=r(m / E, 3), bolt_gr_per_lbf=r(g_lbf, 2),
        usable="yes" if not hand else "yes, flagged (hand shot)", distinct_bow="yes",
        notes=(f"peak force and stroke at 31 in; area to 32 in recomputed {e32:.2f} ft.lb against {se:.2f} printed; "
               "speed read back from KE and arrow mass"
               + ("; sheet: 'I am not sure if I came to full draw or how accurate I was with the reading on the chronograph'"
                  if hand else "")),
    )
F_RECURVE = sum(fills31) / len(fills31)   # measured recurve fill at the shot draw

# ---------------------------------------------------------------------------
# B. Prescott, "An analysis of crossbow data" (2003, rev. 2005), appendix data
# from S. S. Faust's test of 2003-04-12. Peak draw weight measured with a bow
# scale; in-lb = power stroke (in) x draw weight (lb); speeds chronographed,
# average of 12 shots per bolt type (appendix averages, all shots). Bolt masses
# "about" 2.75 oz (77.96 g, egg Baldar) and 962.7 gr (62.38 g, UHMW).
# Prod material, style, length and brace height from the appendix (p. 24-25).
PRESCOTT = [
    # id, lb, in-lb, v Baldar fps, v UHMW fps, prod material, style, brace in, Table 1 M (g)
    ("A", 76, 717.25, 79.92, 86.08, "steel", "recurved", 2 + 3 / 16, 35),
    ("B", 73, 597.6875, 80.25, 86.67, "steel (Gladius)", "reflex", 3.25, 31),
    ("C", 92, 586.5, 84.75, 94.00, "fibreglass (Hou-Shigh)", "recurved", 3 + 9 / 16, 4),
    ("D", 43, 346.6875, 59.67, 64.50, "fibreglass", "straight", 3 + 11 / 16, 30),
    ("E", 65, 524.0625, 79.42, 87.50, "fibreglass (Power-Tuff)", "straight", 2 + 15 / 16, 10),
    ("F", 64, 560.0, 76.17, 84.25, "fibreglass (sheet)", "straight", 3.0, 3),
    ("G", 48, 396.0, 62.42, 67.42, "fibreglass", "straight", 3 + 5 / 8, 31),
    ("H", 46, 635.375, 87.58, 94.67, "fibreglass (dual electric fence posts)", "straight", 4.0, 30),
    ("J", 76, 584.25, 83.17, 92.25, "steel (Gladius)", "reflex", 3 + 9 / 16, 5),
    ("K", 71, 656.75, 91.83, 100.58, "aluminium", "reflex", 3.125, 15),
    ("L", 64, 572.0, 81.92, 90.08, "aluminium", "recurved", 3.125, 12),
]
M_BALDAR, M_UHMW = 77.96, 62.38


def two_bolt_M(vb, vu):
    """Klopsteg / Prescott two-bolt effective mass, his equation (3), g."""
    return (M_UHMW * vu ** 2 - M_BALDAR * vb ** 2) / (vb ** 2 - vu ** 2)


# Prescott excluded two velocities as outliers (P < 0.001) before his Table 1
# without naming them. From the appendix shot list: F UHMW has one shot at 78
# fps among 84-86 (all 12: 84.25 avg; without it 933/11 = 84.82), and C egg
# Baldar one at 87 among 84-85 (all 12: 84.75; without it 930/11 = 84.55).
PRESCOTT_EXCL = {"F": (76.17, 933 / 11), "C": (930 / 11, 94.00)}

for xb, lb, inlb, vb, vu, mat, style, brace, m_t1 in PRESCOTT:
    F = lb * LBF
    L = inlb / lb * INCH
    vb_m, vu_m = vb * FPS, vu * FPS
    M = two_bolt_M(vb_m, vu_m)
    note_M = f"M {M:.1f} g from the appendix averages; Prescott Table 1 gives {m_t1} g"
    if xb in PRESCOTT_EXCL:
        vb2, vu2 = PRESCOTT_EXCL[xb]
        note_M += (f" (excluding the outlier shot: {two_bolt_M(vb2 * FPS, vu2 * FPS):.1f} g, "
                   "which reproduces it)")
    for bolt, m, v in (("egg Baldar", M_BALDAR, vb_m), ("UHMW", M_UHMW, vu_m)):
        K = ke(m, v)
        E_lin = F_LINEAR * F * L / 1000.0
        E_rec = F_RECURVE * F * L / 1000.0
        note = (f"stored energy from peak force x stroke with a stated linear curve (f 0.50); "
                f"eta_alt with the measured recurve fill; {note_M}")
        if xb == "C":
            note += "; source corrected C's poundage from 92 to 102 lb but the table still prints 92 (102 lb would lower eta by 10 %)"
        g_lbf = m / GR / lb
        add(
            id=f"PRES-{xb}-{'BAL' if bolt == 'egg Baldar' else 'UHMW'}",
            group="B crossbow, measured peak force, stroke and speed",
            bolt_class=bolt_class(g_lbf),
            name=f"SCA combat crossbow {xb}, {bolt} bolt (Prescott / Faust test)",
            bow_type=f"crossbow, {style} {mat} prod, brace {brace:.2f} in",
            sources="S6",
            source_kind="test report (the source's measurement); curve shape assumed by BAL",
            peak_force_N=r(F, 1), stroke_mm=r(L, 1), fill_factor=F_LINEAR,
            stored_J=r(E_lin, 2), stored_how="computed, f 0.50 x F x L",
            bolt_g=m, speed_mps=r(v, 2), bolt_KE_J=r(K, 2),
            eta=r(K / E_lin, 3), eta_alt=r(K / E_rec, 3),
            eta_alt_how=f"f {F_RECURVE:.3f} (Adam recurve fill at the shot draw)",
            bolt_g_per_J_stored=r(m / E_lin, 3), bolt_gr_per_lbf=r(g_lbf, 1),
            effective_mass_g=r(M, 1), usable="yes (curve shape assumed)",
            distinct_bow="yes" if bolt == "egg Baldar" else f"no: same bow as PRES-{xb}-BAL",
            notes=note,
        )


# ---------------------------------------------------------------------------
# C. Pistol crossbows, advertised figures.
def pistol(id_, name, typ, src, lb, stroke_in, fps, gr, usable, distinct, notes, ke_ftlb=None):
    F = lb * LBF
    L = stroke_in * INCH
    v = fps * FPS
    m = gr * GR if gr else ""
    K = ke(m, v) if gr else (ke_ftlb * FTLB if ke_ftlb else "")
    FL = F * L / 1000.0
    if gr:
        g_lbf = gr / lb
    elif ke_ftlb:  # implied bolt mass from printed KE and speed
        m_imp = 2 * K / v ** 2 * 1000.0
        g_lbf = m_imp / GR / lb
        m = m_imp
    else:
        g_lbf = None
    common = dict(id=id_, group="C pistol crossbow, advertised", name=name, bow_type=typ,
                  bolt_class=bolt_class(g_lbf) if g_lbf else "unknown",
                  sources=src, source_kind="advertised (manufacturer or retailer)",
                  peak_force_N=r(F, 1), stroke_mm=r(L, 1),
                  bolt_g=r(m, 2) if m != "" else "", speed_mps=r(v, 2),
                  bolt_KE_J=r(K, 2) if K != "" else "",
                  bolt_gr_per_lbf=r(g_lbf, 2) if g_lbf else "",
                  usable=usable, distinct_bow=distinct, notes=notes)
    if typ.startswith("recurve"):
        E = F_LINEAR * FL
        add(fill_factor=F_LINEAR, stored_J=r(E, 2),
            stored_how="computed, f 0.50 x F x L (linear curve from brace, stated)",
            eta=r(K / E, 3) if K != "" else "",
            eta_alt=r(K / (F_RECURVE * FL), 3) if K != "" else "",
            eta_alt_how=f"f {F_RECURVE:.3f} (Adam recurve fill at the shot draw)",
            bolt_g_per_J_stored=r(m / E, 3) if m != "" else "", **common)
    else:
        prod = K / FL if K != "" else ""
        add(fill_factor="", stored_J="", stored_how="not established: cam curve not published",
            eta="", eta_alt=r(prod, 3) if prod != "" else "",
            eta_alt_how="f x eta = KE / (F x L), not an efficiency", **common)


pistol("EK-R9-MFR", "Ek Archery Cobra System R9, 90 lb", "recurve pistol crossbow", "S1",
       90, 7.5, 220, 165, "yes (curve shape assumed)", "yes",
       "manufacturer: 220 fps with 165 gr, 24.05 J printed; bow 2.0 kg (4.4 lb)")
pistol("EK-R9-NS", "Ek Archery Cobra R9 as in NORTH_STAR s.3 (240 fps, 155 gr)", "recurve pistol crossbow", "S2",
       90, 7.5, 240, 155, "yes, flagged (retailer figure contradicting the manufacturer)",
       "no: same bow as EK-R9-MFR",
       "NORTH_STAR's source tenringarchery.com returns 404 (2026-12-01); retailers also give 8 in stroke (S3) "
       "and 50 or 130 gr bolts; shown beside the manufacturer row, not counted as a second bow")
pistol("EK-RX-MFR", "Ek Archery Cobra System RX, 130 lb", "recurve pistol crossbow", "S1",
       130, 7.5, 230, 260, "yes (curve shape assumed)", "yes",
       "manufacturer: 230 fps with 260 gr, 41.42 J printed; same frame as R9")
pistol("FF78000", "Firefield Stinger FF78000, 80 lb (NORTH_STAR s.3 'classic 80 lb pistol')",
       "recurve pistol crossbow (fibreglass composite limbs, nylon composite stock)", "S7",
       80, 6.0, 175, 110, "yes (curve shape assumed; bolt mass a range)", "yes",
       "spec sheet: 80 lbs, power stroke 6 in, 175 fps, recommended arrow 100-120 grain, 6.5 in; "
       "the sheet does not say which bolt gave 175 fps; row at 110 gr: 100 gr gives eta 0.340, 120 gr 0.408 (f 0.50)")
pistol("MK-80A4", "Man Kung MK-80A4 80 lb", "recurve pistol crossbow", "S8",
       80, 6.8, 160, None, "no: bolt mass not published", "yes",
       "stroke from one retailer only; speed 160 fps; 6.5 in aluminium bolts, mass not given")
pistol("BAT", "Ballista BAT, 130 lb", "compound pistol crossbow", "S9",
       130, 6.75, 330, None, "no: stored energy not established (cam curve unpublished)", "yes",
       "Pyramyd: 330 fps and 36 ft.lb printed -> implied bolt 149 gr; bow 1.12 kg", ke_ftlb=36)
pistol("BAT-REV", "Ballista BAT Reverse, 150 lb", "compound pistol crossbow, reverse draw", "S10",
       150, 8.25, 420, None, "no: stored energy not established (cam curve unpublished)", "yes",
       "Pyramyd: 420 fps and 55 ft.lb printed -> implied bolt 140 gr; bow 1.36 kg", ke_ftlb=55)

# ---------------------------------------------------------------------------
# D. PX2 reference row (not evidence; for the ratio columns).
m_px = PX2_BOLT_GR * GR
add(id="PX2", group="Z PX2 reference (not evidence)", bolt_class="pistol-class (< 3 gr/lbf)",
    name="PX2 target build, 154 gr bolt",
    bow_type="reverse-draw compound pistol crossbow, no let-off", sources="S11",
    source_kind="simulated (STR-01, draw_force) and assumed masses",
    peak_force_N=PX2_F, stroke_mm=PX2_L, fill_factor=r(PX2_E / (PX2_F * PX2_L / 1000.0), 3),
    stored_J=PX2_E, stored_how="simulated (draw_force, STR-01)",
    bolt_g=r(m_px, 3), speed_mps=r(math.sqrt(2 * 0.65 * PX2_E / (m_px / 1000.0)), 2),
    bolt_KE_J=r(0.65 * PX2_E, 2), eta=0.65, eta_alt="", eta_alt_how="",
    bolt_g_per_J_stored=r(m_px / PX2_E, 3), bolt_gr_per_lbf=r(PX2_BOLT_GR / (PX2_F / LBF), 2),
    effective_mass_g="160.57 referred at full draw (BAL-01, audited, merged on main)",
    usable="reference", distinct_bow="", provenance="assumed (eta) / simulated (stored)",
    notes="speed and KE are the NORTH_STAR 65 % assumption, not a result")


# ---------------------------------------------------------------------------
def pct(xs, p):
    """Percentile with linear interpolation between order statistics (numpy default)."""
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    lo = math.floor(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def summary(label, sel, col="eta"):
    xs = [float(x[col]) for x in sel]
    if not xs:
        return
    print(f"  {label:<52} n {len(xs):>2}  {min(xs):.3f}-{max(xs):.3f}  median {statistics.median(xs):.3f}"
          f"  p10 {pct(xs, 0.1):.3f}  p90 {pct(xs, 0.9):.3f}  below 0.65: {sum(x < 0.65 for x in xs)}")


# Kooi 1983, Table 3.10 (eta against m_a, inextensible string, no tip mass) and Table 3.11
# (eta against tip mass m_t at m_a = 0.0769). Masses scaled by one limb's mass; m_a is half the arrow.
KOOI_T310 = [(0.0192, 0.48), (0.0384, 0.69), (0.0769, 0.89), (0.1538, 0.98), (0.3077, 0.98)]
KOOI_T311 = [(0.0, 0.89), (0.077, 0.87), (0.154, 0.84), (0.231, 0.82)]
KOOI_T311_MA = 0.0769
KOOI_ELASTIC = 0.836 - 0.807          # Table 4.2: inextensible -> elastic string, with string mass
# PX2 per side, BAL-01 docs/ballistics/masses.md on main (`simulated` on `assumed` CAD-01 masses)
PX2_LIMB_G = (132.3 + 36.4) / 2       # limb per side
PX2_TIP_G = (87.8 + 38.3) / 2         # tip assembly, cam and pulley per side


def interp(x, table):
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(f"{x} outside the table")


def kooi_placement(bolt_gr):
    """PX2 on Kooi Tables 3.10/3.11. Returns (distributed, tip linear-in-eta, tip virtual-mass),
    each with the elastic-string correction applied. Rough, `assumed`: extrapolated beyond Table 3.11."""
    m = bolt_gr * GR
    ma_dist = (m / 2) / (PX2_LIMB_G + PX2_TIP_G)
    dist = interp(ma_dist, KOOI_T310) - KOOI_ELASTIC
    ma = (m / 2) / PX2_LIMB_G
    mt = PX2_TIP_G / PX2_LIMB_G
    e0 = interp(ma, KOOI_T310)
    (t0, e_t0), (t1, e_t1) = KOOI_T311[0], KOOI_T311[-1]
    lin = e0 + (e_t1 - e_t0) / (t1 - t0) * mt - KOOI_ELASTIC
    k = lambda e: KOOI_T311_MA * (1 - e) / e      # Kooi's virtual mass, eq. 3.90
    dk = (k(e_t1) - k(e_t0)) / (t1 - t0)
    kv = ma * (1 - e0) / e0 + dk * mt
    vm = ma / (ma + kv) - KOOI_ELASTIC
    return ma_dist, dist, ma, mt, lin, vm


def hysteresis_share(f_hz):
    """Jamaludin 1992 eq. 5 loss factor, and the loss of a 0 -> max -> 0 cycle as a fraction of the
    energy at max: (pi/2)*eta_l (quadratic damping, amplitude max/2)."""
    el = 4.86e-3 + 4.92e-5 * f_hz
    return el, math.pi / 2 * el


def main():
    cols = list(rows[0].keys())
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("Adam sheets: area to 32 in recomputed vs printed, and area to the 31 in shot draw (ft.lb)")
    for riser, rating, e32, se, e31 in adam_check:
        print(f"  {riser} in {rating} lb: {e32:6.2f} vs {se:6.2f} ({100 * (e32 / se - 1):+.2f} %), to 31 in {e31:6.2f}")
    print(f"Adam recurve fill at 31 in: mean {F_RECURVE:.3f}, min {min(fills31):.3f}, max {max(fills31):.3f}")
    for row in rows:
        print(f"{row['id']:<14} F {row['peak_force_N']!s:>7} L {row['stroke_mm']!s:>6} E {row['stored_J']!s:>7} "
              f"m {row['bolt_g']!s:>6} v {row['speed_mps']!s:>6} K {row['bolt_KE_J']!s:>6} "
              f"eta {row['eta']!s:>6} alt {row['eta_alt']!s:>6} gr/lbf {row['bolt_gr_per_lbf']!s:>5} "
              f"M {row['effective_mass_g']!s:>6} usable {row['usable']}")
    use = [x for x in rows if str(x["usable"]).startswith("yes") and x["eta"] != ""]
    single = [x for x in use if x["distinct_bow"] == "yes"]
    print("Statistics on eta (f 0.50 where the curve is not published):")
    summary("all usable rows", use)
    summary("all usable rows, one row per bow", single)
    summary("heavy (> 5 gr/lbf)", [x for x in use if x["bolt_class"].startswith("heavy")])
    summary("pistol-class (< 3 gr/lbf), one row per bow", [x for x in single if x["bolt_class"].startswith("pistol")])
    summary("pistol-class, one row per bow, eta_alt (f recurve)",
            [x for x in single if x["bolt_class"].startswith("pistol")], col="eta_alt")
    summary("Adam unflagged (31 in)", [x for x in use if x["group"].startswith("A") and x["usable"] == "yes"])
    summary("Adam flagged (31 in)", [x for x in use if x["group"].startswith("A") and x["usable"] != "yes"])
    for style in ("recurved", "straight", "reflex"):
        sel = [x for x in use if x["group"].startswith("B") and f", {style} " in x["bow_type"]]
        summary(f"SCA {style} prods", sel)
        summary(f"SCA {style} prods, eta_alt", sel, col="eta_alt")
    print(f"PX2: {PX2_BOLT_GR / (PX2_F / LBF):.2f} gr/lbf, {m_px / PX2_E:.3f} g/J, "
          f"fill {PX2_E / (PX2_F * PX2_L / 1000.0):.3f}")
    print("Kooi placement of PX2 (elastic string applied): distributed | limb + tip, linear in eta / virtual mass")
    for gr in (154, 232, 260):
        ma_d, d, ma, mt, lin, vm = kooi_placement(gr)
        print(f"  {gr} gr: m_a {ma_d:.4f} -> {d:.3f} | m_a {ma:.4f}, m_t {mt:.3f} -> {lin:.3f} / {vm:.3f}")
    print("Hysteresis, Jamaludin eq. 5, loss of a 0 -> max -> 0 cycle = (pi/2) eta_l:")
    for f in (0, 50, 70, 100, 320):
        el, share = hysteresis_share(f)
        print(f"  {f:>3} Hz: eta_l {el:.5f}, loss {100 * share:.2f} % of stored")
    print(f"PX2 floor 11 J needs eta {11.0 / PX2_E:.3f}; bounds 154 gr 0.35/0.54/0.86 -> "
          f"{0.35 * PX2_E:.1f}/{0.54 * PX2_E:.1f}/{0.86 * PX2_E:.1f} J; 230-260 gr 0.55/0.70/0.86 -> "
          f"{0.55 * PX2_E:.1f}/{0.70 * PX2_E:.1f}/{0.86 * PX2_E:.1f} J")
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
