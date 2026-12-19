"""SEAR-CAD session 14 (Gabriel 12-19: "pick the most obvious simple option" on Amazon; coordinator pick a 98A TPU,
Fillamentum Flexfill TPU 98A as reference; if it fails, TPU 64D): today's sleeve (2.15 mm TPU under the tooth, keyed
pocket, nothing else moved) across a SOURCED 98A band and a 64D band, same law and rates as tpu95a_band.py.

1. Moduli (sourced where a sheet prints one, else derived and said so):
   Flexfill TPU 98A (Fillamentum TDS, DIN 53504, 200 mm/min): stress 12.1 MPa at 10 % and 22.1 MPa at 50 % elongation;
     no static modulus printed (only a dynamic storage modulus 444 MPa, ISO 6721, 20 degC: not a quasi-static E).
     Secant at 10 %: 121 MPa (derived from the sheet).
   Shore-to-modulus (Gent 1958, ASTM D2240 relation E = 0.0981(56+7.62336 S)/(0.137505(254-2.54 S)), sourced relation):
     98A 112.8 MPa, 95A 43.8 MPa. The 95A sheets read 26 MPa (D638), i.e. Gent x0.59 for printed 95A; the same factor
     on 98A gives 66.9 MPa.  98A band of E used: 67 (Gent scaled to the printed-95A sheets) - 121 (sheet secant 10 %).
   BASF Ultrafuse TPU 64D (TDS v1.1, ISO 527): Young's modulus 168 / 205 MPa (two build directions).
2. Spread on one reel (assumed, as tpu95a_band.py): temperature 10-35 degC x0.8-1.2, Z vs X-Y x0.85; bench 0b
   calibration E_c / E 0.93-1.38 (bench0b_calib.json, estimate).
3. Rows: TRIG-STOPS2's ring law at the 7075 energy (tpu95a_band.py), tooth / bore on the converged read-back rates
   (tooth3d_rb_R0.5_n8.json). Targets (Gabriel 12-19): strain <= 0.40 at 408 N, no bottoming at 600 N, tooth u <= 0.85.

    python docs/sear_cad/tpu98a_band.py   -> docs/sear_cad/tpu98a_band.json
Labels: sheet values sourced; Gent relation sourced, its 0.59 printed factor derived from the 95A sheets (estimate);
spread assumed; calibration estimate; forces / strain simulated (ring law); stresses hand on simulated FE rates.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tpu95a_band as B95  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "docs" / "sear_chk"))


def gent(s):
    return 0.0981 * (56 + 7.62336 * s) / (0.137505 * (254 - 2.54 * s))


SHEETS = {"Flexfill TPU 98A, Gent scaled to printed 95A sheets": 26.0 / gent(95) * gent(98),
          "Flexfill TPU 98A, sheet secant at 10 % (DIN 53504)": 12.1 / 0.10,
          "Ultrafuse TPU 64D low (ISO 527)": 168.0, "Ultrafuse TPU 64D high (ISO 527)": 205.0}
ES = (40.0, 45.6, 50.0, 54.3, 60.0, 70.0, 83.0, 100.0, 120.0, 140.0, 170.0, 200.0, 240.0, 280.0, 340.0)


def main():
    import sear_chk as SC
    rb = json.loads((HERE / "tooth3d_rb_R0.5_n8.json").read_text())["per_N_of_total_stop_force"]
    R = SC.S2.ring()
    Bd = [(SC.poly("cheek_m"), SC.G.W_CHEEK), (SC.poly("centre"), SC.G.W_CENTRE)]
    rows = []
    for E in ES:
        law = SC.S2.law(R, Bd, E)
        row = {"E_c_MPa": E}
        for ld in ("408.0", "600.0"):
            r = SC.S2.at_energy(law, SC.S2J["design_energy_J"][ld] * B95.F_E)
            d = dict(r)
            if r.get("F_N"):
                d["tooth_MPa"] = round(rb["tooth"] * r["F_N"], 1)
                d["u_tooth"] = round(rb["tooth"] * r["F_N"] / B95.LIM[ld]["tooth"], 3)
                d["u_bore"] = round(rb["bore"] * r["F_N"] / B95.LIM[ld]["bore"], 3)
            d["u_strain"] = round(r["strain"] / B95.LIM[ld]["strain"], 3)
            row[ld[:3]] = d
        rows.append(row)
        print(json.dumps(row), flush=True)
    CAL, TEMP, OR = B95.CAL, B95.TEMP, B95.ORIENT
    bands = {n: {"E_sheet_MPa": round(E, 1), "E_c_nominal_23C": round(E * CAL[1], 1),
                 "E_c_range_one_reel": [round(E * OR * TEMP[0] * CAL[0], 1), round(E * TEMP[1] * CAL[2], 1)]}
             for n, E in SHEETS.items()}
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "sources": {
        "Flexfill 98A": "https://www.materialpro3d.cz/user/documents/upload/datasheet_flexfill98a.pdf; "
                        "https://www.materialpro3d.cz/user/related_files/fillamentum_flexfill_92a__98a_-_technical_data_sheet.pdf",
        "Ultrafuse 64D": "https://cdn.shopify.com/s/files/1/0264/8791/4555/files/Ultrafuse_TPU_64D_TDS_EN_v1.1.pdf",
        "Gent": "A.N. Gent, Trans. IRI 34 (1958) 46; ASTM D2240 Shore A to Young's modulus relation"},
        "gent_MPa": {"95A": round(gent(95), 1), "98A": round(gent(98), 1)},
        "bands_E_c_MPa": bands, "rows": rows}
    (HERE / "tpu98a_band.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
