"""HANDLES (Gabriel 12-13): what each handle carries, wood or not, and the Tensioner mounts. Hand calculations.

Frame B, mm, N, MPa. Every input carries its label and source; every output is a hand calculation on them.
Geometry read from the CAD export pack data/cad_exports/2026-12-07_p2 (meshes + Load transforms, sections taken in
scratch, numbers copied here with the place they were measured).

    python docs/handles/handles_calc.py   -> docs/handles/handles_calc.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "handles_calc.json"

# ---------------------------------------------------------------- loads (simulated unless stated)
TS = {  # cable tension on the Tensioner, per side, N
    "latched E35 (BAL-04 full draw, p2 pick)": 501.5,
    "latched E40 (x40/35, assumed linear in E)": 501.5 * 40 / 35,
    "shot 154 gr b E35 EA 222.5 (DRY-LOADS A.3)": 1404.0,
    "shot 154 gr C E40 EA 222.5 (DRY-LOADS A.3)": 1659.0,
    "dry fire b E35 EA 222.5 (DRY-LOADS A.2)": 2749.0,
    "dry fire C E40 EA 270.2 (DRY-LOADS A.2, worst corner)": 3343.0,
}
DX = {"C brace": 0.7703, "b brace": 0.7533, "C rear stop": 0.9334}  # in-plane cable direction, x part (root2.py)
F_NUT = {"nominal E35": 517.0, "limit E40": 600.0}  # string force held by the nut (DESIGN_LOCK)
LEVER_PIVOT_E40 = 627.8  # cocking lever pivot reaction at the E40 rear stop, into the plate stack (FE-COCK / FE-HANDLE)
HAND_CAP = 120.0  # DESIGN_LOCK hand force cap at the ArmSpacer (the holding hand reacts it at the grip)
BOW_MASS_KG = 1.9886  # CAD-Z mass_properties_load __assembly__ (assumed densities), CoM x -228.1
G = 9.81

# ---------------------------------------------------------------- geometry (CAD, measured on the export meshes)
GEO = {
    "cross bolt M4x30-7": "x -226.39 z 17.67, through HandleLeft tip | Tensioner rear block | HandleRight tip, nut y -14",
    "cheek tip at the cross bolt": "y 10.5..12.5 (2.0 mm, counterbored for head/nut), hole edge x -224.35, tip x -220.9",
    "riser screws into Tensioner": "2x M4x12 countersunk (A. Riser-1/M4x12 Countersunk-1/-2) at x -241.6, y +-5.2, "
                                   "z 26.9 -> 14.9: through the riser lip (z 23..27, 4 mm, countersunk 2.5) into the "
                                   "Tensioner rear block (z 13.5..23); hole edge to riser front x -235.6: 4.0 mm",
    "riser to handle stack": "8x M4x18 vertical (A. Riser-1/M4x18-1..8) x -292.4/-284.4/-269.4/-262.4; inner four "
                             "(y +-4.45) into HandleMiddle, outer four (y +-13.5) into HandleLeft/Right (Gabriel "
                             "leaves the outer four out on his prototype)",
    "plate stack": "HandleLeft | SliderBody_MidPlate2 (3 mm) | HandleMiddle (y +-7.45) | MidPlate2 | HandleRight, four "
                   "M4x30 cross bolts x -272.6/-279.3/-290.3/-305.0; HandleMiddle's width sets the rear spacing of "
                   "the trigger plate pair (MidPlateV2 inner faces y +-3.5, nut 6.625 wide: 0.19 mm a side)",
    "grip": "HandleLeft/Right lower cheeks 8.3 mm thick (y 15.2..23.5) either side of HandleSwivel (30 mm, y +-15), "
            "grip 36-40 mm fore-aft at z -80, 47 mm wide overall, z -30 .. -126; swivel pivot M4x30-6 at x -304.7 z -36.9",
    "cheek neck": "HandleLeft at z -35: x -310.1..-261.1 (49 mm) x 13 mm",
}
CHEEK_TIP = dict(t=2.0, d=4.0, lig=3.4)
LIP = dict(t=4.0, d=4.0, lig=4.0)

# ---------------------------------------------------------------- materials
AL6061 = dict(Sy=276.0, tau_y=0.577 * 276.0, Fbry=1.5 * 276.0)  # Fbry = 1.5 Sy assumed (e/D 1.5-2 bearing yield)
AL7075 = dict(Sy=503.0, tau_y=0.577 * 503.0, Fbry=1.5 * 503.0)
M4_AS = 8.78  # mm2 tensile stress area
SCREW = {"8.8": dict(Rp=640.0), "12.9": dict(Rp=1100.0)}
# Wood Handbook FPL-GTR-190 (2010), Table 5-3a (metric), 12 % MC rows, mean clear-wood values; Table 5-6 CoV;
# Table 5-7 tension parallel (sugar maple only). Read from the reproduction in CED course S04-019 (cedengineering.com).
WOOD = {
    "hard maple (sugar maple)": dict(SG=0.63, MOR=109.0, E=12600.0, c_par=54.0, c_perp=10.1, shear=16.1, t_perp=None,
                                     hard_N=6400, t_par=108.2),
    "black walnut": dict(SG=0.55, MOR=101.0, E=11600.0, c_par=52.3, c_perp=7.0, shear=9.4, t_perp=4.8, hard_N=4500,
                         t_par=None),
    "yellow birch": dict(SG=0.62, MOR=114.0, E=13900.0, c_par=56.3, c_perp=6.7, shear=13.0, t_perp=6.3, hard_N=5600,
                         t_par=None),
}
WOOD_COV = dict(MOR=0.16, c_par=0.18, c_perp=0.28, shear=0.14, t_par=0.25)  # Table 5-6
for w in WOOD.values():
    w["rho_kg_m3"] = round(w["SG"] * 1.12 * 1000)  # SG on oven-dry mass and 12 % volume -> density at 12 % MC
# seasonal movement: dimensional change coefficient across the grain, per % MC (assumed typical hardwood,
# tangential; radial about half). Not read from a table this session.
C_T = 0.0035
DMC = 6.0  # % MC swing indoor-dry to humid outdoor (assumed)

MASS_6061 = {"HandleLeft": 169.53, "HandleRight": 164.08, "HandleMiddle": 94.23, "HandleSwivel": 95.67,
             "TopHandle": 81.68}  # CAD-Z bom.csv (6061, 2.70)


def m(x):
    return round(x, 2)


def loads_table():
    """Force each handle carries, per case, today's design (CAD load path)."""
    ts_lat = TS["latched E40 (x40/35, assumed linear in E)"]
    rows = []
    cases = [
        ("holding (bow weight)", 0.0, None),
        ("latched, E40 limit (600 N at the nut)", ts_lat, "C rear stop"),
        ("cocking, E40 rear stop", ts_lat, "C rear stop"),
        ("shot 154 gr, C E40", TS["shot 154 gr C E40 EA 222.5 (DRY-LOADS A.3)"], "C brace"),
        ("unstopped dry fire, C E40 EA 270.2", TS["dry fire C E40 EA 270.2 (DRY-LOADS A.2, worst corner)"], "C brace"),
    ]
    for name, ts, d in cases:
        FT = 2 * DX[d] * ts if d else 0.0  # forward pull of both cables on the Tensioner (y parts cancel)
        plate = F_NUT["limit E40"] if name.startswith("latched") else (LEVER_PIVOT_E40 if name.startswith("cocking") else 0.0)
        hand = HAND_CAP if name.startswith("cocking") else BOW_MASS_KG * G
        rows.append(dict(
            case=name,
            tensioner_forward_N=m(FT),
            tensioner_via_cheeks_bound_per_cheek_N=m(FT / 2),
            plate_stack_N=m(plate),
            plate_share_per_cheek_bound_N=m(plate / 2),
            grip_hand_N=m(hand),
            riser_joint_today_bound_N=m(FT + plate),
            riser_joint_if_tensioner_on_riser_N=m(plate),
        ))
    return rows


