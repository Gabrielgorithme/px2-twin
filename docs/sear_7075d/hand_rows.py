"""SEAR-7075D: hand rows of the chosen R3 design (4.0 mm liner), scaled from SEAR-7075C's R3 rows by the stop force,
plus the Wide-band stack of the stop and clearance rows.

Forces: stop_dyn.json static rows (the quasi-static law SEAR-7075C used) and the dynamic maxima (traction, trigger free).
Scaled rows (SEAR-7075C routes.json R3 'loads', at 3.2 mm): needles s0, Ø2 axle, 7075 cheek lug ring, lock pin,
trigger pivot pin; linear in the stop force (labels as SEAR-7075C: hand on simulated energies, assumed Kt/fretting).
Stack (Wide): liner thickness +-0.1 (printed TPU, assumed), strain ~ t^-0.60 (fitted on stop_dyn 3.2/4.0/4.5);
first-contact position shift from hook outline 0.05 + sear outline 0.05 + two pivots (part 0.04 + plate 0.04 each)
+ play 2 x 0.008 = 0.276 mm linear worst, at ~10 mm/rad of bush travel per sear angle (arm): deepest angle shift;
clearances minus 0.276 mm.

    python docs/sear_7075d/hand_rows.py   -> docs/sear_7075d/hand_rows.json
Labels: hand on simulated forces; tolerances assumed (TRIG-CHK1 Wide bands); allowables assumed (SEAR-7075C).
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    R = json.loads((ROOT / "docs" / "sear_7075c" / "routes.json").read_text())["R3"]
    D = json.loads((HERE / "stop_dyn.json").read_text())["cases"]
    HK = json.loads((HERE / "hook.json").read_text())
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "rows": {}}
    t_exp = math.log(D["t4.0_408_floor_static"]["strain"] / D["t3.2_408_floor_static"]["strain"]) / math.log(4.0 / 3.2)
    out["strain_exponent_t"] = round(t_exp, 3)
    for k in ("408_floor", "408_stiff", "600_floor", "600_stiff"):
        s3, s4 = D[f"t3.2_{k}_static"], D[f"t4.0_{k}_static"]
        dyn = max((v["F_max_N"] for kk, v in D.items() if kk.startswith(f"t4.0_{k}_") and "static" not in kk), default=s4["F_max_N"])
        dyn_s = max((v["strain"] for kk, v in D.items() if kk.startswith(f"t4.0_{k}_") and "static" not in kk), default=s4["strain"])
        f = max(dyn, s4["F_max_N"]) / R["rows"][k]["F_N"]
        L = R["loads"][k]
        lim = 0.40 if k.startswith("408") else 0.60
        strain = max(s4["strain"], dyn_s)
        strain_tol = strain * (4.0 / 3.9) ** (-t_exp)
        out["rows"][k] = {
            "F_N_static_law": s4["F_max_N"], "F_N_dynamic_max": dyn, "force_ratio_vs_7075C": round(f, 3),
            "strain": round(strain, 4), "strain_limit": lim, "strain_margin_pct": round(100 * (1 - strain / lim), 1),
            "strain_at_t3.9": round(strain_tol, 4), "strain_margin_tol_pct": round(100 * (1 - strain_tol / lim), 1),
            "deepest_deg": s4["deepest_deg"], "margin_to_leg_reach_deg": round(s4["deepest_deg"] + 48.5, 2),
            "margin_to_leg_reach_tol_deg": round(s4["deepest_deg"] + 48.5 - math.degrees(0.276 / 10.0), 2),
            "needle_s0": round(L["needle_s0"] / f, 2), "axle_MPa": round(L["axle_MPa"] * f, 1),
            "axle_limit": 700.0 if k.startswith("408") else 1200.0,
            "cheek_lug_with_fretting_MPa": round(L["cheek_lug_with_fretting_MPa"] * f, 1),
            "cheek_lug_limit": 334.0 if k.startswith("408") else 460.0,
            "lock_hole_edge_MPa": round(L["lock_hole_edge_fatigue_MPa"] * f, 1),
            "trigger_pivot_radial_N": round(max(dyn, s4["F_max_N"]), 1),
            "trigger_pivot_pin_bending_MPa": round((444.0 if k.startswith("408") else 596.0) * max(dyn, s4["F_max_N"]) /
                                                   R["rows"][k.split("_")[0] + "_stiff"]["F_N"], 1),
            "trigger_pivot_pin_limit": 992.0 if k.startswith("408") else 1300.0,
            "plate_hole_bearing_MPa_t2": round(max(dyn, s4["F_max_N"]) / 2 / (3.0 * 2.0), 1)}
    cl = HK["clearance_mm"]
    out["clearance_nominal_mm"] = cl
    out["clearance_wide_worst_mm"] = {k: round(v - 0.276, 3) for k, v in cl.items() if not k.startswith("bush_S3_before")}
    (HERE / "hand_rows.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
