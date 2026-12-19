"""SEAR-7075D: R3's stop as a time simulation: the sear's bush caught by the TPU liner on the trigger hook, with the
bush's own spin, the trigger free to turn about its pivot against the finger, and the liner's traction (Coulomb slip
while the bush spins up, rolling resistance once it rolls). Gives, per reel / load / liner thickness / trigger angle /
bush spin case: liner strain, stop force, deepest sear angle, and the drag pulse the finger feels (torque on the
trigger, its finger-equivalent force at the 29.1 mm arm, and how far the trigger is pushed forward).

Model (2D, frame B; twin angle signs: sear + closing, trigger + pull; a twin angle d is a B rotation by -d):
  - sear: rigid, I_s = 3.296e-7 kg m^2 (SEAR-7075C, 7075 plates + steel stock parts), arriving at the first-contact
    angle with the design energy (TRIG-STOPS2's 0.246 / 0.401 J x 1.004, SEAR-7075C), spring torque neglected (it
    adds < 1 % over the stop);
  - liner: a concave arc of radius R_s (trigger frame) about C_l (the trigger pivot, or offset by e for Carbon's 3B),
    t thick; normal force = SEAR-7075C's Winkler cylinder law F = 4/3 E W sqrt(2 R_eff) delta^1.5 / t, W = 5.6 mm;
  - bush: DIN 179 4x7 cut to 6.0, 1.22 g (steel), I_b about its axle = m (r_o^2 + r_i^2)/2 on needles (needle drag
    neglected); its spin is a state: traction = -mu_s F_n tanh(v_slip / 5 mm/s) while it slips, plus the rolling
    resistance moment mu_r F_n R_b on the bush (hysteresis of the rubber), so the liner carries mu_r F_n once rolling;
  - trigger: I_t = 9.40e-6 (TOY-TRIG-REF, CAD x densities) + the hook (this design, hand) about the pivot; the finger
    holds F_f at 29.1 mm in the pull sense, with an effective finger-tip mass m_f at that arm (assumed 0 / 5 g);
    starts at rest at th0 (3.2 .. 8 deg: the stop comes ~2 ms after the break, SEAR-7075C assumption).
Labels: geometry simulated (2D twin outlines); energies simulated (TRIG-STOPS2's release model) with an assumed inertia
scaling; TPU law and limits, mu_s, mu_r, finger force and finger mass assumed.

    python docs/sear_cad/stop_dyn.py      -> docs/sear_cad/stop_dyn.json (SEAR-CAD: constants from design_point.py)
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PS = np.array([-195.43266, 9.59015]) * 1e-3
PT = np.array([-215.89, 6.0]) * 1e-3
import design_point as DP  # noqa: E402  (SEAR-CAD A1)
AXLE0 = np.array(DP.AXLE) * 1e-3
I_S = 3.295948e-7
U = {"408": 0.2470, "600": 0.4026}        # J (SEAR-7075C design_energy_Nmm: 246 x 1.0041, 401 x 1.0041)
E_REEL = {"floor": 54.3e6, "stiff": 143.5e6}
R_B, R_IN, W = 3.5e-3, 2.0e-3, 5.6e-3
M_B = 7850.0 * math.pi * (R_B ** 2 - R_IN ** 2) * 6.0e-3
I_B = 0.5 * M_B * (R_B ** 2 + R_IN ** 2)
I_T0 = 9.40e-6
ARM_F = 29.1e-3
A_CONTACT = -34.0


def rot(p, deg, o):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    d = p - o
    return o + np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]])


def perp(v):
    return np.array([-v[1], v[0]])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def geometry(t_liner, e_off=0.0, axle=AXLE0, a_contact=A_CONTACT):
    """Liner surface radius R_s about C_l (trigger rest frame) so that the bush touches at a_contact with the trigger
    at TH_REF; e_off moves C_l perpendicular to PT->contact (Carbon 3B), sign + = the normal force passes on the pull
    side of the pivot (its torque pushes the trigger rearward, into the finger)."""
    c = rot(axle, -a_contact, PS)
    u = (c - PT) / np.linalg.norm(c - PT)
    C_l = PT + e_off * perp(u) * -1.0
    R_s = np.linalg.norm(c - C_l) + R_B
    return {"C_l": C_l, "R_s": R_s, "R_eff": 1.0 / (1.0 / R_B - 1.0 / R_s), "t": t_liner, "axle": axle}


def law(delta, Ec, g):
    return 4.0 / 3.0 * Ec * W * math.sqrt(2 * g["R_eff"]) * max(delta, 0.0) ** 1.5 / g["t"]


def simulate(g, load, reel, th0=5.0, spin="matched", mu_s=0.6, mu_r=0.045, F_f=15.0, m_f=0.0, I_hook=1.0e-6,
             dt=2.0e-7, t_end=4.0e-3):
    Ec = E_REEL[reel]
    I_t = I_T0 + I_hook + m_f * ARM_F ** 2
    a = math.radians(A_CONTACT + 0.02)       # rad, twin sign (opening negative)
    ad = -math.sqrt(2 * U[load] / I_S)
    th, thd = math.radians(th0), 0.0
    # bush spin (plot CCW, rad/s): 'matched' = rolling on the liner from the start, 'zero', 'reverse' = -matched
    c = rot(g["axle"], -math.degrees(a), PS)
    vc = -ad * perp(c - PS)                    # B-CCW rate = -twin rate
    Cl = rot(g["C_l"], -th0, PT)
    n = (c - Cl) / np.linalg.norm(c - Cl)
    tt = perp(n)
    w_match = -np.dot(vc, tt) / R_B           # rolling: v_c + w x (R_B n) has no tangential part
    wb = {"matched": w_match, "zero": 0.0, "reverse": -w_match}[spin]
    hist = []
    started, ended = False, False
    t = 0.0
    out = {"delta_max": 0.0, "F_max": 0.0, "a_deepest_deg": A_CONTACT, "M_trig": [], "imp_fwd": 0.0, "imp_rear": 0.0}
    th_min = th
    while t < t_end:
        c = rot(g["axle"], -math.degrees(a), PS)
        Cl = rot(g["C_l"], -math.degrees(th), PT)
        d = c - Cl
        dist = np.linalg.norm(d)
        n = d / dist
        tt = perp(n)
        delta = dist + R_B - g["R_s"]
        Fn = law(delta, Ec, g)
        vc = -ad * perp(c - PS)
        P = c + R_B * n
        v_bushP = vc + wb * perp(R_B * n)
        v_linP = -thd * perp(P - PT)
        vs = np.dot(v_bushP - v_linP, tt)
        # rolling resistance: moment on the bush opposing its rolling relative to the liner
        w_rel = wb - (-thd)
        M_rr = -mu_r * Fn * R_B * math.tanh(w_rel / 50.0) if Fn > 0 else 0.0
        # traction on the bush along tt, implicit stick/slip on the bush spin (the stiff DOF): the traction that brings
        # the slip to zero in this step, clipped to the Coulomb limit
        Ft_stick = -vs * I_B / (R_B ** 2 * dt) - M_rr / R_B
        Ft = max(-mu_s * Fn, min(mu_s * Fn, Ft_stick)) if Fn > 0 else 0.0
        F_bush = -Fn * n + Ft * tt
        tau_s = cross(c - PS, F_bush)                                     # B-CCW on the sear
        tau_b = cross(R_B * n, Ft * tt) + M_rr
        F_lin = -F_bush
        tau_t = cross(P - PT, F_lin)                                      # B-CCW on the trigger (= forward)
        add = -tau_s / I_S
        wbd = tau_b / I_B
        thdd = (-tau_t + F_f * ARM_F) / I_t
        if th <= math.radians(DP.TH_REST) and thdd < 0:                     # rest stop
            thdd, thd = 0.0, max(thd, 0.0)
        ad += add * dt
        a += ad * dt
        wb += wbd * dt
        thd += thdd * dt
        th += thd * dt
        th_min = min(th_min, th)
        if Fn > 0:
            started = True
            out["delta_max"] = max(out["delta_max"], delta)
            out["F_max"] = max(out["F_max"], Fn)
            out["a_deepest_deg"] = min(out["a_deepest_deg"], math.degrees(a))
            M_fwd = tau_t                                                 # + = pushes the trigger forward (against the finger)
            out["M_trig"].append((t, M_fwd, Fn, vs))
            if M_fwd > 0:
                out["imp_fwd"] += M_fwd * dt
            else:
                out["imp_rear"] -= M_fwd * dt
        elif started:
            ended = True
            break
        t += dt
    M = np.array(out.pop("M_trig"))
    T = M[:, 0]
    dur = T[-1] - T[0]
    win = max(1, int(1.0e-4 / dt))
    Mf = np.convolve(M[:, 1], np.ones(win) / win, mode="valid")
    slip_end = T[np.argmax(np.abs(M[:, 3]) < 0.02)] - T[0] if np.any(np.abs(M[:, 3]) < 0.02) else dur
    return {"strain": round(out["delta_max"] / g["t"], 4), "F_max_N": round(out["F_max"], 1),
            "deepest_deg": round(out["a_deepest_deg"], 2), "contact_ms": round(dur * 1e3, 3),
            "spin_slip_us": round(slip_end * 1e6, 1),
            "M_trig_fwd_peak_Nmm": round(1e3 * float(M[:, 1].max()), 1),
            "M_trig_rear_peak_Nmm": round(-1e3 * float(M[:, 1].min()), 1),
            "M_trig_fwd_peak_0p1ms_Nmm": round(1e3 * float(Mf.max()), 1),
            "finger_eq_peak_0p1ms_N": round(float(Mf.max()) / ARM_F, 1),
            "finger_eq_mean_N": round((out["imp_fwd"] - out["imp_rear"]) / dur / ARM_F, 1),
            "impulse_fwd_Nmms": round(1e6 * out["imp_fwd"], 2), "impulse_rear_Nmms": round(1e6 * out["imp_rear"], 2),
            "trigger_pushed_fwd_deg": round(math.degrees(math.radians(th0) - th_min), 3),
            "trigger_end_deg": round(math.degrees(th), 3), "trigger_end_rate_deg_ms": round(math.degrees(thd) * 1e-3, 3)}


def main():
    out = {"_labels": __doc__.split("Labels:")[1].split("\n\n")[0].strip(),
           "bush_mass_g": round(M_B * 1e3, 3), "I_bush_kg_m2": I_B, "cases": {}}
    # validation: SEAR-7075C's quasi-static rows (t 3.2, trigger held, no traction): strain 0.388/0.263/0.471/0.320
    for t_l in (3.2, 4.0, 4.5):
        g = geometry(t_l * 1e-3)
        for load in ("408", "600"):
            for reel in ("floor", "stiff"):
                k = f"t{t_l}_{load}_{reel}_static"
                out["cases"][k] = simulate(g, load, reel, mu_s=0.0, mu_r=0.0, F_f=0.0, I_hook=1e3)
    out["R_s_mm"] = {t: round(geometry(t * 1e-3)["R_s"] * 1e3, 3) for t in (3.2, 4.0, 4.5)}
    # drag pulse: liner 3.2 (SEAR-7075C) and the design thickness, trigger at 3.2 / 5 / 8 deg, spin cases, mu ranges
    for t_l in (3.2, 4.0):
        g = geometry(t_l * 1e-3)
        for load, reel in (("408", "stiff"), ("600", "stiff"), ("600", "floor")):
            for spin in ("matched", "zero", "reverse"):
                for mu_r in (0.02, 0.045, 0.07):
                    for th0 in (3.2, 8.0):
                        for m_f in (0.0, 0.005):
                            k = f"t{t_l}_{load}_{reel}_{spin}_mur{mu_r}_th{th0}_mf{int(m_f * 1e3)}"
                            out["cases"][k] = simulate(g, load, reel, th0=th0, spin=spin, mu_r=mu_r, m_f=m_f)
    # Carbon 3B: the liner arc's centre offset so the normal force passes e behind the pivot
    for e in (0.6e-3, 1.25e-3):
        g = geometry(4.0e-3, e_off=e)
        for reel in ("floor", "stiff"):
            for mu_r in (0.02, 0.07):
                k = f"3B_e{e * 1e3:.2f}_t4.0_600_{reel}_zero_mur{mu_r}_th5"
                out["cases"][k] = simulate(g, "600", reel, th0=5.0, spin="zero", mu_r=mu_r)
    (HERE / "stop_dyn.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in out["cases"].items():
        if "static" in k or ("mur0.045_th8.0_mf0" in k and "stiff" in k) or k.startswith("3B") or ("reverse" in k and "mur0.07_th3.2_mf0" in k):
            print(k, {q: v[q] for q in ("strain", "F_max_N", "deepest_deg", "contact_ms", "spin_slip_us", "M_trig_fwd_peak_Nmm",
                                        "finger_eq_peak_0p1ms_N", "finger_eq_mean_N", "impulse_fwd_Nmms", "impulse_rear_Nmms",
                                        "trigger_pushed_fwd_deg")})


if __name__ == "__main__":
    main()