def tensioner_paths():
    out = {}
    for case, key, d in [("shot C E40", "shot 154 gr C E40 EA 222.5 (DRY-LOADS A.3)", "C brace"),
                         ("dry C E40 EA270", "dry fire C E40 EA 270.2 (DRY-LOADS A.2, worst corner)", "C brace"),
                         ("shot b E35", "shot 154 gr b E35 EA 222.5 (DRY-LOADS A.3)", "b brace"),
                         ("dry b E35 EA222.5", "dry fire b E35 EA 222.5 (DRY-LOADS A.2)", "b brace")]:
        P = DX[d] * TS[key]  # per side: per cheek (cross-bolt path) or per riser screw (riser path)
        ct, lp = CHEEK_TIP, LIP
        r = dict(P_per_side_N=m(P))
        # today's cross-bolt path, if it took everything: 6061 cheek tip, 2.0 thick, 3.4 ligament
        r["cheek_tip_bearing_MPa"] = m(P / (ct["d"] * ct["t"]))
        r["cheek_tip_bearing_margin_6061"] = m(AL6061["Fbry"] / (P / (ct["d"] * ct["t"])))
        r["cheek_tip_tearout_MPa"] = m(P / (2 * ct["lig"] * ct["t"]))
        r["cheek_tip_tearout_margin_6061"] = m(AL6061["tau_y"] / (P / (2 * ct["lig"] * ct["t"])))
        for wn, w in WOOD.items():
            r[f"cheek_tip_tearout_margin_{wn}"] = m(w["shear"] / (P / (2 * ct["lig"] * ct["t"])))
        # riser path alone (option B): 7075 lip 4 mm, 4.0 ligament to the riser front; M4 screw in shear
        r["lip_bearing_MPa"] = m(P / (lp["d"] * lp["t"]))
        r["lip_bearing_margin_7075"] = m(AL7075["Fbry"] / (P / (lp["d"] * lp["t"])))
        r["lip_tearout_margin_7075"] = m(AL7075["tau_y"] / (P / (2 * lp["lig"] * lp["t"])))
        for g, s in SCREW.items():
            r[f"M4_{g}_shear_margin_yield"] = m(0.577 * s["Rp"] * M4_AS / P)
        # fitted Ø4 hardened dowel (ISO 8734 min double shear about 22.5 kN, assumed from memory of the table -> 11.3 single)
        r["dowel4_single_shear_margin_ult"] = m(11300.0 / P)
        out[case] = r
    return out


