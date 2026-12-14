"""SEAR-7075: hand checks of the three sear plates in 7075-T6 against 4140 Q&T, and the table for the handoff.

Inputs: TRIG-CHK2's sear rows (docs/handoffs/TRIG-CHK2.md pass 1 / pass 2 tables), FE-TRIG's 3D sear results and this
task's 7075 FE (docs/sear_7075/sear7075_fe.json), SEAR-BEARING's B2 geometry (Ø7 roller, axle +0.5 mm, lug R2.5).
Every constant is labelled; nothing is measured.

    python docs/sear_7075/sear7075_checks.py   -> docs/sear_7075/sear7075_checks.json
"""
import json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FE_RAW = json.loads((HERE / "sear7075_fe.json").read_text())["cases"]
FE_SOURCE = {}


def _scale(d, f):
    if isinstance(d, dict):
        return {k: (_scale(v, f) if k not in ("at_B", "key", "n_nodes", "n_elements") else v) for k, v in d.items()}
    if isinstance(d, (int, float)) and not isinstance(d, bool):
        return d * f
    if isinstance(d, list):
        return [_scale(v, f) for v in d]
    return d


class _FE(dict):
    """FE case lookup with stated fallbacks: a 517 N case missing -> the 600 N case x N_ns ratio (linear model);
    a 7075 case missing -> the 4140 stresses (assumed: plates of one material, loads fixed by statics)."""
    def __getitem__(self, k):
        if k in FE_RAW:
            FE_SOURCE[k] = "FE"
            return FE_RAW[k]
        mat, F = k.split("_")[0], k.split("_")[1]
        alt = k.replace("517", "600")
        if F == "517" and alt in FE_RAW:
            FE_SOURCE[k] = f"{alt} x 872.3/1012.4"
            return _scale(FE_RAW[alt], 872.3 / 1012.4)
        if mat == "7075":
            FE_SOURCE[k] = "4140 values (7075 FE not available)"
            return self[k.replace("7075", "4140")]
        raise KeyError(k)

    def get(self, k, d=None):
        try:
            return self[k]
        except KeyError:
            return d


FE = _FE()

# ---------------------------------------------------------------- materials (assumed, handbook)
MAT = {
    "4140": {"Sy": 655.0, "Su": 1000.0, "E": 210000.0, "nu": 0.30, "rho": 7.85, "H_MPa": 2900.0,
             "src": "4140 Q&T 28-32 HRC, Sy 655 (DESIGN_LOCK / TRIG-FIX assumed); HV ~300 -> H 2.9 GPa"},
    "7075": {"Sy": 503.0, "Sy_min": 460.0, "Su": 572.0, "Su_min": 540.0, "E": 71700.0, "nu": 0.33, "rho": 2.81,
             "H_MPa": 1470.0, "bearing": 250.0, "shear": 503.0 / math.sqrt(3),
             "src": "7075-T6/T651 typical Sy 503 / Su 572 / E 71.7 GPa / 150 HB (ASM Handbook vol. 2, MatWeb; the "
                    "project's al_Sy, docs/fe/trig/loads.py); guaranteed minimum for T651 plate 6-12.5 mm Rp0.2 460 / "
                    "Rm 540 (EN 485-2); bearing allowable 250 (R9b, TRIG-FIX)"},
}
# Fatigue, 7075-T6: Basquin sf' 1466 MPa, b -0.143 (Dowling, Mechanical Behavior of Materials, Table 9.1), Marin
# ka 0.838 machined (Shigley), R = 0 per shot, SWT mean-stress correction: the model of docs/fe/trig/loads.py
# block_fatigue (303.4 MPa at 1e5) and px2_twin/sims/carriage_statics/plate_notch_fe.py. assumed.
SF_, B_, KA = 1466.0, -0.143, 0.838


def smax_allow(N):
    sar = SF_ * (2 * N) ** B_ * KA
    return math.sqrt(2.0) * sar


def life(smax):
    """cycles to failure at R = 0 for a peak (max principal) stress smax, same model."""
    sar = smax / math.sqrt(2.0) / KA
    return 0.5 * (sar / SF_) ** (1.0 / B_)


