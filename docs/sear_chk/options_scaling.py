"""SEAR-CHK: the check table at 408 N / 600 N / 25 000 cycles (4140 Q&T as assumed today), the options for the lock-pin
wall, and the material scaling table (7075-T6, C45 normalised, S355 as delivered). Reads sear_chk.json and
tooth_fe.json; writes options_scaling.json.

    python docs/sear_chk/options_scaling.py
Labels: CAD geometry measured; loads simulated (sear_chk.py); FE stresses simulated (tooth_fe.py, scaled linearly with
the centre plate's sleeve force); hand = hand estimate; material data assumed; the material table is SCALING (the
4140 stresses re-used against other allowables: force-loaded parts, stresses do not depend on E), not a simulation.
"""
import json
import math
from pathlib import Path

from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "sear_chk.json").read_text())
FE = json.loads((HERE / "tooth_fe.json").read_text())
PROF = json.loads((HERE / "cad_profiles.json").read_text())
PS = tuple(PROF["pivot_B"])
LOCK = (-199.4734, 11.0608)
R_LOCK = math.hypot(LOCK[0] - PS[0], LOCK[1] - PS[1])
NEW_LOCK = (-197.939, 6.613)            # option A: the point of all three plates farthest from every edge and hole
SY, A25 = 655.0, S["allowables"]["fatigue_25k_R0_4140"]
PIN = {"Rm": 1300.0, "shear_static": 0.6 * 1300.0, "shear_25k": 0.577 * 992.0}   # ISO 8734 hardened, TRIG-STOPS2 data


def steel_25k(Su):
    """TRIG-STOPS2's line (S2.steel_25k) for another Su: 0.9 Su at 1e3 to 0.5 Su x 0.78 x 0.9 at 1e6, Goodman to R 0."""
    Se = 0.5 * Su * 0.78 * 0.9
    Sa = 0.9 * Su * 25.0 ** (math.log10(Se / (0.9 * Su)) / 3.0)
    return 2.0 / (1.0 / Sa + 1.0 / Su)


def reel_sweep(Es=(54.3, 60.0, 65.0, 70.0, 75.0, 80.0, 90.7, 110.0, 143.5)):
    """Sleeve force at 600 / 408 N against the reel's modulus (TRIG-STOPS2's law on the CAD outline, x the energy factor)."""
    import sys
    sys.path.insert(0, str(HERE))
    import sear_chk as SC
    R = SC.S2.ring()
    B = [(SC.poly("cheek_m"), SC.G.W_CHEEK), (SC.poly("centre"), SC.G.W_CENTRE)]
    fac = S["energy_factor_roller"]["energy_factor"]
    rows = {}
    for E in Es:
        law = SC.S2.law(R, B, E)
        rows[E] = {F: SC.S2.at_energy(law, SC.S2J["design_energy_J"][F] * fac).get("F_N") for F in ("408.0", "600.0")}
    return rows


def walls_at(pt, d=1.5):
    out = {}
    for n in ("centre", "cheek_m", "cheek_p"):
        p = PROF["plates"][n]
        holes = [h for h in p["holes"] if Point(LOCK).distance(Polygon(h).centroid) > 0.1]
        g = Polygon(p["exterior"], holes)
        c = Point(pt).buffer(d / 2, 256)
        out[n] = round(min([g.exterior.distance(c)] + [Polygon(h).exterior.distance(c) for h in holes]), 3)
    return out


