"""SEAR-7075C: can the sear be all 7075-T6? Numbers check of four stop routes (Gemini Carbon's top 3 + Gabriel's thin
sleeve), each with a 7075-T6 sear (hardened stock pins, dowels, roller and needles kept where the design has them).

Inputs reused (not re-derived):
  - inertia parts: SEAR-CHK sear_chk.json "inertia" (CAD masses of the SEAR-BUSH sear + stock parts);
  - stop design energies: TRIG-STOPS2 (0.246 / 0.401 J at I 3.244e-7), scaled with SEAR-CHK's inertia ratio rule;
  - stop law on today's drawn tooth: SEAR-CHK stop_law_CAD (forces at the floor / stiff reel), tooth FE per newton:
    SEAR-CHK tooth_fe.json (as drawn, T1 full tooth, -y cheek tooth), reel sweep optionT2_reel_sweep;
  - latch-side and pin data: SEAR-BUSH hand_checks.json (axle, needles, cheek tails at N_st 427.7 N), SEAR-7075B
    allowables (7075-T6 25 000-cycle R 0 369.8 MPa; Rp0.2 min 460; Kt 3 and fretting 1.5 at pressed pins);
  - geometry: hw_geom (pivots, sear and trigger outlines), TRIG-STOPS environment (env_all), SEAR-BUSH axle position.
Routes:
  R1 inverted stop: TPU pad under a 7075 cradle cap in the sear's centre band, hitting a bare Ø3 dowel (Gemini #1);
  R2 refinement suite: TRIG-STOPS2 sleeve kept, full-buttress tooth (SEAR-CHK T1), reel cap (T2), lock pin moved
     (option A), in 7075 (Gemini #2);
  R3 trigger-pocket stop: the sear's DIN 179 bush (Ø7) caught by a TPU liner on an arc concentric with the trigger
     pivot, on a hook of the trigger halves; the upper stop sleeve is deleted (Gemini #3);
  R4 thin sleeve: 0.6 mm TPU skin on the stop dowel, the cushioning moved into TPU grommets in the frame plates
     (Gabriel's route, Gemini concept 3).
    python docs/sear_7075c/routes.py      -> docs/sear_7075c/routes.json
Labels: geometry simulated (2D, frame B, from the twin's outlines); energies simulated (TRIG-STOPS2 release model) with
an assumed inertia scaling; TPU law, its limits and every allowable assumed; forces from the laws are hand values on
simulated energies; FE values quoted from SEAR-CHK are simulated (linear, scaled by force).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

RHO_AL, RHO_ST = 2810.0, 7850.0
E_FLOOR, E_STIFF = 54.3, 143.5            # bench test 0b accepted window (TRIG-STOPS / TRIG-STOPS2)
EPS_408, EPS_600 = 0.40, 0.60
AL = {"Sy_min": 460.0, "Sy_typ": 503.0, "fat25k_R0": 369.8, "bearing": 250.0, "b_basquin": -0.143}
KT_PIN, FRET = 3.0, 1.5
DOWEL3 = {"static": 1300.0, "fat25k": 992.0}            # hardened ISO 8734 Ø3 (TRIG-STOPS2)
AXLE2 = {"static": 1200.0, "fat25k": 700.0}             # SEAR-BUSH hand_checks limits
PS = (-195.43266, 9.59015)
PT = (-215.89, 6.0)
AXLE = (-201.8449, 0.6459)
LOCK_TODAY, LOCK_A = (-199.47338, 11.06079), (-197.939, 6.613)
R_BUSH, W_BUSH = 3.5, 5.6               # DIN 179 bush OD 7, cut to 6.0; 0.2 chamfer each end not counted


def jl(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def inertia():
    S = jl("docs/sear_chk/sear_chk.json")["inertia"]
    pl = S["plates_kg_m2"]
    st = S["stock_kg_m2"]
    k = RHO_AL / RHO_ST
    I_pl_al = {n: v * k for n, v in pl.items()}
    I_st = sum(st.values())
    I_al = sum(I_pl_al.values()) + I_st
    I_steel = S["I_total"]
    roller_needles = st["roller DIN 179 4x7x6 (SEAR-BUSH)"] + st["needles 9 x 1x5.8"]
    roller_assy = roller_needles + st["axle 2x10.3"] + st["washers 2 x M2"]
    return {"I_7075_kg_m2": I_al, "I_4140_today_kg_m2": I_steel, "I_trig_stops2_kg_m2": S["I_trig_stops2_kg_m2"],
            "I_centre_7075": I_pl_al["centre"], "I_cheek_side_7075": I_al - I_pl_al["centre"],
            "share_centre_7075": I_pl_al["centre"] / I_al, "share_cheek_side_7075": 1 - I_pl_al["centre"] / I_al,
            "share_steel_parts_7075": I_st / I_al, "I_roller_needles": roller_needles, "I_roller_assy": roller_assy,
            "share_roller_needles": roller_needles / I_al, "share_roller_assy": roller_assy / I_al,
            "mass_plates_7075_g": round(sum(jl("docs/sear_chk/cad_profiles.json")["plates"][n]["mass_g_steel_7850"]
                                            for n in ("centre", "cheek_m", "cheek_p")) * k, 3)}


def energies(I):
    """TRIG-STOPS2 design energies at I 3.244e-7, scaled by SEAR-CHK's rule (+44 % inertia -> +11.2 % energy, linear)."""
    I0 = I["I_trig_stops2_kg_m2"]
    slope = 0.112 / (I["I_4140_today_kg_m2"] / I0 - 1.0)
    f = 1.0 + slope * (I["I_7075_kg_m2"] / I0 - 1.0)
    return {"408": 246.0 * f, "600": 401.0 * f, "factor_vs_trig_stops2": f, "slope_dE_per_dI": slope}


