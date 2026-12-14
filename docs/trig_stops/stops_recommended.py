"""TRIG-STOPS session 2: the open stops, checked end to end.

  nut   RECOMMENDED: Ø3 hardened dowel + printed TPU 95A sleeve OD 6.5 at B(-192.0, 22.4) (nut_boss_scan); local boss
        on the top edge of the three frame plates each side, up to z 25.4 (1.5 mm wall over the Ø3 hole)
  sear  lead L, REJECTED: Ø3 dowel + TPU 95A sleeve OD 6.0 at B(-202.0, 14.5) (sear_lobe_scan) with the sear's lobe
        top trimmed where the sleeve sweeps it. It fails the sear spring: the trim takes away the leg seat (the lobe's
        top-left corner carries the 7.0 mm leg's tip from -31 to -38.5 deg) and the sleeve lets the sear open past
        -38.75 deg, where the leg tip runs off the lobe (leg_reach below). Kept here so the numbers are reproducible.

What it does: the static angles (sleeve, bare pin, closing) and clearances from the scans; the release model
(release_model.run) with the new stop angles and contact arms and each sleeve's own force law (Winkler layer in series
with the pin's bending, stop_designs) and TPU hysteresis (restitution 0.5), at 331 / 408 / 600 N x bolts 0 / 154 /
400 gr x contact damping 0 / 0.05; the EA 160 kN string factor recomputed for these stops; design energies; the energy
method on the design energies (nominal TPU E and its 40-90 MPa band); the sleeve-omitted case (bare Ø3 pin); the sear
spring at the deepest sear angle; the nut rebound against the sear's rim friction.
    python docs/trig_stops/stops_recommended.py   -> docs/trig_stops/stops_recommended.json   (about 2 min)
Labels: angles and clearances simulated (2D outlines); energies and forces simulated (release model, inputs as
release_model.INPUTS); TPU data, dowel fatigue, restitution and friction assumed (stop_designs.MATERIALS).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "docs" / "trigger_hw"))
import release_model as RMOD  # noqa: E402
import stop_designs as SD  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import nut_boss_scan as NB  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

REC = {
    "sear": {"c_B": (-202.0, 14.5), "d_pin": 3.0, "d_sleeve": 6.0, "mat": "TPU95A", "a": 6.0, "w": 10.5, "R_part": 6.0},
    "nut": {"c_B": (-192.0, 22.4), "d_pin": 3.0, "d_sleeve": 6.5, "mat": "TPU95A", "a": 6.0, "w": 6.625, "R_part": 5.0},
}
E_REST = 0.5           # TPU restitution (assumed, stop_designs.MATERIALS)
MU_RIM = 0.15          # nut-sear rim friction, dry steel (assumed, the twin's low value: least braking, worst rebound)
NUT_CAM_DEG = 20.0     # below this the sear's cam can close an empty nut (session 1 note)


def contact_arm(geom, part, c, d_sl, a_deg):
    """Moment arm of the contact normal about the part pivot at first contact (mm)."""
    P = H.place(geom, part, a_deg)
    p1, p2 = nearest_points(P, Point(c))
    n = np.array([p2.x - p1.x, p2.y - p1.y]); n /= np.linalg.norm(n)
    r = np.array([p1.x - H.PIV[part][0], p1.y - H.PIV[part][1]])
    return float(abs(r[0] * n[1] - r[1] * n[0])), (round(p1.x, 3), round(p1.y, 3))


def sleeve_law(spec, E_c=None):
    """F(pen) table for a sleeve on a pin: pen = layer approach + F / k_bend, F = C dl^1.5 (stop_designs)."""
    m = SD.MATERIALS[spec["mat"]]
    Ec = E_c or m["E_c"]
    t = (spec["d_sleeve"] - spec["d_pin"]) / 2
    C = 4.0 / 3.0 * Ec * spec["w"] * math.sqrt(spec["d_sleeve"]) / t        # sqrt(2 R_o) = sqrt(d_sleeve)
    kb = SD.k_bend(spec["d_pin"], spec["a"], spec["w"])
    dl = np.linspace(0.0, 0.98 * t, 4000)
    F = C * dl ** 1.5
    pen = dl + F / kb
    kb_hard = kb                                     # past 0.98 t: bottomed out, pin bending only (steep)

    def curve(pen_m):
        p = pen_m * 1e3
        if p <= pen[-1]:
            return float(np.interp(p, pen, F))
        return float(F[-1] + kb_hard * (p - pen[-1]) * 50.0)

    def layer(pen_mm):
        return float(np.interp(pen_mm, pen, dl))
    return curve, layer, {"C": C, "k_bend_N_per_mm": kb, "wall_mm": t}


def statics():
    E = SL.env_all()
    s = SL.evaluate(REC["sear"]["c_B"], REC["sear"]["d_sleeve"], E=E)
    En = NB.env()
    n = NB.evaluate(REC["nut"]["c_B"], REC["nut"]["d_sleeve"], E=En)
    s_arm, s_pt = contact_arm(SL.HEAD, "sear", REC["sear"]["c_B"], REC["sear"]["d_sleeve"], s["a_open_head"] - 0.02)
    n_arm, n_pt = contact_arm(H.nut_B(), "nut", REC["nut"]["c_B"], REC["nut"]["d_sleeve"], n["angle_sleeve"] - 0.02)
    s.update({"contact_arm_mm": round(s_arm, 3), "contact_point_B": s_pt})
    n.update({"contact_arm_mm": round(n_arm, 3), "contact_point_B": n_pt, "lig_today_plates": T.ligament(REC["nut"]["c_B"], 1.5)})
    # the trimmed lobe still touches the sleeve closing at +2.0 by construction; check the untrimmed head never does
    return {"sear": s, "nut": n}


def rim_friction_work(theta_from_deg):
    """Work (J) the sear's rim friction takes out of a nut rebounding from theta_from to NUT_CAM_DEG, sear at its rim
    rest (-31.07): normal force = sear spring closing torque / its arm, friction torque on the nut = mu N x arm."""
    Sv = H.sear_vs_nut_B()
    Nn = H.nut_B()
    curve = json.loads((HERE.parents[1] / "docs" / "trigger_hw" / "trig_hw.json").read_text(encoding="utf-8"))["sear_spring"]["curve"]
    T_close = min(curve, key=lambda r: abs(r["sear_deg"] + 31.07))["sear_closing_Nmm"]
    W = 0.0
    rows = []
    for th in np.arange(theta_from_deg, NUT_CAM_DEG, -1.0):
        Pn, Ps = H.place(Nn, "nut", th), H.place(Sv, "sear", -31.07)
        q_n, q_s = nearest_points(Pn, Ps)
        c = np.array([(q_n.x + q_s.x) / 2, (q_n.y + q_s.y) / 2])
        rs = c - np.array(H.PIV["sear"]); rn = c - np.array(H.PIV["nut"])
        # normal along the line from the nut pivot (rim concentric to the nut pivot): unit radial of the nut
        nrm = rn / np.linalg.norm(rn)
        arm_s = abs(rs[0] * nrm[1] - rs[1] * nrm[0])
        N = T_close / max(arm_s, 0.5)
        Tf = MU_RIM * N * float(np.linalg.norm(rn))          # tangential friction x radius about the nut pivot
        W += Tf * math.radians(1.0) * 1e-3
        rows.append({"nut_deg": float(th), "N_N": round(N, 2), "T_friction_Nmm": round(Tf, 2)})
    return W, T_close, rows


def main():
    out = {"recommended": {k: {**v, "c_B": list(v["c_B"])} for k, v in REC.items()}, "restitution": E_REST}
    st = statics()
    out["statics"] = st
    ns = (st["nut"]["angle_sleeve"], st["nut"]["contact_arm_mm"])
    ss = (-st["sear"]["a_open_head"], st["sear"]["contact_arm_mm"])
    cn, ln, pn = sleeve_law(REC["nut"])
    cs, ls, ps = sleeve_law(REC["sear"])
    out["laws"] = {"nut": pn, "sear": ps}
    # regression: the patched model reproduces session 1's base case (hard stops, TRIG-HW angles)
    b0 = RMOD._brief(RMOD.run(331.0, 154.0, RMOD.K_HARD))
    old = [r for r in RMOD_JSON["sensitivity"] if r["F0_N"] == 331.0 and r["what"] == "base"][0]
    out["regression_331_154_hard"] = {"now": {"nut_E_J": b0["nut_E_J"], "sear_E_J": b0["sear_E_J"]},
                                      "session1": {"nut_E_J": old["nut_E_J"], "sear_E_J": old["sear_E_J"]}}
    print("regression", out["regression_331_154_hard"], flush=True)
    cases = []
    for F0 in (331.0, 408.0, 600.0):
        for gr in (0.0, 154.0, 400.0):
            for z in (0.0, 0.05):
                r = RMOD.run(F0, gr, RMOD.K_HARD, zeta=z, curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=ss,
                             e_stop=E_REST)
                row = {"F0_N": F0, "bolt_gr": gr, "zeta": z}
                for part, law, (a0, arm), spec in (("nut", ln, ns, REC["nut"]), ("sear", ls, ss, REC["sear"])):
                    d = r[part]
                    if d.get("E_impact_J") is None:
                        row[part] = {"no_contact": True}
                        continue
                    t = (spec["d_sleeve"] - spec["d_pin"]) / 2
                    dl = law(d["pen_mm"])
                    row[part] = {"E_J": d["E_impact_J"], "F_N": d["peak_force_N"], "pen_mm": d["pen_mm"],
                                 "strain": dl / t, "max_angle_deg": a0 + math.degrees(d["pen_mm"] / arm),
                                 "pin_MPa": d["peak_force_N"] / 2 * (spec["a"] - spec["w"] / 4) / (math.pi * spec["d_pin"] ** 3 / 32),
                                 "t_contact_ms": d["t_contact_ms"], "E_rebound_J": d.get("E_rebound_J")}
                cases.append(row)
                print(F0, gr, z, {p: {k: round(v, 3) for k, v in row[p].items() if isinstance(v, float)} for p in ("nut", "sear")}, flush=True)
    out["cases"] = cases
    # EA 160 kN factor for these stops (154 gr, undamped)
    fac = {}
    for F0 in (331.0, 600.0):
        kw = dict(curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=ss, e_stop=E_REST)
        b = RMOD.run(F0, 154.0, RMOD.K_HARD, **kw)
        s = RMOD.run(F0, 154.0, RMOD.K_HARD, k_str=RMOD.INPUTS["k_str_N_per_mm"]["value"] * 160.0 / 300.0, **kw)
        fac[F0] = {p: max(1.0, s[p]["E_impact_J"] / b[p]["E_impact_J"]) for p in ("nut", "sear")}
        print("EA160", F0, fac[F0], flush=True)
    out["EA160_factor"] = {str(k): v for k, v in fac.items()}
    design = {}
    for F0 in (331.0, 408.0, 600.0):
        f = fac[331.0 if F0 == 408.0 else F0]
        rows = [c for c in cases if c["F0_N"] == F0]
        design[F0] = {}
        for part in ("nut", "sear"):
            Eenv = max(c[part]["E_J"] for c in rows if "E_J" in c[part])
            Ed = Eenv * f[part]
            spec = REC[part]
            SD.STOPS[part] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
            nom = SD.solve_sleeve(Ed, spec["d_pin"], spec["d_sleeve"], spec["mat"], part)
            lo = SD.solve_sleeve(Ed, spec["d_pin"], spec["d_sleeve"], spec["mat"], part, E_c=40.0)
            hi = SD.solve_sleeve(Ed, spec["d_pin"], spec["d_sleeve"], spec["mat"], part, E_c=90.0)
            bare = SD.solve_hard(Ed, spec["d_pin"], part)
            arm = st[part]["contact_arm_mm"]
            a0 = ns[0] if part == "nut" else ss[0]
            dmax = lo["delta_layer_mm"] + lo["F_N"] / SD.k_bend(spec["d_pin"], spec["a"], spec["w"])
            design[F0][part] = {"E_env_J": Eenv, "E_design_J": Ed, "F_N": nom["F_N"], "strain": nom["strain"],
                                "strain_band": [hi["strain"], lo["strain"]], "F_band_N": [lo["F_N"], hi["F_N"]],
                                "pin_MPa": nom["pin_bending_MPa"], "pin_MPa_band_max": hi["pin_bending_MPa"],
                                "max_angle_deg_soft_end": a0 + math.degrees(dmax / arm),
                                "rebound_J": nom["rebound_J"],
                                "omitted_bare_pin": {"F_N": bare["F_N"], "pin_MPa": bare["pin_bending_MPa"],
                                                     "contact_MPa": bare["contact_p_MPa"]}}
            print("design", F0, part, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in design[F0][part].items() if k != "omitted_bare_pin"},
                  "bare", {k: round(v) for k, v in bare.items() if k in ("F_N", "pin_bending_MPa")}, flush=True)
    out["design"] = {str(k): v for k, v in design.items()}
    # sear spring at the deepest sear angle (soft end of the TPU band, 600 N design energy)
    hw = json.loads((HERE.parents[1] / "docs" / "trigger_hw" / "trig_hw.json").read_text(encoding="utf-8"))["sear_spring"]
    c36 = [r for r in hw["curve"] if r["sear_deg"] == -36.0][0]
    deepest = design[600.0]["sear"]["max_angle_deg_soft_end"]
    T_sp = c36["spring_Nmm"] + hw["rate_Nmm_per_deg"] * 0.5 * (deepest - 36.0)   # leg turns ~0.5 deg per sear deg
    out["sear_spring_at_deepest"] = {"sear_deg": -deepest, "spring_Nmm": T_sp,
                                     "sigma_MPa": hw["sigma_max_MPa"] * T_sp / hw["T_max"], "Rm_MPa": hw["Rm_MPa"],
                                     "_note": "leg-to-sear ratio 0.5 deg/deg from the TRIG-HW curve (-36..-35 rows), linear extrapolation"}
    # nut rebound vs rim friction
    W, Tc, rows = rim_friction_work(ns[0])
    reb = max(c["nut"].get("E_rebound_J") or 0.0 for c in cases if "E_J" in c["nut"])
    out["nut_rebound"] = {"E_rebound_max_J": reb, "rim_friction_work_to_20deg_J": W, "sear_closing_Nmm_at_rim": Tc,
                          "mu": MU_RIM, "rows": rows[::5],
                          "verdict": "rebound may carry the nut back under 20 deg" if reb > W else "rim friction stops the rebound above 20 deg"}
    print("rebound", out["nut_rebound"]["E_rebound_max_J"], W, flush=True)
    out["sear_spring_leg"] = leg_reach()
    print("leg", out["sear_spring_leg"], flush=True)
    (HERE / "stops_recommended.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8", newline="\n")


def leg_reach():
    """Sear angle at which the sear spring's working leg (straight, from pin D, TRIG-HW leg model on the sear's centre
    band) no longer reaches the lobe, for the 7.0 mm leg and a 7.5 mm one; and whether lead L's lobe trim leaves the
    leg any seat at the rim rest and at -36 deg."""
    D = T.PIN_D["c"]
    Sv = H.sear_vs_nut_B()
    out = {}
    for L in (7.0, 7.5):
        lost, seat = None, []
        for s in np.arange(-30.0, -50.01, -0.25):
            a, p = T.leg_contact(tuple(D), L, H.place(Sv, "sear", float(s)), -60.0, 15.0)
            if a is None:
                lost = float(s)
                break
            q = H.place(Point(p), "sear", -float(s))
            seat.append([float(s), round(q.x, 3), round(q.y, 3)])
        out[f"leg_{L}"] = {"loses_lobe_at_sear_deg": lost, "seat_in_sear_frame_last": seat[-1] if seat else None,
                           "seat_in_sear_frame_-31": seat[4] if len(seat) > 4 else None}
    sl = Point(REC["sear"]["c_B"]).buffer(REC["sear"]["d_sleeve"] / 2, 96)
    St = Sv.difference(SL.sweep_in_sear_frame(sl, -33.983, 2.0))
    out["lead_L_trimmed_leg_contact"] = {str(s): T.leg_contact(tuple(D), 7.0, H.place(St, "sear", s), -60.0, 15.0)[0]
                                         for s in (-31.07, -36.0)}
    return out


RMOD_JSON = json.loads((HERE / "release_model.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