N_TARGET = 1.0e5          # project precedent for 7075 latch parts (release block, loads.py block_fatigue)
N_SPEC = 2.0e4            # the spec's suggestion, reported beside it
KT_PIN = 3.0              # pin-loaded hole in a thin lug, net-section Kt (Peterson chart, close-fit pin, W/d 2-2.2; TRIG-CHK2's value), assumed
FRET = 1.5                # fretting knock-down at a pressed pin in aluminium near 1e5 cycles (assumed, Schijve ch. 15 range 1.5-3)

# loads: 600 N mu 0.30 (static, hard limit), 517 N (fatigue), 375 N real latched (reported); TRIG-03 envelope +3 %
R517 = 872.3 / 1012.4     # N_ns ratio 517/600 (FE-TRIG loads)
R375 = 375.0 / 600.0
ENV = 1.03


def row(check, steel, al, limit_st, limit_al, note, label, b2=None, kind="static"):
    u_st = steel / limit_st if steel is not None else None
    u_al = al / limit_al if al is not None else None
    return {"check": check, "kind": kind, "steel_MPa": steel, "al_MPa": al, "limit_4140": limit_st, "limit_7075": limit_al,
            "u_4140": None if u_st is None else round(u_st, 3), "u_7075": None if u_al is None else round(u_al, 3),
            "pass_7075": None if u_al is None else u_al <= 1.0, "b2": b2, "note": note, "label": label}