def linear_bound(U408, F_allow_408_stiff):
    """Any stop whose stiffness scales as E_c / t (pad, sleeve, grommet): F_stiff * eps_floor = 2 U sqrt(Es/Ef) / t.
    Returns the least TPU thickness for eps_floor <= 0.40 with F_stiff <= F_allow at 408 N."""
    return 2.0 * U408 * math.sqrt(E_STIFF / E_FLOOR) / (F_allow_408_stiff * EPS_408)


def al_fatigue(n):
    return AL["fat25k_R0"] * (n / 25000.0) ** AL["b_basquin"]


# ---------------------------------------------------------------------------------------------------------------- R2
def route2(I, U):
    C = jl("docs/sear_chk/sear_chk.json")
    T = jl("docs/sear_chk/tooth_fe.json")["runs"]
    O = jl("docs/sear_chk/options_scaling.json")
    law = C["stop_law_CAD"]
    # forces at TRIG-STOPS2 energies (CAD outline) -> 7075 energy factor (F ~ U^0.6 for this law, from the 1.112 rows)
    f_e = U["factor_vs_trig_stops2"]
    expo = math.log(law["600N_stiff_143.5"]["CAD_outline_x_energy_factor"]["F_N"] / law["600N_stiff_143.5"]["CAD_outline"]["F_N"]) / math.log(1.112)
    F = {k: law[k]["CAD_outline"]["F_N"] * f_e ** expo for k in law}
    F_ref = law["600N_stiff_143.5"]["CAD_outline_x_energy_factor"]["F_N"]       # force of the FE state (1488.3 N)
    per_N = {"as_drawn": T["searchk_centre_pstress"]["tooth_peak_vm_MPa"] / F_ref,
             "T1_full_tooth": T["searchk_centre_pstress_full_tooth"]["tooth_peak_vm_MPa"] / F_ref,
             "T1_hollow_tension": T["searchk_centre_pstress_full_tooth"]["tooth_max_tension_MPa"] / F_ref,
             "cheek_m_tooth": T["searchk_centre_pstress_cheek_m"]["tooth_peak_vm_MPa"] / F_ref}
    # reel sweep (as drawn, steel energies x1.112): peak -> force, at 600 N; 408 N forces from the floor/stiff ratio
    sweep = []
    # SEAR-CHK's reel sweep: forces on the drawn tooth with the steel sear's energy (x1.112); back to the 7075 energy
    for Ec_s, row in sorted(O["optionT2_reel_sweep"].items(), key=lambda kv: float(kv[0])):
        Ec = float(Ec_s)
        k7 = (f_e / 1.112) ** expo
        F600, F408 = row["F_600_N"] * k7, row["F_408_N"] * k7
        if True:
            sweep.append({"E_c": Ec, "F600_N": round(F600, 1), "F408_N": round(F408, 1),
                          "T1_600_MPa": round(per_N["T1_full_tooth"] * F600, 1),
                          "T1_408_MPa": round(per_N["T1_full_tooth"] * F408, 1),
                          "u_T1_600_vs_460": round(per_N["T1_full_tooth"] * F600 / AL["Sy_min"], 3),
                          "u_T1_408_vs_25k": round(per_N["T1_full_tooth"] * F408 / AL["fat25k_R0"], 3)})
    # lock-pin hand-over (option A), 7075 sear: the centre plate takes 78.7 % of the sleeve force; the cheek side's
    # inertia (90.6 % of I) needs its torque through the lock pin
    share_c = C["lock_pin_load"]["408N_stiff_143.5"]["share_centre"]
    arm = law["408N_stiff_143.5"]["CAD_outline"]["arm_mm"]
    R_A = math.hypot(LOCK_A[0] - PS[0], LOCK_A[1] - PS[1])
    k_pin = (share_c - I["share_centre_7075"]) * arm / R_A
    walls_A = 1.64
    net_cheek = 2 * walls_A * 1.75
    lock = {}
    for k in ("408N_floor_54.3", "408N_stiff_143.5", "600N_floor_54.3", "600N_stiff_143.5"):
        Fp = k_pin * F[k]
        lock[k] = {"F_stop_N": round(F[k], 1), "F_lock_pin_N": round(Fp, 1),
                   "bearing_cheek_MPa": round(Fp / 2 / (1.5 * 1.75), 1),
                   "hole_edge_net_x_Kt3_x_fret_MPa": round(Fp / 2 / net_cheek * KT_PIN * FRET, 1)}
    for k in lock:
        lim = AL["fat25k_R0"] if k.startswith("408") else AL["Sy_min"]
        v = lock[k]["hole_edge_net_x_Kt3_x_fret_MPa"] if k.startswith("408") else lock[k]["bearing_cheek_MPa"]
        lock[k]["u"] = round(v / (lim if k.startswith("408") else AL["bearing"]), 3)
    tooth = {}
    for k in F:
        lim = AL["fat25k_R0"] if k.startswith("408") else AL["Sy_min"]
        tooth[k] = {"F_N": round(F[k], 1), **{f"{n}_MPa": round(v * F[k], 1) for n, v in per_N.items()},
                    "u_T1": round(per_N["T1_full_tooth"] * F[k] / lim, 3), "u_as_drawn": round(per_N["as_drawn"] * F[k] / lim, 3)}
    # the largest reel cap at which T1 passes both rows (interpolated on the sweep)
    cap = None
    for a, b in zip(sweep, sweep[1:]):
        ua, ub = max(a["u_T1_600_vs_460"], a["u_T1_408_vs_25k"]), max(b["u_T1_600_vs_460"], b["u_T1_408_vs_25k"])
        if ua <= 1.0 < ub:
            cap = a["E_c"] + (b["E_c"] - a["E_c"]) * (1.0 - ua) / (ub - ua)
    return {"energy_exponent_F_vs_U": round(expo, 3), "stress_per_N_of_stop_force": {k: round(v, 4) for k, v in per_N.items()},
            "tooth_7075": tooth, "reel_sweep_T1_7075": sweep, "reel_cap_for_T1_MPa": round(cap, 1) if cap else None,
            "lock_pin_optionA_7075": lock, "lock_pin_force_per_N_stop": round(k_pin, 4),
            "notes": "R2 keeps TRIG-STOPS2's sleeve, dowel and lobe step; the step's lock-pin wall is fixed by option A only."}