def option_a():
    """Gabriel's idea: a 3 mm tongue from the Tensioner block back over HandleMiddle to x -292, clamped up against
    the riser by the inner four M4x18 (they pass through it), full width y +-10.5 (narrower leaves 0.7 mm beside
    the screw holes at y +-4.45), so HandleMiddle's top and both MidPlate2 tops are cut 3 mm over x -292..-250.6."""
    t, w, L = 3.0, 21.0, 41.4
    net = (w - 2 * 4.5) * t
    preload = 0.7 * SCREW["8.8"]["Rp"] * M4_AS  # N per screw, 70 % proof-ish (assumed)
    mu = 0.2  # Al-Al dry (assumed)
    slip = 4 * preload * mu  # friction on the tongue's riser face only: the HandleMiddle face passes load to the handle
    r = dict(tongue_mm=[L, w, t], added_mass_g_7075=m(L * w * t * 2.81e-3 - 2 * 3.14159 * 2.25 ** 2 * t * 2.81e-3 * 2),
             net_section_mm2=net, M4_preload_N=m(preload), riser_face_slip_N=m(slip))
    for case, key in [("shot C E40", "shot 154 gr C E40 EA 222.5 (DRY-LOADS A.3)"),
                      ("dry C E40 EA270", "dry fire C E40 EA 270.2 (DRY-LOADS A.2, worst corner)")]:
        FT = 2 * DX["C brace"] * TS[key]
        r[case] = dict(FT_N=m(FT), tongue_net_MPa=m(FT / net), tongue_margin_7075=m(AL7075["Sy"] / (FT / net)),
                       friction_carries=bool(FT <= slip), slip_margin=m(slip / FT),
                       thread_engagement_left_mm=6.0)
    return r


