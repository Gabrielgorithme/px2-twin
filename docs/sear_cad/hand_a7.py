"""SEAR-CAD A7: hand checks. (1) drop / jar-off: the acceleration (g) that turns the trigger past its break with
the pull floor holding it, today's trigger and with the hook; (2) liner retention with the glue at zero (the lock: no
check may rely on glue), the top 15 deg without lips; (3) side stack of the sear in its 11.0 mm slot.

    python docs/sear_cad/hand_a7.py     -> docs/sear_cad/hand_a7.json
Labels: hand; trigger mass from CAD (CAD-D3: TriggerLeft 9.43 g, TriggerRight 9.05 g), its centre of mass from the
outer-face outline (estimate, 2D); hook mass and centre from hook.json (estimate, 7075, 10.5 mm); pull floor simulated
(latch twin); TPU modulus, friction, press fit, plate stock tolerances assumed.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trigger_hw", HERE):
    sys.path.insert(0, str(p))
import design_point as DP  # noqa: E402
import stop_ext as SE  # noqa: E402

G = 9.81


def main():
    import hw_geom as H
    T = H.trigger_faces()["-5.25"]
    T = max(getattr(T, "geoms", [T]), key=lambda g: g.area)
    c = T.centroid
    r_trig = math.hypot(c.x - DP.PT[0], c.y - DP.PT[1])
    m_trig = (9.43 + 9.05) * 1e-3
    I_h, m_h, cg_h, hk = SE.hook_inertia()
    cgh = (DP.PT[0] + cg_h[0] * 1e3, DP.PT[1] + cg_h[1] * 1e3)
    m_tot = m_trig + m_h
    cg = ((m_trig * c.x + m_h * cgh[0]) / m_tot, (m_trig * c.y + m_h * cgh[1]) / m_tot)
    r_tot = math.hypot(cg[0] - DP.PT[0], cg[1] - DP.PT[1])
    lat = json.loads((HERE / "latch_rows.json").read_text())["files"]["rows_d2_7075"]
    floors = {"nominal": lat[f"{DP.LATCH_DESIGN}|rest{DP.TH_REST:.2f}|nom"]["floor_min_N"],
              "wide_worst": lat[f"{DP.LATCH_DESIGN}|rest{DP.TH_REST:.2f}|wide_mc"]["floor_min_N"]}
    drop = {}
    for k, F in floors.items():
        M = F * 29.1e-3                                   # N m at the break, 517 N mu 0.05
        drop[k] = {"floor_N": F, "floor_torque_Nmm": round(M * 1e3, 1),
                   "g_today_trigger": round(M / (m_trig * r_trig * 1e-3 * G), 0),
                   "g_with_hook": round(M / (m_tot * r_tot * 1e-3 * G), 0)}
    # (2) liner retention, glue zero (estimate): TPU strip 4.0 x 7.0, density 1.2 g/cm3
    E_floor = 54.3                                        # MPa, SEAR-7075C's floor reel (softest)
    R_mid = 0.5 * (hk["R_s_mm"] + hk["R_f_mm"])
    psi0, psi1 = hk["psi_channel_deg"]
    cut = hk["cheek_band_rule"]["cheek_band_ends_at_psi_deg"]
    L_all, L_top = math.radians(psi1 - psi0) * R_mid, math.radians(psi1 - cut) * R_mid
    L_lips = L_all - L_top
    m_top = 4.0 * 7.0 * L_top * 1.2e-3                     # g
    g_jar = max(v["g_with_hook"] for v in drop.values())
    F_jar_top = m_top * 1e-3 * g_jar * G                   # N, the top part's own inertia at the jar-off level
    F_1000g = m_top * 1e-3 * 1000 * G
    I = 7.0 * 4.0 ** 3 / 12                                # mm4, the strip bending out of the channel (radially)
    defl_1000g = F_1000g * L_top ** 3 / (8 * E_floor * I)  # uniformly loaded cantilever from the lipped part
    # lipped part: side press fit 0.05 per side (printed 7.1 in the 7.0 slot, assumed), over the 2.8 mm the lips cover
    p_fit = E_floor * 0.05 / 3.5
    F_hold = 2 * 0.5 * p_fit * 2.8 * L_lips                # N, mu 0.5 (assumed)
    m_all = 4.0 * 7.0 * L_all * 1.2e-3
    retention = {"liner_length_mm": round(L_all, 2), "top_without_lips_mm": round(L_top, 2), "lipped_mm": round(L_lips, 2),
                 "m_top_g": round(m_top, 3), "m_liner_g": round(m_all, 3),
                 "sideways_top": "nothing in the top 15 deg: above z_B -0.3 only the centre band (|y| <= 3.5) exists, "
                                 "the liner fills its full width; the top is held sideways only as a cantilever of the "
                                 "strip from the lipped part (and by the bush, which presses it into the floor at every stop)",
                 "radial_top_deflection_at_1000g_mm": round(defl_1000g, 4),
                 "lipped_press_fit_hold_N": round(F_hold, 2), "liner_inertia_at_1000g_N": round(m_all * 1e-3 * 1000 * G, 2),
                 "F_top_at_jar_off_level_N": round(F_jar_top, 3),
                 "stop_load_direction": "radial into the floor (compression) + traction along the arc into the channel's "
                                        "round end walls: the stop itself needs no retention"}
    # (3) side stack: three plates (7.0 + 2 x 1.75 = 10.5, stock thickness assumed +-0.05 each, the 7.0 centre +-0.08)
    # and two bosses (0.15, -0.03 drawn; faced +-0.02) in the 11.0 slot (+-0.05 assumed: two frame plates' spacing)
    nom = 11.0 - 10.5 - 2 * 0.15
    tol_plates = 0.05 + 0.05 + 0.08
    worst_min = 11.0 - 0.05 - (10.5 + tol_plates) - 2 * (0.15 + 0.02)
    worst_max = 11.0 + 0.05 - (10.5 - tol_plates) - 2 * (0.15 - 0.03 - 0.02)
    rss = math.sqrt(0.05 ** 2 + 0.05 ** 2 + 0.05 ** 2 + 0.08 ** 2 + 2 * 0.02 ** 2)
    side = {"nominal_total_gap_mm": round(nom, 3), "per_side_nominal_mm": round(nom / 2, 3),
            "linear_worst_total_min_mm": round(worst_min, 3), "linear_worst_total_max_mm": round(worst_max, 3),
            "rss_total_mm": [round(nom - rss, 3), round(nom + rss, 3)],
            "faced_at_assembly": "bosses drawn 0.18, faced to (measured slot - measured plate stack - 2 x 0.05..0.08) / 2 "
                                 "each: per side 0.05-0.08 whatever the stock (needs boss >= 0.12 after facing for S12's "
                                 "stacked run; plate stack up to 10.5 + 0.18 leaves 0.12 at 11.0 - 0.05 - 2 x 0.08)"}
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "trigger_mass_g": round(m_trig * 1e3, 2),
           "trigger_cg_B_est": [round(c.x, 2), round(c.y, 2)], "trigger_cg_r_mm": round(r_trig, 2),
           "hook_mass_g": round(m_h * 1e3, 2), "hook_cg_B": [round(v, 2) for v in cgh],
           "with_hook_mass_g": round(m_tot * 1e3, 2), "with_hook_cg_r_mm": round(r_tot, 2),
           "drop_jar_off_g": drop, "liner_retention_glue_zero": retention, "side_stack": side}
    (HERE / "hand_a7.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