# ---------------------------------------------------------------------------------------------------------------- R1
def route1(I, U, L_cap=5.0, w=7.0, R_cradle=1.6, arm=7.94):
    """Pad under a rigid cap: F = E A eps (uniform compression), U = 1/2 E A eps^2 t. Size t for eps 0.40 at 408 N on the
    floor reel, then the stiff-reel forces; cap = beam on the pad (M = F L / 8), dowel bending from SEAR-CHK's rate."""
    A = w * L_cap
    t = 2 * U["408"] / (E_FLOOR * A * EPS_408 ** 2)
    C = jl("docs/sear_chk/sear_chk.json")["stop_law_CAD"]["408N_stiff_143.5"]["CAD_outline"]
    dowel_rate = C["dowel_MPa"] / C["F_N"]
    rows = {}
    for load in ("408", "600"):
        for nm, Ec in (("floor", E_FLOOR), ("stiff", E_STIFF)):
            k = Ec * A / t
            d = math.sqrt(2 * U[load] / k)
            Fv = k * d
            M = Fv * L_cap / 8
            h_cap = math.sqrt(6 * M / (w * (AL["fat25k_R0"] if load == "408" else AL["Sy_min"])))
            T_stop = Fv * arm
            F_lock_A = T_stop * I["share_cheek_side_7075"] / math.hypot(LOCK_A[0] - PS[0], LOCK_A[1] - PS[1])
            rows[f"{load}_{nm}"] = {"strain": round(d / t, 3), "stroke_mm": round(d, 3), "F_N": round(Fv, 1),
                                    "dowel_MPa": round(dowel_rate * Fv, 1), "cap_h_needed_mm": round(h_cap, 2),
                                    "cradle_bearing_MPa": round(Fv / (w * 2 * R_cradle), 1),
                                    "F_lock_pin_optionA_N": round(F_lock_A, 1),
                                    "lock_hole_bearing_cheek_MPa": round(F_lock_A / 2 / (1.5 * 1.75), 1),
                                    "lock_hole_edge_fatigue_MPa": round(F_lock_A / 2 / (2 * 1.64 * 1.75) * KT_PIN * FRET, 1)}
    # what it would take to hand the cheek side's torque over at 408 N stiff in 7075 fatigue: net section per cheek
    F_l = rows["408_stiff"]["F_lock_pin_optionA_N"]
    net_need = F_l / 2 / (AL["fat25k_R0"] / (KT_PIN * FRET))
    return {"pad": {"A_mm2": A, "w_mm": w, "L_cap_mm": L_cap, "t_pad_mm": round(t, 3)}, "rows": rows,
            "radial_build_mm": round(t + max(rows["408_stiff"]["cap_h_needed_mm"], rows["600_stiff"]["cap_h_needed_mm"]) + 0.2, 2),
            "freed_radial_space_mm": 1.75 + 1.5,
            "lock_pin_net_section_needed_per_cheek_mm2": round(net_need, 2),
            "lock_pin_net_section_optionA_per_cheek_mm2": round(2 * 1.64 * 1.75, 2)}


