"""TRIG-STOPS session 3: the stepped-lobe lead for the sear open stop, end to end (not a recommendation yet).

The lead (sear_seat_scan.json `concepts.stepped_lobe_lead`): the lobe's top-left corner is kept only as a rib in the
plane of the sear spring's leg, so the 7.5 mm leg keeps its whole seat (reach -47.75 deg on the uncut lobe); across the
rest of the sear's width the lobe is cut where a shortened Ø3 + TPU 95A sleeve sweeps it (as lead L). In the rib's
plane the bare Ø3 dowel clears the uncut sear over the sweep (`bare_dowel_sweep_to_uncut_sear_mm`: 0.39 mm at
B(-202.0, 14.5), 0.55 mm at B(-202.25, 14.5)); plate walls and 2D clearances as for lead L (`walls_and_clearances`).
Here:
  spring   the 7.5 mm leg on a d 1.3 wire torsion spring (Di 3.0, D 4.3, 3.5 coils, E 206 GPa): rate, preload for
           TRIG-HW's 28.13 N mm closing at the latch, cocking balance (>= 1.5 x the trigger's opening push, -31..-19 deg),
           largest torque and wire stress to -47 deg; the d 1.2 3-coil spring for comparison;
  release  release_model.run with the nut stop of design F (TPU 95A OD 6.5, 42.85 deg, arm 7.79) and the stepped-lobe
           sear stop (sleeve 8.1 mm long; OD 6.0 at B(-202.0, 14.5) or OD 6.5 at B(-202.25, 14.5)), TPU hysteresis
           (e 0.5), the new spring's closing curve in place of TRIG-HW's, at 331 / 408 / 600 N x bolts 0 / 154 / 400 gr
           x contact damping 0 / 0.05, the EA 160 kN factor, design energies, energy method (TPU E 60, band 40-90),
           deepest sear angle at the soft end against the leg's reach -47.75 deg with 1 deg margin.
  combo    the case session 3 points to: the 7.0 mm leg modelled as the wire (reach on the uncut rib), the d 1.3
           spring, the OD 6.5 sleeve split around the rib at the CAD leg plane (y 1.2-2.4): 7.7 mm of sleeve.
  wire     TRIG-HW's leg is a line; the real leg is a Ø1.2 wire (its surface meets the sear 0.6 mm earlier). On the
           uncut sear: reach, latch angle and both springs (tuned to 28.13 N mm at the latch, or to the 1.5
           cocking balance) for legs of 6.42 (as CAD-D5 draws it), 7.0 and 7.5 mm.
    python docs/trig_stops/sear_stepped_lobe.py   -> docs/trig_stops/sear_stepped_lobe.json   (about 3 min)
Labels: geometry and dynamics simulated; spring, wire Rm (2150 MPa at d 1.3, interpolated EN 10270-1 DH), TPU data and
restitution assumed. The leg's y plane (1.2-2.4) is read from the CAD export pack (handoff, Next steps 1); the rib's
width and plane are NOT checked in SolidWorks yet (session 4).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import sear_seat_scan as Q  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import stops_recommended as SR  # noqa: E402
import release_model as RMOD  # noqa: E402
import stop_designs as SD  # noqa: E402
import trig_hw as T  # noqa: E402

E_WIRE = 206000.0
SPRINGS = {"d1.3_3.5coils": {"d": 1.3, "D": 4.3, "n": 3.5, "Rm": 2150.0},
           "d1.2_3coils (TRIG-HW)": {"d": 1.2, "D": 4.2, "n": 3.0, "Rm": 2180.0}}
SLEEVE_W = 8.1          # sear width 10.5 - rib 2.0 - 2 x 0.2
VARIANTS = {"OD6.0": {"c_B": (-202.0, 14.5), "d_sleeve": 6.0}, "OD6.5": {"c_B": (-202.25, 14.5), "d_sleeve": 6.5}}
LEG_REACH = -47.75


def spring(spec, rows):
    d, D, n = spec["d"], spec["D"], spec["n"]
    rate = E_WIRE * d ** 4 / (64.0 * D * n) * math.pi / 180.0
    C = D / d
    Ki = (4 * C * C - C - 1) / (4 * C * (C - 1))
    sig = Ki * 32.0 / (math.pi * d ** 3)
    ok = [r for r in rows if r.get("leg_deg") is not None]
    s0 = next(r for r in ok if r["sear_deg"] == 0.0)
    T0 = Q.T_LATCH / s0["ratio"]
    curve = [{"sear_deg": r["sear_deg"], "spring_Nmm": T0 + rate * (s0["leg_deg"] - r["leg_deg"]),
              "closing_Nmm": r["ratio"] * (T0 + rate * (s0["leg_deg"] - r["leg_deg"]))} for r in ok]
    by = {c["sear_deg"]: c for c in curve}
    ab = [(r["sear_deg"], by[r["sear_deg"]]["closing_Nmm"] / r["sear_opening_Nmm"]) for r in Q.HW["approach_balance"]["rows"]
          if r.get("sear_opening_Nmm") and r["sear_opening_Nmm"] > 1e-6 and r["sear_deg"] in by]
    w = min(ab, key=lambda t: t[1])
    Tm = max(c["spring_Nmm"] for c in curve if c["sear_deg"] >= -47.0)
    return {"rate_Nmm_per_deg": round(rate, 3), "Ki": round(Ki, 3), "T0_Nmm": round(T0, 2),
            "latch_closing_Nmm": round(T0 * s0["ratio"], 2), "cocking_worst": [w[0], round(w[1], 3)],
            "T_max_Nmm": round(Tm, 1), "sigma_max_MPa": round(sig * Tm, 0), "sigma_over_Rm": round(sig * Tm / spec["Rm"], 3),
            "Rm_MPa": spec["Rm"], "body_len_mm": round((n + 1) * d, 2), "OD_mm": round(D + d, 2)}, curve


def patch_release_spring(curve, reach=LEG_REACH):
    """Replace release_model's sear closing table (opening angle rad -> closing N m) by this spring's; zero past the
    leg's reach (the leg is off the lobe)."""
    op = np.array([-c["sear_deg"] for c in curve]) * math.pi / 180.0
    tq = np.array([c["closing_Nmm"] for c in curve]) * 1e-3
    f = PchipInterpolator(op, tq, extrapolate=True)
    tab = f(RMOD._PH)
    tab[RMOD._PH > -reach * math.pi / 180.0] = 0.0
    RMOD.TSEAR = tab


