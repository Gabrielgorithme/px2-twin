"""BOW-PAPER hand checks: cam HK0608 (INA), CableKnob M6 tightening, LimbClampSpacer under the M4 preload.

Frame B units (mm, N, MPa). Loads are quoted from audited Run 2 results (`simulated`); catalogue and handbook
values are `assumed` and each one names its source. Writes bow_paper.json next to this file.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/bow_paper/bow_paper.py
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).parent
OUT = {"task": "BOW-PAPER", "units": "mm, N, MPa, N·m"}

# --------------------------------------------------------------------------------------------------------------
# Loads (simulated, audited)
# --------------------------------------------------------------------------------------------------------------
AXLE = {
    # case: (axle N per cam, source)
    "154 gr shot E35 b p2_sized": (1772.0, "DRY-LOADS stop table, 'none' row (154 gr axle 1772 N)"),
    "154 gr shot E37 c (scaled x37/40)": (2297.9 * 37 / 40, "AS-SIZE-FE 2297.9 N at E40 (c), scaled to the E37 design case"),
    "154 gr shot E40 c": (2297.9, "AS-SIZE-FE table 'Loads' (BAL-03 via TENS-OPT, setting c)"),
    "rear stop E40": (879.8, "AS-SIZE-FE (latched, upper bound)"),
    "dry fire b E35 EA 222.5": (3589.0, "DRY-LOADS established, true peak"),
    "dry fire C E40 EA 222.5": (4003.0, "DRY-LOADS / DRY-FIX, worst true peak"),
}

# --------------------------------------------------------------------------------------------------------------
# 1. HK0608 (INA HK0608-B, drawn cup, open ends): Fw 6, D 10, C 8
# --------------------------------------------------------------------------------------------------------------
C0R = 1650.0   # N, INA HK0608-B static rating (RS Components listing 137-1579 of the INA part; assumed, catalogue)
CR = 2030.0    # N, dynamic rating (same listing)
S0_REQ = 3.0   # Schaeffler's static safety asked for drawn cup needle roller bearings (assumed: catalogue rule)
P0_ISO = 4000.0  # MPa, ISO 76 contact pressure that defines C0 for roller bearings (raceway >= 670 HV)


def fH0(hv):
    """Static hardness factor for a raceway softer than 670 HV (assumed: the usual curve, (HV/670)^2 on the
    allowable load, i.e. the allowable Hertz pressure scales with HV; capped at 1)."""
    return min(1.0, (hv / 670.0) ** 2)


# ISO 8734 type A dowel: through-hardened 550-650 HV30 (assumed: standard's hardness band), Ra <= 0.8 um (standard),
# ground dowels usually 0.2-0.4 um; Ø6 m6 = +0.004 / +0.012.
PIN_HV = (550.0, 650.0)
bearing_rows = []
for case, (F, src) in AXLE.items():
    row = {"case": case, "axle_N": round(F, 1), "source": src,
           "S0_catalogue": round(C0R / F, 3),
           "S0_pin_550HV": round(C0R * fH0(PIN_HV[0]) / F, 3),
           "S0_pin_650HV": round(C0R * fH0(PIN_HV[1]) / F, 3),
           "p0_hertz_MPa": round(P0_ISO * math.sqrt(F / C0R)),   # p0 ~ sqrt(load) in line contact
           "brinell_at_this_load": F > C0R * fH0(PIN_HV[0])}
    bearing_rows.append(row)
# load that keeps S0 = 1 and S0 = 3 on the 550 HV pin
OUT["hk0608"] = {
    "C0r_N": C0R, "Cr_N": CR, "S0_required_schaeffler": S0_REQ,
    "pin_hardness_HV": PIN_HV, "fH0": [round(fH0(h), 3) for h in PIN_HV],
    "load_at_S0_1_on_550HV_pin_N": round(C0R * fH0(PIN_HV[0])),
    "load_at_S0_3_catalogue_N": round(C0R / S0_REQ),
    "rows": bearing_rows,
    "fit": {
        "Fw_ring_gauge_tol_um": [10, 28],  # inscribed circle of HK, Fw 6 (assumed: INA's F8-like band, after press-in into a gauge ring)
        "pin_m6_um": [4, 12],
        "pin_h6_um": [-8, 0],
        "clearance_m6_um": [10 - 12, 28 - 4],
        "clearance_h6_um": [10 - 0, 28 + 8],
        "housing": "INA asks N6 in steel; in light alloy a tighter bore (R6) so the thin cup is held over a hot/cold "
                   "range (assumed: Schaeffler drawn-cup mounting rules). Ø10 R6 = -0.016 / -0.025.",
    },
}

# Static checks of the parts round the bearing at the bearing's own loads (hand)
# cup in the 7075 bore: the cup is thin, so the hub bore carries the roller load: projected pressure, cos peak
for case in ("154 gr shot E40 c", "dry fire C E40 EA 222.5"):
    F = AXLE[case][0]
    p = 4 / math.pi * F / (10.0 * 8.0)
    OUT["hk0608"].setdefault("hub_bore_pressure", []).append(
        {"case": case, "p_MPa": round(p, 1), "margin_7075_503": round(503 / p, 2)})

# --------------------------------------------------------------------------------------------------------------
# 2. CableKnob M6 x 20 countersunk 10.9, through the Tensioner wing with a nut
# --------------------------------------------------------------------------------------------------------------
d, P_th, d2, d3 = 6.0, 1.0, 5.350, 4.773
As, A3 = 20.12, math.pi * d3 ** 2 / 4
W3 = math.pi * d3 ** 3 / 32           # bending section on the minor diameter (AS-SIZE-FE's)
Wp3 = math.pi * d3 ** 3 / 16
SY = 940.0                             # 10.9 Rp0.2 (ISO 898-1)
SY129 = 1100.0                         # 12.9
TS = {"154 gr E40 c": 1829.8, "154 gr E37 c (scaled)": 1829.8 * 37 / 40, "154 gr E40 b (FE-KNOB)": 1708.44,
      "dry fire C E40 (DRY-LOADS)": 3099.0, "dry fire EA300 (FE-KNOB)": 3443.0,
      "dry fire C E40 EA 270.2 (DRY-FIX)": 3342.8,
      # design case E37 (DESIGN_LOCK 12-14): DRY-FIX's worst corner scaled by E^0.58, the exponent of DRY-LOADS' own
      # b E35 -> b E40 pair at EA 222.5 (2749 -> 2971 N); linear scaling would give 3092 N (less conservative)
      "dry fire C E37 EA 270.2 (scaled E^0.58)": 3342.8 * (37 / 40) ** (math.log(2971 / 2749) / math.log(40 / 35))}
TS_DRY = "dry fire C E37 EA 270.2 (scaled E^0.58)"   # the dry fire the band is judged at
TS_SHOT = "154 gr E37 c (scaled)"                    # the shot the band is judged at
MU_TH = (0.10, 0.14)   # thread friction with medium threadlocker wet (assumed: Loctite 243 K ~0.17)
K_BAND = (0.16, 0.20)  # nut factor with the threadlocker wet (assumed; K 0.2 dry is AS-SIZE-FE's)


def screw_vm(P, Ts, arm, torsion=0.0):
    """AS-SIZE-FE's model: preload on As + bending of Ts over 'arm' on d3 + 4/3 peak shear, plus optional
    residual torsion (MPa)."""
    s = P / As + Ts * arm / W3
    tau = 4 / 3 * Ts / A3 + torsion
    return math.sqrt(s ** 2 + 3 * tau ** 2)


def residual_torsion(P, mu=0.12, keep=0.5):
    """Thread torque P (0.16 p + 0.58 d2 mu), half of it kept after the joint settles (VDI 2230 habit)."""
    return keep * P * (0.16 * P_th + 0.58 * d2 * mu) / Wp3


# minimum preload: the head stays seated on its cone through the shot. Frictionless cone: the cord pull wedges
# the head up by 4/pi x Ts (FE-KNOB's loose-screw load), so P_min = 4/pi Ts.
knob = {"model": "AS-SIZE-FE hand model (preload on As + bending on d3, arm 2.5 / 3.5 mm) plus a residual-torsion "
                 "sensitivity; head lift-off from FE-KNOB's cone wedge 4/pi Ts",
        "Ts_N": TS}
P_min = 4 / math.pi * TS["154 gr E40 c"]
knob["P_min_seated_N"] = round(P_min)
# the lock wants nothing broken in a dry fire: a lifted head (FE-KNOB loose case, 1256 MPa at Ts 1708.44 N) at the
# worst dry fire would be ~2350 MPa, so the head must stay seated there too: P_min = 4/pi x Ts(worst dry fire, E37)
P_min_dry = 4 / math.pi * TS[TS_DRY]
knob["P_min_seated_dry_fire_N"] = {k: round(4 / math.pi * v) for k, v in TS.items() if k.startswith("dry")}
knob["band_judged_at"] = {"dry fire": TS_DRY, "shot": TS_SHOT}


def p_max(Ts, arm, sy, torsion):
    lo, hi = 0.0, 20000.0
    for _ in range(60):
        m = (lo + hi) / 2
        t = residual_torsion(m) if torsion else 0.0
        if screw_vm(m, Ts, arm, t) < sy:
            lo = m
        else:
            hi = m
    return lo


pm = {}
for arm in (2.5, 3.5):
    for tor in (False, True):
        pm[f"arm {arm} torsion {'kept' if tor else 'none'} 10.9"] = round(p_max(TS["154 gr E40 c"], arm, SY, tor))
        pm[f"arm {arm} torsion {'kept' if tor else 'none'} 12.9"] = round(p_max(TS["154 gr E40 c"], arm, SY129, tor))
knob["P_max_for_margin_1_at_154gr_E40_N"] = pm

# Knob lip, 7075-T6 (AS-SIZE-FE established coefficients: 115 MPa/kN cable, rope wrap; 33 MPa/kN preload)
def lip(Ts, P):
    return 115.0 * Ts / 1000 + 33.0 * P / 1000


# chosen band: from head seated in the dry fire to the lower of (10.9 margin 1.0 at the E37 shot, arm 3.5, torsion
# kept) and (7075 knob lip under its tensile strength 572 MPa in the dry fire: the lip may mark, not break)
P_shot_max = p_max(TS[TS_SHOT], 3.5, SY, True)
P_lip_max = (572.0 - 115.0 * TS[TS_DRY] / 1000) / 0.033
knob["P_max_10.9_E37_shot_arm3.5_torsion_N"] = round(P_shot_max)
knob["P_max_lip_below_Su_in_dry_fire_N"] = round(P_lip_max)
P_LO, P_HI = P_min_dry, min(P_shot_max, P_lip_max)
T_LO = K_BAND[1] * P_LO * d / 1000     # the high K gives the least preload for a torque
T_HI = K_BAND[0] * P_HI * d / 1000
# spec: 5.0-5.6 N·m (nominal 5.3): K 0.20 at 5.0 gives 4.17 kN (seated in the E37 EA 270.2 dry fire needs 4.07 kN),
# K 0.16 at 5.6 gives 5.83 kN (under 6.20 kN lip cap and 6.34 kN shot cap). Was 3.5-4.5 (head lifted in a dry fire).
T_SPEC = (5.0, 5.6)
knob["band_preload_N"] = [P_LO, P_HI]
knob["K_band"] = K_BAND
knob["torque_band_Nm_exact"] = [round(T_LO, 2), round(T_HI, 2)]
knob["torque_spec_Nm"] = T_SPEC
pre_at_spec = [T_SPEC[0] / (K_BAND[1] * d) * 1000, T_SPEC[1] / (K_BAND[0] * d) * 1000]
knob["preload_at_spec_ends_N"] = [round(x) for x in pre_at_spec]
rows = []
for case, Ts in TS.items():
    for P in pre_at_spec:
        for arm in (2.5, 3.5):
            for grade, sy in (("10.9", SY), ("12.9", SY129)):
                v0 = screw_vm(P, Ts, arm)
                v1 = screw_vm(P, Ts, arm, residual_torsion(P))
                rows.append({"case": case, "Ts_N": round(Ts, 1), "P_N": round(P), "arm": arm, "grade": grade,
                             "vm_MPa": round(v0, 1), "margin": round(sy / v0, 3),
                             "vm_with_torsion_MPa": round(v1, 1), "margin_with_torsion": round(sy / v1, 3),
                             "head_seated": P >= 4 / math.pi * Ts,
                             "lip_7075_MPa": round(lip(Ts, P), 1), "lip_margin": round(503 / lip(Ts, P), 3)})
knob["rows"] = rows
# loose screw (FE-KNOB): 1256 MPa at 154 gr E40 b -> scale
knob["loose_fe_knob_MPa_per_N"] = 1256.0 / 1708.44
knob["loose_dry_fire_MPa_and_margin_10.9"] = {k: [round(1256.0 / 1708.44 * v), round(SY / (1256.0 / 1708.44 * v), 3)]
                                              for k, v in TS.items() if k.startswith("dry")}
# seated dry fire: the elastic vM peak passes yield (margin 0.68-0.74 in 10.9) but bending dominates on a round
# section (shape factor 1.70); plastic-collapse check of the minor section, M/Mp + (N/Np)^2 with the shear taken off
# the yield (von Mises reduction sqrt(1 - 3 (tau/sy)^2)), 10.9 at Rp0.2, arm 3.5, top of band (worst):
def collapse_factor(P, Ts, arm, sy):
    tau = Ts / A3                                   # mean shear for a plastic section
    sye = sy * math.sqrt(max(0.0, 1 - 3 * (tau / sy) ** 2))
    Mp, Np = d3 ** 3 / 6 * sye, A3 * sye
    lo, hi = 0.0, 5.0                               # load factor on Ts (preload kept)
    for _ in range(60):
        m = (lo + hi) / 2
        t2 = m * Ts / A3
        sye2 = sy * math.sqrt(max(1e-9, 1 - 3 * (t2 / sy) ** 2))
        u = m * Ts * arm / (d3 ** 3 / 6 * sye2) + (P / (A3 * sye2)) ** 2
        lo, hi = (m, hi) if u < 1 else (lo, m)
    return lo
knob["dry_fire_plastic_collapse_factor_on_Ts"] = {
    f"{c} | {g} P {round(P)} arm {a}": round(collapse_factor(P, TS[c], a, sy), 3)
    for c in (TS_DRY, "dry fire C E40 EA 270.2 (DRY-FIX)")
    for g, sy in (("10.9", SY), ("12.9", SY129)) for P in pre_at_spec for a in (2.5, 3.5)}
knob["old_spec_3.5_4.5_low_end_preload_N"] = round(3.5 / (K_BAND[1] * d) * 1000)
OUT["knob"] = knob

# --------------------------------------------------------------------------------------------------------------
# 3. LimbClampSpacer x4 (2 per side? -> one per clamp, 2 M4 per clamp) under the M4 clamp preload
# --------------------------------------------------------------------------------------------------------------
A_SP = 123.0      # mm², net face (CAD volume 628 mm³ / 5.10, CAD-GAB2), shared by 2 screws
T_SP = 5.10       # thickness
d4, As4, A_N4, d3_4 = 4.0, 8.78, 12.57, 3.141
A3_4 = math.pi * d3_4 ** 2 / 4
# bolt compliance (VDI 2230 style): free thread over the grip 10.1 + head 0.5d + engaged 0.5d + nut 0.4d
delta_b = (10.1 / As4 + 0.5 * d4 / A_N4 + 0.5 * d4 / A3_4 + 0.4 * d4 / A_N4) / 210000.0
MAT = {
    # name: (E0 MPa, short-term compressive yield MPa, sustained creep ratio band Ec/E0 at 23 °C, softening °C, source)
    "PLA printed": (3500.0, (50.0, 60.0), (0.25, 0.40), 55.0,
                    "assumed: printed PLA compressive yield 50-70 MPa, creep modulus 25-40 % of E at 1000 h near 1/3 "
                    "of strength, glass transition 55-60 °C (HDT 0.45 MPa ~ 55 °C)"),
    "POM-C black (machined stock)": (2800.0, (90.0, 100.0), (0.33, 0.50), 100.0,
                                     "assumed: POM-C compressive strength ~100 MPa (ISO 604), deformation under "
                                     "13.8 MPa 0.5-1 % in 24 h, creep modulus 1/3-1/2 of E long term, HDT 1.8 MPa ~100 °C"),
    "6061-T6 (original)": (69000.0, (276.0, 276.0), (1.0, 1.0), 150.0, "handbook"),
}
# external load that tries to open the spacer joint: the tension-wall exit force. AS-SIZE-FE: wall 3.0 at 154 gr
# E40 (c) 140 MPa / 0.231 MPa/N = 606 N; dry fire scales with the axle (4003 / 2297.9). Upper bound: all of it on
# the spacer edge, shared by the 2 screws.
F_EXIT_SHOT = 140.0 / 0.231
F_EXIT_DRY = F_EXIT_SHOT * 4003.0 / 2297.9
SEP = {"154 gr E40 c": F_EXIT_SHOT / 2, "dry fire C E40": F_EXIT_DRY / 2}
K4 = (0.16, 0.24)   # M4 dry / oily kit screws (assumed)
TORQUES = {"hand, L-key snug-to-firm (assumed 1.5-3.0)": (1.5, 3.0), "stated 1.0": (1.0, 1.0)}
sp = {"A_net_mm2": A_SP, "t_mm": T_SP, "bolt_compliance_mm_per_N": delta_b,
      "separation_force_per_screw_N_upper_bound": {k: round(v) for k, v in SEP.items()},
      "rows": []}
for tname, (tlo, thi) in TORQUES.items():
    Fmin = tlo / (K4[1] * d4) * 1000
    Fmax = thi / (K4[0] * d4) * 1000
    for mname, (E0, sy, cr, soft, src) in MAT.items():
        delta_s = T_SP / ((A_SP / 2) * E0)
        sig_max = 2 * Fmax / A_SP
        ratio_lo = (delta_b + delta_s) / (delta_b + delta_s / cr[0])
        ratio_hi = (delta_b + delta_s) / (delta_b + delta_s / cr[1])
        sp["rows"].append({
            "torque": tname, "material": mname, "preload_per_screw_N": [round(Fmin), round(Fmax)],
            "sigma_MPa": [round(2 * Fmin / A_SP, 1), round(sig_max, 1)],
            "yield_margin_worst": round(sy[0] / sig_max, 2),
            "preload_kept_after_creep": [round(ratio_lo, 2), round(ratio_hi, 2)],
            "residual_min_N": round(Fmin * ratio_lo),
            "residual_over_shot_separation": round(Fmin * ratio_lo / SEP["154 gr E40 c"], 2),
            "residual_over_dryfire_separation": round(Fmin * ratio_lo / SEP["dry fire C E40"], 2),
            "softening_C": soft, "source": src})
OUT["spacer"] = sp

(HERE / "bow_paper.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                     newline="\n")
print(json.dumps({"hk": bearing_rows, "fitc": OUT["hk0608"]["fit"], "hub": OUT["hk0608"]["hub_bore_pressure"],
                  "Pmin": knob["P_min_seated_N"], "Pmax": pm, "T": knob["torque_band_Nm_exact"], "Tspec": T_SPEC,
                  "pre": knob["preload_at_spec_ends_N"], "sep": sp["separation_force_per_screw_N_upper_bound"]},
                 indent=1, ensure_ascii=False))
for r in rows:
    print(r["case"], r["P_N"], r["arm"], r["grade"], r["margin"], r["margin_with_torsion"], r["head_seated"], r["lip_margin"])
for r in sp["rows"]:
    print(r)
