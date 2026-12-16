"""SEAR-BUSH: hand checks of the stock-bush roller in the cheek fork, both layouts, against today's Ø6 tire.

Layouts (the latch twin sees the same 2D geometry for both: OD 7 at the same axle position):
  L1 (compared, every hardened part as bought): DIN 179 A 4 x 7 x 8 drill bush uncut; 9 x ISO 3096 Ø1 x 7.8 needles
     (NRA-1X7.80); the two 1.75 sear cheeks are the fork, pocketed 0.70 deep on their inner faces round the axle
     (1.05 left) so that the 8.0 bush fits between them; Ø2 axle rough cut from the P11 stock.
  L2 (chosen, one garage cut: handoff decision 1): the same bush cut to 6.0 +-0.1; 9 x Ø1 x 5.8 needles (NRA-1X5.80);
     full 1.75 cheeks with an M2 washer (0.3) on each side as keeper; Ø2 axle from P11.
Today's column is computed in the same models at the twin's own today row (od6, rest -0.33).
Checks: y-stack and end plays; needle static safety (ISO 76, nominal overlap as today's 4.6) and needle contact; the
roller on the 7075 release block (TRIG-NOBLOCK model: aligned, 1.3 and 2.0 mrad); axle bending (stress, fatigue at
R = 0, deflection); the cheek tails and lugs that now carry the roller; the extra axle-centre compliance against
today's fork, which the latch twin adds (bush_twin.L2_EXTRA_517 was computed for L2; each layout's difference is
reported here and turned into a break correction with the twin's own v-sensitivity).
Loads N_st: latch twin rows of the chosen design (docs/sear_bush/bush_twin.json, simulated). Everything else here is a
hand calculation with handbook/assumed data.

    python docs/sear_bush/hand_checks.py [design] [rest]   -> docs/sear_bush/hand_checks.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_noblock"))
import noblock as NB  # noqa: E402  (TRIG-NOBLOCK contact model, materials and limits)
sys.path.insert(0, str(ROOT / "docs" / "fe" / "trig"))
import loads as LOADS  # noqa: E402  (trigger allowables: pin_static, pin_fatigue, sear_Sy)

E_ST, NU = 210000.0, 0.30
ES_SS = 1.0 / (2 * (1 - NU ** 2) / E_ST)            # steel on steel, 115 385 MPa
S = np.array([-195.4327, 9.5901])                   # sear pivot, latch pose, frame B
P6 = np.array([-201.8642, 0.6512])                  # today's Ø6 axle (CAD-D2)
P_B2 = np.array([-202.3461, 0.7846])                # SEAR-BEARING B2 axle (OD 7, contact kept)
D_LINE = (P_B2 - P6) / np.linalg.norm(P_B2 - P6)    # force line at the roller, away from the block
F_ROLLER_DIR = np.array([-0.9678, 0.2518])          # force of the block on the roller (twin fn_st_B, reversed)
DW, DPW, Z = 1.0, 3.0, 9                            # needle Ø, pitch Ø (axle 2 + needle 1), count
BOSS_R, LUG_R = 3.05, 2.5                           # pivot boss (CAD-D2); lug about the axle (roller R - 1.0)
SEAR_W = 10.5                                       # 1.75 + 7.0 + 1.75 (frame plates' inner faces at +-5.5)
POCKET_R = 3.8                                      # pocket / centre-plate cut radius about the axle (bush R 3.5 + 0.3)
SY_4140 = 655.0                                     # sear plates, 4140 Q&T assumed (loads.ALLOWABLES sear_Sy)
DVDEG = 2.1                                         # twin: break per mm of axle along the force line (b2 rows, deg/mm)
Q_RATIO = 194.0 / 380.3                             # heaviest needle / N_st (TRIG-FIX)
NST_TODAY = {"600": 380.3}                          # today's N_st at 600 N mu 0.30 (TRIG-FIX); __main__ puts in the
                                                    # twin's own today row (od6, rest -0.33), the new design's model
BLOCK_W, BLOCK_EDGE = 7.0, 0.2                      # release block width; its face edges broken 0.2 (assumed, check CAD)

TODAY = {"name": "today (CAD-D2)", "bush": 5.0, "bush_tol": 0.0, "gap": 5.2, "gap_tol": 0.0, "washer": 0.0,
         "needle": 4.8, "needle_tol": 0.05, "span": 6.1, "edge": 0.3, "R": 3.0}
LAYOUTS = {
    "L1": {"name": "L1 as bought: 4x7x8 bush uncut, cheeks pocketed to 1.05", "bush": 8.0, "bush_tol": 0.1,
           "gap": SEAR_W - 2 * 1.05, "gap_tol": 0.1, "washer": 0.0, "needle": 7.8, "needle_tol": 0.22,
           "t_tail": 1.05, "t_full": 1.75, "span": SEAR_W - 2 * 1.05 + 1.05, "edge": 0.3, "R": 3.5,
           "axle_len": 10.2, "axle_tol": 0.2},
    "L2": {"name": "L2 one cut: bush cut to 6.0, M2 washers, full 1.75 cheeks", "bush": 6.0, "bush_tol": 0.1,
           "gap": 7.0, "gap_tol": 0.05, "washer": 0.3, "washer_tol": 0.05, "needle": 5.8, "needle_tol": 0.18,
           "t_tail": 1.75, "t_full": 1.75, "span": 7.0 + 1.75, "edge": 0.3, "R": 3.5,
           "axle_len": 10.3, "axle_tol": 0.1},
}


def c0_iso76(Lwe):
    """ISO 76 basic static radial load rating of a full-complement needle set (contact angle 0)."""
    return 44.0 * (1 - DW / DPW) * Z * Lwe * DW


def hertz_line(Q, L, R, es):
    return math.sqrt(Q / L * es / (math.pi * R))


def ss_partial_udl(P, L, b, d=2.0, E=E_ST):
    """Simply supported span L, load P spread over the central length b: max moment, stress and mid deflection."""
    I = math.pi * d ** 4 / 64.0
    M = P / 2.0 * (L / 2.0 - b / 4.0)
    defl = P * (8 * L ** 3 - 4 * L * b ** 2 + b ** 3) / (384.0 * E * I)
    return M, 32.0 * M / (math.pi * d ** 3), defl


def geometry(v_design):
    P = P_B2 + v_design * D_LINE
    arm = P - S
    Larm = float(np.linalg.norm(arm))
    ua = arm / Larm
    perp = np.array([ua[1], -ua[0]])
    return P, Larm, ua, perp, float(F_ROLLER_DIR @ perp), float(F_ROLLER_DIR @ ua)


def lwe(L):
    """Needle-to-bore overlap (today's convention: 5.0 + 4.8 - 5.2 = 4.6), nominal and at the tolerance ends."""
    gap = L["gap"] - 2 * L["washer"]
    nom = min(L["needle"], L["bush"], L["bush"] + L["needle"] - gap)
    gap_max = L["gap"] + L["gap_tol"] - 2 * (L["washer"] - L.get("washer_tol", 0.0))
    lo = min(L["needle"] - L["needle_tol"], L["bush"] - L["bush_tol"],
             L["bush"] - L["bush_tol"] + L["needle"] - L["needle_tol"] - gap_max)
    return nom, lo


def tail_compliance(F, L, v_design):
    """Two cheek tails as tapered cantilevers from the boss edge to the axle, under F/2 each (perpendicular part);
    thickness t_tail inside the pocket radius, t_full outside."""
    _, Larm, _, perp, fperp, _ = geometry(v_design)
    xs = np.linspace(0.0, Larm - BOSS_R, 800)            # x from the axle towards the boss edge
    h = 2 * (LUG_R + (BOSS_R - LUG_R) * xs / Larm)
    t = np.where(xs < POCKET_R, L["t_tail"], L["t_full"])
    I = t * h ** 3 / 12.0
    Fp = F / 2.0 * abs(fperp)
    d = float(np.trapezoid(Fp * xs * xs / (E_ST * I), xs))
    return d * (perp if fperp > 0 else -perp)


def layout_checks(key, nst, v_design):
    L = LAYOUTS[key]
    o = {"name": L["name"]}
    # ---------------- fit
    gap_in = (L["gap"] - L["gap_tol"] - 2 * (L["washer"] + L.get("washer_tol", 0.0)),
              L["gap"] + L["gap_tol"] - 2 * (L["washer"] - L.get("washer_tol", 0.0)))
    support = min(L["t_tail"], (L["axle_len"] - L["axle_tol"] - L["gap"] - L["gap_tol"]) / 2)
    o["fit"] = {"cheek_gap_mm": [round(L["gap"] - L["gap_tol"], 3), round(L["gap"] + L["gap_tol"], 3)],
                "bush_mm": [L["bush"] - L["bush_tol"], L["bush"] + L["bush_tol"]],
                "bush_end_play_mm": [round(gap_in[0] - L["bush"] - L["bush_tol"], 3),
                                     round(gap_in[1] - L["bush"] + L["bush_tol"], 3)],
                "needle_end_play_mm": [round(gap_in[0] - L["needle"], 3),
                                       round(gap_in[1] - L["needle"] + L["needle_tol"], 3)],
                "needle_end_play_today_mm": 0.4,
                "axle_mm": [L["axle_len"] - L["axle_tol"], L["axle_len"] + L["axle_tol"]],
                "axle_inside_sear_faces": L["axle_len"] + L["axle_tol"] <= SEAR_W,
                "axle_support_per_cheek_min_mm": round(support, 3),
                "bush_width_vs_block_7.0": ("overhangs the block by up to %.2f a side: trigger cheeks need a relief"
                                            % ((L["bush"] + L["bush_tol"] - BLOCK_W) / 2 + o_play(gap_in, L) / 2)
                                            if L["bush"] + L["bush_tol"] > BLOCK_W else "inside the block width")}
    # ---------------- needles
    Lnom, Llo = lwe(L)
    Lt, _ = lwe(TODAY)
    q600 = nst["600"] * Q_RATIO
    Rin, Rout = 1 / (1 / 0.5 + 1 / 1.0), 1 / (1 / 0.5 - 1 / 2.0)
    o["needles"] = {"Lwe_nominal_mm": round(Lnom, 3), "Lwe_tol_min_mm": round(Llo, 3), "Lwe_today_mm": round(Lt, 3),
                    "C0_N": round(c0_iso76(Lnom), 1), "C0_today_N": round(c0_iso76(Lt), 1),
                    "s0_600": round(c0_iso76(Lnom) / nst["600"], 3),
                    "s0_600_at_tol_min": round(c0_iso76(Llo) / nst["600"], 3),
                    "s0_600_today": round(c0_iso76(Lt) / NST_TODAY["600"], 3),
                    "Q_max_600_N": round(q600, 1),
                    "p0_needle_on_axle_600_MPa": round(hertz_line(q600, Lnom, Rin, ES_SS)),
                    "p0_needle_on_axle_600_today_MPa": round(hertz_line(NST_TODAY["600"] * Q_RATIO, Lt, Rin, ES_SS)),
                    "p0_needle_in_bore_600_MPa": round(hertz_line(q600, Lnom, Rout, ES_SS))}
    # ---------------- roller on the 7075 release block (TRIG-NOBLOCK)
    Reff = L["R"] * 6.0 / (L["R"] + 6.0)
    L_blk = min(L["bush"] - L["bush_tol"] - 2 * L["edge"], BLOCK_W - 2 * BLOCK_EDGE)
    o["block"] = {"contact_L_mm": round(L_blk, 3), "R_eff_mm": round(Reff, 4),
                  "contact_ends_on": ("block face edges (bush overhangs)" if L["bush"] - L["bush_tol"] > BLOCK_W
                                      else "bush edges (as today)"),
                  "p0_MPa": {c: {f"{m:.1f}mrad": round(NB.misaligned(nst[c], L_blk, Reff, m / 1000.0, NB.ES_SA))
                                 for m in (0.0, 1.3, 2.0)} for c in ("600", "517", "331")},
                  "hole_offset_0.02mm_tilt_mrad": round(0.02 / L["span"] * 1000, 2)}
    # ---------------- axle bending (project allowables, docs/fe/trig/loads.py: pin_static at 600 N, pin_fatigue at
    # the real load, 408 N)
    ax = {}
    for c in ("600", "517", "408"):
        M, sig, dfl = ss_partial_udl(nst[c], L["span"], Lnom)
        ax[c] = {"M_Nmm": round(M, 1), "sigma_MPa": round(sig), "defl_mid_um": round(dfl * 1000, 1)}
    o["axle"] = {"span_mm": round(L["span"], 3), "load_length_mm": round(Lnom, 3), "by_case": ax,
                 "u_static_600": round(ax["600"]["sigma_MPa"] / LOADS.ALLOWABLES["pin_static"], 3),
                 "u_fatigue_408": round(ax["408"]["sigma_MPa"] / LOADS.ALLOWABLES["pin_fatigue"], 3),
                 "model": "simply supported on the cheek mid-planes, load spread over the needle length (conservative: "
                          "the axle is retained in reamed holes)"}
    # ---------------- cheek tails (each carries N_st / 2)
    _, Larm, _, _, fperp, fpar = geometry(v_design)
    tails = {}
    for c in ("600", "517"):
        F1 = nst[c] / 2.0
        secs = {}
        for tag, x, t in (("pocket_edge", POCKET_R, L["t_tail"]), ("boss_edge", Larm - BOSS_R, L["t_full"])):
            h = 2 * (LUG_R + (BOSS_R - LUG_R) * x / Larm)
            sig = 6 * F1 * abs(fperp) * x / (t * h ** 2) + F1 * abs(fpar) / (t * h)
            secs[tag] = {"x_from_axle_mm": round(x, 3), "t_mm": t, "h_mm": round(h, 3), "sigma_MPa": round(sig, 1),
                         "u_vs_Sy_4140": round(sig / SY_4140, 3)}
        lig = LUG_R - 1.0
        tails[c] = {"F_per_cheek_N": round(F1, 1), "sections": secs,
                    "lug_shear_out_MPa": round(F1 / (2 * lig * L["t_tail"]), 1),
                    "hole_bearing_MPa": round(F1 / (2.0 * support), 1)}
    o["cheek_tails"] = tails
    # ---------------- extra axle-centre compliance at 517 N against today's fork (today's tail taken as rigid)
    F = nst["517"]
    d_ax = ss_partial_udl(F, L["span"], Lnom)[2] - ss_partial_udl(F, TODAY["span"], Lt)[2]
    vec = d_ax * F_ROLLER_DIR + tail_compliance(F, L, v_design)
    o["compliance_517"] = {"axle_bending_extra_um": round(d_ax * 1000, 2),
                           "vector_B_mm": [round(float(vec[0]), 5), round(float(vec[1]), 5)],
                           "along_force_line_um": round(float(vec @ D_LINE) * 1000, 2)}
    return o


def o_play(gap_in, L):
    return gap_in[1] - (L["bush"] - L["bush_tol"])


def main(nst: dict, v_design: float, out_path: Path = HERE / "hand_checks.json"):
    """nst: {'600','517','408','331'} -> N_st at mu 0.30 from the twin rows of the chosen design."""
    sys.path.insert(0, str(HERE))
    import bush_twin as BT
    out = {"provenance": "hand calculations (assumed handbook data and limits); N_st from the latch twin (simulated)",
           "N_st_N": nst, "N_st_today_600_N": NST_TODAY["600"], "v_design_mm": v_design,
           "limits": {"block_shakedown_MPa": round(NB.P_SHAKE), "block_first_yield_MPa": round(NB.P_YIELD),
                      "needle_s0_today": round(c0_iso76(4.6) / NST_TODAY["600"], 3),
                      "pin_static_MPa": LOADS.ALLOWABLES["pin_static"], "pin_fatigue_MPa": LOADS.ALLOWABLES["pin_fatigue"],
                      "sear_Sy_4140_assumed_MPa": SY_4140},
           "today_block_p0_600_MPa": {f"{m:.1f}mrad": round(NB.misaligned(NST_TODAY["600"], 4.4, 2.0, m / 1000.0, NB.ES_SA))
                                      for m in (0.0, 1.3, 2.0)},
           "today_axle_600": {"sigma_MPa": round(ss_partial_udl(NST_TODAY["600"], 6.1, 4.6)[1]),
                              "u_static_600": round(ss_partial_udl(NST_TODAY["600"], 6.1, 4.6)[1] / LOADS.ALLOWABLES["pin_static"], 3),
                              "defl_um": round(ss_partial_udl(NST_TODAY["600"], 6.1, 4.6)[2] * 1000, 1)},
           "today_axle_408_sigma_MPa": (round(ss_partial_udl(NST_TODAY["408"], 6.1, 4.6)[1]) if "408" in NST_TODAY else None),
           "layouts": {k: layout_checks(k, nst, v_design) for k in LAYOUTS}}
    twin_extra = np.array(BT.L2_EXTRA_517)
    for k in LAYOUTS:
        c = out["layouts"][k]["compliance_517"]
        dv = float((np.array(c["vector_B_mm"]) - twin_extra) @ D_LINE)
        c["twin_used_um_along_force_line"] = round(float(twin_extra @ D_LINE) * 1000, 2)
        c["difference_um"] = round(dv * 1000, 2)
        c["break_correction_deg"] = round(dv * DVDEG, 4)
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    dname = sys.argv[1] if len(sys.argv) > 1 else "l2_v-0.37_c2.0"
    rest = float(sys.argv[2]) if len(sys.argv) > 2 else -0.5
    sys.path.insert(0, str(HERE))
    import bush_twin as BT
    rows = json.loads((HERE / "bush_twin.json").read_text(encoding="utf-8"))["rows"]
    nst = {}
    keys = {"d600_mu030": "600", "d517_mu030": "517", "r408_mu030": "408", "r331_mu030": "331"}
    for r in rows:
        key = keys.get(r.get("load"))
        if key and r.get("mc") is None and r.get("design") == dname and r.get("rest") == rest:
            nst[key] = float(r["N_st"])
        if key and r.get("mc") is None and r.get("design") == "od6" and r.get("rest") == -0.33:
            NST_TODAY[key] = float(r["N_st"])      # today on the twin's own basis (same model as the new design)
    main(nst, BT.design(dname)["v"])