def wire_model():
    """TRIG-HW's leg model is a line. The leg is a Ø1.2 wire: its surface meets the sear 0.6 mm before the centreline
    does, i.e. the centreline meets the sear grown by 0.6 mm. On the UNCUT sear (the stepped lobe's rib), for legs of
    6.42 mm (CAD-D5 draws S1 from r 1.5 to 6.42, its tip corner on the flank), 7.0 and 7.5 mm: reach, latch angle,
    and each spring tuned two ways (28.13 N mm at the latch; preload for the 1.5 cocking balance)."""
    SVb = Q.SV.buffer(0.6, 32)
    out = {}
    abr = [r for r in Q.HW["approach_balance"]["rows"] if r.get("sear_opening_Nmm") and r["sear_opening_Nmm"] > 1e-6]
    for L in (6.42, 7.0, 7.5):
        ok = [r for r in Q.leg_track(SVb, L) if r.get("leg_deg") is not None]
        s0 = next(r for r in ok if r["sear_deg"] == 0.0)
        by = {r["sear_deg"]: r for r in ok}
        row = {"reach_deg": ok[-1]["sear_deg"], "leg_deg_at_latch": s0["leg_deg"], "ratio_at_latch": s0["ratio"], "springs": {}}
        for k, sp in SPRINGS.items():
            d, D, n = sp["d"], sp["D"], sp["n"]
            rate = E_WIRE * d ** 4 / (64.0 * D * n) * math.pi / 180.0
            C = D / d
            sig = (4 * C * C - C - 1) / (4 * C * (C - 1)) * 32.0 / (math.pi * d ** 3)
            T28 = Q.T_LATCH / s0["ratio"]
            Tbal = max([T28] + [1.5 * r["sear_opening_Nmm"] / by[r["sear_deg"]]["ratio"] - rate * (s0["leg_deg"] - by[r["sear_deg"]]["leg_deg"])
                                for r in abr if r["sear_deg"] in by])
            res = {}
            for lab, T0 in (("latch_28.13", T28), ("cocking_1.5", Tbal)):
                cl = {r["sear_deg"]: r["ratio"] * (T0 + rate * (s0["leg_deg"] - r["leg_deg"])) for r in ok}
                cock = min(cl[r["sear_deg"]] / r["sear_opening_Nmm"] for r in abr if r["sear_deg"] in cl)
                Tm = max(T0 + rate * (s0["leg_deg"] - r["leg_deg"]) for r in ok if r["sear_deg"] >= -47.0)
                res[lab] = {"T0_Nmm": round(T0, 2), "latch_closing_Nmm": round(T0 * s0["ratio"], 2), "cocking_min": round(cock, 3),
                            "T_max_Nmm": round(Tm, 1), "sigma_max_MPa": round(sig * Tm), "sigma_over_Rm": round(sig * Tm / sp["Rm"], 3)}
            row["springs"][k] = res
        out[str(L)] = row
        print("wire leg", L, row, flush=True)
    return out