def wood_checks():
    """Per wood, the checks that decide each handle once the Tensioner is on the riser (option B)."""
    out = {}
    # cheek neck: the holding hand reacts the 120 N cocking pull at the bottom of the grip (bound), two cheeks
    M = HAND_CAP * (126 - 35)  # N mm
    Zc = 13 * 49 ** 2 / 6
    s_neck = M / (2 * Zc)
    # plate-stack bolt bearing in a cheek: half the lever-pivot reaction on ONE bolt (bound) and shared by four
    P1 = LEVER_PIVOT_E40 / 2
    b1 = P1 / (4.0 * 13.0)
    b4 = b1 / 4
    # crushing under an M4 cross-bolt washer (Ø9 / Ø4.3) and a Ø16 washer
    A9 = 3.14159 / 4 * (9 ** 2 - 4.3 ** 2)
    A16 = 3.14159 / 4 * (16 ** 2 - 4.3 ** 2)
    # swivel pivot M4 in 30 mm of wood
    sw = HAND_CAP / (4.0 * 30.0)
    for wn, w in WOOD.items():
        tp = w["t_perp"]  # sugar maple has no tension-perpendicular value in Table 5-3a
        out[wn] = dict(
            density_kg_m3=w["rho_kg_m3"],
            neck_bending_MPa=m(s_neck), neck_margin_along_grain=m(w["MOR"] / s_neck),
            neck_margin_across_grain_t_perp=m(tp / s_neck) if tp else None,
            cheek_bolt_bearing_one_bolt_MPa=m(b1), cheek_bolt_bearing_margin_perp_one_bolt=m(w["c_perp"] / b1),
            cheek_bolt_bearing_margin_perp_four_bolts=m(w["c_perp"] / b4),
            max_preload_M4_washer9_N_at_half_c_perp=m(0.5 * w["c_perp"] * A9),
            max_preload_M4_washer16_N_at_half_c_perp=m(0.5 * w["c_perp"] * A16),
            swivel_pivot_bearing_MPa=m(sw), swivel_pivot_margin_perp=m(w["c_perp"] / sw),
            mass_cheeks_g=m((MASS_6061["HandleLeft"] + MASS_6061["HandleRight"]) * w["rho_kg_m3"] / 2700),
            mass_swivel_g=m(MASS_6061["HandleSwivel"] * w["rho_kg_m3"] / 2700),
            mass_tophandle_g=m(MASS_6061["TopHandle"] * w["rho_kg_m3"] / 2700),
            mass_middle_g=m(MASS_6061["HandleMiddle"] * w["rho_kg_m3"] / 2700),
        )
    move = dict(per_13mm_cheek_mm=m(13 * C_T * DMC), per_14_9mm_middle_mm=round(14.9 * C_T * DMC, 3),
                nut_side_clearance_mm=round((7.0 - 6.625) / 2, 3))
    return out, move


def main():
    wc, move = wood_checks()
    res = dict(
        note="hand calculations, HANDLES; loads simulated (sources in keys), wood means from Wood Handbook "
             "FPL-GTR-190 Table 5-3a / 5-6 / 5-7, metal allowables and screw/dowel strengths assumed",
        geometry=GEO, Ts_N=TS, cable_dx=DX, wood=WOOD, wood_cov=WOOD_COV,
        loads_by_case=loads_table(), tensioner_paths=tensioner_paths(), option_a=option_a(),
        wood_checks=wc, seasonal_movement=move, mass_6061_g=MASS_6061,
    )
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: res[k] for k in ("loads_by_case", "tensioner_paths", "option_a", "seasonal_movement")}, indent=1))
    print(json.dumps(wc, indent=1))


if __name__ == "__main__":
    main()
