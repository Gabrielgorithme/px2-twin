"""TRIG-NOBLOCK: Ø6 steel roller on a 7075-T6 face instead of the hardened release block (contact numbers).

Same Hertz line-contact and tilt model as TRIG-CHK1 / TRIG-FIX (docs/trigger_chk1/chk1.py `misaligned`, contact length
L_ST 4.4 mm = roller tire 5.0 - 2 x 0.3, R_eff 2.0 = roller R3 on the block face R6), with the composite modulus of
steel on 7075 instead of steel on steel. Loads N_st from docs/fe/trig/loads.py (TRIG-FIX run values, `simulated`);
the 375 N service row scales N_st linearly with the string force (517/600 ratio of N_st is 0.861 vs 0.862 of F).

    python docs/trigger_noblock/noblock.py      -> prints the tables, writes docs/trigger_noblock/noblock.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# materials (assumed, handbook): bearing-steel roller; 7075-T6 plate; O1 for the home-made block
E_ST, NU_ST = 210000.0, 0.30
E_AL, NU_AL = 71700.0, 0.33
SY_AL = 503.0                     # 7075-T6 yield (DESIGN_LOCK / loads.py ALLOWABLES al_Sy)
HV_AL, HV_BRG = 175.0, 700.0      # 7075-T6 ~150 HB ~175 HV; bearing steel 58-62 HRC ~650-750 HV

# limits, set before any number is computed (Johnson, Contact Mechanics, line contact):
#   first yield (Tresca, max shear 0.300 p0 at z 0.79 b): p0 = Sy / 0.60 = 1.67 Sy  -> no permanent dent at all
#   elastic shakedown, repeated rolling, frictionless (p0 = 4 k, k = Sy/sqrt 3): 2.31 Sy -> a dent forms in the
#   first loads, then stops growing (stable); above it the dent keeps growing (ratchets)
P_YIELD = 1.67 * SY_AL            # 840 MPa
P_SHAKE = 4.0 * SY_AL / math.sqrt(3.0)   # 1162 MPa
# cross-check: ISO 76 static rating of roller bearings, 4000 MPa line contact <-> permanent set 1e-4 x roller diameter,
# scaled by hardness to 7075 (assumed)
P_ISO_AL = 4000.0 * HV_AL / HV_BRG      # 1000 MPa
D_ROLLER = 6.0

L_ST, R_ROLLER, R_FACE = 4.4, 3.0, 6.0
R_EFF = R_ROLLER * R_FACE / (R_ROLLER + R_FACE)    # 2.0
TILTS_MRAD = (0.0, 1.3, 2.0)                       # 1.3: TRIG-FIX chain (pins bonded); 2.0 sensitivity
N_ST = {"600 N (hard limit), mu 0.30": 380.3, "517 N (nominal), mu 0.30": 327.5,
        "375 N (real latched, scaled)": 380.3 * 375.0 / 600.0}


def e_star(e1, n1, e2, n2):
    return 1.0 / ((1 - n1 ** 2) / e1 + (1 - n2 ** 2) / e2)


ES_SS = e_star(E_ST, NU_ST, E_ST, NU_ST)
ES_SA = e_star(E_ST, NU_ST, E_AL, NU_AL)


def misaligned(F, L, R, theta, es):
    """TRIG-CHK1's model (docs/trigger_chk1/chk1.py), modulus as an argument."""
    q = F / L
    if theta <= 0:
        return math.sqrt(q * es / (math.pi * R))
    b = math.sqrt(4 * q * R / (math.pi * es))
    kl = math.pi * es / (2 * math.log(4 * R / b) - 1)
    if theta * L <= 2 * q / kl:
        qm = q + kl * theta * L / 2
    else:
        qm = 2 * F / min(math.sqrt(2 * F / (kl * theta)), L)
    return math.sqrt(qm * es / (math.pi * R))


def half_width(F, L, R, es):
    return math.sqrt(4 * (F / L) * R / (math.pi * es))


def approach(F, L, es_parts, b):
    """Elastic approach of two cylinders (Johnson eq. 4.45 form): sum over bodies of 2q(1-nu^2)/(pi E) (ln(4R/b) - 1/2)."""
    q = F / L
    return sum(2 * q * c / math.pi * (math.log(4 * R / b) - 0.5) for c, R in es_parts)


def main():
    out = {"provenance": "loads simulated (TRIG-FIX runs); Hertz/tilt model, materials and limits assumed",
           "limits_MPa": {"first_yield_1.67Sy": round(P_YIELD, 1), "shakedown_2.31Sy": round(P_SHAKE, 1),
                          "iso76_hardness_scaled": round(P_ISO_AL, 1)},
           "E_star_MPa": {"steel_steel": round(ES_SS, 1), "steel_7075": round(ES_SA, 1)}, "rows": []}
    for lab, N in N_ST.items():
        row = {"case": lab, "N_st_N": round(N, 1)}
        for key, es in (("steel", ES_SS), ("7075", ES_SA)):
            row[key] = {f"{t:.1f}mrad": round(misaligned(N, L_ST, R_EFF, t * 1e-3, es), 0) for t in TILTS_MRAD}
            row[key]["b_mm"] = round(half_width(N, L_ST, R_EFF, es), 4)
        p0 = row["7075"]["0.0mrad"]
        p13 = row["7075"]["1.3mrad"]
        row["7075_margins_pct"] = {"aligned_vs_yield": round(100 * (P_YIELD - p0) / P_YIELD, 1),
                                   "aligned_vs_shakedown": round(100 * (P_SHAKE - p0) / P_SHAKE, 1),
                                   "1.3mrad_vs_shakedown": round(100 * (P_SHAKE - p13) / P_SHAKE, 1)}
        # elastic approach, roller + face, steel-on-steel vs steel-on-7075 (latched face recession equivalent)
        c_st, c_al = (1 - NU_ST ** 2) / E_ST, (1 - NU_AL ** 2) / E_AL
        b_ss, b_sa = row["steel"]["b_mm"], row["7075"]["b_mm"]
        d_ss = approach(N, L_ST, ((c_st, R_ROLLER), (c_st, R_FACE)), b_ss)
        d_sa = approach(N, L_ST, ((c_st, R_ROLLER), (c_al, R_FACE)), b_sa)
        row["approach_um"] = {"steel": round(1e3 * d_ss, 2), "7075": round(1e3 * d_sa, 2),
                              "extra": round(1e3 * (d_sa - d_ss), 2)}
        out["rows"].append(row)
    # run-in dent bound under the fixed (bonded-pin) tilt: the high end sinks until the line bears evenly
    out["tilt_runin_dent_um"] = {f"{t:.1f}mrad": round(1e3 * t * 1e-3 * L_ST / 2, 2) for t in TILTS_MRAD if t}
    out["iso76_set_at_limit_um"] = round(1e3 * 1e-4 * D_ROLLER, 2)
    # hardness a home-made steel block needs (steel on steel, 600 N, 1.3 mrad = TRIG-CHK1 run max 1893 MPa)
    p_st = 1893.0
    out["steel_block_Sy_needed_MPa"] = {"no_yield": round(p_st / 1.67, 0), "shakedown": round(p_st / 2.31, 0)}
    # R8 / R6 effect of a face recession (TRIG-CHK1 4a: block face -7.6 N/mm on the upper pull)
    out["R8_shift_N_per_um"] = 7.6e-3
    (HERE / "noblock.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