def walls_and_clearances(v, E):
    """sear_lobe_scan.evaluate at the variant (plate walls round the Ø3 hole, 2D sleeve clearances, bare-pin angle).
    The 2D leg-sweep clearance is to the sleeve's outline; the sleeve pieces sit outside the leg's plane, where only
    the bare dowel is (its clearance = sleeve's + (OD - 3) / 2)."""
    r = SL.evaluate(tuple(v["c_B"]), v["d_sleeve"], E=E)
    return {"lig_min_mm": r["lig_min"], "clear_mm": r["clear"], "a_bare_pin_head_deg": r["a_bare_pin_head"],
            "bare_dowel_to_leg_sweep_mm": round(r["clear"]["spring_leg_sweep"] + (v["d_sleeve"] - 3.0) / 2, 3)}


def run_variant(name, v, w_sl, leg_reach, cn, ns, E=None):
    spec = {"c_B": v["c_B"], "d_pin": 3.0, "d_sleeve": v["d_sleeve"], "mat": "TPU95A", "a": 6.0, "w": w_sl,
            "R_part": 6.0}
    sl = Point(v["c_B"]).buffer(v["d_sleeve"] / 2, 96)
    a_open = T.first_contact_deg(SL.HEAD, "sear", sl, -31.5, -36.5, 0.01)
    arm, pt = SR.contact_arm(SL.HEAD, "sear", v["c_B"], v["d_sleeve"], a_open - 0.02)
    ss = (-a_open, arm)
    cs, ls, ps = SR.sleeve_law(spec)
    # in the rib's plane only the bare Ø3 dowel is there: its sweep (sear frame, a_open..+2.0) to the uncut sear
    bare = SL.sweep_in_sear_frame(Point(v["c_B"]).buffer(1.5, 64), a_open, 2.0).distance(Q.SV)
    res = {"spec": {**spec, "c_B": list(v["c_B"])}, "a_open_deg": a_open, "contact_arm_mm": round(arm, 3),
           "contact_point_B": pt, "law": ps, "bare_dowel_sweep_to_uncut_sear_mm": round(bare, 3), "cases": []}
    if E is not None:
        res["walls_and_clearances"] = walls_and_clearances(v, E)
    print(name, "a_open", a_open, "bare dowel to uncut sear", round(bare, 3), res.get("walls_and_clearances"), flush=True)
    t_wall = (v["d_sleeve"] - 3.0) / 2
    for F0 in (331.0, 408.0, 600.0):
        for gr in (0.0, 154.0, 400.0):
            for z in (0.0, 0.05):
                r = RMOD.run(F0, gr, RMOD.K_HARD, zeta=z, curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=ss,
                             e_stop=SR.E_REST)
                d = r["sear"]
                row = {"F0_N": F0, "bolt_gr": gr, "zeta": z, "nut_E_J": r["nut"].get("E_impact_J"),
                       "nut_F_N": r["nut"].get("peak_force_N")}
                if d.get("E_impact_J") is not None:
                    row.update({"sear_E_J": d["E_impact_J"], "sear_F_N": d["peak_force_N"],
                                "sear_strain": ls(d["pen_mm"]) / t_wall,
                                "sear_max_deg": -a_open + math.degrees(d["pen_mm"] / arm)})
                res["cases"].append(row)
                print(name, F0, gr, z, {k: round(x, 3) for k, x in row.items() if isinstance(x, float)}, flush=True)
    fac = {}
    for F0 in (331.0, 600.0):
        kw = dict(curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=ss, e_stop=SR.E_REST)
        b = RMOD.run(F0, 154.0, RMOD.K_HARD, **kw)
        s = RMOD.run(F0, 154.0, RMOD.K_HARD, k_str=RMOD.INPUTS["k_str_N_per_mm"]["value"] * 160.0 / 300.0, **kw)
        fac[F0] = max(1.0, s["sear"]["E_impact_J"] / b["sear"]["E_impact_J"])
    res["EA160_factor"] = {str(k): v2 for k, v2 in fac.items()}
    SD.STOPS["sear"] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
    design = {}
    for F0 in (331.0, 408.0, 600.0):
        Eenv = max(c["sear_E_J"] for c in res["cases"] if c["F0_N"] == F0 and c.get("sear_E_J") is not None)
        Ed = Eenv * fac[331.0 if F0 == 408.0 else F0]
        nom = SD.solve_sleeve(Ed, 3.0, v["d_sleeve"], "TPU95A", "sear")
        lo = SD.solve_sleeve(Ed, 3.0, v["d_sleeve"], "TPU95A", "sear", E_c=40.0)
        hi = SD.solve_sleeve(Ed, 3.0, v["d_sleeve"], "TPU95A", "sear", E_c=90.0)
        dmax = lo["delta_layer_mm"] + lo["F_N"] / SD.k_bend(3.0, spec["a"], spec["w"])
        deep = -a_open + math.degrees(dmax / arm)
        design[str(F0)] = {"E_env_J": Eenv, "E_design_J": Ed, "F_N": nom["F_N"], "strain": nom["strain"],
                           "strain_band": [hi["strain"], lo["strain"]], "pin_MPa": nom["pin_bending_MPa"],
                           "pin_MPa_band_max": hi["pin_bending_MPa"], "deepest_deg_soft_end": deep,
                           "margin_to_leg_reach_deg": -leg_reach - deep,
                           "dyn_max_deg": max(c["sear_max_deg"] for c in res["cases"] if c["F0_N"] == F0 and c.get("sear_max_deg"))}
        print(name, "design", F0, {k: round(x, 3) for k, x in design[str(F0)].items() if isinstance(x, float)}, flush=True)
    res["design"] = design
    res["leg_reach_deg"] = leg_reach
    return res


