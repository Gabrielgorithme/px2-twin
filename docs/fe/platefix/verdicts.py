"""PLATE-FIX: every plate verdict that was judged at 6061-T6, re-judged at 7075-T6 (DESIGN_LOCK, Gabriel 12-14).

No re-solve: the stresses are the audited ones (linear elastic, so the material change moves only the allowable; the
E 68.9 -> 71.7 GPa stiffness change moves a statically determinate plate's stress by 0 %, and a plate sharing load in
parallel with another plate by at most +4 %, FE-RISER-MAT's bound, stated per row where it applies).
Allowables (assumed, SolidWorks library / the project's 7075 model):
  - 6061-T6 Sy 276 MPa (the old verdicts), 6061 shear yield 160 MPa (SAFE-SOURCE)
  - 7075-T6 Sy 460 MPa (static, one-off loads: rear stop over-travel bound, 600 N latch limit, yank abuse)
  - 7075-T6 fatigue, 25 000 cycles (5 000 shots x 5, DESIGN_LOCK 12-14), R = 0, machined: sigma_max 338 MPa
    (px2_twin/core/allowables.py, ALLOWABLE-7075 12-21; was 358.9)
  - 7075-T6 shear yield 0.577 x 460 = 265 MPa (von Mises), bearing 250 MPa (the project's 7075 bearing allowable, TRIG-FIX)
Design case E37 (Gabriel 12-14): rows solved at E40 are scaled by 37/40 (every carriage, lever and latch force is linear
in the limb modulus, FE-MOVE3 session 13); E40 is kept as the conservative row where the source gives it.

    python docs/fe/platefix/verdicts.py   -> docs/fe/platefix/verdicts.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA, SHEAR_7075_MPA, SY_7075_MPA  # noqa: E402

SY61, SY75, FAT75, TAU61, TAU75 = 276.0, SY_7075_MPA, FATIGUE_7075_25K_MPA, 160.0, SHEAR_7075_MPA
E37 = 37.0 / 40.0

# part, spot, load case, stress MPa, kind ("cyclic": every shot or cocking stroke -> 7075 fatigue governs;
# "static": one-off -> 7075 Sy), old allowable, source
ROWS = [
    ("SliderBody_OutPlateV2 (+ mirror)", "front slot round rear end", "cycle peak, sample 94 latch/close, E37, bound share 0.5",
     278.0, "cyclic", SY61, "FE-MOVE3 move3.json cycle_E37; CalculiX c2f3396323157938 x 37/35, converged +2.0 %"),
    ("SliderBody_OutPlateV2 (+ mirror)", "front slot round rear end", "same, derived stiffness share 0.567 of the side",
     157.5, "cyclic", SY61, "FE-MOVE3 move3.json cycle_E37 peak_E37_derived_share"),
    ("SliderBody_OutPlateV2 (+ mirror)", "front slot round rear end", "cycle peak, E40 (old design case)",
     300.6, "cyclic", SY61, "FE-MOVE3 move3.json cycle_E40"),
    ("SliderBody_OutPlateV2 (+ mirror)", "rear slot flank", "rear stop E40 (E37: x 37/40)",
     137.9, "cyclic", SY61, "FE-COCK 33468b247a7614d1, converged +0.1 %"),
    ("SliderBody_OutPlateV2 (+ mirror)", "lever pivot bore", "rear stop E40, pin holes also held",
     121.0, "cyclic", SY61, "FE-COCK 0ca7486e43f399f7, converged +1.1 %"),
    ("PlateArm", "arm by the crank boss", "hand peak while cocking E40 (stowed pose)",
     123.4, "cyclic", SY61, "FE-COCK cdf17f8e71e36ed7, converged +2.0 %"),
    ("PlateArm_ M", "arm by the crank boss", "hand peak while cocking E40",
     125.2, "cyclic", SY61, "FE-COCK b5d27170fc9dd727, converged +3.6 %"),
    ("PlateArm", "inboard arm", "rear stop E40",
     84.1, "cyclic", SY61, "FE-COCK f23f79a14a8851f9, converged +0.3 %"),
    ("SliderBody_MidPlate2 (x2)", "nut-pin bore", "latched 517 N (nominal), mu 0.30, bound share 0.5",
     130.9, "cyclic", SY61, "FE-HANDLE 73f635ec9622edba (STEP 9103446f747316f5), converged -0.2 %"),
    ("SliderBody_MidPlate2 (x2)", "nut-pin bore", "latched at the 600 N hard limit (x 600/517)",
     130.9 * 600.0 / 517.0, "static", SY61, "FE-HANDLE, linear scale"),
    ("PlateArm (hand row)", "lever_arm_bending", "hand peak E40 (twin effort row)",
     91.8, "cyclic", SY61, "TWIN-12 / px2_twin/effort/rows_hand.json"),
    ("SliderBody_OutPlateV2 (hand row)", "body_plate_pivot_bore_bearing", "rear stop E40 (twin effort row)",
     66.7, "cyclic", SY61, "TWIN-12 / px2_twin/effort/rows_hand.json"),
]
SHEAR_ROWS = [
    ("SliderBody_MidPlateV2 (+ mirror; 7075 since CAD-STOW 12-06, judged at 6061)", "Safe-bolt hole shear-out",
     "150 N yank in Safe (abuse, one-off; 110 with no -y prop, the worse)", 110.0, TAU61, TAU75, "SAFE-SOURCE (assumed hand model)"),
]


def row(part, spot, case, s, kind, old, src):
    e40 = "E40" in case and "E37" not in case.split("(")[0]
    new = FAT75 if kind == "cyclic" else SY75
    r = dict(part=part, spot=spot, case=case, stress_MPa=round(s, 1), kind=kind,
             old_allowable=f"6061-T6 Sy {old:g}", old_margin=round(old / s, 2), old_verdict="pass" if s < old else "FAIL",
             new_allowable=("7075-T6 fatigue 25 000 cycles %.1f" % FAT75) if kind == "cyclic" else "7075-T6 Sy %g" % SY75,
             new_margin=round(new / s, 2), new_margin_static_Sy=round(SY75 / s, 2),
             new_verdict="pass" if s < new else "FAIL", source=src, label="simulated stress; allowables assumed")
    if e40:
        r["stress_E37_MPa"] = round(s * E37, 1)
        r["new_margin_E37"] = round(new / (s * E37), 2)
    return r


def main() -> dict:
    rows = [row(*x) for x in ROWS]
    for part, spot, case, s, old, new, src in SHEAR_ROWS:
        rows.append(dict(part=part, spot=spot, case=case, stress_MPa=s, kind="static (shear)",
                         old_allowable=f"6061-T6 shear yield {old:g}", old_margin=round(old / s, 2), old_verdict="pass",
                         new_allowable=f"7075-T6 shear yield {new:g} (0.577 Sy)", new_margin=round(new / s, 2),
                         new_verdict="pass", source=src, label="assumed (hand model); allowables assumed"))
    out = dict(task="PLATE-FIX", allowables=dict(sy_6061=SY61, sy_7075=SY75, fatigue_7075_25k_R0_goodman=FAT75,
                                                   shear_6061=TAU61, shear_7075=TAU75), rows=rows,
               min_new_margin=min(r["new_margin"] for r in rows))
    (HERE / "verdicts.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for r in rows:
        print(f"{r['part'][:34]:34s} {r['spot'][:28]:28s} {r['stress_MPa']:7.1f} old {r['old_margin']:5.2f} "
              f"{r['old_verdict']:4s} new {r['new_margin']:5.2f} {r['new_verdict']}")
    return out


if __name__ == "__main__":
    main()
