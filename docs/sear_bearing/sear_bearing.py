"""SEAR-BEARING: can the sear roller (OD 6.000, width 5.00 in the sear's 5.2 fork slot, on a Ø2 x 7 axle) be a stock
miniature bearing? Hand calculations on maker data, against the roller force N_st from the latch.

Labels: N_st `simulated` (TRIG-FIX loads, docs/fe/trig/loads.py, quoted by docs/handoffs/TRIG-NOBLOCK.md §2.1);
maker ratings as published (sources in docs/handoffs/SEAR-BEARING.md); everything else `assumed` hand calculation.

    python docs/sear_bearing/sear_bearing.py      -> docs/sear_bearing/sear_bearing.json"""
import json, math
from pathlib import Path

# roller force at the sear-trigger contact (N), TRIG-NOBLOCK §2.1 (simulated)
CASES = {"600 N hard limit mu 0.30": 380.3, "517 N nominal mu 0.30": 327.5, "375 N real latched": 237.7}
# block contact model, TRIG-NOBLOCK / TRIG-CHK1 (assumed): roller R3 on the R6 face, steel on 7075-T6
E_STAR, R_EFF, P_SHAKE, P_YIELD = 59660.0, 2.0, 1162.0, 840.0
S0_MIN = 1.0   # ISO 76 static safety for a ball/needle bearing in normal service (assumed guideline; 0.5 = quiet,
               # low-accuracy duty only)

# (name, bore, OD, width, C (N), C0 (N), edge break r_s per side (mm), rows side by side, ball/roller dia, note)
CANDIDATES = [
    ("692ZZ (NSK 692ZZMC3)", 2.0, 6.0, 3.0, 365.0, 98.0, 0.1, 1, 1.2, "NSK catalogue Cr 365 / C0r 98 N"),
    ("692 open (NSK 692MC3)", 2.0, 6.0, 2.3, 365.0, 98.0, 0.1, 1, 1.2, "NSK catalogue Cr 365 / C0r 98 N"),
    ("2 x 692 open side by side", 2.0, 6.0, 4.6, 365.0 * 2 ** 0.7, 196.0, 0.1, 2, 1.2,
     "two NSK 692MC3; C0 x2, C x2^0.7 (ISO 281 pair rule)"),
    ("MR62ZZ", 2.0, 6.0, 2.5, 280.0, 80.0, 0.1, 1, None, "distributor data (Lily) 63 / 18 lbf"),
    ("MR63ZZ (Ø3 axle)", 3.0, 6.0, 2.5, 208.0, 74.0, 0.1, 1, None, "MISUMI table Cr 208 / C0r 74 N"),
]


def p0(n, length):
    """Peak Hertz pressure (MPa), line contact of length `length` mm, aligned."""
    return math.sqrt(n * E_STAR / (math.pi * R_EFF * length))


def needle_c0(z, dw, lwe, dpw):
    """ISO 76 static rating of a radial roller set, alpha 0: C0 = 44 (1 - Dw/Dpw) Z Lwe Dw."""
    return 44.0 * (1.0 - dw / dpw) * z * lwe * dw


def main():
    out = {"provenance": "hand calculation (assumed models) on maker ratings; N_st simulated (TRIG-FIX)",
           "cases_N_st": CASES, "limits": {"s0_min": S0_MIN, "p0_shakedown_MPa": P_SHAKE, "p0_first_yield_MPa": P_YIELD,
                                            "slot_mm": 5.2, "od_mm": 6.0}, "rows": []}
    ref_c0 = needle_c0(9, 1.0, 4.6, 3.0)
    rows = [{"name": "today: Ø6 x Ø4 x 5.0 tire on 9 Ø1 x 4.8 needles, Ø2 axle", "bore": 2.0, "od": 6.0, "width": 5.0,
             "C_N": None, "C0_N": round(ref_c0), "contact_mm": 4.4, "rows": 1, "dw": 1.0,
             "note": "ISO 76 C0, Lwe 4.6 (4.8 - 2 x 0.1 end relief, assumed)"}]
    for name, d, od, b, c, c0, rs, nrow, dw, note in CANDIDATES:
        rows.append({"name": name, "bore": d, "od": od, "width": b, "C_N": round(c), "C0_N": c0,
                     "contact_mm": round(b - 2 * rs * nrow, 2), "rows": nrow, "dw": dw, "note": note})
    rows.append({"name": "plain: DIN 179 A 3 x 6 x 8 bush cut to 5.0 on a Ø3 dowel", "bore": 3.0, "od": 6.0,
                 "width": 5.0, "C_N": None, "C0_N": None, "contact_mm": 4.4, "rows": 1, "dw": None,
                 "note": "no rolling elements: journal pressure checked instead (static, greased, 62 HRC on hardened)"})
    for r in rows:
        r["fits_slot"] = r["width"] <= 5.0 + 1e-9
        r["by_case"] = {}
        for k, n in CASES.items():
            row = {"p0_block_MPa": round(p0(n, r["contact_mm"])),
                   "p0_margin_to_shakedown": round(1 - p0(n, r["contact_mm"]) / P_SHAKE, 3)}
            if r["C0_N"]:
                s0 = r["C0_N"] / n
                row["s0"] = round(s0, 2)
                if r["dw"] and r["dw"] > 1.0:        # ball bearings: ISO 76 4200 MPa at C0, set ~ (P/C0)^2 1e-4 Dw
                    row["ball_contact_MPa"] = round(4200 * (n / r["C0_N"]) ** (1 / 3))
                    row["raceway_dent_um"] = round(1e-4 * r["dw"] * 1000 * (n / r["C0_N"]) ** 2, 2)
            if r["C0_N"] is None and r["bore"] == 3.0:
                row["journal_pressure_MPa"] = round(n / (3.0 * 5.0), 1)
            r["by_case"][k] = row
        g = r["by_case"]["600 N hard limit mu 0.30"]
        r["pass_static_600"] = (g.get("s0", 99) >= S0_MIN)
        r["pass_block_600"] = g["p0_block_MPa"] <= P_SHAKE
        r["pass_all_600"] = r["fits_slot"] and r["pass_static_600"] and r["pass_block_600"]
    out["rows"] = rows
    p = Path(__file__).resolve().parent / "sear_bearing.json"
    p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        g = r["by_case"]
        print(f'{r["name"]:62s} C0 {r["C0_N"]!s:>5} fit {r["fits_slot"]!s:5} '
              + " | ".join(f'{k[:4]} s0 {v.get("s0", "-")} p0 {v["p0_block_MPa"]} '
                           f'{v.get("ball_contact_MPa", "")} {v.get("raceway_dent_um", "")}' for k, v in g.items())
              + f'  PASS600 {r["pass_all_600"]}')


if __name__ == "__main__":
    main()
