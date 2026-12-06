"""MID-BR: the comparison table (options a-d) from the FE results, static and fatigue, with the stated load magnitudes.

    python docs/carriage/MID-BR/mid_br_compare.py      # -> mid_br_compare.json

Inputs (all in this folder): bridge_study_metrics.json (2D coupled stack, L1 over the stroke, shares),
bridge_stow_cases_metrics.json (2D per N: L3 handling, L4 hand stowing), bridge_fe3d_metrics_groove.json (3D TET10
submodel, two densities, groove 66.1; as drawn: coarse level only, scratch log, quoted).

Targets (as for the other plates: STR-16, CAR-W): static SF >= 1.5 on yield at E 40 for cocking and >= 1.0 at the
bounds (600 N overload x 600/517, handling at 2 g, hand-stowing abuse); fatigue SF >= 1.0 at 1e5 shots, R = 0,
machined surface (SWT and Goodman).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from px2_twin.sims.carriage_statics.plate_notch_fe import YIELD, fatigue_7075  # noqa: E402

OUT = HERE / "mid_br_compare.json"
OVERLOAD = 600.0 / 517.0          # peak string force at the nut over nominal (DESIGN_LOCK 2), applied to E 40 loads
MASS_KG = 2.6                     # assumed: CAD volumes x density, every body part as aluminium (upper bound)
G_HANDLING = 2.0                  # assumed: bow carried or rested by the front of the stack, 2 g
STOW_NORMAL_N = 20.0              # assumed: hand force on the carriage while stowing, total (both sides)
STOW_ABUSE_N = 100.0              # assumed: a hard thumb push, total
SHARE_LEVER_STOW = (11.5 - 9.05) / (11.5 - 6.85)   # pin across MidPlateV2's 1.3 web (|y| 6.85) and OutPlateV2 (11.5)
CYCLES = 1e5
# The 3D peak sits on the groove's floor-to-wall edge where it meets the slot flank: a sharp re-entrant edge in the
# model (elements removed by centroid, flat end-mill floor), so it grows with refinement (+19 % from h 0.40 to 0.30,
# close to the 90-degree re-entrant singularity rate (0.40/0.30)^0.456 = 1.14). Design value: the fine-mesh peak x 1.3
# (one more refinement step at the observed rate, +10 %): assumed notch allowance.
NOTCH = 1.3


def fatigue_6061(p1):
    """1e5 cycles, R = 0, machined. Basquin through 0.9 Su at 1e3 cycles and 96.5 MPa at 5e8 (MatWeb 6061-T6,
    completely reversed): both points assumed (Shigley's estimate method). Marin ka capped at 1.0."""
    su = YIELD["6061-T6"]["Su"]
    b = math.log10(96.5 / (0.9 * su)) / math.log10(5e8 / 1e3)
    sar = 0.9 * su * (CYCLES / 1e3) ** b
    ka = min(1.0, 4.51 * su ** -0.265)
    s = sar * ka
    swt = math.sqrt(2.0) * s
    good = 2.0 / (1.0 / s + 1.0 / su)
    return dict(b=round(b, 4), sigma_ar_MPa=round(sar, 1), ka=round(ka, 3), smax_allow_SWT_MPa=round(swt, 1),
                smax_allow_Goodman_MPa=round(good, 1), SF_SWT=round(swt / p1, 3), SF_Goodman=round(good / p1, 3))


def main():
    st = json.loads((HERE / "bridge_study_metrics.json").read_text(encoding="utf-8"))
    sc = json.loads((HERE / "bridge_stow_cases_metrics.json").read_text(encoding="utf-8"))
    f3 = json.loads((HERE / "bridge_fe3d_metrics_groove.json").read_text(encoding="utf-8"))["cases"]["groove 66.1"]
    coup = "Mid + OutPlateV2 tied at the front screws"
    L = st["levels"]["0.2"]
    l1 = {g: L[f"{g} | {coup}"]["L1 cocking"]["by_share"] for g in ("as drawn", "groove 66.1")}
    share_rows = {g: {k: v["worst"]["bridge_vm"] for k, v in l1[g].items()} for g in l1}
    fine = f3["levels"]["fine (h 0.30, 4 layers)"]
    k_vm = f3["factor_3D_over_2D_vm"]
    k_p1 = f3["factor_3D_over_2D_p1"]
    # governing cocking point, groove, 3D fine (the submodel is driven by the share-1 field; share moves it < 1.3 %)
    s1_vm, s1_p1 = fine["vm_peak_MPa"] * NOTCH, fine["p1_peak_MPa"] * NOTCH
    as_drawn_3d = dict(vm=37.8, p1=38.9, level="coarse (h 0.40) only, scratch/MID-BR/fe3d.log",
                       note="2D coupled at the same point 39.5 MPa")
    per = sc["levels"]["0.2"]["groove 66.1"]
    per_ad = sc["levels"]["0.2"]["as drawn"]
    l3_N = MASS_KG * 9.81 * G_HANDLING / 2.0            # per side (Mid + Out half-stack)
    l4 = max((v["vm"], k) for k, v in per.items() if k.startswith("L4"))
    l4_p1 = max(v["p1"] for k, v in per.items() if k.startswith("L4"))
    cases = {
        "L1 cocking, E 40 (3D fine x notch 1.3)": dict(vm=s1_vm, p1=s1_p1),
        "L1 cocking, 600 N overload (x 600/517)": dict(vm=s1_vm * OVERLOAD, p1=s1_p1 * OVERLOAD),
        "L3 handling 2 g on the stack front (2D h0.2 x 3D factor, same peak point as L1)": dict(
            vm=per["L3 stack front 1 N down, per N"]["vm"] * l3_N * k_vm * NOTCH,
            p1=per["L3 stack front 1 N down, per N"]["p1"] * l3_N * k_p1 * NOTCH, per_side_N=round(l3_N, 1)),
        "L4 hand stowing, normal 20 N total, lever share (2D h0.2 x 3D factor x notch)": dict(
            vm=l4[0] * STOW_NORMAL_N / 2 * SHARE_LEVER_STOW * k_vm * NOTCH,
            p1=l4_p1 * STOW_NORMAL_N / 2 * SHARE_LEVER_STOW * k_p1 * NOTCH),
        "L4 hand stowing, abuse 100 N total, lever share (2D h0.2 x 3D factor x notch)": dict(
            vm=l4[0] * STOW_ABUSE_N / 2 * SHARE_LEVER_STOW * k_vm * NOTCH,
            p1=l4_p1 * STOW_ABUSE_N / 2 * SHARE_LEVER_STOW * k_p1 * NOTCH),
        "L4 hand stowing, abuse 100 N total, all on MidPlateV2 (bound, x 3D factor x notch)": dict(
            vm=l4[0] * STOW_ABUSE_N / 2 * k_vm * NOTCH, p1=l4_p1 * STOW_ABUSE_N / 2 * k_p1 * NOTCH),
    }
    mats = {"6061-T6": YIELD["6061-T6"]["Sy"], "7075-T6 (B209 plate min 455)": YIELD["7075-T6"]["Sy_B209_plate_min"]}
    table = {}
    for cname, c in cases.items():
        table[cname] = {k: round(v, 1) if isinstance(v, float) else v for k, v in c.items()}
        table[cname]["SF static"] = {m: round(sy / c["vm"], 2) for m, sy in mats.items()}
    fat = {"6061-T6": fatigue_6061(s1_p1), "7075-T6": fatigue_7075(s1_p1)["machined_ka"],
           "design p1 (fine x notch) MPa": round(s1_p1, 1)}
    # sharp-edge view without the allowance, for the record
    fat["without notch allowance"] = {"6061-T6 SF_Goodman": fatigue_6061(fine["p1_peak_MPa"])["SF_Goodman"],
                                      "7075-T6 SF_SWT": fatigue_7075(fine["p1_peak_MPa"])["machined_ka"]["SF_SWT"]}
    out = {
        "task": "MID-BR", "doc": __doc__.split("\n\n")[2],
        "assumed_inputs": dict(notch_allowance=NOTCH, overload=round(OVERLOAD, 3), mass_kg=MASS_KG, g_handling=G_HANDLING,
                               stow_normal_total_N=STOW_NORMAL_N, stow_abuse_total_N=STOW_ABUSE_N,
                               share_lever_stow=round(SHARE_LEVER_STOW, 3)),
        "L1_bridge_vm_2D_by_share_MPa": share_rows,
        "3D": dict(groove_fine=fine, groove_coarse=f3["levels"]["coarse (h 0.40, 4 layers)"],
                   mesh_change_pct=f3["mesh_change_pct"], factor_3D_over_2D_vm=k_vm, factor_3D_over_2D_p1=k_p1,
                   as_drawn=as_drawn_3d, load_point=f3["load_point"]),
        "per_N_2D_h0.2": {"groove 66.1": per, "as drawn": per_ad},
        "cases_groove_MPa": table,
        "fatigue_L1_1e5_R0_machined": fat,
        "labels": {"stresses": "simulated", "loads": "simulated (stroke) / assumed (handling, stowing, overload)",
                   "allowables": "assumed (handbook)"},
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