def main():
    rows = Q.leg_curve(L=7.5, step=0.25)
    out = {"_labels": "geometry, dynamics simulated; spring, Rm, TPU assumed", "sleeve_w_mm": SLEEVE_W,
           "leg_reach_deg": LEG_REACH, "springs": {}}
    curves = {}
    for k, sp in SPRINGS.items():
        out["springs"][k], curves[k] = spring(sp, rows)
        print(k, out["springs"][k], flush=True)
    patch_release_spring(curves["d1.3_3.5coils"])
    st = json.loads((HERE / "stops_recommended.json").read_text(encoding="utf-8"))["statics"]["nut"]
    ns = (st["angle_sleeve"], st["contact_arm_mm"])
    cn, _, _ = SR.sleeve_law(SR.REC["nut"])
    out["nut_stop"] = {"angle_deg": ns[0], "arm_mm": ns[1]}
    out["variants"] = {}
    E = SL.env_all()
    for name, v in VARIANTS.items():
        out["variants"][name] = run_variant(name, v, SLEEVE_W, LEG_REACH, cn, ns, E=E)
    # the combination session 3 points to: 7.0 mm leg modelled as the Ø1.2 wire (reach -49.0 on the uncut rib), d 1.3
    # 3.5-coil spring at 28.13 N mm at the latch, OD 6.5 sleeve split around the rib at the CAD leg plane (y 1.2-2.4):
    # 5.65 + 2.05 = 7.7 mm of sleeve
    SVb = Q.SV.buffer(0.6, 32)
    rows_w = [r for r in Q.leg_track(SVb, 7.0) if r.get("leg_deg") is not None]
    reach_w = rows_w[-1]["sear_deg"]
    spw, curve_w = spring(SPRINGS["d1.3_3.5coils"], rows_w)
    out["wire7.0_d1.3"] = {"reach_deg": reach_w, "spring": spw}
    print("wire 7.0 d1.3", reach_w, spw, flush=True)
    patch_release_spring(curve_w, reach_w)
    out["variants"]["OD6.5_w7.7_wire7.0_d1.3"] = run_variant("OD6.5_w7.7_wire7.0", VARIANTS["OD6.5"], 7.7, reach_w, cn, ns,
                                                             E=E)
    out["wire_model_uncut"] = wire_model()
    (HERE / "sear_stepped_lobe.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8",
                                                 newline="\n")


if __name__ == "__main__":
    main()
