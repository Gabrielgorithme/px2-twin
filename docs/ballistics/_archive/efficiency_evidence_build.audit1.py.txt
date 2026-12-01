"""Build docs/ballistics/efficiency_evidence.csv (task BAL-06).

Every input below is transcribed from a named source (see SOURCES and the
markdown document). Nothing here is measured by PX2; every row is `assumed`
(advertised or literature figures). Rows that come from a test report carry
the source's own measurement, labelled as such in `source_kind`.

Run from the repository root:
    python -m docs.ballistics.efficiency_evidence_build      (or)
    python docs/ballistics/efficiency_evidence_build.py
It rewrites the CSV and prints a summary. Units: N, mm, g, m/s, J.
"""
from __future__ import annotations

import csv
import math
import os

LBF = 4.4482216152605      # N per lbf
INCH = 25.4                # mm per in
FTLB = 1.3558179483314     # J per ft.lbf
GR = 0.06479891            # g per grain
FPS = 0.3048               # m/s per ft/s
INLB = LBF * INCH / 1000.0 # J per in.lbf

# Fill factor f = stored energy / (peak force x power stroke).
F_LINEAR = 0.50            # linear curve from zero at brace (stated shape)
F_RECURVE_MEASURED = 0.53  # Adam Archery measured recurve curves, computed below

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "efficiency_evidence.csv")


def ke(m_g: float, v_mps: float) -> float:
    return 0.5 * m_g / 1000.0 * v_mps ** 2


rows: list[dict] = []


def add(**kw):
    base = dict(
        id="", group="", name="", bow_type="", sources="", source_kind="",
        peak_force_N="", stroke_mm="", fill_factor="", stored_J="", stored_how="",
        bolt_g="", speed_mps="", bolt_KE_J="", eta="", eta_alt="", eta_alt_how="",
        bolt_g_per_J_stored="", bolt_gr_per_lbf="", effective_mass_g="",
        usable="", provenance="assumed", notes="",
    )
    base.update(kw)
    rows.append(base)


def r(x, n=3):
    return "" if x == "" or x is None else round(x, n)


