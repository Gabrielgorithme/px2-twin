"""HSS-FATIGUE: a sourced fatigue allowable for the bought hardened HSS backer flat (BackerFlatHSS2x4, 2.0 x 4.0 x 14.8),
derived the way the borrowed 743 MPa dowel line was (Goodman on Se / Rm to sigma_max at R 0; TRIG-STOPS, hss_fe.py),
at the lock's design life of 25 000 cycles (run2/lock/2_build.md: 5 000 shots x scatter factor 5), replacing only the
material data.

Grade: the listing (Amazon.fr B0H2GGGVBK, HW-LIST6 P42) states no grade; lathe-tool HSS blanks are commonly M2
(1.3343, JIS SKH51), the lowest-alloy HSS grade sold as blanks; M35 / M42 are stronger. Taken as M2 (assumption, said so).

Sources (full citations in docs/handoffs/HSS-FATIGUE.md):
  [K] Kashi, Horikawa, Miyajima, Ueno, Sakaida, Kawano, Yamamoto, "Fatigue Strength of High-Speed Tool Steel, JIS SKH51,
      with TiAlN/DLC Nano-Multilayered Hard Coating Film", J. Japan Society for Design Engineering 53(1), 2018,
      pp. 43-56, doi:10.14953/jjsde.2017.2745. Uncoated SKH51 (= M2), 789 HV (~63 HRC), Table 1; 4-point bending,
      10 Hz, R 0.1, load control, p. 46; tension face polished #2000/#3000; Table 2 static 4-point bend strength
      3505 MPa average; Fig. 5 S-N (sigma_max): high-cycle line ~1300 MPa at 5e4 cycles to ~1150 MPa at 1e7 (runouts),
      low-cycle point ~1310 MPa at 2.5e4 (read from the figure).
  [S] Budynas & Nisbett, Shigley's Mechanical Engineering Design, 10th ed., McGraw-Hill 2015, section 6-9: Table 6-2
      surface factor ka = a Sut^b, ground a 1.58 b -0.085 (MPa); eq. 6-20 / 6-24 size factor kb = 1 for an equivalent
      diameter de = 0.808 sqrt(h b) <= 2.79 mm in bending; load factor kc = 1 (bending); Table 6-5 reliability
      (0.897 at 90 %, 0.814 at 99 %).
  [D] Dowling, "Mean stress effects in stress-life fatigue and the Walker equation", Fatigue Fract. Eng. Mater. Struct.
      32 (2009) 163-179: Goodman with the ultimate strength is inaccurate for many steels, SWT
      (sigma_ar = sqrt(sigma_max sigma_a)) is a good general choice. Used as the brittle cross-check: the lower wins.

    python docs/hss_fatigue/allowable.py  -> docs/hss_fatigue/allowable.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "allowable.json"

R_TEST = 0.1
S_TEST = {"5e4_high_cycle_line_start": 1300.0, "2.5e4_point": 1310.0, "1e7_runout": 1150.0}   # [K] Fig. 5, sigma_max
RM_BEND = 3505.0            # [K] Table 2, static 4-point bend strength (used as Rm in Goodman: see note)
SUT_FOR_KA = RM_BEND
KA = 1.58 * SUT_FOR_KA ** -0.085      # [S] Table 6-2, ground (the test face was mirror-polished)
DE = 0.808 * math.sqrt(2.0 * 4.0)     # [S] eq. 6-24, rectangle h x b in bending
KB = 1.0                               # [S] eq. 6-20: de <= 2.79 mm
KC = 1.0                               # bending, as the test
KE = {"lock_life_scatter_5": 1.0, "90pct": 0.897, "99pct": 0.814}     # [S] Table 6-5; the lock's scatter 5 on life
KF = 1.0                               # the FE peak is the bar's own resolved geometry (unnotched strip edge at mid-span)
F_408_BAR = 702.3                      # SEAR-BACKER secant200_408, key 29c80034f662362b, simulated
F_600_BAR = 923.6                      # SEAR-BACKER secant200_600, key 82eac70acb655e4d, simulated, converged
U_TARGET = 0.85


def to_R0(smax_R, R, Rm):
    """sigma_max at R -> sigma_max at R 0, by Goodman (equivalent fully reversed amplitude, Rm) and by SWT; both."""
    sa, sm = smax_R * (1 - R) / 2, smax_R * (1 + R) / 2
    sar = sa / (1 - sm / Rm)                                  # Goodman
    good = 2 * sar / (1 + sar / Rm)                           # R 0: sa = sm = S/2, S/2 / (1 - S/(2 Rm)) = sar
    swt = math.sqrt(smax_R * sa)                              # SWT: sar = sqrt(smax sa); R 0: sqrt(S * S/2) = sar
    return good, swt * math.sqrt(2.0), sar


def main() -> dict:
    out = {"grade": "M2 / 1.3343 / SKH51 (assumed: listing states no grade; the common blank grade)",
           "hardness": "listing states none; source specimen 789 HV ~63 HRC; strips sold at HRC 60-69",
           "factors": dict(ka_ground=round(KA, 4), de_mm=round(DE, 3), kb=KB, kc=KC, ke=KE, kf=KF),
           "cases": {}}
    for life, S in S_TEST.items():
        for rel, ke in KE.items():
            s = S * KA * KB * KC * ke / KF
            g, w, sar = to_R0(s, R_TEST, RM_BEND)
            allow = min(g, w)
            out["cases"][f"{life}|{rel}"] = dict(sigma_max_test_R01=S, knocked_down_R01=round(s, 1),
                                                 sar_goodman=round(sar, 1), R0_goodman=round(g, 1), R0_swt=round(w, 1),
                                                 allowable_R0=round(allow, 1), u_408=round(F_408_BAR / allow, 3))
    main_key = "5e4_high_cycle_line_start|lock_life_scatter_5"
    a = out["cases"][main_key]["allowable_R0"]
    out["allowable_R0_MPa"] = a
    out["allowable_basis"] = ("[K] Fig. 5 high-cycle line start 1300 MPa sigma_max at R 0.1 (5e4 cycles, below the 2.5e4 "
                              "design-life point), x ka ground x kb x kc x ke (the lock's life scatter 5), to R 0 by the "
                              "lower of Goodman (Rm = bend strength 3505) and SWT")
    out["u_408"] = round(F_408_BAR / a, 3)
    out["clears_0p85"] = a >= 825.0 and F_408_BAR / a <= U_TARGET
    out["static"] = dict(bend_strength_MPa=RM_BEND, u_600_vs_bend=round(F_600_BAR / RM_BEND, 3),
                         u_600_vs_project_1300=round(F_600_BAR / 1300.0, 3))
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