# ---------------------------------------------------------------------------------------------------------------- R3
def route3(I, U, a_contact=-34.0, t_liner=3.2, h_hook=3.0):
    import hw_geom as H
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    from shapely import affinity
    import sear_lobe_scan as SL

    def roller_at(a):
        p = affinity.rotate(Point(AXLE), -a, origin=PS)
        return np.array([p.x, p.y])

    def dist_T(a):
        return float(np.hypot(*(roller_at(a) - PT)))

    R_s = dist_T(a_contact) + R_BUSH                     # liner surface radius about the trigger pivot
    R_eff = 1.0 / (1.0 / R_BUSH - 1.0 / R_s)
    d_eff = 2 * R_eff
    path = []
    for a in np.arange(3.5, -50.01, -0.5):
        path.append({"a_deg": round(float(a), 1), "r_roller_from_trigger_pivot_mm": round(dist_T(a), 3)})
    mono = all(path[i + 1]["r_roller_from_trigger_pivot_mm"] > path[i]["r_roller_from_trigger_pivot_mm"] for i in range(len(path) - 1)
               if path[i]["a_deg"] > -48.0)

    def arm(a):
        c = roller_at(a)
        u = (np.array(PT) - c) / np.hypot(*(np.array(PT) - c))
        r = c - np.array(PS)
        return float(-(r[0] * u[1] - r[1] * u[0]))      # closing arm (mm) of a force along u

    def law(delta, Ec):
        return 4.0 / 3.0 * Ec * W_BUSH * math.sqrt(d_eff) * max(delta, 0.0) ** 1.5 / t_liner

    rows = {}
    for load in ("408", "600"):
        for nm, Ec in (("floor", E_FLOOR), ("stiff", E_STIFF)):
            W = 0.0
            a = a_contact
            da = -0.01
            while W < U[load] and a > -60:
                d0 = dist_T(a) + R_BUSH - R_s
                d1 = dist_T(a + da) + R_BUSH - R_s
                Fm = 0.5 * (law(d0, Ec) + law(d1, Ec))
                W += Fm * arm(a + da / 2) * abs(math.radians(da))
                a += da
            d = dist_T(a) + R_BUSH - R_s
            Fv = law(d, Ec)
            rows[f"{load}_{nm}"] = {"deepest_deg": round(a, 2), "penetration_mm": round(d, 3), "strain": round(d / t_liner, 3),
                                    "F_N": round(Fv, 1), "arm_mm": round(arm(a), 3), "T_stop_Nmm": round(Fv * arm(a), 1),
                                    "margin_to_leg_reach_deg": round(a - (-48.5), 2)}
    HC = jl("docs/sear_bush/hand_checks.json")
    L2 = HC["layouts"]["L2"]
    N_st600 = HC["N_st_N"]["600"]
    loads = {}
    for k, r in rows.items():
        F = r["F_N"]
        F_needles = F * (1 - I["I_roller_needles"] / I["I_7075_kg_m2"]) if False else F * (1 - jl("docs/sear_chk/sear_chk.json")["inertia"]["stock_kg_m2"]["roller DIN 179 4x7x6 (SEAR-BUSH)"] / I["I_7075_kg_m2"])
        F_axle = F * (1 - I["I_roller_needles"] / I["I_7075_kg_m2"])
        F_lugs = F * (1 - I["I_roller_assy"] / I["I_7075_kg_m2"])
        T = r["T_stop_Nmm"]
        R_lock = math.hypot(LOCK_TODAY[0] - PS[0], LOCK_TODAY[1] - PS[1])
        F_lock = T * I["share_centre_7075"] / R_lock
        axle_sig = L2["axle"]["by_case"]["600"]["sigma_MPa"] * F_axle / N_st600
        lug_per_cheek = F_lugs / 2
        lug_sig = 183.3 * lug_per_cheek / (N_st600 / 2)             # SEAR-CHK lug ring 1.0 hand: 183.3 at N_st/2 (600)
        loads[k] = {"needles_N": round(F_needles, 1), "needle_s0": round(L2["needles"]["s0_600"] * N_st600 / F_needles, 2),
                    "axle_N": round(F_axle, 1), "axle_MPa": round(axle_sig, 1),
                    "cheek_lug_N_each": round(lug_per_cheek, 1), "cheek_lug_net_x_Kt3_MPa": round(lug_sig, 1),
                    "cheek_lug_with_fretting_MPa": round(lug_sig * FRET, 1),
                    "lock_pin_today_N": round(F_lock, 1), "lock_hole_edge_fatigue_MPa": round(F_lock / 2 / (2 * 1.55 * 1.75) * KT_PIN * FRET, 1),
                    "trigger_pivot_radial_N": round(F, 1)}
    # hook region in the trigger frame (rest pose): annulus R_s .. R_s + t + h over the contact angles for the trigger
    # angles it can have during the stop (break 3.2 deg .. TH_IMPACT: the stop comes ~2 ms after the break, the finger
    # moves the trigger < 1 deg in that time; assumed), widened by the contact half-width + 2 deg
    th_break, th_over, th_rest, th_imp = 3.2, 19.871, -0.8053, 8.0
    phis = []
    for a in np.arange(a_contact, min(r["deepest_deg"] for r in rows.values()) - 0.5, -0.25):
        c = roller_at(a)
        phis.append(math.degrees(math.atan2(c[1] - PT[1], c[0] - PT[0])))
    half_w = math.degrees(math.sqrt(d_eff * max(r["penetration_mm"] for r in rows.values())) / R_s) + 2.0
    # place(): a trigger-frame point at angle psi appears at psi - theta in frame B -> psi = phi + theta
    psi0 = min(phis) + th_break - half_w
    psi1 = max(phis) + th_imp + half_w
    ring = []
    for ps_ in np.linspace(psi0, psi1, 80):
        ring.append((PT[0] + R_s * math.cos(math.radians(ps_)), PT[1] + R_s * math.sin(math.radians(ps_))))
    Ro = R_s + t_liner + h_hook
    for ps_ in np.linspace(psi1, psi0, 80):
        ring.append((PT[0] + Ro * math.cos(math.radians(ps_)), PT[1] + Ro * math.sin(math.radians(ps_))))
    hook = Polygon(ring)                                   # liner + hook body, trigger rest frame
    sear = unary_union([H.sear_B(), Point(AXLE).buffer(R_BUSH, 96)])
    sear_body = H.sear_B().difference(Point(AXLE).buffer(R_BUSH + 0.05, 96))    # plates only: the bush (R3.5) covers the lugs
    E = SL.env_all()
    env = {k: v for k, v in E.items() if k not in ("trigger_sweep",)}

    def place_T(g, th):
        return affinity.rotate(g, -th, origin=PT)

    clear = {"sear_body_vs_hook_min_mm": 1e9, "roller_vs_hook_before_contact_min_mm": 1e9,
             "roller_vs_hook_at_rim_rest_any_trigger_min_mm": 1e9, "env_min_mm": {}}
    # (i) the sear body (all plates, roller excluded) over its whole swing against the hook at every trigger angle
    for th in np.arange(th_rest, th_over + 0.01, 1.0):
        hk = place_T(hook, th)
        for a in np.arange(3.5, -48.01, -0.5):
            sb = affinity.rotate(sear_body, -a, origin=PS)
            clear["sear_body_vs_hook_min_mm"] = min(clear["sear_body_vs_hook_min_mm"], sb.distance(hk))
    # (ii) the roller before the designed contact, trigger between the break and TH_IMPACT
    for th in np.arange(th_break, th_imp + 0.01, 0.5):
        hk = place_T(hook, th)
        for a in np.arange(3.5, a_contact + 0.49, -0.5):
            rb = Point(roller_at(a)).buffer(R_BUSH, 96)
            clear["roller_vs_hook_before_contact_min_mm"] = min(clear["roller_vs_hook_before_contact_min_mm"], rb.distance(hk))
    # (iii) the roller at the sear's open rest (rim rest -31.07) for any trigger angle (trigger held back after the shot)
    for th in np.arange(th_rest, th_over + 0.01, 0.5):
        rb = Point(roller_at(-31.07)).buffer(R_BUSH, 96)
        clear["roller_vs_hook_at_rim_rest_any_trigger_min_mm"] = min(clear["roller_vs_hook_at_rim_rest_any_trigger_min_mm"],
                                                                     rb.distance(place_T(hook, th)))
    sweep_hook = unary_union([place_T(hook, th) for th in np.arange(th_rest, th_over + 0.01, 0.5)])
    for k, v in env.items():
        clear["env_min_mm"][k] = round(float(v.distance(sweep_hook)), 3)
    clear["env_note"] = ("'midarm' is not in the sear/trigger band: the sear's own roller and cheek lugs cross it on every "
                         "shot (look at the open roller positions); listed for completeness")
    clear = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in clear.items()}
    # close stop without the upper sleeve: a bare Ø3 dowel the lobe meets when closing (+1.5..+3 deg), clear of the
    # opening swing to -47 deg and of the spring coil / leg sweep / Tensioner by 0.2 (scan near design S's hole)
    import trig_hw as Tw
    a_close_S = Tw.first_contact_deg(H.sear_B(), "sear", Point(-202.50, 14.18).buffer(1.5, 64), 0.0, 6.0, 0.02)
    a_open_bare = Tw.first_contact_deg(H.sear_B(), "sear", Point(-202.50, 14.18).buffer(1.5, 64), 0.0, -60.0, 0.05)
    keep = unary_union([E["spring_coil"], E["spring_leg_sweep"], E["tensioner"]])
    best = None
    for cx in np.arange(-203.5, -199.99, 0.25):
        for cz in np.arange(11.75, 14.51, 0.25):
            pin = Point(cx, cz).buffer(1.5, 64)
            if pin.distance(keep) < 0.2 or pin.intersects(H.sear_B()):
                continue
            ac = Tw.first_contact_deg(H.sear_B(), "sear", pin, 0.0, 4.0, 0.05)
            if ac is None or not (1.5 <= ac <= 3.0):
                continue
            ao = Tw.first_contact_deg(H.sear_B(), "sear", pin, 0.0, -50.0, 0.1)
            if ao is not None and ao > -47.0:
                continue
            cand = {"c_B": [round(float(cx), 2), round(float(cz), 2)], "close_contact_deg": ac, "open_contact_deg": ao,
                    "clear_to_coil_leg_tensioner_mm": round(float(pin.distance(keep)), 3)}
            if best is None or abs(ac - 2.0) < abs(best["close_contact_deg"] - 2.0):
                best = cand
    # friction torque on the trigger: rolling resistance of the bush on the TPU liner (hysteresis, assumed 0.03-0.06 x F)
    fr = {k: {"tangential_N": [round(0.03 * r["F_N"], 1), round(0.06 * r["F_N"], 1)],
              "torque_on_trigger_Nmm": [round(0.03 * r["F_N"] * R_s, 0), round(0.06 * r["F_N"] * R_s, 0)],
              "equivalent_finger_N_at_29mm": [round(0.03 * r["F_N"] * R_s / 29.1, 1), round(0.06 * r["F_N"] * R_s / 29.1, 1)]}
          for k, r in rows.items()}
    # hook body bending (assumed section: full 10.5 width, h_hook thick, force offset e from the section centroid)
    e = 4.0
    Z = 10.5 * h_hook ** 2 / 6
    hookb = {k: {"M_Nmm": round(r["F_N"] * e, 0), "sigma_MPa": round(r["F_N"] * e / Z, 1),
                 "u": round(r["F_N"] * e / Z / (AL["fat25k_R0"] if k.startswith("408") else AL["Sy_min"]), 3)} for k, r in rows.items()}
    return {"R_s_liner_mm": round(R_s, 3), "t_liner_mm": t_liner, "h_hook_mm": h_hook, "R_eff_mm": round(R_eff, 3),
            "a_contact_deg": a_contact, "roller_moves_away_from_trigger_pivot_monotonic": mono,
            "roller_path": path[::4], "rows": rows, "loads": loads, "clearance": clear,
            "hook_trigger_frame_angles_deg": [round(psi0, 2), round(psi1, 2)],
            "hook_outline_trigger_rest_frame": [[round(x, 3), round(y, 3)] for x, y in hook.exterior.coords],
            "close_stop_bare_dowel_at_design_S_hole_deg": a_close_S, "bare_dowel_open_contact_deg": a_open_bare,
            "close_stop_dowel_candidate": best, "trigger_angle_range_at_impact_deg": [th_break, th_imp],
            "friction_estimate": fr, "hook_bending_assumed_section": {"e_mm": e, "Z_mm3": round(Z, 2), "rows": hookb}}


