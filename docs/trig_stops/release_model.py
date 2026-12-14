"""TRIG-STOPS: rigid-body release model of the latch (string point + nut + sear) with compliant open stops.

Bodies and coordinates (SI inside, mm / deg / N / J reported):
  x      string centre at the nut, displacement forward (+x B) from the latched seat; mass m_str + bolt
  theta  nut opening angle (twin deg sign, + = opening); inertia I_nut about the Ø3 pivot
  phi    sear opening angle (= -twin sear angle); inertia I_sear about its pivot
Contacts (unilateral penalty springs, stiff enough that the result no longer depends on them):
  string -> nut horn  : x <= g(theta)           (geom_tables.json, the Ø3 string at the CAD groove height)
  nut -> sear         : phi >= p(theta)          (the sear riding the nut's catch then its rim)
  nut open stop       : theta <= 51.61 deg, linear stop spring k_stop at the contact arm (6.46 mm)
  sear open stop      : phi <= 34.69 deg,  linear stop spring k_stop at the contact arm (5.33 mm)
Forces: the string pull at the nut, model A "stretch" F = max(0, F0 - k_str x) (BAL-03: the bow side lags by more
than 1 ms, so the string point only gets the string's own stretch; the string then goes slack), model B "rigid" F =
F0 held until the string clears the horn (TRIG-HW §7's assumption, an upper bound); the sear spring's closing torque
(TRIG-HW curve). Not modelled (all would lower the impact): friction at the nut-sear contact, pivots, string on the
horn; plate and pin damping; the trigger (it has left the sear at the break).
    python docs/trig_stops/release_model.py   -> docs/trig_stops/release_model.json
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GT = json.loads((HERE / "geom_tables.json").read_text(encoding="utf-8"))
HW = json.loads((ROOT / "docs" / "trigger_hw" / "trig_hw.json").read_text(encoding="utf-8"))
GRAIN_G = 0.06479891
D2R = math.pi / 180.0

# ------------------------------------------------------------------ inputs (labelled)
INPUTS = {
    "F0_N": {"real_331": 331.0, "real_408": 408.0, "proof_600": 600.0,
             "_label": "331 simulated (p2_pick BAL-03: 2 x Tp 178.5 N x ex 0.927 = twin latch F_string 328.3); "
                       "408 upper end of the real band (spec, simulated); 600 the latch hard limit (DESIGN_LOCK)"},
    "k_str_N_per_mm": {"value": 2 * 192.08 * 0.9274 ** 2,
                       "_label": "simulated: 2 k ex^2 at the latched state, k = 192.08 N/mm per primary half (string in series "
                                 "with its cable, EA 300 kN assumed, BAL-03 Fields), ex 0.9274"},
    "M_bow_g": {"value": 82.63, "_label": "simulated: BAL-03 referred bow mass mu at the latched beta (p2_pick, cam D drawn "
                "mass); the free-bow follow x_bow(t) from BAL-03 fits 75-85 g over 0.25-2.75 ms"},
    "m_str_g": {"value": 2.024, "_label": "simulated: BAL-01 primary-string term at the nock, latched s (BAL-03 tab_s)"},
    "bolts_gr": {"value": [0.0, 154.0, 400.0], "_label": "assumed: DESIGN_LOCK 2 bolts; 0 = dry fire (worst for the latch)"},
    "I_nut_kg_m2": {"value": 7.7e-6 * 6.625 * GT["nut_outline"]["area_mm2"] * GT["nut_outline"]["rg2_mm2"] * 1e-6,
                    "_label": "simulated from the frozen nut outline, D2 7.7 g/cm3, 6.625 wide, string slot not removed (upper)"},
    "I_sear_kg_m2": {"value": 5.56e-3 * GT["sear_outline"]["rg2_mm2"] * 1e-6,
                     "_label": "5.56 g (SEAR-7075, twin mesh 708 mm3 in 4140) x rg^2 of today's silhouette (uniform "
                               "thickness assumed, +-20 %)"},
    "sear_spring": {"_label": "TRIG-HW curve (assumed hand calc, docs/trigger_hw/trig_hw.json sear_spring.curve)"},
    "nut_stop": {"theta_deg": GT["nut_stop"]["theta_deg"], "arm_mm": GT["nut_stop"]["arm_mm"],
                 "_label": "TRIG-HW static stop angle; arm of the contact normal (geom_tables, simulated)"},
    "sear_stop": {"open_deg": GT["sear_stop"]["open_deg"], "arm_mm": GT["sear_stop"]["arm_mm"],
                  "_label": "TRIG-HW static stop angle; arm (geom_tables, simulated)"},
}

_gth = np.array(GT["string"]["theta_deg"]) * D2R
_gx = np.array(GT["string"]["dx_mm"]) * 1e-3
G = PchipInterpolator(_gth, _gx, extrapolate=True)
DG = G.derivative()
TH_CLEAR = GT["string"]["theta_clear_deg"] * D2R
_pth = np.array(GT["sear"]["theta_deg"]) * D2R
_pp = np.array(GT["sear"]["open_deg"]) * D2R
P = PchipInterpolator(_pth, _pp, extrapolate=True)
DP = P.derivative()
_cv = HW["sear_spring"]["curve"]
_sd = np.array([-c["sear_deg"] for c in _cv])[::-1] * D2R          # opening angle
_st = np.array([c["sear_closing_Nmm"] for c in _cv])[::-1] * 1e-3   # N m, closing
SEAR_T = PchipInterpolator(_sd, _st, extrapolate=True)

K_STRING_CONTACT = 5.0e6     # N/m  penalty, string on horn
K_NS_CONTACT = 5.0e7         # N/m  penalty at 5 mm on the sear -> torsional below
ZETA_CONTACT = 0.0           # light damping on the two drive contacts only (restitution about 0.85); stops undamped
H_TAB = 0.005 * D2R          # uniform table step (rad)
_TH = np.arange(0.0, 75.0 * D2R, H_TAB)
TG, TDG = G(np.minimum(_TH, TH_CLEAR)), DG(np.minimum(_TH, TH_CLEAR))
TP, TDP = P(np.minimum(_TH, 60.0 * D2R)), DP(np.minimum(_TH, 60.0 * D2R))
TP[_TH > 60.0 * D2R] = TP[_TH <= 60.0 * D2R][-1]
TDP[_TH > 60.0 * D2R] = 0.0
_PH = np.arange(-5.0 * D2R, 60.0 * D2R, H_TAB)
TSEAR = SEAR_T(_PH)


def _lk(tab, v, v0=0.0):
    i = int((v - v0) / H_TAB)
    i = 0 if i < 0 else (len(tab) - 2 if i > len(tab) - 2 else i)
    f = (v - v0) / H_TAB - i
    return tab[i] + f * (tab[i + 1] - tab[i])


def run(F0, bolt_gr, k_stop, model="bow", zeta=None, I_sear=None, I_nut=None, k_str=None, m_str=None, t_end=8e-3,
        k_stop_sear=None, dt=1e-7, stop_curve=None, curve_nut=None, curve_sear=None, nut_stop=None, sear_stop=None,
        e_stop=None):
    """One release. k_stop: linear stop stiffness at the contact (N/m) for both stops (k_stop_sear overrides the
    sear's). stop_curve: optional callable (pen_m -> force N) replacing the linear spring at both stops; curve_nut /
    curve_sear: the same per stop (they win over stop_curve). nut_stop = (theta_deg, arm_mm), sear_stop = (open_deg,
    arm_mm): stop angle and contact arm (default: TRIG-HW's pins, INPUTS). e_stop: restitution of the stops (the
    unloading force is e^2 times the loading force, so the stop gives back e^2 of the energy; None = elastic)."""
    I_n = I_nut or INPUTS["I_nut_kg_m2"]["value"]
    I_s = I_sear or INPUTS["I_sear_kg_m2"]["value"]
    ks = (k_str or INPUTS["k_str_N_per_mm"]["value"]) * 1e3
    m = (m_str or INPUTS["m_str_g"]["value"]) * 1e-3 + bolt_gr * GRAIN_G * 1e-3
    th_ns = (nut_stop[0] if nut_stop else INPUTS["nut_stop"]["theta_deg"]) * D2R
    a_ns = (nut_stop[1] if nut_stop else INPUTS["nut_stop"]["arm_mm"]) * 1e-3
    ph_ss = (sear_stop[0] if sear_stop else INPUTS["sear_stop"]["open_deg"]) * D2R
    a_ss = (sear_stop[1] if sear_stop else INPUTS["sear_stop"]["arm_mm"]) * 1e-3
    cn = curve_nut or stop_curve
    cs = curve_sear or stop_curve
    e2 = 1.0 if e_stop is None else e_stop ** 2
    kss = k_stop_sear or k_stop
    Kns = K_NS_CONTACT * (5e-3) ** 2
    zc = ZETA_CONTACT if zeta is None else zeta
    c_str = 2 * zc * math.sqrt(K_STRING_CONTACT * m)
    c_ns = 2 * zc * math.sqrt(Kns * I_s)
    rigid = model == "rigid"
    Mb = INPUTS["M_bow_g"]["value"] * 1e-3
    e0 = F0 / ks                      # string stretch at latch (m)
    st = {"xb": 0.0, "vb": 0.0}

    def stop_force(pen, k, curve=None):
        return curve(pen) if curve else k * pen

    x = F0 / K_STRING_CONTACT
    th = 0.0
    ph = _lk(TP, 0.0) - (F0 * _lk(TDG, 0.0) / max(_lk(TDP, 0.0), 1e-9)) / Kns
    xd = thd = phd = 0.0
    t = 0.0
    W_string = 0.0                    # work of the string pull on the string point
    D_loss = 0.0                      # contact damping loss
    nut = {"in": False, "done": False}
    sear = {"in": False, "done": False}
    KEn_max = KEs_max = 0.0
    lift = None
    clear_t = None
    n = int(t_end / dt)

    def acc(x, xd, th, thd, ph, phd):
        if rigid:
            fx = F0
        elif model == "stretch":
            fx = F0 - ks * x if x < e0 else 0.0
        else:  # bow: string spring between the bow (mass Mb, driven by F0) and the string point
            e = st["xb"] - x + e0
            fx = ks * e if e > 0.0 else 0.0
        if rigid and th >= TH_CLEAR:
            fx = 0.0
        Tn = 0.0
        Ts = -_lk(TSEAR, ph, _PH[0])
        p_loss = 0.0
        if th < TH_CLEAR:
            pen = x - _lk(TG, th)
            if pen > 0.0:
                dg = _lk(TDG, th)
                rate = xd - dg * thd
                lam = K_STRING_CONTACT * pen + c_str * rate
                if lam < 0.0:
                    lam = 0.0
                fx -= lam
                Tn += lam * dg
                p_loss += max(0.0, (lam - K_STRING_CONTACT * pen) * rate)
        pen_s = _lk(TP, th) - ph
        if pen_s > 0.0:
            dp = _lk(TDP, th)
            rate = dp * thd - phd
            C = Kns * pen_s + c_ns * rate
            if C < 0.0:
                C = 0.0
            Ts += C
            Tn -= C * dp
            p_loss += max(0.0, (C - Kns * pen_s) * rate)
        if th > th_ns:
            Tn -= stop_force((th - th_ns) * a_ns, k_stop, cn) * a_ns * (e2 if thd < 0.0 else 1.0)
        if ph > ph_ss:
            Ts -= stop_force((ph - ph_ss) * a_ss, kss, cs) * a_ss * (e2 if phd < 0.0 else 1.0)
        return fx / m, Tn / I_n, Ts / I_s, p_loss, (fx if not rigid else F0) * 0.0

    res = {"F0_N": F0, "bolt_gr": bolt_gr, "k_stop_N_per_m": k_stop, "model": model}
    for _ in range(n):
        # semi-implicit (symplectic) Euler
        ax, an, as_, pl, _u = acc(x, xd, th, thd, ph, phd)
        if model == "bow":
            e = st["xb"] - x + e0
            st["vb"] += (F0 - (ks * e if e > 0.0 else 0.0)) / Mb * dt
            st["xb"] += st["vb"] * dt
        xd += ax * dt; thd += an * dt; phd += as_ * dt
        x += xd * dt; th += thd * dt; ph += phd * dt
        t += dt
        D_loss += pl * dt
        KEn = 0.5 * I_n * thd * thd
        KEs = 0.5 * I_s * phd * phd
        if lift is None and ph - _lk(TP, th) > 2e-4:
            lift = th
        if clear_t is None and th >= TH_CLEAR:
            clear_t = t
        if not nut["done"]:
            KEn_max = max(KEn_max, KEn)
            if th > th_ns and not nut["in"]:
                nut.update({"in": True, "t_contact_ms": t * 1e3, "E_impact_J": KEn, "omega_rad_s": thd, "pk": 0.0})
            if nut["in"]:
                nut["pk"] = max(nut["pk"], th - th_ns)
                if th <= th_ns:
                    nut.update({"done": True, "rebound_omega_rad_s": thd, "E_rebound_J": KEn})
        if not sear["done"]:
            KEs_max = max(KEs_max, KEs)
            if ph > ph_ss and not sear["in"]:
                sear.update({"in": True, "t_contact_ms": t * 1e3, "E_impact_J": KEs, "omega_rad_s": phd, "pk": 0.0})
            if sear["in"]:
                sear["pk"] = max(sear["pk"], ph - ph_ss)
                if ph <= ph_ss:
                    sear.update({"done": True, "rebound_omega_rad_s": phd, "E_rebound_J": KEs})
        if nut["done"] and sear["done"]:
            break
    for d, a, k, cv in ((nut, a_ns, k_stop, cn), (sear, a_ss, kss, cs)):
        if d.get("in"):
            pen = d.pop("pk") * a
            d["pen_mm"] = pen * 1e3
            d["peak_force_N"] = stop_force(pen, k, cv)
        d.pop("in"); d.pop("done")
    res["nut"] = nut
    res["sear"] = sear
    res["t_end_ms"] = t * 1e3
    res["sear_lift_off_nut_deg"] = None if lift is None else lift / D2R
    res["string_clear_ms"] = None if clear_t is None else clear_t * 1e3
    res["KE_nut_max_before_stop_J"] = KEn_max
    res["KE_sear_max_before_stop_J"] = KEs_max
    res["E_stretch_J"] = None if rigid else F0 ** 2 / (2 * ks)
    res["contact_damping_loss_J"] = D_loss
    if not nut.get("t_contact_ms"):
        res["nut"]["max_theta_deg"] = th / D2R
    return res


def _brief(r):
    return {"nut_E_J": r["nut"].get("E_impact_J"), "nut_F_N": r["nut"].get("peak_force_N"),
            "nut_t_ms": r["nut"].get("t_contact_ms"), "nut_max_theta_deg": r["nut"].get("max_theta_deg"),
            "sear_E_J": r["sear"].get("E_impact_J"), "sear_F_N": r["sear"].get("peak_force_N"),
            "sear_t_ms": r["sear"].get("t_contact_ms"), "string_clear_ms": r["string_clear_ms"],
            "sear_lift_off_nut_deg": r["sear_lift_off_nut_deg"], "contact_loss_J": r["contact_damping_loss_J"]}


K_HARD = 1.5e7   # N/m, TRIG-HW's hard Ø2 pin (bending, span 8, centre load)


def main():
    out = {"inputs": INPUTS, "K_HARD_N_per_m": K_HARD, "cases": [], "sensitivity": [], "sweep": []}
    for F0 in (331.0, 408.0, 600.0):
        for gr in INPUTS["bolts_gr"]["value"]:
            for zeta in (0.0, 0.05):
                r = {"F0_N": F0, "bolt_gr": gr, "model": "bow", "zeta_contact": zeta, **_brief(run(F0, gr, K_HARD, zeta=zeta))}
                out["cases"].append(r)
                print("case", F0, gr, zeta, {k: round(v, 3) for k, v in r.items() if isinstance(v, float)}, flush=True)
        r = {"F0_N": F0, "bolt_gr": 0.0, "model": "rigid", "zeta_contact": 0.0, **_brief(run(F0, 0.0, K_HARD, model="rigid"))}
        out["cases"].append(r)
        print("case rigid", F0, {k: round(v, 3) for k, v in r.items() if isinstance(v, float)}, flush=True)
    # one-at-a-time sensitivity at 331 N and 600 N, 154 gr bolt, undamped contacts
    base = INPUTS
    var = [("I_sear x0.8", {"I_sear": 0.8 * base["I_sear_kg_m2"]["value"]}),
           ("I_sear x1.2", {"I_sear": 1.2 * base["I_sear_kg_m2"]["value"]}),
           ("I_nut x0.95", {"I_nut": 0.95 * base["I_nut_kg_m2"]["value"]}),
           ("k_str EA 160 kN", {"k_str": base["k_str_N_per_mm"]["value"] * 160.0 / 300.0}),
           ("m_str x1.3", {"m_str": 1.3 * base["m_str_g"]["value"]})]
    for F0 in (331.0, 600.0):
        b = _brief(run(F0, 154.0, K_HARD))
        out["sensitivity"].append({"F0_N": F0, "what": "base", **b})
        for name, kw in var:
            r = _brief(run(F0, 154.0, K_HARD, **kw))
            out["sensitivity"].append({"F0_N": F0, "what": name, **r})
            print("sens", F0, name, "nut E %.3f (base %.3f) sear E %.3f (base %.3f)" % (
                r["nut_E_J"] or 0, b["nut_E_J"] or 0, r["sear_E_J"] or 0, b["sear_E_J"] or 0), flush=True)
    # stop stiffness sweep (linear stop), 154 gr and dry, undamped
    for F0 in (331.0, 600.0):
        for k in (1e5, 3e5, 1e6, 3e6, 1e7, 1.5e7, 5e7):
            for gr in (0.0, 154.0):
                r = {"F0_N": F0, "bolt_gr": gr, "k_stop_N_per_m": k, **_brief(run(F0, gr, k))}
                out["sweep"].append(r)
                print("sweep", F0, gr, "%.0e" % k, "nut E %.3f F %.0f | sear E %.3f F %.0f" % (
                    r["nut_E_J"] or 0, r["nut_F_N"] or 0, r["sear_E_J"] or 0, r["sear_F_N"] or 0), flush=True)
    (HERE / "release_model.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline=chr(10))


if __name__ == "__main__":
    main()