def main():
    run = FE["runs"]["searchk_centre_pstress"]
    run_e = FE["runs"]["searchk_centre_pstrain"]
    Fc_fe = FE["loads"]["Fc_full_N"]
    states = {}
    for key in ("408N_floor_54.3", "600N_floor_54.3", "408N_stiff_143.5", "600N_stiff_143.5"):
        law = S["stop_law_CAD"][key]["CAD_outline_x_energy_factor"]
        Fc = S["tooth_cutline"][key]["CAD"]["share_centre"] * law["F_N"]
        k = Fc / Fc_fe
        lp = S["lock_pin_load"][key]
        F_lp = lp["F_lock_pin_tangential_N"]
        F_new = F_lp * R_LOCK / math.hypot(NEW_LOCK[0] - PS[0], NEW_LOCK[1] - PS[1])
        states[key] = {"F_sleeve_N": law["F_N"], "F_centre_N": round(Fc, 1),
                       "tooth_FE_plane_stress_MPa": round(run["tooth_peak_vm_MPa"] * k, 1),
                       "tooth_FE_plane_strain_MPa": round(run_e["tooth_peak_vm_MPa"] * k, 1),
                       "tooth_cutline_CAD_MPa (unscaled pressure, as TRIG-STOPS2)": S["tooth_cutline"][key]["CAD"]["cutline"]["sigma_MPa"],
                       "lock_pin_today_N": F_lp, "lock_pin_optionA_N": round(F_new, 1),
                       "ligament_today_FE_vm_MPa": round(run["ligament_max_vm_MPa"] * k, 1)}
        for nm, F in (("today", F_lp), ("optionA", F_new)):
            states[key][nm] = {"pin_double_shear_MPa": round(F / (2 * math.pi * 0.75 ** 2), 1),
                               "bearing_cheek_MPa": round(F / 2 / (1.5 * 1.75), 1),
                               "bearing_centre_MPa": round(F / (1.5 * 7.0), 1)}
    var = FE["runs"].get("searchk_centre_pstress_full_tooth")
    for key, st in states.items():
        k = st["F_centre_N"] / Fc_fe
        st["tooth_FE_max_tension_MPa"] = round(run["tooth_max_tension_MPa"] * k, 1)
        st["tooth_FE_min_principal_MPa"] = round(run["tooth_min_principal_MPa"] * k, 1)
        if var:
            st["optionT1_full_tooth_vm_MPa"] = round(var["tooth_peak_vm_MPa"] * k, 1)
        ck = FE["runs"].get("searchk_centre_pstress_cheek_m")
        if ck:
            st["cheek_m_tooth_vm_MPa"] = round(ck["tooth_peak_vm_MPa"] * k, 1)
            st["cheek_m_tooth_max_tension_MPa"] = round(ck["tooth_max_tension_MPa"] * k, 1)
            st["optionT1_full_tooth_max_tension_MPa"] = round(var["tooth_max_tension_MPa"] * k, 1)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "states": states}
    sw = reel_sweep()
    share = S["tooth_cutline"]["600N_stiff_143.5"]["CAD"]["share_centre"]
    out["optionT2_reel_sweep"] = {str(E): {"F_600_N": v["600.0"], "F_408_N": v["408.0"],
                                           "tooth_vm_600_MPa": round(run["tooth_peak_vm_MPa"] * share * v["600.0"] / Fc_fe, 1),
                                           "tooth_vm_408_MPa": round(run["tooth_peak_vm_MPa"] * share * v["408.0"] / Fc_fe, 1)}
                                  for E, v in sw.items()}

    # ---- the check table (4140 Q&T: Sy 655, 25 000 cycles R 0: 734.5), governing reel per row
    g4, g6 = states["408N_stiff_143.5"], states["600N_stiff_143.5"]
    t = []
    t.append(["lock-pin wall (centre plate, -y cheek), R11 >= 1.5 mm", "0.120 mm (measured)", "fail", "geometry rule"])
    t.append(["lock-pin wall, ISO 8734 m6 press fit in H7 (hand)", "hoop strain up to %.2f %% vs yield %.2f %%" % (
        100 * S["lock_pin_press_fit_hand"]["hoop_strain_thin_ligament_at_0.008"], 100 * SY / 210000), "fail", "assembly"])
    t.append(["tooth, FE peak (plane stress), 408 N stiff reel, 25 000 cycles", g4["tooth_FE_plane_stress_MPa"], A25,
              round(g4["tooth_FE_plane_stress_MPa"] / A25, 3)])
    t.append(["tooth, FE peak (plane stress), 600 N stiff reel, once", g6["tooth_FE_plane_stress_MPa"], SY,
              round(g6["tooth_FE_plane_stress_MPa"] / SY, 3)])
    t.append(["tooth, FE peak (plane strain bracket), 600 N stiff reel, once", g6["tooth_FE_plane_strain_MPa"], SY,
              round(g6["tooth_FE_plane_strain_MPa"] / SY, 3)])
    t.append(["tooth, FE largest tension (plane stress), 408 N stiff, 25 000 cycles", g4["tooth_FE_max_tension_MPa"], A25,
              round(g4["tooth_FE_max_tension_MPa"] / A25, 3)])
    t.append(["tooth, FE largest tension (plane stress), 600 N stiff, once", g6["tooth_FE_max_tension_MPa"], SY,
              round(g6["tooth_FE_max_tension_MPa"] / SY, 3)])
    f4, f6 = states["408N_floor_54.3"], states["600N_floor_54.3"]
    t.append(["tooth, FE peak (plane stress), 600 N floor reel 54.3, once", f6["tooth_FE_plane_stress_MPa"], SY,
              round(f6["tooth_FE_plane_stress_MPa"] / SY, 3)])
    t.append(["lock-pin ligament today, FE (plane stress), 408 N stiff impact (information)", g4["ligament_today_FE_vm_MPa"], A25,
              round(g4["ligament_today_FE_vm_MPa"] / A25, 3)])
    if "cheek_m_tooth_vm_MPa" in g6:
        t.append(["-y cheek tooth, FE peak (plane stress), 600 N stiff, once", g6["cheek_m_tooth_vm_MPa"], SY,
                  round(g6["cheek_m_tooth_vm_MPa"] / SY, 3)])
        t.append(["-y cheek tooth, FE peak, 408 N stiff, 25 000 cycles", g4["cheek_m_tooth_vm_MPa"], A25,
                  round(g4["cheek_m_tooth_vm_MPa"] / A25, 3)])
    if "optionT1_full_tooth_vm_MPa" in g6:
        t.append(["option T1 (full tooth), FE peak, 600 N stiff, once", g6["optionT1_full_tooth_vm_MPa"], SY,
                  round(g6["optionT1_full_tooth_vm_MPa"] / SY, 3)])
        t.append(["option T1 (full tooth), FE peak, 408 N stiff, 25 000 cycles", g4["optionT1_full_tooth_vm_MPa"], A25,
                  round(g4["optionT1_full_tooth_vm_MPa"] / A25, 3)])
    t.append(["lock pin, double shear, 408 N stiff, 25 000 cycles (today / option A)",
              "%s / %s" % (g4["today"]["pin_double_shear_MPa"], g4["optionA"]["pin_double_shear_MPa"]), round(PIN["shear_25k"], 1),
              round(g4["optionA"]["pin_double_shear_MPa"] / PIN["shear_25k"], 3)])
    t.append(["lock pin, double shear, 600 N stiff, once (today / option A)",
              "%s / %s" % (g6["today"]["pin_double_shear_MPa"], g6["optionA"]["pin_double_shear_MPa"]), PIN["shear_static"],
              round(g6["optionA"]["pin_double_shear_MPa"] / PIN["shear_static"], 3)])
    t.append(["lock-pin hole bearing, each cheek, 408 N stiff, 25 000 cycles (option A)", g4["optionA"]["bearing_cheek_MPa"], A25,
              round(g4["optionA"]["bearing_cheek_MPa"] / A25, 3)])
    t.append(["lock-pin hole bearing, each cheek, 600 N stiff, once (option A)", g6["optionA"]["bearing_cheek_MPa"], SY,
              round(g6["optionA"]["bearing_cheek_MPa"] / SY, 3)])
    lug6, lug4 = 213.8 / (2 * 1.0 * 1.75) * 3.0, 145.6 / (2 * 1.0 * 1.75) * 3.0   # SEAR-BUSH per-cheek axle load, Kt 3
    t.append(["roller-axle lug ring 1.0 mm in the cheeks (SEAR-BUSH), 600 N, net x Kt 3 (hand)", round(lug6, 1), SY, round(lug6 / SY, 3)])
    t.append(["roller-axle lug ring, 408 N, 25 000 cycles, net x Kt 3 (hand)", round(lug4, 1), A25, round(lug4 / A25, 3)])
    out["check_table_4140"] = [dict(zip(("check", "value_MPa", "allowable_MPa", "u"), r)) for r in t]

    # ---- options for the lock-pin wall
    out["options"] = {
        "A_move_pin": {"pin_B": NEW_LOCK, "r_from_pivot_mm": round(math.hypot(NEW_LOCK[0] - PS[0], NEW_LOCK[1] - PS[1]), 3),
                       "walls_mm": walls_at(NEW_LOCK), "move_mm": round(math.hypot(NEW_LOCK[0] - LOCK[0], NEW_LOCK[1] - LOCK[1]), 2),
                       "lock_pin_408_600_stiff_N": [g4["lock_pin_optionA_N"], g6["lock_pin_optionA_N"]]},
        "B_smaller_pin_same_place": {"d1.0_wall_mm": round(0.120 + 0.25, 3), "d1.2_wall_mm": round(0.120 + 0.15, 3),
                                     "verdict": "fails R11 (1.5) whatever the size: the step's R3.45 arc passes 4.32 mm from the pin centre"},
        "C_shallower_step": {"STOPS-CAD sweep (0 deg)": 0.220, "SEAR-BUSH sweep (+2.8 deg)": 0.120,
                             "verdict": "no sweep reaches 1.5: the step's inner arc R4.951 about the pivot is 0.65 mm inside the hole's outer edge (r 5.05)"},
        "D_relax_R11_here": {"verdict": "Gabriel only (lowers a rule); 0.12 mm also yields under the press fit and is not reliably millable"}}
    # ---- scaling table
    mats = {"4140 Q&T (today, assumed)": (655.0, 1000.0, A25),
            "7075-T6 (scaling; Sy 503 typical, 460 guaranteed min; 25k R0 369.8 from SEAR-7075B)": (460.0, 540.0, 369.8),
            "C45+N normalised, as delivered <=16 mm (scaling; Re 340, Rm 620)": (340.0, 620.0, steel_25k(620.0)),
            "S355 as delivered (scaling; Re 355, Rm 470 min)": (355.0, 470.0, steel_25k(470.0)),
            "C45+QT (scaling; Re 490, Rm 700)": (490.0, 700.0, steel_25k(700.0))}
    rows = []
    for m, (sy, su, a25) in mats.items():
        rows.append({"material": m, "Sy": sy, "Su": su, "fatigue_25k_R0": round(a25, 1),
                     "tooth_408_25k_u": round(g4["tooth_FE_plane_stress_MPa"] / a25, 3),
                     "tooth_600_once_u": round(g6["tooth_FE_plane_stress_MPa"] / sy, 3),
                     "lockpin_bearing_cheek_optA_408_25k_u": round(g4["optionA"]["bearing_cheek_MPa"] / a25, 3),
                     "lockpin_bearing_cheek_optA_600_u": round(g6["optionA"]["bearing_cheek_MPa"] / sy, 3),
                     "lug_ring_408_25k_u": round(lug4 / a25, 3), "lug_ring_600_u": round(lug6 / sy, 3)})
    out["scaling_table"] = {"note": "SCALING, not a simulation: the 4140 stresses (force-loaded, independent of E) against "
                                    "each material's allowables; 7075 plates also make the sear lighter (lower stop energy, "
                                    "not credited) and add fretting at pressed pins (SEAR-7075 F3/F4, not in this table)",
                            "rows": rows}
    (HERE / "options_scaling.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
