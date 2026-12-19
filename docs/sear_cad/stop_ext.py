"""SEAR-CAD A3: R3's stop beyond SEAR-7075D's stop_dyn (which ends at the end of contact): the rebound with liner
damping followed 10 ms (or to the next contact), a liner 2x stiffer than the stiff reel, the trigger anywhere from
the break (2.0 deg) to its over-travel (19.87 deg) at impact, and a fast pull (36 N held after the break): contact
position on the liner (trigger frame psi) against the channel and its lipless top.

Model: stop_dyn.py's (docs/sear_cad, constants from design_point.py: v -1.00, rest -1.55), plus
  - liner damping, Hunt-Crossley: F = F_el (1 + alpha d(delta)/dt), alpha = 3 (1 - e) / (2 v_in) (e: coefficient of
    restitution of the bush on the liner, assumed; low damping e 0.81 = 65 % energy return, loss factor ~0.22; high
    damping e 0.55 = 30 %, ~0.44; TPU 90-95A rebound resilience 30-65 %, assumed); e 1.0 = stop_dyn's elastic law;
  - after separation: sear spring closing torque M_SP (assumed 50 N mm, SEAR-BUSH's 43 N mm at the latch, more at
    the open rest), trigger free under the finger; the sear meets the open nut's flank at -31.07 deg (TRIG-HW: the
    sear rests on the open nut there) unless it falls back onto the liner first;
  - the hook's own inertia from hook.json's outline (7075, 10.5 mm thick, hand) in place of stop_dyn's 1e-6 kg m^2;
  - trigger stops at rest (-1.55) and over-travel (19.871).
Time from break to contact (for the fast pull): constant-torque estimate t = 2 Phi / omega_end, Phi = latch - (-34)
deg, omega_end = sqrt(2 U / I_s) (estimate); Carbon's 2 ms beside it (assumed).

    python docs/sear_cad/stop_ext.py     -> docs/sear_cad/stop_ext.json
Labels: simulated (2D time simulation) on assumed damping, spring torque, finger force/mass and TPU law; I_hook hand.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design_point as DP  # noqa: E402
import stop_dyn as SD  # noqa: E402

M_SP = 0.050           # N m, sear spring closing torque during the rebound (assumed)
RHO_T = 2810.0 * 10.5e-3   # kg/m^2: 7075 plate 10.5 mm (both halves), as SEAR-7075D's mass estimate


def hook_inertia():
    hk = json.loads((HERE / "hook.json").read_text())
    P = np.array(hk["outline_body_B"]) * 1e-3 - np.array(SD.PT)
    x, y = P[:, 0], P[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    A = 0.5 * cr.sum()
    J = (cr * (x * x + x * x1 + x1 * x1 + y * y + y * y1 + y1 * y1)).sum() / 12.0
    cx, cy = (cr * (x + x1)).sum() / (6 * A), (cr * (y + y1)).sum() / (6 * A)
    return abs(J) * RHO_T, abs(A) * RHO_T, (cx, cy), hk


def sim(g, load, reel, th0=3.2, thd0=0.0, F_f=15.0, m_f=0.0, e=1.0, Ec_scale=1.0, I_hook=1e-6, spin="matched",
        mu_s=0.6, mu_r=0.045, dt=2.0e-7, t_after=10.0e-3):
    Ec = SD.E_REEL[reel] * Ec_scale
    I_t = SD.I_T0 + I_hook + m_f * SD.ARM_F ** 2
    a = math.radians(SD.A_CONTACT + 0.02)
    ad = -math.sqrt(2 * SD.U[load] / SD.I_S)
    th, thd = math.radians(th0), math.radians(thd0)
    c = SD.rot(g["axle"], -math.degrees(a), SD.PS)
    vc = -ad * SD.perp(c - SD.PS)
    Cl = SD.rot(g["C_l"], -th0, SD.PT)
    n = (c - Cl) / np.linalg.norm(c - Cl)
    v_in = abs(np.dot(vc, n))
    alpha = 3 * (1 - e) / (2 * v_in) if e < 1 else 0.0
    w_match = -np.dot(vc, SD.perp(n)) / SD.R_B
    wb = {"matched": w_match, "zero": 0.0, "reverse": -w_match}[spin]
    t, started, t_sep, delta_prev = 0.0, False, None, 0.0
    o = {"F_max": 0.0, "delta_max": 0.0, "deepest": 0.0, "psi_min": 99.0, "psi_max": -99.0, "th_at_contact": th0,
         "th_max": th0, "th_min": th0, "contacts": 0}
    in_contact = False
    ad_in = ad
    th_rest, th_over = math.radians(DP.TH_REST), math.radians(DP.TH_OVER)
    while True:
        c = SD.rot(g["axle"], -math.degrees(a), SD.PS)
        Cl = SD.rot(g["C_l"], -math.degrees(th), SD.PT)
        d = c - Cl
        dist = np.linalg.norm(d)
        n = d / dist
        tt = SD.perp(n)
        delta = dist + SD.R_B - g["R_s"]
        ddel = (delta - delta_prev) / dt
        delta_prev = delta
        Fe = SD.law(delta, Ec, g) if delta > 0 else 0.0
        Fn = max(0.0, Fe * (1 + alpha * ddel)) if delta > 0 else 0.0
        vc = -ad * SD.perp(c - SD.PS)
        P = c + SD.R_B * n
        v_bushP = vc + wb * SD.perp(SD.R_B * n)
        v_linP = -thd * SD.perp(P - SD.PT)
        vs = np.dot(v_bushP - v_linP, tt)
        w_rel = wb + thd
        M_rr = -mu_r * Fn * SD.R_B * math.tanh(w_rel / 50.0) if Fn > 0 else 0.0
        Ft_stick = -vs * SD.I_B / (SD.R_B ** 2 * dt) - M_rr / SD.R_B
        Ft = max(-mu_s * Fn, min(mu_s * Fn, Ft_stick)) if Fn > 0 else 0.0
        F_bush = -Fn * n + Ft * tt
        tau_s = SD.cross(c - SD.PS, F_bush)
        tau_b = SD.cross(SD.R_B * n, Ft * tt) + M_rr
        tau_t = SD.cross(P - SD.PT, -F_bush)
        add = -tau_s / SD.I_S + (M_SP / SD.I_S if t_sep is not None else 0.0)
        thdd = (-tau_t + F_f * SD.ARM_F) / I_t
        if th <= th_rest and thdd < 0:
            thdd, thd = 0.0, max(thd, 0.0)
        if th >= th_over and thdd > 0:
            thdd, thd = 0.0, min(thd, 0.0)
        ad += add * dt
        a += ad * dt
        wb += tau_b / SD.I_B * dt
        thd += thdd * dt
        th += thd * dt
        if Fn > 0:
            if not in_contact:
                o["contacts"] += 1
                if o["contacts"] == 1:
                    o["th_at_contact"] = math.degrees(th)
            in_contact, started = True, True
            o["F_max"] = max(o["F_max"], Fn)
            o["delta_max"] = max(o["delta_max"], delta * 1e3)
            o["deepest"] = min(o["deepest"], math.degrees(a))
            psi = math.degrees(math.atan2(P[1] - SD.PT[1], P[0] - SD.PT[0])) + math.degrees(th)
            o["psi_min"], o["psi_max"] = min(o["psi_min"], psi), max(o["psi_max"], psi)
        elif in_contact:
            in_contact = False
            if t_sep is None:
                t_sep = t
                o["ad_out"] = ad
                o["e_eff"] = round(abs(ad / ad_in), 3)
                o["KE_sear_sep_mJ"] = round(0.5 * SD.I_S * ad ** 2 * 1e3, 2)
        o["th_max"], o["th_min"] = max(o["th_max"], math.degrees(th)), min(o["th_min"], math.degrees(th))
        if t_sep is not None and math.degrees(a) >= DP.A_OPEN_REST:
            o["meets"] = "open nut flank at -31.07 deg"
            o["t_after_sep_ms"] = round((t - t_sep) * 1e3, 3)
            o["KE_at_nut_mJ"] = round(0.5 * SD.I_S * ad ** 2 * 1e3, 2)
            o["omega_at_nut_rad_s"] = round(ad, 1)
            break
        if t_sep is not None and t - t_sep > t_after:
            o["meets"] = "nothing within 10 ms"
            break
        if t > 12e-3 and not started:
            o["meets"] = "no contact"
            break
        t += dt
    o["sear_at_end_deg"] = round(math.degrees(a), 2)
    o["trigger_end_deg"] = round(math.degrees(th), 2)
    return {k: (round(float(v), 3) if isinstance(v, float) else v) for k, v in o.items()}


def main():
    I_hook, m_hook, cg, hk = hook_inertia()
    g = SD.geometry(4.0e-3)
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "I_hook_kg_m2": I_hook, "m_hook_kg": round(m_hook, 5),
           "hook_cg_from_PT_mm": [round(1e3 * v, 2) for v in cg], "M_SP_Nm": M_SP,
           "channel_psi_deg": hk["psi_channel_deg"], "straight_floor_psi_deg": [hk["psi_channel_deg"][0] + 2.0, hk["psi_channel_deg"][1] - 2.0],
           "lipless_from_psi_deg": hk["cheek_band_rule"]["cheek_band_ends_at_psi_deg"], "cases": {}}
    C = out["cases"]
    # rebound: e 1.0 (stop_dyn), 0.81 (low damping), 0.55 (high damping); I_hook stop_dyn's 1e-6 and the hand value
    for load, reel in (("408", "floor"), ("408", "stiff"), ("600", "floor"), ("600", "stiff")):
        for e in (1.0, 0.81, 0.55):
            C[f"rebound_{load}_{reel}_e{e}"] = sim(g, load, reel, e=e, I_hook=I_hook)
        C[f"rebound_{load}_{reel}_e0.81_Ihook1e-6"] = sim(g, load, reel, e=0.81, I_hook=1e-6)
    # 2x stiff liner
    for load in ("408", "600"):
        for sc in (1.5, 1.67, 2.0):
            C[f"stiff{sc}x_{load}_e1.0"] = sim(g, load, "stiff", Ec_scale=sc, I_hook=I_hook)
    # trigger angle at impact (held by 15 N), 600 N stiff and floor
    for th0 in (2.0, 5.0, 8.0, 12.0, 16.0, 19.87):
        for reel in ("floor", "stiff"):
            C[f"th{th0}_600_{reel}"] = sim(g, "600", reel, th0=th0, e=0.81, I_hook=I_hook)
    # fast pull: 36 N held from the break (2.0 deg, at rest) for the break-to-contact time
    for load in ("408", "600"):
        om = math.sqrt(2 * SD.U[load] / SD.I_S)
        t_est = 2 * math.radians(DP.A_LATCH - SD.A_CONTACT) / om
        for t_c, lab in ((t_est, "est"), (2.0e-3, "2ms")):
            for m_f in (0.0, 0.005):
                I_t = SD.I_T0 + I_hook + m_f * SD.ARM_F ** 2
                acc = 36.0 * SD.ARM_F / I_t
                th0 = min(2.0 + math.degrees(0.5 * acc * t_c ** 2), DP.TH_OVER)
                thd0 = math.degrees(acc * t_c) if th0 < DP.TH_OVER else 0.0
                r = sim(g, load, "floor", th0=th0, thd0=thd0, F_f=36.0, m_f=m_f, e=0.81, I_hook=I_hook)
                r.update({"t_break_to_contact_ms": round(t_c * 1e3, 3), "th_at_impact_deg": round(th0, 2)})
                C[f"fastpull_{load}_floor_{lab}_mf{int(m_f * 1e3)}"] = r
    lo, hi = out["straight_floor_psi_deg"]
    out["psi_range_all_cases"] = [round(min(v["psi_min"] for v in C.values()), 2), round(max(v["psi_max"] for v in C.values()), 2)]
    out["psi_outside_straight_floor"] = {k: [v["psi_min"], v["psi_max"]] for k, v in C.items() if v["psi_max"] > hi or v["psi_min"] < lo}
    (HERE / "stop_ext.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in C.items():
        print(k, v, flush=True)
    print("I_hook", I_hook, "m", m_hook, "cg", cg, "psi range", out["psi_range_all_cases"], "straight floor", lo, hi)


if __name__ == "__main__":
    main()