def main():
    A, S = MAT["7075"], MAT["4140"]
    out = {"materials": MAT, "fatigue_model": {"sf": SF_, "b": B_, "ka": KA, "R": 0, "mean_stress": "SWT",
                                               "smax_allow_1e5": round(smax_allow(N_TARGET), 1),
                                               "smax_allow_2e4": round(smax_allow(N_SPEC), 1),
                                               "Kt_pin": KT_PIN, "fretting_factor": FRET}}
    rows = []
    # ---------------- static, TRIG-CHK2 hand rows (stress is load-driven: same in both materials), 600 N x 1.03
    s = 164.6 * ENV
    rows.append(row("cheek root bending at the nose dowel (R9d), 600 N +3 %", s, s, S["Sy"], A["Sy"],
                    "TRIG-CHK2 164.6 MPa at N_ns 1011.5 N; vs EN min 460: u %.2f" % (s / A["Sy_min"]), "assumed (hand, simulated load)",
                    b2="same (B2 does not move the nose dowel or N_ns)"))
    s = 94.0 * ENV
    rows.append(row("nose-dowel hole bearing, 2 cheeks x 1.75 (R9b)", s, s, 250.0, A["bearing"], "TRIG-CHK2 94.0 MPa",
                    "assumed", b2="same"))
    s = 77.0
    rows.append(row("lock-pin hole bearing, centre plate 7.0", s, s, 250.0, A["bearing"], "TRIG-CHK2 77 MPa (812 N)", "assumed", b2="same"))
    s = 812.0 / 2 / (1.5 * 1.75)
    rows.append(row("lock-pin hole bearing, each cheek 1.75 (double shear, 406 N)", round(s, 1), round(s, 1), 250.0,
                    A["bearing"], "not in TRIG-CHK2's table: added here", "assumed", b2="same"))
    rows.append(row("lock-pin tear-out", 37.0, 37.0, S["Sy"] / math.sqrt(3), A["shear"], "TRIG-CHK2 37 MPa", "assumed", b2="same"))
    rows.append(row("pivot boss wall 1.525: lug net x Kt 3", 134.0, 134.0, S["Sy"], A["Sy"], "TRIG-CHK2 45 x 3", "assumed", b2="same"))
    rows.append(row("pivot bore bearing, average over 10.5", 45.0, 45.0, 250.0, A["bearing"], "1430 N / (3 x 10.5)", "assumed", b2="same"))
    lug_net = 190.0 / (2 * 1.0 * 0.9)
    lug_net_b2 = 190.0 / (2 * 1.5 * 0.9)
    rows.append(row("roller lug ring 1.0 x fork walls 0.9: net x Kt 3", round(lug_net * 3, 1), round(lug_net * 3, 1),
                    S["Sy"], A["Sy"], "TRIG-CHK2 106 x 3; +50 %% overload 476 (7075 u 0.95)",
                    "assumed", b2="ring 1.5 (lug R2.5): %.0f MPa, u %.2f" % (lug_net_b2 * 3, lug_net_b2 * 3 / A["Sy"])))
    rows.append(row("fork wall bearing on the Ø2 axle", 105.7, 105.7, 250.0, A["bearing"], "TRIG-FIX 105.7", "assumed",
                    b2="same (same axle, same N_st)"))
    # ---------------- static, 3D FE (FE-TRIG steel, this task 7075), 600 N mu 0.30
    st, al = FE["4140_600_mu030"]["spots"], FE["7075_600_mu030"]["spots"]
    alf = FE_RAW.get("7075_600_mu030_fine", {}).get("spots", {})
    fine_ratio_st = 469.2 / 447.6     # FE-TRIG fine / mid at the cheek (converged +4.6 %)
    for k, lab in (("sear_upper_converged", "upper cheek peak (3D FE, broad zone)"),
                   ("sear_center_plate_smooth", "centre plate peak (3D FE)"),
                   ("sear_fork_lug", "fork lug (3D FE)")):
        s_st, s_al = st[k]["vm_MPa"], al[k]["vm_MPa"]
        note = "mid mesh"
        if k == "sear_upper_converged":
            s_st = 469.2
            s_al = alf.get(k, {}).get("vm_MPa", round(s_al * fine_ratio_st, 1))
            note = "fine mesh (FE-TRIG 469.2 converged +4.6 %%); x1.03 envelope: 7075 %.0f; vs EN min 460: u %.2f" % (
                s_al * ENV, s_al * ENV / A["Sy_min"])
        rows.append(row(lab + ", 600 N", s_st, s_al, S["Sy"], A["Sy"], note, "simulated (FE, tie mode)",
                        b2="unchanged (cheek)" if k != "sear_fork_lug" else "lug ring 1.0 -> 1.5: lower"))
    rows.append(row("pivot bore, cheek interior, pin in contact, 600 N", 473.5, 473.5, S["Sy"], A["Sy"],
                    "FE-TRIG pin-contact 473.5 (527.9 first element layer, upper bound: 7075 u %.2f); not re-solved for "
                    "7075: a softer bore spreads the contact, so the steel value is an upper bound (assumed)" % (527.9 / A["Sy"]),
                    "simulated (FE-TRIG, steel) / assumed for 7075", b2="same"))
    # ---------------- fatigue at 517 N (max principal, R = 0)
    fa = FE["7075_517_mu030"]
    fs = FE["4140_517_mu030"]
    lim = smax_allow(N_TARGET)
    for tag, lab in (("cheeks", "cheeks: largest max principal (3D FE, smooth)"), ("centre_upper", "centre plate: largest max principal (3D FE)")):
        p = fa[f"p1_max_{tag}"]["p1_MPa"] * (fine_ratio_st if tag == "cheeks" else 1.0)
        rows.append(row(lab + ", 517 N", round(fs[f"p1_max_{tag}"]["p1_MPa"] * (fine_ratio_st if tag == "cheeks" else 1.0), 1),
                        round(p, 1), None or 1e9, lim, "life %.2g cycles (2e4 allowable %.0f); at 375 N real %.0f MPa, life %.2g" % (
                            life(p), smax_allow(N_SPEC), p * R375 / R517 * 1.0, life(p * R375 / R517)),
                        "simulated (FE) / assumed S-N", kind="fatigue", b2="same"))
    holes = [
        ("nose-dowel hole, cheek net (W 6.6, t 1.75), pressed dowel", (872.3 / 2) / ((6.6 - 3.0) * 1.75), True, "same"),
        ("lock-pin hole, cheek net (W 4.6, t 1.75), 406 N x 0.86", (406.0 * R517) / ((4.6 - 1.5) * 1.75), True, "same"),
        ("roller lug ring, net 2 x 1.0 x 0.9 per wall, pressed axle", (327.5 / 2) / (2 * 1.0 * 0.9), True,
         "ring 1.5: %.0f MPa, u %.2f" % ((327.5 / 2) / (2 * 1.5 * 0.9) * KT_PIN * FRET,
                                       (327.5 / 2) / (2 * 1.5 * 0.9) * KT_PIN * FRET / smax_allow(N_TARGET))),
        ("pivot boss wall 1.525, lug net (turning pin, no fretting factor)", 45.0 * R517, False, "same"),
    ]
    for lab, net, pressed, b2 in holes:
        p = net * KT_PIN * (FRET if pressed else 1.0)
        rows.append(row(lab + ", 517 N, Kt 3" + (" x fretting 1.5" if pressed else ""), None, round(p, 1), None, lim,
                        "net %.1f MPa; life %.2g cycles; without fretting factor %.0f MPa" % (net, life(p), net * KT_PIN),
                        "assumed (hand)", kind="fatigue", b2=b2))
    out["rows"] = rows

    # ---------------- pivot-bore wear (Archard), the sear turns on its fixed Ø3 pin (TRIG-HW §5.1)
    R_pin = 1039.2          # N, FE pivot reaction at 517 N (sear_results.json)
    L_eff = 3.5             # mm: the two cheeks carry most of the pivot load (FE-TRIG bore study), assumed
    p = R_pin / (3.0 * L_eff)
    r_d = math.hypot(-192.1337 + 195.4327, 15.1907 - 9.5901)
    dth = 1.345 / r_d       # rad, upper bound: the dowel slides the whole catch (s 0 -> 1.345) by sear rotation alone
    slide = 1.5 * dth       # mm per shot at the bore, under load
    wear = {"p_MPa_517": round(p, 1), "p_MPa_375": round(p * R375 / R517, 1), "slide_per_shot_mm": round(slide, 3),
            "sear_rotation_under_load_deg_bound": round(math.degrees(dth), 1),
            "label": "assumed (Archard V = k F s / H, k order of magnitude: Rabinowicz / Hutchings tables)", "cases": []}
    for N in (N_SPEC, N_TARGET):
        for mat, ks in (("7075", {"greased": 1e-5, "dry": 1e-4}), ("4140", {"greased": 1e-6, "dry": 1e-5})):
            for cond, k in ks.items():
                h = k * p * slide * N / MAT[mat]["H_MPa"]
                wear["cases"].append({"shots": N, "material": mat, "condition": cond, "k": k, "depth_mm_517": round(h, 4),
                                      "depth_mm_375": round(h * R375 / R517, 4)})
    out["wear_pivot"] = wear

    # ---------------- press fits (Lame, thick cylinder hub, solid steel pin), retention mu 0.15
    def press(d, D, L, delta, Eh, nuh, Es=210000.0, nus=0.30, mu=0.15):
        pr = delta / d / ((1 / Eh) * ((D**2 + d**2) / (D**2 - d**2) + nuh) + (1 / Es) * (1 - nus))
        hoop = pr * (D**2 + d**2) / (D**2 - d**2)
        return {"p_MPa": round(pr, 1), "hoop_MPa": round(hoop, 1), "F_push_N": round(mu * pr * math.pi * d * L, 1)}
    pf = {"label": "assumed (Lame, mu 0.15, effective hub OD = hole + 2 x wall)", "rows": []}
    for name, d, D, L, deltas in (("nose dowel Ø3 m6 in each cheek H7 (wall 1.80, L 1.75)", 3.0, 6.6, 1.75, (0.002, 0.008)),
                                  ("roller axle Ø2 m6 in each fork wall H7 (ring 1.0, L 0.9)", 2.0, 4.0, 0.9, (0.002, 0.008)),
                                  ("roller axle, B2 ring 1.5", 2.0, 5.0, 0.9, (0.002, 0.008))):
        for dl in deltas:
            for mat in ("4140", "7075"):
                r_ = press(d, D, L, dl, MAT[mat]["E"], MAT[mat]["nu"])
                pf["rows"].append({"fit": name, "interference_mm": dl, "material": mat, **r_})
    out["press_fit"] = pf

    # ---------------- mass
    V = 708.4   # mm3, Sear#1 in the twin mesh px2_2026-12-12 (trimesh volume, mesh not watertight: approximate)
    out["mass"] = {"volume_mm3": V, "m_4140_g": round(V * 7.85e-3, 2), "m_7075_g": round(V * 2.81e-3, 2),
                   "label": "assumed (twin mesh volume)"}
    out["fe_source"] = FE_SOURCE
    (HERE / "sear7075_checks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(f"{r['kind']:8s} {r['check'][:70]:70s} st {r['steel_MPa']} al {r['al_MPa']} lim {r['limit_7075']:.0f} u {r['u_7075']} b2 {r['b2']}")
    print(json.dumps(wear, indent=0)[:1500]); print(json.dumps(pf["rows"])[:2000]); print(out["mass"], out["fatigue_model"])


if __name__ == "__main__":
    main()