# ---------------------------------------------------------------------------------------------------------------- R4
def route4(I, U, r2):
    per_N_T1 = r2["stress_per_N_of_stop_force"]["T1_full_tooth"]
    k_pin = r2["lock_pin_force_per_N_stop"]
    # the stop force a 7075 sear tolerates at 408 N on the stiffest reel: tooth (T1 shape) and lock-pin hole (option A
    # walls 1.64, 25k with Kt 3 x fretting 1.5), and at 600 N: tooth Sy_min, lock-pin bearing
    F_tooth_408 = AL["fat25k_R0"] / per_N_T1
    F_lock_408 = AL["fat25k_R0"] / (KT_PIN * FRET) * (2 * 1.64 * 1.75) * 2 / k_pin
    F_allow = min(F_tooth_408, F_lock_408)
    t_need = linear_bound(U["408"], F_allow)
    d_pin = 3.0
    od = d_pin + 2 * t_need
    edge = 3.42
    # skin (0.6 mm) in a conforming hollow, pressure over 0.89 of a half wrap of OD 4.2, w 8.1
    F_floor = F_allow * math.sqrt(E_FLOOR / E_STIFF)
    p_s = F_allow / (8.1 * 4.2 * 0.89)
    p_f = F_floor / (8.1 * 4.2 * 0.89)
    return {"F_allow_408_stiff_N": {"tooth_T1": round(F_tooth_408, 1), "lock_pin_optionA": round(F_lock_408, 1), "governing": round(F_allow, 1)},
            "grommet_wall_needed_mm": round(t_need, 2), "grommet_OD_mm": round(od, 2),
            "plate_edge_distance_mm": edge, "bore_breaks_plate_edge_by_mm": round(od / 2 - edge, 2),
            "boss_growth_for_1.5_wall_mm": round(od / 2 + 1.5 - edge, 2),
            "skin_strain_stiff": round(p_s / E_STIFF, 3), "skin_strain_floor": round(p_f / E_FLOOR, 3),
            "today_od65_sleeve_clearance_to_tensioner_coil_mm": [0.24, 0.20]}


