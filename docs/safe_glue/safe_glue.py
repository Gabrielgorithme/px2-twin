"""SAFE-GLUE: the safety bolt's four tube sleeves bonded with an anaerobic retaining compound on a Ø2 hardened core,
instead of tapped M2.5 on a threaded rod (SAFE-SOURCE). Gabriel 12-14: "I'll go with the glue if there's no downsides".

Same outer shape as SAFE-SOURCE (Ø4, 32 long, sleeves S0 0-2.40, S1 2.40-5.40, S2 5.40-11.95, S3 23.05-32.00 from the
+y end; V-grooves 2.40 / 5.40). The core is a Ø2 hardened pin, 31.0 long, 0.5 recessed at each end; the bare core
between S2 and S3 is the neck.

Checks (the same models SAFE-SOURCE used, rerun with the new core):
  1. fit and bond gap: tube bore tolerance against the core, what to do when the bore runs small;
  2. bond: axial loads on each sleeve (detent click, the two stops pushed hard, the stop impact after a snap,
     a punch on the core), retaining-compound capacity at the gap with a hobby knock-down; Loctite 641 and 648;
     the peel at S2's inner end where the neck moment passes from the core into the sleeve;
  3. the 150 N yank in Safe and the 45 N cap: SAFE-SOURCE's beam, core Ø2 instead of the M2.5 minor diameter;
  4. neck clearance in the 3.00 slots over the trigger travel (SAFE-NEW geometry), the stop angle (outer shape
     unchanged), the detent (unchanged groove);
  5. mass.
Labels: geometry = design values (CAD / SAFE-NEW outlines); break angle = simulated (hw_twin, via SAFE-NEW);
stresses, adhesive and material strengths, tolerances, push force and push speed = assumed (hand models, data-sheet
minima and standard tolerances as remembered or read in a search snippet, see SOURCES); nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "safe_new"))
sys.path.insert(0, str(ROOT / "docs" / "safe_source"))
import safe_new as SN  # noqa: E402
import safe_source as SS  # noqa: E402

E = 206000.0
RHO = 7.85e-3                     # g/mm^3
SLEEVES = {"S0": (0.0, 2.40), "S1": (2.40, 5.40), "S2": (5.40, 11.95), "S3": (23.05, 32.00)}   # from the +y end
CORE = (0.5, 31.5)                # core 31.0 long, 0.5 recessed at each end
TUBE_OD, TUBE_ID = 4.0, 2.0

SOURCES = {
    "tube": "EN 10305-1 +C, D 4 x 1: OD and ID +-0.08 (assumed: standard as remembered, not read; SAFE-SOURCE used "
            "the same +-0.08 OD band)",
    "core_ISO8734_m6": "Ø2 m6: 2.002-2.008 (ISO 286)",
    "core_h6_or_g6": "ground pins / ejector pins / HSS rod Ø2 h6..g6: 1.990-2.000 (assumed)",
    "drill_2.05": "M2.5 tap drill Ø2.05 run through the bore by hand: hole 2.05-2.10 (oversize 0-0.05, assumed)",
    "648": "Loctite 648: compressive shear ISO 10123 steel pins and collars >= 25 N/mm2 after 24 h at 22 C (Henkel "
           "TDS 2016, search snippet); gap fill up to 0.15 mm (retailer listing)",
    "641": "Loctite 641: >= 6.5 N/mm2 (Henkel TDS 2004 LMS minimum, search snippet; typical 8.5 as TRIG-REVIEW-CHK used)",
    "knockdowns": "scatter 0.7 and home application 0.8 (TRIG-GLUE / TRIG-REVIEW-CHK); gap factor 0.6 for a "
                  "0.04-0.11 diametral gap against the 0.02-0.05 optimum (assumed from Henkel's generic gap curves); "
                  "repeated impacts 0.5 (about 1e4 cycles; TRIG-GLUE's 0.3 is for 1e6)",
    "glue_modulus": "cured anaerobic E about 2000 MPa (assumed)",
}


def fit():
    bore = (TUBE_ID - 0.08, TUBE_ID + 0.08)
    out = {}
    for core, (c0, c1) in (("ISO 8734 m6", (2.002, 2.008)), ("h6/g6 ground pin", (1.990, 2.000))):
        out[core] = {"bore_as_drawn": list(bore), "diametral_gap_as_drawn": [bore[0] - c1, bore[1] - c0],
                     "after_2.05_drill": [2.05 - c1, 2.10 - c0]}
    out["max_gap_648"] = 0.15
    out["rule"] = ("dowel slides in with a light push and no felt rock: glue as is. Does not enter: run a Ø2.05 "
                   "(M2.5 tap) drill through the sleeve. Gap then 0.04-0.11 diametral, inside 0.15")
    return out


def strength(product, repeated=False):
    base = {"648": 25.0, "641": 6.5}[product]
    tau = base * 0.7 * 0.8 * 0.6
    return tau * (0.5 if repeated else 1.0)


def bond_areas(lost_inner_S2=0.0, lost_inner_S3=0.0):
    a = {}
    for k, (y0, y1) in SLEEVES.items():
        L = min(y1, CORE[1]) - max(y0, CORE[0])
        if k == "S2":
            L -= lost_inner_S2
        if k == "S3":
            L -= lost_inner_S3
        a[k] = {"bonded_length": L, "area_mm2": math.pi * 2.0 * L}
    return a


def masses():
    tube_A = math.pi * (TUBE_OD ** 2 - TUBE_ID ** 2) / 4
    m = {k: tube_A * (y1 - y0) * RHO for k, (y0, y1) in SLEEVES.items()}
    m["core"] = math.pi * 2.0 ** 2 / 4 * (CORE[1] - CORE[0]) * RHO
    m["total_g"] = sum(m.values())
    m["note"] = "chamfers ignored (about -0.02 g); the CAD's mass is read after the edit"
    return m


def stop_impact(v, stopped=("S3",), n=125):
    """1-D chain: the core as an elastic bar (n nodes), each sleeve rigidly bonded to the core nodes it covers. At t=0
    everything moves at v toward the stop; the stopped sleeves (and the core nodes they cover) are held (rigid stop,
    conservative: the trigger half, the finger and the glue line all add compliance). Returns the peak axial force
    passed through the stopped sleeves' bonds = the force needed to stop everything else. At the Safe over-push stop
    S0, S1 and S2 butt end to end behind the finger and stop together on their faces, so all three are held and only
    the core and S3 decelerate through their bonds. Converged: 163 / 176 / 171 / 176 N at 0.5 m/s for 32 / 63 / 125 /
    249 nodes (Fire stop). For comparison the bare core alone gives rho c A v = 63 N at 0.5 m/s; the bonded sleeves
    add impedance."""
    ys = np.linspace(CORE[0], CORE[1], n)
    dy = ys[1] - ys[0]
    EA = E * math.pi * 2.0 ** 2 / 4
    k = EA / dy
    m = np.full(n, math.pi * 2.0 ** 2 / 4 * dy * RHO)
    tube_A = math.pi * (TUBE_OD ** 2 - TUBE_ID ** 2) / 4
    held = np.zeros(n, bool)
    for s, (y0, y1) in SLEEVES.items():
        idx = np.where((ys >= y0 - dy / 2) & (ys <= y1 + dy / 2))[0]
        ms = tube_A * (y1 - y0) * RHO
        m[idx] += ms / len(idx)
        if s in stopped:
            held[idx] = True
    m_kg = m * 1e-3
    k_Nm = k * 1e3
    u = np.zeros(n)
    vel = np.where(held, 0.0, v)
    dt = 0.2 * math.sqrt(m_kg.min() / k_Nm)
    peak = 0.0
    for _ in range(int(2e-4 / dt)):
        du = np.diff(u)
        f_spring = k_Nm * du                       # tension positive
        F = np.zeros(n)
        F[:-1] += f_spring
        F[1:] -= f_spring
        # force into the held block = sum of spring forces at its boundaries
        hb = np.where(held)[0]
        f_in = 0.0
        if hb[0] > 0:
            f_in += -f_spring[hb[0] - 1]
        if hb[-1] < n - 1:
            f_in += f_spring[hb[-1]]
        peak = max(peak, abs(f_in))
        acc = np.where(held, 0.0, F / m_kg)
        vel += acc * dt
        u += vel * dt
        u[held] = 0.0
    m_moving = float(m[~held].sum())
    return {"v_m_s": v, "peak_bond_force_N": peak, "moving_mass_g": m_moving,
            "pulse_note": "tens of microseconds (stress wave in the 31 mm core)"}


def shear_lag(L, Gg=700.0, t=0.025, d=2.0):
    """Volkersen shear lag of a core bonded in a tube, load passed from the core to the tube: the bond shear peaks at
    the end where the core load enters and decays over 1/lambda. Returns the effective bonded length tanh(lam L)/lam
    (capacity = tau_allow * pi d * L_eff when the bond is taken as failing at its elastic peak; brittle bound) and the
    peak / average ratio."""
    EAc = E * math.pi * d ** 2 / 4
    EAt = E * math.pi * (TUBE_OD ** 2 - d ** 2) / 4
    lam = math.sqrt(Gg * math.pi * d / t * (1 / EAc + 1 / EAt))
    return {"lambda_per_mm": lam, "L": L, "L_eff": math.tanh(lam * L) / lam, "peak_over_avg": lam * L / math.tanh(lam * L)}


def peel_end(M0, d=2.0, t=0.025, Eg=2000.0):
    """Hetenyi beam on an elastic foundation: the core (EI) carries M0 into the sleeve through the glue line (foundation
    modulus Eg * d / t per unit length). Peak line pressure 2 M0 beta^2 at the sleeve end, decaying over 1/beta."""
    EI = E * math.pi * d ** 4 / 64
    kf = Eg * d / t
    beta = (kf / (4 * EI)) ** 0.25
    p = 2 * M0 * beta ** 2
    return {"M0_Nmm": M0, "beta_per_mm": beta, "decay_length_mm": 1 / beta, "peak_radial_stress_MPa": p / d,
            "glue_line_radial_mm": t}


def beam_core(P, supports, D_core=2.0, D_bore=2.10):
    """SAFE-SOURCE's beam with the Ø2 core: patch its two section constants, run, restore."""
    old = (SS.D_ROD_CORE, SS.D_TAP)
    SS.D_ROD_CORE, SS.D_TAP = D_core, D_bore
    try:
        return SS.beam(P, supports=supports)
    finally:
        SS.D_ROD_CORE, SS.D_TAP = old


