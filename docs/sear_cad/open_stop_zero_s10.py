"""SEAR-CAD session 10, option zero: do the parts in Gabriel's CAD today already stop the sear acceptably once the sear
is the two-half 7075-T6 part? The stop in his CAD: the Ø3 hardened dowel with the printed TPU OD 6.5 eccentric sleeve at
B(-202.50, 14.18) (TRIG-STOPS2 design, STOPS-CAD), meeting the sear's tooth (R3.30 hollow) at -34 deg. It is also the
close stop kept by decision 2 (lobe step). No trigger hook, no liner part, no frame change.

Rows per measured sleeve modulus E_c (bench test 0b), at 408 N (25 000 cycles) and 600 N (static):
  - stop force F: SEAR-7075C's R2 law at the 7075 energy (routes.json R2 reel_sweep_T1_7075; the R2 law is the CAD
    outline's ring law); arm 7.959 mm (sear_chk stop_law_CAD);
  - tooth: stress per N of F, 2D (SEAR-CHK FE, as drawn 0.5783 / T1 0.4775 MPa/N) and 3D on the two-half sear
    (tooth3d_s10.json, when solved);
  - roller axle (Ø2, hardened): the roller (DIN 179 bush + needles) is decelerated through the axle: axle force =
    I_bush+needles / I_total x T / r_axle; bending at SEAR-7075C R3's rate (1.929 MPa/N, SEAR-BUSH L2 model);
  - 7075 cheek lug ring (each half's lug): half of (bush + needles + axle + washers) share; R3's rate 1.285 MPa/N per
    lug (net x Kt 3 x fretting 1.5);
  - needles: s0 = C0 / F_bush (C0 from R3's 276.5 N at s0 5.16);
  - lock pin: the two halves are one piece each, so it carries only the -y half's surplus (the sleeve covers that half
    more): 3D model's F_lock / F (upper bound, the axle, nose dowel and pivot also couple the halves); R3's hole-edge
    rate 0.415 MPa/N;
  - TPU strain and dowel: TRIG-STOPS2 / SEAR-CHK (unchanged by the material: energy x1.004).
Limits (assumed, SEAR-7075C): 7075 25k 369.8 / 50k 334.9 / static 460; axle 700 (25k) / 1200; needles s0 >= 1.

    python docs/sear_cad/open_stop_zero_s10.py   -> docs/sear_cad/open_stop_zero_s10.json
Labels: energies simulated (TRIG-STOPS2 release model, 7075 inertia), forces hand on the R2 ring law (simulated),
stresses hand on FE rates (simulated) and assumed allowables.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARM, R_AX = 7.959, 11.005
AXLE_RATE, LUG_RATE, LOCK_RATE = 1.929, 1.285, 0.415
C0 = 276.5 * 5.16
# S12 (pivot bore) under the stop, estimate: the -y half's pivot reaction per N of stop force from tooth3d_s10 (1159 N
# at F 1411.5), scaled on the two-half S12 run at the latch (275.4 MPa at 600 N, pivot reaction 1281 N for the whole
# sear, i.e. ~640 N a half); judged at 460 (600 N) and at 334.9 (408 N: latch + stop = two pulses a shot, 50k)
PIV_K, S12_LATCH, PIV_LATCH_HALF = 1159.1 / 1411.5, 275.4, 1281.0 / 2
LIM = {"408": {"al": 369.8, "lug": 334.9, "axle": 700.0}, "600": {"al": 460.0, "lug": 460.0, "axle": 1200.0}}


def main():
    R = json.loads((ROOT / "docs" / "sear_7075c" / "routes.json").read_text())
    S = json.loads((ROOT / "docs" / "sear_chk" / "sear_chk.json").read_text())["inertia"]
    st = S["stock_kg_m2"]
    k = 2.81 / 7.85
    I_tot = sum(v * k for v in S["plates_kg_m2"].values()) + sum(st.values())
    sh_axle = (st["roller DIN 179 4x7x6 (SEAR-BUSH)"] + st["needles 9 x 1x5.8"]) / I_tot
    sh_lug = sh_axle + (st["axle 2x10.3"] + st["washers 2 x M2"]) / I_tot
    t3 = {}
    p3 = HERE / "tooth3d_s10.json"
    if p3.is_file():
        for v, run in json.loads(p3.read_text()).get("runs", {}).items():
            if run.get("per_N_of_total_stop_force") and run.get("converged"):
                t3[v] = run["per_N_of_total_stop_force"]["tooth_vm"]
                lock_k = (run["loads"]["F_lock"][0] ** 2 + run["loads"]["F_lock"][1] ** 2) ** 0.5 / 1411.5
    lock_k = locals().get("lock_k", 0.27)
    rates = {"tooth_2D_as_drawn": 0.5783, "tooth_2D_T1": 0.4775, **{f"tooth_3D_{v}": r for v, r in t3.items()}}
    rows = []
    for r in R["R2"]["reel_sweep_T1_7075"]:
        row = {"E_c_MPa": r["E_c"]}
        for load, F in (("408", r["F408_N"]), ("600", r["F600_N"])):
            T = F * ARM
            F_ax = sh_axle * T / R_AX
            F_lug = sh_lug * T / R_AX / 2
            L = LIM[load]
            row[load] = {"F_N": round(F, 1), "T_Nmm": round(T, 0),
                         "axle_N": round(F_ax, 1), "axle_MPa": round(F_ax * AXLE_RATE, 1),
                         "u_axle": round(F_ax * AXLE_RATE / L["axle"], 3),
                         "lug_N_each": round(F_lug, 1), "lug_MPa": round(F_lug * LUG_RATE, 1),
                         "u_lug": round(F_lug * LUG_RATE / L["lug"], 3),
                         "needle_s0": round(C0 / F_ax, 2),
                         "lock_pin_N_upper": round(lock_k * F, 1), "lock_hole_MPa": round(lock_k * F * LOCK_RATE, 1),
                         "u_lock": round(lock_k * F * LOCK_RATE / L["al"], 3),
                         "pivot_half_N": round(PIV_K * F, 1),
                         "S12_stop_MPa_est": round(S12_LATCH * PIV_K * F / PIV_LATCH_HALF, 1),
                         "u_S12_stop_est": round(S12_LATCH * PIV_K * F / PIV_LATCH_HALF / L["lug"], 3),
                         **{f"u_{n}": round(F * q / L["al"], 3) for n, q in rates.items()}}
        rows.append(row)

    def cap(key):
        ok = [x["E_c_MPa"] for x in rows if x["408"][key] <= 1.0 and x["600"][key] <= 1.0]
        lo = rows[0]["E_c_MPa"]
        return max(ok) if ok and ok[0] == lo else None
    caps = {k_: cap(k_) for k_ in rows[0]["408"] if k_.startswith("u_")}
    out = {"_labels": "energies simulated (TRIG-STOPS2 model, 7075 inertia); forces hand on the R2 ring law (simulated); "
                      "stresses hand on FE rates (simulated); allowables and inertia shares assumed",
           "inertia_shares": {"I_total_kg_m2": I_tot, "axle_path_bush_needles": round(sh_axle, 4),
                              "lug_path_with_axle_washers": round(sh_lug, 4)},
           "rates_MPa_per_N": {"axle": AXLE_RATE, "lug_each": LUG_RATE, "lock_hole": LOCK_RATE, **rates},
           "lock_pin_share_of_F_upper": round(lock_k, 3), "needle_C0_N": round(C0, 0),
           "fixed_rows": {"TPU_strain_floor_54.3": {"408": 0.358, "600": 0.463, "limit": [0.40, 0.60]},
                          "dowel_408_stiff_143.5_MPa": {"value": 796, "limit_25k": 992},
                          "deepest_deg_600_floor": -40.9, "leg_reach_deg": -48.5,
                          "source": "docs/established/TRIG-STOPS2.md (7075 energy x1.004)"},
           "rows": rows, "highest_E_c_passing_each_row_MPa": caps,
           "reading": "every row passes on the floor reel; the axle and the tooth set the highest accepted modulus "
                      "(the sleeve must measure between 54.3 MPa and the lowest of those caps in bench test 0b)"}
    (HERE / "open_stop_zero_s10.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(caps), json.dumps(out["inertia_shares"]))
    for x in rows:
        print(x["E_c_MPa"], {ld: {k_: x[ld][k_] for k_ in ("F_N", "axle_MPa", "u_axle", "u_lug", "needle_s0", "u_lock",
                                                            "u_tooth_2D_as_drawn", "u_tooth_2D_T1")} for ld in ("408", "600")})


if __name__ == "__main__":
    main()