def hybrid(I, r2):
    """Fallback: today's stop (TRIG-STOPS2 sleeve, T1 full tooth, lock pin at option A) with steel cheeks (Gabriel's
    plate, 4140-like: Sy 655, 25k R0 734.5, SEAR-CHK) and a 7075 centre plate. Inertia: cheeks steel, centre 7075."""
    S = jl("docs/sear_chk/sear_chk.json")["inertia"]
    k = RHO_AL / RHO_ST
    I_c = S["plates_kg_m2"]["centre"] * k
    I_h = I_c + S["plates_kg_m2"]["cheek_m"] + S["plates_kg_m2"]["cheek_p"] + sum(S["stock_kg_m2"].values())
    I0 = I["I_trig_stops2_kg_m2"]
    slope = 0.112 / (I["I_4140_today_kg_m2"] / I0 - 1.0)
    f_e = 1.0 + slope * (I_h / I0 - 1.0)
    fF = (f_e / 1.0040437560960789) ** r2["energy_exponent_F_vs_U"]      # forces relative to the all-7075 rows
    share_c = jl("docs/sear_chk/sear_chk.json")["lock_pin_load"]["408N_stiff_143.5"]["share_centre"]
    arm = jl("docs/sear_chk/sear_chk.json")["stop_law_CAD"]["408N_stiff_143.5"]["CAD_outline"]["arm_mm"]
    R_A = math.hypot(LOCK_A[0] - PS[0], LOCK_A[1] - PS[1])
    k_pin = (share_c - I_c / I_h) * arm / R_A
    rows = []
    for r in r2["reel_sweep_T1_7075"]:
        F408, F600 = r["F408_N"] * fF, r["F600_N"] * fF
        per = r2["stress_per_N_of_stop_force"]["T1_full_tooth"]
        Fp = k_pin * F408
        rows.append({"E_c": r["E_c"], "u_T1_7075_600": round(per * F600 / AL["Sy_min"], 3),
                     "u_T1_7075_408": round(per * F408 / AL["fat25k_R0"], 3),
                     "lock_hole_centre_7075_408_u": round(Fp / (2 * 1.64 * 7.0) * KT_PIN * FRET / AL["fat25k_R0"], 3),
                     "lock_hole_steel_cheek_408_u": round(Fp / 2 / (2 * 1.64 * 1.75) * KT_PIN * FRET / 734.454, 3)})
    cap = None
    for a, b in zip(rows, rows[1:]):
        ua, ub = max(a["u_T1_7075_600"], a["u_T1_7075_408"]), max(b["u_T1_7075_600"], b["u_T1_7075_408"])
        if ua <= 1.0 < ub:
            cap = a["E_c"] + (b["E_c"] - a["E_c"]) * (1.0 - ua) / (ub - ua)
    m_saved = jl("docs/sear_chk/cad_profiles.json")["plates"]["centre"]["mass_g_steel_7850"] * (1 - k)
    return {"I_hybrid_kg_m2": I_h, "energy_factor_vs_trig_stops2": round(f_e, 4), "lock_pin_force_per_N_stop": round(k_pin, 4),
            "rows": rows, "reel_cap_MPa": round(cap, 1) if cap else None, "mass_saved_g": round(m_saved, 2)}


def main():
    I = inertia()
    U = energies(I)
    r2 = route2(I, U)
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "inertia": I, "design_energy_Nmm": U,
           "allowables_assumed": {"7075": AL, "Kt_pin": KT_PIN, "fretting": FRET, "dowel3": DOWEL3, "axle2": AXLE2,
                                  "7075_fatigue_50k_R0": round(al_fatigue(50000), 1)},
           "linear_law_note": "for any stop with stiffness ~ E_c/t: F_stiff x eps_floor = 2 U sqrt(143.5/54.3) / t",
           "R1": route1(I, U), "R2": r2, "R3": route3(I, U), "R4": route4(I, U, r2), "hybrid_fallback": hybrid(I, r2)}
    (HERE / "routes.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("inertia", "design_energy_Nmm")}, indent=1, default=float))
    for r in ("R1", "R2", "R3", "R4", "hybrid_fallback"):
        print(r, json.dumps(out[r], default=float)[:2500])


if __name__ == "__main__":
    main()
