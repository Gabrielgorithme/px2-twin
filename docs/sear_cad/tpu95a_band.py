"""SEAR-CAD session 13 (Gabriel 12-19: design the sear stop for printed TPU 95A only): the stop rows across a SOURCED
95A band instead of the 54.3-143.5 MPa bench window.

1. Datasheet moduli of printed 95A (sourced, room temperature; the numbers as the sheets print them):
     Ultimaker TPU 95A     26 MPa tensile modulus, ASTM D638 (newer sheet: 67 +- 6 MPa by ASTM D3039, another method)
     NinjaTek Cheetah 95A  26 MPa tensile modulus, ASTM D638
     Bambu Lab TPU 95A     9.2 +- 0.4 MPa (X-Y), 7.8 +- 0.5 MPa (Z), ISO 527;  TPU 95A HF 9.8 +- 0.7 (X-Y)
   Spread on one reel (assumed, not sourced): temperature 10-35 degC x0.8-1.2 about 23 degC; Z against X-Y x0.85 (the
   Bambu ratio); infill 100 % (the sleeves are solid).
2. Bench test 0b's E_c against E: bench0b_calib.json (estimate, in-house linear FE): 0.93-1.15 x E at the 100 N
   reading (plane stress / plane strain), x1.0-1.2 for compression stiffening at 10-20 % (neo-Hookean): 0.93-1.38.
3. Stop rows at each E_c: TRIG-STOPS2's ring law on the CAD outline (sear_chk's law, as SEAR-CHK / SEAR-7075C), at the
   7075 sear's energy (x1.004 of TRIG-STOPS2's, SEAR-7075C routes.json), so the rows are the same as
   open_stop_zero_s10.json's at 54.3-143.5. Tooth and bore from the converged read-back FE rates
   (tooth3d_rb_R0.5_n8.json, 0.4592 / 0.3751 MPa/N), limits as before (assumed, SEAR-7075C).

    python docs/sear_cad/tpu95a_band.py   -> docs/sear_cad/tpu95a_band.json
Labels: datasheets sourced; spread factors assumed; calibration estimate; forces / strain simulated (ring law); stresses
hand on simulated FE rates.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "sear_chk"))

F_E = 1.0040437560960789        # 7075 energy / TRIG-STOPS2's (docs/sear_7075c/routes.json)
LIM = {"408.0": {"tooth": 369.8, "bore": 334.9, "strain": 0.40}, "600.0": {"tooth": 460.0, "bore": 460.0, "strain": 0.60}}
SHEETS = {"Ultimaker TPU 95A (ASTM D638)": 26.0, "NinjaTek Cheetah 95A (ASTM D638)": 26.0,
          "Bambu TPU 95A X-Y (ISO 527)": 9.2, "Bambu TPU 95A Z (ISO 527)": 7.8, "Bambu TPU 95A HF X-Y (ISO 527)": 9.8,
          "Ultimaker TPU 95A, newer sheet (ASTM D3039, other method)": 67.0}
CAL = (0.93, 1.15, 1.38)        # E_c / E: low, linear plane strain, high with stiffening (bench0b_calib.json)
TEMP, ORIENT = (0.8, 1.2), 0.85
ES = (8.0, 10.0, 12.0, 14.0, 17.0, 20.0, 25.0, 30.0, 36.0, 43.6, 50.0, 54.3, 65.0, 83.0, 100.0)


def main():
    import sear_chk as SC
    rb = json.loads((HERE / "tooth3d_rb_R0.5_n8.json").read_text())["per_N_of_total_stop_force"]
    R = SC.S2.ring()
    B = [(SC.poly("cheek_m"), SC.G.W_CHEEK), (SC.poly("centre"), SC.G.W_CENTRE)]
    rows = []
    for E in ES:
        law = SC.S2.law(R, B, E)
        row = {"E_c_MPa": E}
        for ld in ("408.0", "600.0"):
            r = SC.S2.at_energy(law, SC.S2J["design_energy_J"][ld] * F_E)
            d = dict(r)
            if r.get("F_N"):
                d["tooth_MPa"] = round(rb["tooth"] * r["F_N"], 1)
                d["u_tooth"] = round(rb["tooth"] * r["F_N"] / LIM[ld]["tooth"], 3)
                d["u_bore"] = round(rb["bore"] * r["F_N"] / LIM[ld]["bore"], 3)
            d["u_strain"] = round(r["strain"] / LIM[ld]["strain"], 3)
            row[ld[:3]] = d
        rows.append(row)
        print(json.dumps(row), flush=True)
    bands = {}
    for name, E in SHEETS.items():
        bands[name] = {"E_sheet_MPa": E, "E_c_nominal_23C": round(E * CAL[1], 1),
                       "E_c_range_one_reel": [round(E * ORIENT * TEMP[0] * CAL[0], 1), round(E * TEMP[1] * CAL[2], 1)]}
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "sources": {
        "Ultimaker": "https://www.matterhackers.com/r/0HMNp5 (TDS TPU 95A, D638 26 MPa); "
                     "https://cadxpert.pl/wp-content/uploads/2024/11/spec_Ultimaker-TPU95A-TDS.pdf (D3039 67 MPa)",
        "NinjaTek": "https://ninjatek.com/wp-content/uploads/Cheetah-TDS.pdf",
        "Bambu": "https://www.solidprint3d.co.uk/wp-content/uploads/2023/08/Bambu-TPU-95A_Technical-Data-Sheet.pdf; "
                 "https://store.bblcdn.eu/s8/default/16df21baf482453999b3dbb61cc110e7/Bambu_TPU_95A_HF_Technical_Data_Sheet.pdf"},
        "spread_assumed": {"temperature_10_35C": TEMP, "Z_vs_XY": ORIENT, "calibration_Ec_over_E": CAL},
        "bands_E_c_MPa": bands, "rows": rows}
    (HERE / "tpu95a_band.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