def neck_clearance(G, dn, ecc=0.0):
    """Least distance from the neck (Ø dn, axis offset by ecc toward the worst side) to either trigger half over the
    whole travel (-1.6 .. 22.6 deg)."""
    Q = np.array(G["Q"])
    best = 9.0
    for a in np.arange(SN.A["travel_lo"], SN.A["travel_hi"] + 1e-9, 0.1):
        for T in (G["TL"], G["TR"]):
            Tp = SN.place(T, a)
            d0 = Tp.distance(Point(tuple(Q)).buffer(dn / 2, 128))
            best = min(best, d0)
    return {"neck_d": dn, "min_gap_to_trigger_halves_mm": best - ecc, "ecc_subtracted": ecc}


def main():
    out = {"provenance": __doc__.split("Labels:")[1].strip(), "sources": SOURCES}
    out["fit"] = fit()
    out["masses_g"] = masses()

    # ---- 2. bond
    areas = bond_areas()
    out["bond_areas"] = areas
    out["tau_design_MPa"] = {p: {"static": strength(p), "repeated": strength(p, True)} for p in ("648", "641")}
    imp = {}
    for v in (0.3, 0.5, 1.0):
        imp[f"{v:.1f}"] = {"Fire stop (S3 held)": stop_impact(v, ("S3",)),
                           "Safe over-push stop (S0-S2 held)": stop_impact(v, ("S0", "S1", "S2"))}
    out["stop_impact"] = imp
    # bond capacity per load path (N): which bonds carry each case
    A = {k: v["area_mm2"] for k, v in areas.items()}
    cases = {
        "click 9 N, pushing S3 toward +y (to Fire)": {"load": 9.0, "bonds": ["S3"], "repeated": True},
        "click 9 N, S0-S2 bonds to the core (to Fire)": {"load": 9.0, "bonds": ["S0", "S1", "S2"], "repeated": True},
        "click 9 N, pushing S0 toward -y (to Safe)": {"load": 0.0, "bonds": [], "repeated": True,
                                                       "note": "S0-S1-S2 butt end to end: compression, no bond load"},
        "100 N finger on S3 at the Fire stop (static)": {"load": 0.0, "bonds": [], "repeated": False,
                                                          "note": "S3's own face stops on TriggerRight: compression"},
        "100 N finger on S0 at the Safe over-push stop (static)": {"load": 0.0, "bonds": [], "repeated": False,
                                                                    "note": "S0->S1->S2 butt to TriggerRight: compression"},
        "snap into the Fire stop, 0.5 m/s": {"load": imp["0.5"]["Fire stop (S3 held)"]["peak_bond_force_N"],
                                             "bonds": ["S3"], "repeated": True},
        "snap into the Fire stop, 1.0 m/s": {"load": imp["1.0"]["Fire stop (S3 held)"]["peak_bond_force_N"],
                                             "bonds": ["S3"], "repeated": True},
        "snap into the Safe stop, 1.0 m/s": {"load": imp["1.0"]["Safe over-push stop (S0-S2 held)"]["peak_bond_force_N"],
                                             "bonds": ["S0", "S1", "S2"], "repeated": True},
        "100 N pin punch on the recessed core, -y end (abuse, once)": {"load": 100.0, "bonds": ["S3"], "repeated": False},
        "100 N pin punch on the recessed core, +y end (abuse, once)": {"load": 100.0, "bonds": ["S0", "S1", "S2"],
                                                                       "repeated": False},
    }
    rows = {}
    for name, c in cases.items():
        r = {"load_N": c["load"], "bonds": c["bonds"]}
        if c.get("note"):
            r["note"] = c["note"]
        for p in ("648", "641"):
            cap = sum(A[b] for b in c["bonds"]) * strength(p, c["repeated"])
            r[f"capacity_{p}_N"] = cap
            r[f"margin_{p}"] = (cap / c["load"]) if c["load"] > 0 else None
        # the project's audited adhesive allowable (TRIG-GLUE: 8.1 MPa static, 2.4 MPa fatigue), average shear
        tg = 2.4 if c["repeated"] else 8.1
        cap = sum(A[b] for b in c["bonds"]) * tg
        r["capacity_TRIG-GLUE_allowable_N"] = cap
        r["margin_TRIG-GLUE_allowable"] = (cap / c["load"]) if c["load"] > 0 else None
        # 648 with the shear-lag peak (brittle bound)
        cap = sum(math.pi * 2.0 * shear_lag(areas[b]["bonded_length"])["L_eff"] for b in c["bonds"]) * strength("648", c["repeated"])
        r["capacity_648_shear_lag_peak_N"] = cap
        r["margin_648_shear_lag_peak"] = (cap / c["load"]) if c["load"] > 0 else None
        rows[name] = r
    out["bond_cases"] = rows
    out["shear_lag"] = {k: shear_lag(v["bonded_length"]) for k, v in areas.items()}

    # ---- 3. yank and cap with the Ø2 core (SAFE-SOURCE's three support models)
    plates, plates_in, TL, TR = SN.outlines()
    G = SN.option_a(TL, TR)
    r = G["r"]
    loads = {}
    for tag, F in (("yank_150N", SN.YANK), ("cap_45N", SN.CAP)):
        P = F * SN.ARM_GROOVE[1] / r
        row = {"bolt_force_N": P}
        for model, sup in (("plate_mid_layers (6.5, 11.5, -9.7)", (6.5, 11.5, -9.7)),
                           ("hole_edges (5.5, 12.5, -9.7)", (5.5, 12.5, -9.7)),
                           ("no -y prop (6.5, 11.5)", (6.5, 11.5))):
            b = beam_core(P, sup)
            # SAFE-SOURCE's beam names the core 'rod'; the neck stress is on the Ø2 core
            b["sigma_neck_core_MPa"] = b.pop("sigma_neck_rod_core_MPa")
            b["sigma_neck_core_Kt1.55_MPa"] = 1.55 * b["sigma_neck_core_MPa"]
            R1 = b["reactions_N"][sup[0]]
            b["bearing_MidPlateV2_2mm_MPa"] = abs(R1) / (2.0 * 4.0)
            b["plate_shear_out_MPa"] = abs(R1) / (2 * 2.5 * 2.0)
            b["peel_S2_inner_end"] = peel_end(b["M_Nmm"]["neck rod (y -8.55..2.55)"])
            row[model] = b
        row["bearing_TriggerLeft_MPa"] = P / ((5.25 - 2.75) * 4.0)
        loads[tag] = row
    out["loads"] = loads
    out["allowables_assumed"] = {"tube E235+C Re": 384.0, "core hardened (ISO 8734 / ejector pin / HSS) Rp0.2 lower bound": 1000.0,
                                 "A2 rod Rp0.2 (SAFE-SOURCE)": 210.0, "7075 bearing": 250.0, "6061 shear yield": 160.0,
                                 "648 tensile (peel) about": 20.0}
    # SAFE-SOURCE's rows for the side-by-side
    ss = json.loads((ROOT / "docs" / "safe_source" / "safe_source.json").read_text(encoding="utf-8"))
    cmp = {}
    for model in ("plate_mid_layers (6.5, 11.5, -9.7)", "hole_edges (5.5, 12.5, -9.7)", "no -y prop (6.5, 11.5)"):
        a, b = ss["loads"]["yank_150N"][model], loads["yank_150N"][model]
        cmp[model] = {"S2 tube with core MPa (SAFE-SOURCE -> SAFE-GLUE)": [a["sigma_tube_with_rod_MPa"], b["sigma_tube_with_rod_MPa"]],
                      "S2 tube alone MPa": [a["sigma_tube_alone_MPa"], b["sigma_tube_alone_MPa"]],
                      "neck core MPa": [a["sigma_neck_rod_core_MPa"], b["sigma_neck_core_MPa"]],
                      "neck margin (A2 210 -> hardened 1000, Kt 1.55 on glue)":
                          [210.0 / a["sigma_neck_rod_core_MPa"] if a["sigma_neck_rod_core_MPa"] else None,
                           1000.0 / b["sigma_neck_core_Kt1.55_MPa"] if b["sigma_neck_core_Kt1.55_MPa"] else None],
                      "MidPlateV2 bearing / shear-out MPa": [[a["bearing_MidPlateV2_2mm_MPa"], a["plate_shear_out_MPa"]],
                                                             [b["bearing_MidPlateV2_2mm_MPa"], b["plate_shear_out_MPa"]]]}
    out["yank_vs_SAFE_SOURCE"] = cmp

    # ---- 4. neck clearance, stop, detent
    ecc = 0.055   # radial: half the largest diametral glue gap (0.11) - the core may sit off-centre in the sleeves
    out["neck_clearance"] = {"SAFE-SOURCE Ø2.5": neck_clearance(G, 2.5),
                             "SAFE-GLUE Ø2.0 centred": neck_clearance(G, 2.0),
                             "SAFE-GLUE Ø2.0, core 0.055 off-centre": neck_clearance(G, 2.0, ecc)}
    stop = {}
    for d in (4.000, 3.980):
        blk = SS.safe_stop(G, d)
        worst = blk + SS.CAD_BLEND_SHIFT + math.degrees((SN.TOL["trigger_features"] + SN.TOL["plate_hole"]) / r)
        stop[f"{d:.3f}"] = {"stop_worst_deg": worst, "margin_to_break_deg": SN.BREAK_ABS[0] - worst}
    out["safe_stop_unchanged"] = stop
    out["detent_unchanged"] = SN.detent()
    (HERE / "safe_glue.json").write_text(json.dumps(SN.rnd(out), indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(SN.rnd(out), indent=1))


if __name__ == "__main__":
    main()