# ---------------------------------------------------------------------------
# A. Adam Archery force-draw sheets (3Rivers Archery PDFs). Recurve, ILF.
# Read: peak force (lb), stored energy (ft.lb), arrow KE (ft.lb), efficiency (%),
# arrow mass (gr). Brace 8.00 in, curve tabulated 13..32 in. The sheet's note:
# speeds were shot by hand through a chronograph and the author is "not sure if
# I came to full draw" for the 55..65 lb limbs.
ADAM = [
    # riser, limb rating lb, peak lb, stored ft.lb, KE ft.lb, eff %, arrow gr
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
ADAM_STROKE_IN = 32.0 - 8.0  # brace 8 in to the last tabulated point 32 in
fills = []
for riser, rating, pk, se, k, eff, gr in ADAM:
    F = pk * LBF
    L = ADAM_STROKE_IN * INCH
    E = se * FTLB
    K = k * FTLB
    m = gr * GR
    v = math.sqrt(2 * K / (m / 1000.0))
    f = E / (F * L / 1000.0)
    fills.append(f)
    hand = rating >= 55
    add(
        id=f"ADAM-{riser}-{rating}", group="A recurve bow, measured curve",
        name=f"ILF {riser} in riser, 3k carbon limbs {rating} lb (Adam Archery sheet)",
        bow_type="recurve hand bow", sources="S4" if riser == "17" else "S5",
        source_kind="vendor test sheet (the source's measurement)",
        peak_force_N=r(F, 1), stroke_mm=r(L, 1), fill_factor=r(f, 3),
        stored_J=r(E, 2), stored_how="read (area under the sheet's measured curve)",
        bolt_g=r(m, 2), speed_mps=r(v, 2), bolt_KE_J=r(K, 2),
        eta=r(K / E, 3), eta_alt="", eta_alt_how="",
        bolt_g_per_J_stored=r(m / E, 3), bolt_gr_per_lbf=r(gr / pk, 2),
        usable="yes" if not hand else "yes, flagged",
        notes=("speed read back from KE and arrow mass; stroke taken 8->32 in"
               + ("; sheet says full draw and chronograph reading uncertain (hand shot)" if hand else "")),
    )
f_adam_mean = sum(fills) / len(fills)

# ---------------------------------------------------------------------------
# B. Prescott, "An analysis of crossbow data" (2003-2005), appendix data from
# Siegfried Sebastian Faust's test of 2003-04-12. Peak draw weight measured
# with a bow scale; in-lb = power stroke (in) x draw weight (lb), measured;
# speeds chronographed, averages of 12 shots per bolt type. Bolt masses "about"
# 2.75 oz (77.96 g, egg Baldar) and 962.7 gr (62.38 g, UHMW).
PRESCOTT = [
    ("A", 76, 717.25, 79.92, 86.08),
    ("B", 73, 597.6875, 80.25, 86.67),
    ("C", 92, 586.5, 84.75, 94.00),
    ("D", 43, 346.6875, 59.67, 64.50),
    ("E", 65, 524.0625, 79.42, 87.50),
    ("F", 64, 560.0, 76.17, 84.25),
    ("G", 48, 396.0, 62.42, 67.42),
    ("H", 46, 635.375, 87.58, 94.67),
    ("J", 76, 584.25, 83.17, 92.25),
    ("K", 71, 656.75, 91.83, 100.58),
    ("L", 64, 572.0, 81.92, 90.08),
]
M_BALDAR, M_UHMW = 77.96, 62.38
for xb, lb, inlb, vb, vu in PRESCOTT:
    F = lb * LBF
    L = inlb / lb * INCH
    vb_m, vu_m = vb * FPS, vu * FPS
    # Klopsteg/Prescott two-bolt effective mass, his equation (3).
    M = (M_UHMW * vu_m ** 2 - M_BALDAR * vb_m ** 2) / (vb_m ** 2 - vu_m ** 2)
    for bolt, m, v in (("egg Baldar", M_BALDAR, vb_m), ("UHMW", M_UHMW, vu_m)):
        K = ke(m, v)
        E_lin = F_LINEAR * F * L / 1000.0
        E_rec = f_adam_mean * F * L / 1000.0
        note = "stored energy from peak force x stroke with a stated linear curve (f 0.50); eta_alt uses the Adam recurve fill"
        if xb == "C":
            note += "; source corrected C's poundage from 92 to 102 lb but the table still prints 92 (102 lb would lower eta by 10 %)"
        add(
            id=f"PRES-{xb}-{'BAL' if bolt == 'egg Baldar' else 'UHMW'}",
            group="B crossbow, measured peak force, stroke and speed",
            name=f"SCA combat crossbow {xb}, {bolt} bolt (Prescott / Faust test)",
            bow_type="crossbow, prod type not stated", sources="S6",
            source_kind="test report (the source's measurement); curve shape assumed by BAL",
            peak_force_N=r(F, 1), stroke_mm=r(L, 1), fill_factor=F_LINEAR,
            stored_J=r(E_lin, 2), stored_how="computed, f 0.50 x F x L",
            bolt_g=m, speed_mps=r(v, 2), bolt_KE_J=r(K, 2),
            eta=r(K / E_lin, 3), eta_alt=r(K / E_rec, 3),
            eta_alt_how=f"f {f_adam_mean:.3f} (Adam recurve mean)",
            bolt_g_per_J_stored=r(m / E_lin, 3), bolt_gr_per_lbf=r(m / GR / lb, 1),
            effective_mass_g=r(M, 1), usable="yes (curve shape assumed)", notes=note,
        )

# ---------------------------------------------------------------------------
# C. Pistol crossbows, advertised figures.
def pistol(id_, name, typ, src, lb, stroke_in, fps, gr, usable, notes, ke_ftlb=None):
    F = lb * LBF
    L = stroke_in * INCH
    v = fps * FPS
    m = gr * GR if gr else ""
    K = ke(m, v) if gr else (ke_ftlb * FTLB if ke_ftlb else "")
    FL = F * L / 1000.0
    if typ.startswith("recurve"):
        E = F_LINEAR * FL
        add(id=id_, group="C pistol crossbow, advertised", name=name, bow_type=typ,
            sources=src, source_kind="advertised (manufacturer or retailer)",
            peak_force_N=r(F, 1), stroke_mm=r(L, 1), fill_factor=F_LINEAR,
            stored_J=r(E, 2), stored_how="computed, f 0.50 x F x L (linear recurve curve stated)",
            bolt_g=r(m, 2) if m != "" else "", speed_mps=r(v, 2), bolt_KE_J=r(K, 2) if K != "" else "",
            eta=r(K / E, 3) if K != "" else "", eta_alt=r(K / (f_adam_mean * FL), 3) if K != "" else "",
            eta_alt_how=f"f {f_adam_mean:.3f} (Adam recurve mean)",
            bolt_g_per_J_stored=r(m / E, 3) if m != "" else "",
            bolt_gr_per_lbf=r(gr / lb, 2) if gr else "", usable=usable, notes=notes)
    else:
        # compound: curve shape not published -> stored energy not established.
        prod = K / FL if K != "" else ""
        add(id=id_, group="C pistol crossbow, advertised", name=name, bow_type=typ,
            sources=src, source_kind="advertised (manufacturer or retailer)",
            peak_force_N=r(F, 1), stroke_mm=r(L, 1), fill_factor="", stored_J="",
            stored_how="not established: cam curve not published",
            bolt_g=r(m, 2) if m != "" else "", speed_mps=r(v, 2), bolt_KE_J=r(K, 2) if K != "" else "",
            eta="", eta_alt=r(prod, 3) if prod != "" else "", eta_alt_how="f x eta = KE / (F x L), not an efficiency",
            bolt_g_per_J_stored="", bolt_gr_per_lbf=r(gr / lb, 2) if gr else "",
            usable=usable, notes=notes)


pistol("EK-R9-MFR", "Ek Archery Cobra System R9, 90 lb", "recurve pistol crossbow", "S1",
       90, 7.5, 220, 165, "yes (curve shape assumed)",
       "manufacturer: 220 fps with 165 gr, 24.05 J printed; bow 2.0 kg (4.4 lb)")
pistol("EK-R9-NS", "Ek Archery Cobra R9 as in NORTH_STAR s.3 (240 fps, 155 gr)", "recurve pistol crossbow", "S2",
       90, 7.5, 240, 155, "no: source not re-found, contradicts S1",
       "tenringarchery.com page returns 404 (2026-12-01); retailers also give 8 in stroke (S3) and 50 or 130 gr bolts; kept for traceability only")
pistol("EK-RX-MFR", "Ek Archery Cobra System RX, 130 lb", "recurve pistol crossbow", "S1",
       130, 7.5, 230, 260, "yes (curve shape assumed)",
       "manufacturer: 230 fps with 260 gr, 41.42 J printed; same frame as R9")
pistol("CLASSIC-80", "Classic 80 lb pistol (NORTH_STAR s.3: 175 fps, 100-120 gr, 6 in)", "recurve pistol crossbow", "S7",
       80, 6.0, 175, 110, "no: FF78000 sheet not re-found; bolt mass a range",
       "100 gr gives eta 0.340, 120 gr gives 0.408 (f 0.50); row uses 110 gr mid; Man Kung MK-80A4 retail: 80 lb, 6.8 in, 160 fps, bolt mass unpublished (S8)")
pistol("MK-80A4", "Man Kung MK-80A4 80 lb", "recurve pistol crossbow", "S8",
       80, 6.8, 160, None, "no: bolt mass not published",
       "stroke from one retailer only; speed 160 fps; 6.5 in aluminium bolts, mass not given")
pistol("BAT", "Ballista BAT, 130 lb", "compound pistol crossbow", "S9",
       130, 6.75, 330, None, "no: stored energy not established (cam curve unpublished)",
       "Pyramyd: 330 fps and 36 ft.lb printed -> implied bolt 149 gr; bow 1.12 kg", ke_ftlb=36)
pistol("BAT-REV", "Ballista BAT Reverse, 150 lb", "compound pistol crossbow, reverse draw", "S10",
       150, 8.25, 420, None, "no: stored energy not established (cam curve unpublished)",
       "Pyramyd: 420 fps and 55 ft.lb printed -> implied bolt 140 gr; bow 1.36 kg", ke_ftlb=55)

# Implied bolt masses for the BAT rows (KE and speed both printed).
for row in rows:
    if row["id"] in ("BAT", "BAT-REV"):
        m = 2 * row["bolt_KE_J"] / row["speed_mps"] ** 2 * 1000.0
        row["bolt_g"] = r(m, 2)
        lb = 130 if row["id"] == "BAT" else 150
        row["bolt_gr_per_lbf"] = r(m / GR / lb, 2)

# ---------------------------------------------------------------------------
# D. PX2 reference row (not evidence; for the ratio columns).
F_px, L_px, E_px, m_px = 517.0, 145.6, 19.8, 9.979
add(id="PX2", group="Z PX2 reference (not evidence)", name="PX2 target build, 154 gr bolt",
    bow_type="reverse-draw compound pistol crossbow, no let-off", sources="S11",
    source_kind="simulated (STR-01, draw_force) and assumed masses",
    peak_force_N=F_px, stroke_mm=L_px, fill_factor=r(E_px / (F_px * L_px / 1000.0), 3),
    stored_J=E_px, stored_how="simulated (draw_force, STR-01)",
    bolt_g=m_px, speed_mps=r(math.sqrt(2 * 0.65 * E_px / (m_px / 1000.0)), 2),
    bolt_KE_J=r(0.65 * E_px, 2), eta=0.65, eta_alt="", eta_alt_how="",
    bolt_g_per_J_stored=r(m_px / E_px, 3), bolt_gr_per_lbf=r(154 / (F_px / LBF), 2),
    effective_mass_g="160.57 referred at full draw (BAL-01, not audited)",
    usable="reference", provenance="assumed (eta) / simulated (stored)",
    notes="speed and KE are the NORTH_STAR 65 % assumption, not a result")


def main():
    cols = list(rows[0].keys())
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"Adam recurve fill factor: mean {f_adam_mean:.3f}, min {min(fills):.3f}, max {max(fills):.3f}")
    for row in rows:
        print(f"{row['id']:<14} F {row['peak_force_N']!s:>7} L {row['stroke_mm']!s:>6} E {row['stored_J']!s:>7} "
              f"m {row['bolt_g']!s:>6} v {row['speed_mps']!s:>6} K {row['bolt_KE_J']!s:>6} "
              f"eta {row['eta']!s:>6} alt {row['eta_alt']!s:>6} g/J {row['bolt_g_per_J_stored']!s:>6} "
              f"gr/lbf {row['bolt_gr_per_lbf']!s:>5} M {row['effective_mass_g']!s:>6}")
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
