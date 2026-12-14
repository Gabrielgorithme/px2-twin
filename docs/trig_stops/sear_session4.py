"""TRIG-STOPS session 4: the stepped-lobe sear stop closed on stock hardware (handoff, Next steps (session 4)).

spring   HW-BUY's stock sear spring (handoff HW-BUY decision 2: d 1.2, OD 6.0 so D 4.8 and Di 3.6, 3 coils, 180 deg legs)
         carrying session 3's 7.0 mm wire-model leg on the uncut rib. Tuned two ways: TRIG-HW's 28.13 N mm closing at
         the latch, or the preload for the 1.5 cocking balance (decision 11). Rate, Wahl factor, largest torque to
         -47 deg, wire stress (E 206 GPa, Rm 2180 MPa at d 1.2, EN 10270-1 DH), leg angles (installed and free included
         angle from TRIG-HW's 197.2 deg at its -18.59 deg leg), body length. Session 3's d 1.3 3.5-coil spring is
         repeated for comparison (no stock source: HW-BUY found d 1.2 only).
         Session 6: the installed angle also follows leg S2, whose tangent under pin C turns when the coil axis moves
         (sessions 4-5 held S2 at TRIG-HW's centred-coil 182.88 deg; seated on the Ø3 pin D it is 180.77 deg, so the
         installed included angle is 198.6 deg, not 200.8). Scale acceptance of the final spring (TRIG-REVIEW-CHK's
         method, kitchen scale at 7.0 mm on a jig at the installed angle): the lowest reading that keeps the cocking
         balance >= 1.5 against TRIG-REVIEW-CHK's stiffest accepted trigger spring (2.68 kg at L 22.76, push scaled
         from TRIG-HW's 67.035 N mm at 26.58 N), and TRIG-REVIEW-CHK's 0.80 kg top.
coil     where the coil really sits: its bore (Di 3.6) is loose on pin D, and the two legs push it one way (S1's
         reaction at the lobe, S2's under pin C, both perpendicular to their leg), so the coil axis sits off the pin
         axis by (Di - d_pin) / 2 along that push. For pin D Ø2 (today, 0.8 mm) and Ø3 (0.3 mm), centred and seated:
         leg reach (wire model, tracked to -62 deg) for legs of 6.9 / 7.0 / 7.1 mm (cut by hand to +-0.1), latch
         closing and wire stress at the 1.5 balance, and the coil's 2D clearance to the trigger's sweep, the Tensioner,
         pin C and the midarm (rule >= 0.2 mm); Ø3 hole walls at pin D.
trim     the lobe cut in the sleeve's planes: the lobe material inside the sweep of the sleeve (grown by a 0.2 mm
         running clearance) over the sear's free swing (+2.0 -> first head contact), its outline (an arc about the
         sear pivot plus the original outline), area and depth, distance to the head, and the close-stop angle the
         true sleeve then gives (TRIG-STOPS' twin rows cover 0.8-3.2 deg).
release  release_model.run with design F at the nut and the lead's sear stop (Ø3 + OD 6.5 sleeve at B(-202.25, 14.5),
         one piece 8.1 mm long beside a 2.0 mm rib at the sear's +y face), the final spring's closing curve (zero past
         the leg's reach), at 331 / 408 / 600 N x bolts 0 / 154 / 400 gr x contact damping 0 / 0.05, e 0.5, for three
         sleeve moduli: TPU 95A as assumed (E_c 60, band 40-90) and the two ends of session 3's measured window (93.4
         and 146.2 MPa, no band: the modulus is then measured on the printed sleeve). Design energies = envelope x
         the EA 160 kN factor (decision 2); energy method for strain, pin and deepest angle against the reach of the
         shortest leg the cut tolerance allows; nut energies from the same runs; wire stress at each load's deepest
         angle.
floor    the reject floor for the reel (session 4's audit): the softest measured E_c either sleeve may have (sear
         sleeve at 0.60 at 600 N, which bench test 4 fires at; the leg reach at 600 N with and without a 1 deg margin);
         the release rerun with the sear sleeve at the floor, and the nut sleeve at the floor with the largest nut
         energy of all four runs, plus its own 0.60-at-600 N and 0.40-at-408 N moduli.
bench    the sleeve compression test (bench sheet, test 0b): approach of a sleeve on a Ø3 dowel squeezed between two
         flats -> E_c through the same law (F = 4/3 E_c L sqrt(d_o) delta^1.5 / t per contact), expected readings.
    python docs/trig_stops/sear_session4.py   -> docs/trig_stops/sear_session4.json   (1-5 min)
Labels: geometry and dynamics simulated; spring data (E, Rm, Wahl), elastomer data and restitution assumed; the stock
spring's size is HW-BUY's (a shop listing), not measured; the leg-force direction neglects friction (assumed).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import sear_seat_scan as Q  # noqa: E402
import sear_stepped_lobe as SSL  # noqa: E402
import stops_recommended as SR  # noqa: E402
import release_model as RMOD  # noqa: E402
import stop_designs as SD  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import stop_search as SS  # noqa: E402
import trig_hw as T  # noqa: E402
import hw_geom as H  # noqa: E402
from shapely.geometry import Point  # noqa: E402
import shapely  # noqa: E402

E_WIRE = SSL.E_WIRE
STOCK = {"d": 1.2, "D": 4.8, "n": 3.0, "Rm": 2180.0}           # HW-BUY: stock 1.2 mm, OD 6, 3 coils, 180 deg
D13 = SSL.SPRINGS["d1.3_3.5coils"]
DI_STOCK = STOCK["D"] - STOCK["d"]                              # 3.6 mm bore
LEG, LEG_TOL = 7.0, 0.1                                         # S1 from the coil axis, cut by hand to +-0.1 mm
PIN_D_NEW = 3.0                                                 # ISO 8734 3 x L in place of the Ø2 pin D
LEAD = {"c_B": (-202.25, 14.5), "d_sleeve": 6.5}
W_SLEEVE = 8.1                                                  # 10.5 sear - 2.0 rib at the +y face - 2 x 0.2
TRIM_CLEAR = 0.2                                                # sleeve-to-trimmed-lobe running clearance
TRIM_END = 0.0      # the grown sleeve is swept from the head contact to 0.0 deg: the true sleeve then meets the trimmed
                    # lobe at about +1.9 deg (the close stop; twin rows cover 0.8-3.2)
HW_INSTALLED_DEG, HW_LEG_LATCH_DEG = 197.2, -18.59              # TRIG-HW §4.3 (line-model leg at the latch)
STRAIN_LONG, STRAIN_MAX, PIN_LIMIT = 0.40, 0.60, 743.0
MODULI = {"TPU95A_assumed": (60.0, (40.0, 90.0)), "measured_93.4": (93.4, None), "measured_146.2": (146.2, None)}
PD0 = tuple(Q.PD)
SVB = Q.SV.buffer(0.6, 32)                                      # wire model: the sear grown by the wire radius


def s2_dir(pd):
    """Direction (deg, frame B) of leg S2 from the coil axis pd: the tangent passing under pin C grown by the wire
    radius (as push_dir). Session 6."""
    cC, rC = T.PIN_C["c"], T.PIN_C["d"] / 2 + 0.6
    Dc = math.hypot(cC[0] - pd[0], cC[1] - pd[1])
    return math.degrees(math.atan2(cC[1] - pd[1], cC[0] - pd[0]) + math.asin(rC / Dc))


S2_HW_DEG = s2_dir(PD0)                                         # 182.88: TRIG-HW's coil centred on pin D


def track(L, pd=PD0):
    Q.PD = pd
    try:
        rows = [r for r in Q.leg_track(SVB, L, s_to=-62.0) if r.get("leg_deg") is not None]
    finally:
        Q.PD = PD0
    for r in rows:
        r["s2_deg"] = s2_dir(pd)
    return rows


def rate_sig(sp):
    d, D, n = sp["d"], sp["D"], sp["n"]
    C = D / d
    return (E_WIRE * d ** 4 / (64.0 * D * n) * math.pi / 180.0,
            (4 * C * C - C - 1) / (4 * C * (C - 1)) * 32.0 / (math.pi * d ** 3), (4 * C * C - C - 1) / (4 * C * (C - 1)))


def tune(sp, rows, T0):
    """Closing curve, cocking balance, largest torque (to -47 deg) and wire stress for preload torque T0 (N mm at the
    latch, spring side)."""
    rate, sig, Ki = rate_sig(sp)
    s0 = next(r for r in rows if r["sear_deg"] == 0.0)
    curve = [{"sear_deg": r["sear_deg"], "spring_Nmm": T0 + rate * (s0["leg_deg"] - r["leg_deg"]),
              "closing_Nmm": r["ratio"] * (T0 + rate * (s0["leg_deg"] - r["leg_deg"]))} for r in rows]
    by = {c["sear_deg"]: c for c in curve}
    abr = [r for r in Q.HW["approach_balance"]["rows"] if r.get("sear_opening_Nmm") and r["sear_opening_Nmm"] > 1e-6
           and r["sear_deg"] in by]
    w = min(((r["sear_deg"], by[r["sear_deg"]]["closing_Nmm"] / r["sear_opening_Nmm"]) for r in abr), key=lambda t: t[1])
    Tm = max(c["spring_Nmm"] for c in curve if c["sear_deg"] >= -47.0)
    pre = T0 / rate
    installed = HW_INSTALLED_DEG + (HW_LEG_LATCH_DEG - s0["leg_deg"]) - (S2_HW_DEG - s0["s2_deg"])   # session 6: S2 too
    return {"rate_Nmm_per_deg": round(rate, 3), "Ki": round(Ki, 3), "T0_Nmm": round(T0, 2), "preload_deg": round(pre, 2),
            "latch_closing_Nmm": round(T0 * s0["ratio"], 2), "cocking_worst": [w[0], round(w[1], 3)],
            "T_max_Nmm": round(Tm, 1), "sigma_max_MPa": round(sig * Tm), "sigma_over_Rm": round(sig * Tm / sp["Rm"], 3),
            "reach_deg": rows[-1]["sear_deg"], "leg_deg_at_latch": round(s0["leg_deg"], 2), "S2_deg": round(s0["s2_deg"], 2),
            "installed_included_deg": round(installed, 1), "free_included_deg": round(installed - pre, 1),
            "rebend_from_180_deg": round(installed - pre - 180.0, 1), "body_len_mm": round((sp["n"] + 1) * sp["d"], 2),
            "OD_mm": round(sp["D"] + sp["d"], 2), "closing_per_deg_of_bend_Nmm": round(rate * s0["ratio"], 2)}, curve


def balance_T0(sp, rows):
    rate = rate_sig(sp)[0]
    s0 = next(r for r in rows if r["sear_deg"] == 0.0)
    by = {r["sear_deg"]: r for r in rows}
    abr = [r for r in Q.HW["approach_balance"]["rows"] if r.get("sear_opening_Nmm") and r["sear_opening_Nmm"] > 1e-6
           and r["sear_deg"] in by]
    T28 = Q.T_LATCH / s0["ratio"]          # never below TRIG-HW's 28.13 N mm closing at the latch (as session 3)
    return max([T28] + [1.5 * r["sear_opening_Nmm"] / by[r["sear_deg"]]["ratio"]
                        - rate * (s0["leg_deg"] - by[r["sear_deg"]]["leg_deg"]) for r in abr])


def push_dir(rows, pd, s):
    """Unit vector of the two legs' net push on the coil at sear angle s (frictionless contacts): S1's reaction at the
    lobe (T / lever, perpendicular to S1, clockwise) and S2's at pin C (T / lever, perpendicular to S2: S2 runs from
    the coil axis tangent under pin C grown by the wire radius)."""
    r = next(x for x in rows if x["sear_deg"] == s)
    a = math.radians(r["leg_deg"])
    p = H.place(Point(r["seat_sear_frame"]), "sear", s)
    lev1 = math.hypot(p.x - pd[0], p.y - pd[1])
    cC, rC = T.PIN_C["c"], T.PIN_C["d"] / 2 + 0.6
    Dc = math.hypot(cC[0] - pd[0], cC[1] - pd[1])
    b = math.atan2(cC[1] - pd[1], cC[0] - pd[0]) + math.asin(rC / Dc)       # the tangent passing under pin C
    lev2 = Dc * math.cos(math.asin(rC / Dc))
    fx = math.sin(a) / lev1 - math.sin(b) / lev2
    fz = -math.cos(a) / lev1 + math.cos(b) / lev2
    n = math.hypot(fx, fz)
    return (fx / n, fz / n), math.degrees(b)


def coil():
    E = SS.env(); E.pop("pin_D")
    sear_sw = H.sweep(SS.S, "sear", -50.0, 2.5, 0.5)
    rows0 = track(LEG)
    out = {"pin_D_c_B": list(PD0), "walls_pin_D": {"d2": T.ligament(PD0, 1.0), "d3": T.ligament(PD0, 1.5)}, "configs": {}}
    dirs = {}
    for s in (0.0, -40.0):
        u, b = push_dir(rows0, PD0, s)
        dirs[str(s)] = {"unit": [round(u[0], 4), round(u[1], 4)], "deg": round(math.degrees(math.atan2(u[1], u[0])) % 360, 1),
                        "S2_deg": round(b, 2)}
    out["leg_push_on_coil"] = dirs
    u = [math.cos(math.radians(dirs["0.0"]["deg"])), math.sin(math.radians(dirs["0.0"]["deg"]))]
    for name, dpin, seated in (("pin_D_2_centred", 2.0, False), ("pin_D_2_seated", 2.0, True),
                               ("pin_D_3_seated", 3.0, True)):
        off = (DI_STOCK - dpin) / 2 if seated else 0.0
        pd = (PD0[0] + off * u[0], PD0[1] + off * u[1])
        c = Point(pd).buffer((STOCK["D"] + STOCK["d"]) / 2, 64)
        row = {"coil_axis_B": [round(pd[0], 3), round(pd[1], 3)], "offset_mm": round(off, 2),
               "coil_clear_mm": {**{k: round(c.distance(g), 3) for k, g in E.items()}, "sear_sweep": round(c.distance(sear_sw), 3)},
               "legs": {}}
        for L in (LEG - LEG_TOL, LEG, LEG + LEG_TOL):
            rows = track(L, pd)
            sp, _ = tune(STOCK, rows, balance_T0(STOCK, rows))
            row["legs"][str(round(L, 2))] = {k: sp[k] for k in ("reach_deg", "latch_closing_Nmm", "cocking_worst",
                                                                  "sigma_max_MPa", "sigma_over_Rm", "leg_deg_at_latch",
                                                                  "S2_deg", "installed_included_deg")}
        out["configs"][name] = row
        print("coil", name, row, flush=True)
    return out, u


G_STD = 9.80665
S1_TOP_KG, S1_HW_F_N, PUSH_HW_NMM = 2.68, 26.58, 67.035        # TRIG-REVIEW-CHK S1 top at L 22.76; TRIG-HW's n 22.4 row
SCALE_R_MM, SCALE_TOP_KG = 7.0, 0.80                            # kitchen scale on leg S1; TRIG-REVIEW-CHK's top


def scale_band(rows, fin):
    """Session 6: design S's sear spring accepted on a kitchen scale (TRIG-REVIEW-CHK's method) at its installed angle.
    Lowest reading for the 1.5 cocking balance against the stiffest accepted trigger spring, and the 0.80 kg top."""
    k = PUSH_HW_NMM / (PUSH_HW_NMM * S1_TOP_KG * G_STD / S1_HW_F_N)     # balance(S1 top) = balance(TRIG-HW push) * k
    lo, hi = 20.0, 80.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if tune(STOCK, rows, mid)[0]["cocking_worst"][1] * k >= 1.5:
            hi = mid
        else:
            lo = mid
    kg_lo = math.ceil(hi / SCALE_R_MM / G_STD * 100.0) / 100.0        # rounded up to the scale's 10 g
    out = {"jig_included_deg": fin["installed_included_deg"], "S1_push_top_Nmm": round(PUSH_HW_NMM / k, 2),
           "T0_min_Nmm": round(hi, 2), "kg_min_exact": round(hi / SCALE_R_MM / G_STD, 4), "rows": {}}
    for kg in (0.66, kg_lo, round(fin["T0_Nmm"] / SCALE_R_MM / G_STD, 3), SCALE_TOP_KG):   # 0.66: TRIG-REVIEW-CHK's low end
        sp = tune(STOCK, rows, kg * G_STD * SCALE_R_MM)[0]
        out["rows"][f"{kg:.3f} kg"] = {"T0_Nmm": sp["T0_Nmm"], "latch_closing_Nmm": sp["latch_closing_Nmm"],
                                       "cocking_vs_S1_top": round(sp["cocking_worst"][1] * k, 3),
                                       "sigma_max_MPa": sp["sigma_max_MPa"], "sigma_over_Rm": sp["sigma_over_Rm"],
                                       "free_included_deg": sp["free_included_deg"]}
    # the free-angle mistake this replaces: bent to sessions 4-5's 194.6 deg on the true installed angle
    sp = tune(STOCK, rows, rate_sig(STOCK)[0] * (fin["installed_included_deg"] - 194.6))[0]
    out["bent_to_194.6_free"] = {"T0_Nmm": sp["T0_Nmm"], "cocking_vs_S1_top": round(sp["cocking_worst"][1] * k, 3)}
    # and a spring accepted on TRIG-REVIEW-CHK's 197.2 deg jig (today's design), then fitted to design S
    for kg in (0.66, 0.80):
        T0 = kg * G_STD * SCALE_R_MM + rate_sig(STOCK)[0] * (fin["installed_included_deg"] - HW_INSTALLED_DEG)
        sp = tune(STOCK, rows, T0)[0]
        out[f"jig_197.2_{kg:.2f}kg_fitted"] = {"T0_Nmm": sp["T0_Nmm"], "sigma_max_MPa": sp["sigma_max_MPa"],
                                               "sigma_over_Rm": sp["sigma_over_Rm"]}
    return out


def springs(u):
    """The stock spring and session 3's d 1.3 spring on the 7.0 mm leg, coil centred (as session 3), and the final
    configuration: the stock spring on a Ø3 pin D, coil seated."""
    rows = track(LEG)
    s0 = next(r for r in rows if r["sear_deg"] == 0.0)
    T28 = Q.T_LATCH / s0["ratio"]
    out = {"centred": {}}
    for name, sp in (("stock_d1.2_OD6_3coils", STOCK), ("d1.3_3.5coils (session 3)", D13)):
        for lab, T0 in (("latch_28.13", T28), ("cocking_1.5", balance_T0(sp, rows))):
            out["centred"][f"{name} | {lab}"], _ = tune(sp, rows, T0)
            print(name, lab, out["centred"][f"{name} | {lab}"], flush=True)
    off = (DI_STOCK - PIN_D_NEW) / 2
    pd = (PD0[0] + off * u[0], PD0[1] + off * u[1])
    rows_f = track(LEG, pd)
    fin, curve = tune(STOCK, rows_f, balance_T0(STOCK, rows_f))
    short = track(LEG - LEG_TOL, pd)
    fin["reach_shortest_leg_deg"] = short[-1]["sear_deg"]
    rows_c = track(LEG - LEG_TOL)
    fin["reach_shortest_leg_coil_centred_deg"] = rows_c[-1]["sear_deg"]
    rate, sig, _ = rate_sig(STOCK)
    for dbend in (-1.0, 1.0, -2.0, 2.0):         # S2 bent off its free angle by dbend deg (more bend = more preload)
        sp2, _ = tune(STOCK, rows_f, fin["T0_Nmm"] + rate * dbend)
        fin[f"bend_{dbend:+.0f}deg"] = {k: sp2[k] for k in ("latch_closing_Nmm", "cocking_worst", "sigma_max_MPa", "sigma_over_Rm")}
    fin["scale_acceptance"] = scale_band(rows_f, fin)
    out["final"] = {"config": "stock d 1.2 OD 6 3 coils, S1 7.0 mm (wire model), pin D Ø3, coil seated", "coil_axis_B":
                    [round(pd[0], 3), round(pd[1], 3)], **fin}
    print("final spring", out["final"], flush=True)
    return out, curve, sig


def trim(a_open):
    """Lobe cut in the sleeve's planes and the close stop it gives."""
    c, R = LEAD["c_B"], LEAD["d_sleeve"] / 2
    PS = Q.PS
    sw = SL.sweep_in_sear_frame(Point(c).buffer(R + TRIM_CLEAR, 192), a_open, TRIM_END, step=0.1)
    cut = SL.LOBE.intersection(sw)
    d = SS.S.difference(cut)            # drop the zero-area slivers a polygon difference leaves on the old outline
    parts = [g for g in getattr(d, "geoms", [d]) if g.geom_type == "Polygon" and g.area > 1e-3]
    St = max(parts, key=lambda g: g.area).buffer(-1e-3, 16).buffer(1e-3, 16)   # opening: no zero-width spikes
    P = shapely.get_coordinates(cut)
    rc = math.hypot(c[0] - PS[0], c[1] - PS[1])
    r_arc = rc - R - TRIM_CLEAR
    on_arc = [p for p in P if abs(math.hypot(p[0] - PS[0], p[1] - PS[1]) - r_arc) < 0.02]
    ang = [math.degrees(math.atan2(p[1] - PS[1], p[0] - PS[0])) for p in on_arc]
    i0, i1 = ang.index(min(ang)), ang.index(max(ang))
    sl = Point(c).buffer(R, 192)
    close = T.first_contact_deg(St, "sear", sl, 0.0, 8.0, 0.02)
    a_head = T.first_contact_deg(St, "sear", sl, 0.0, -40.0, 0.02)
    gaps = [(x * 0.5, H.place(St, "sear", x * 0.5).distance(sl)) for x in range(int(2 * (a_open + 0.5)), int(2 * (close - 0.5)) + 1)]
    gap = min(gaps, key=lambda t: t[1])
    out = {"pivot_B": [round(PS[0], 3), round(PS[1], 3)], "arc_radius_mm": round(r_arc, 3),
           "arc_ends_B_latch_pose": [[round(on_arc[i0][0], 3), round(on_arc[i0][1], 3)], [round(on_arc[i1][0], 3), round(on_arc[i1][1], 3)]],
           "area_mm2": round(cut.area, 3), "depth_mm": round(max(SS.S.exterior.distance(Point(p)) for p in P), 3),
           "bounds_B": [round(v, 3) for v in cut.bounds], "to_head_mm": round(cut.distance(SL.HEAD), 3),
           "points_off_arc_and_outline": int(sum(1 for p in P if abs(math.hypot(p[0] - PS[0], p[1] - PS[1]) - r_arc) >= 0.02
                                                 and SS.S.exterior.distance(Point(p)) > 0.02)),
           "close_stop_deg": close, "head_contact_deg": a_head, "min_gap_over_free_swing_mm": [gap[0], round(gap[1], 3)],
           "sweep_end_deg": TRIM_END, "running_clearance_mm": TRIM_CLEAR, "parts_kept": len(parts)}
    print("trim", out, flush=True)
    return out


def law(E_c):
    spec = {"c_B": LEAD["c_B"], "d_pin": 3.0, "d_sleeve": LEAD["d_sleeve"], "mat": "TPU95A", "a": 6.0, "w": W_SLEEVE,
            "R_part": 6.0}
    return spec, SR.sleeve_law(spec, E_c=E_c)


def release(tag, E_c, band, reach, cn, ns, a_open, arm, curve, sig):
    spec, (cs, ls, ps) = law(E_c)
    t = (LEAD["d_sleeve"] - 3.0) / 2
    ss = (-a_open, arm)
    kw = dict(curve_nut=cn, curve_sear=cs, nut_stop=ns, sear_stop=ss, e_stop=SR.E_REST)
    cases = []
    for F0 in (331.0, 408.0, 600.0):
        for gr in (0.0, 154.0, 400.0):
            for z in (0.0, 0.05):
                r = RMOD.run(F0, gr, RMOD.K_HARD, zeta=z, **kw)
                d = r["sear"]
                row = {"F0_N": F0, "bolt_gr": gr, "zeta": z, "nut_E_J": r["nut"].get("E_impact_J"),
                       "nut_F_N": r["nut"].get("peak_force_N"),
                       "nut_max_deg": (ns[0] + math.degrees(r["nut"]["pen_mm"] / ns[1])) if r["nut"].get("pen_mm") is not None
                       else r["nut"].get("max_theta_deg")}
                if d.get("E_impact_J") is not None:
                    row.update({"sear_E_J": d["E_impact_J"], "sear_F_N": d["peak_force_N"],
                                "sear_strain": ls(d["pen_mm"]) / t, "sear_max_deg": -a_open + math.degrees(d["pen_mm"] / arm)})
                cases.append(row)
        print(tag, F0, "sear E max", round(max(c.get("sear_E_J") or 0 for c in cases if c["F0_N"] == F0), 4),
              "nut E max", round(max(c.get("nut_E_J") or 0 for c in cases if c["F0_N"] == F0), 4), flush=True)
    fac, fac_n = {}, {}
    for F0 in (331.0, 600.0):
        b = RMOD.run(F0, 154.0, RMOD.K_HARD, **kw)
        s = RMOD.run(F0, 154.0, RMOD.K_HARD, k_str=RMOD.INPUTS["k_str_N_per_mm"]["value"] * 160.0 / 300.0, **kw)
        fac[F0] = max(1.0, s["sear"]["E_impact_J"] / b["sear"]["E_impact_J"])
        fac_n[F0] = max(1.0, s["nut"]["E_impact_J"] / b["nut"]["E_impact_J"])
    SD.STOPS["sear"] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
    kb = SD.k_bend(3.0, spec["a"], spec["w"])
    spring_at = {c["sear_deg"]: c["spring_Nmm"] for c in curve}
    design = {}
    for F0 in (331.0, 408.0, 600.0):
        Eenv = max(c["sear_E_J"] for c in cases if c["F0_N"] == F0 and c.get("sear_E_J") is not None)
        Ed = Eenv * fac[331.0 if F0 == 408.0 else F0]
        nom = SD.solve_sleeve(Ed, 3.0, LEAD["d_sleeve"], "TPU95A", "sear", E_c=E_c)
        soft = SD.solve_sleeve(Ed, 3.0, LEAD["d_sleeve"], "TPU95A", "sear", E_c=band[0]) if band else nom
        stiff = SD.solve_sleeve(Ed, 3.0, LEAD["d_sleeve"], "TPU95A", "sear", E_c=band[1]) if band else nom
        deep = -a_open + math.degrees((soft["delta_layer_mm"] + soft["F_N"] / kb) / arm)
        s_hi = max((k for k in spring_at if k <= -deep + 1e-9), default=min(spring_at))   # first tracked angle past it
        design[str(F0)] = {"E_env_J": round(Eenv, 4), "E_design_J": round(Ed, 4), "F_N": round(nom["F_N"], 1),
                           "strain": round(nom["strain"], 3), "strain_soft_end": round(soft["strain"], 3),
                           "pin_MPa": round(nom["pin_bending_MPa"], 1), "pin_MPa_stiff_end": round(stiff["pin_bending_MPa"], 1),
                           "deepest_deg_soft_end": round(deep, 2), "margin_to_reach_deg": round(-reach - deep, 2),
                           "spring_sigma_at_deepest_MPa": [s_hi, round(sig * spring_at[s_hi])],
                           "dyn_max_deg": round(max(c["sear_max_deg"] for c in cases if c["F0_N"] == F0 and c.get("sear_max_deg")), 2),
                           "nut_E_max_J": round(max(c["nut_E_J"] or 0 for c in cases if c["F0_N"] == F0), 4),
                           "nut_F_max_N": round(max(c["nut_F_N"] or 0 for c in cases if c["F0_N"] == F0), 1),
                           "nut_max_deg": round(max(c["nut_max_deg"] or 0 for c in cases if c["F0_N"] == F0), 2)}
        # design F (the nut's sleeve) at this run's nut energies, as session 2 checked it (TPU 95A, band 40-90)
        rn = SR.REC["nut"]
        SD.STOPS["nut"] = {"a": rn["a"], "w": rn["w"], "R_part": rn["R_part"]}
        En = max(c["nut_E_J"] or 0 for c in cases if c["F0_N"] == F0) * fac_n[331.0 if F0 == 408.0 else F0]
        n_nom = SD.solve_sleeve(En, rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut")
        n_lo = SD.solve_sleeve(En, rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=40.0)
        n_hi = SD.solve_sleeve(En, rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=90.0)
        n_deep = ns[0] + math.degrees((n_lo["delta_layer_mm"] + n_lo["F_N"] / SD.k_bend(rn["d_pin"], rn["a"], rn["w"])) / ns[1])
        design[str(F0)]["nut_sleeve"] = {"E_design_J": round(En, 4), "strain": round(n_nom["strain"], 3),
                                         "strain_soft_end": round(n_lo["strain"], 3), "pin_MPa": round(n_nom["pin_bending_MPa"], 1),
                                         "pin_MPa_stiff_end": round(n_hi["pin_bending_MPa"], 1),
                                         "deepest_deg_soft_end": round(n_deep, 2)}
        SD.STOPS["sear"] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
        print(tag, "design", F0, design[str(F0)], flush=True)
    return {"E_c_MPa": E_c, "band_MPa": band, "law": ps, "EA160_factor": {str(k): round(v, 3) for k, v in fac.items()},
            "EA160_factor_nut": {str(k): round(v, 3) for k, v in fac_n.items()},
            "design": design, "cases": cases}


def floor(out, reach, cn, ns, a_open, arm, curve, sig):
    """The reject floor for the reel (bench test 0b; session 4's audit): the softest measured E_c either sleeve may
    have. Sear sleeve, from the window's design energies: 0.60 at 600 N (bench test 4 fires at 600 N), and the leg
    reach at 600 N, at it and 1 deg inside it. The release is rerun with the sear sleeve at the floor for the nut's
    energies there (a softer sear stop changes what the sear throws back onto the nut). The nut sleeve (design F, the
    same reel) is checked at the floor with the largest nut design energy of all four runs, and its own moduli for
    0.60 at 600 N and 0.40 at 408 N are given."""
    from scipy.optimize import brentq
    dz = out["release"]["TPU95A_assumed"]["design"]
    spec, _ = law(60.0)
    SD.STOPS["sear"] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
    kb = SD.k_bend(3.0, spec["a"], spec["w"])

    def sear(E, F0):
        s = SD.solve_sleeve(dz[F0]["E_design_J"], 3.0, LEAD["d_sleeve"], "TPU95A", "sear", E_c=E)
        deep = -a_open + math.degrees((s["delta_layer_mm"] + s["F_N"] / kb) / arm)
        return s, deep

    gov = out["window_measured_E_c_MPa"]["max_0.60_at_600N"]
    res = {"reject_under_MPa": gov,
           "governs": "sear sleeve strain 0.60 at 600 N (bench test 4 fires at 600 N); the same reel for both sleeves",
           "sear_reach_1deg_margin_at_600N_MPa": round(brentq(lambda E: sear(E, "600.0")[1] - (-reach - 1.0), 3.0, 2000.0), 1),
           "sear_reach_at_600N_MPa": round(brentq(lambda E: sear(E, "600.0")[1] + reach, 3.0, 2000.0), 1),
           "sear_at_floor": {}}
    for F0 in ("331.0", "408.0", "600.0"):
        s, deep = sear(gov, F0)
        res["sear_at_floor"][F0] = {"E_design_J": dz[F0]["E_design_J"], "F_N": round(s["F_N"], 1),
                                    "strain": round(s["strain"], 3), "pin_MPa": round(s["pin_bending_MPa"], 1),
                                    "deepest_deg": round(deep, 2), "margin_to_reach_deg": round(-reach - deep, 2)}
    rel = release("floor", gov, None, reach, cn, ns, a_open, arm, curve, sig)
    rn = SR.REC["nut"]
    SD.STOPS["nut"] = {"a": rn["a"], "w": rn["w"], "R_part": rn["R_part"]}
    kbn = SD.k_bend(rn["d_pin"], rn["a"], rn["w"])
    runs = list(out["release"].values()) + [rel]
    En = {F0: max(r["design"][F0]["nut_sleeve"]["E_design_J"] for r in runs) for F0 in ("331.0", "408.0", "600.0")}
    nsol = lambda E, F0: SD.solve_sleeve(En[F0], rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=E)
    res["nut_max_0.60_at_600N_MPa"] = round(brentq(lambda E: nsol(E, "600.0")["strain"] - STRAIN_MAX, 3.0, 2000.0), 1)
    res["nut_long_life_0.40_at_408N_MPa"] = round(brentq(lambda E: nsol(E, "408.0")["strain"] - STRAIN_LONG, 3.0, 2000.0), 1)
    res["nut_at_floor"] = {}
    for F0 in En:
        x = nsol(gov, F0)
        nd = ns[0] + math.degrees((x["delta_layer_mm"] + x["F_N"] / kbn) / ns[1])
        res["nut_at_floor"][F0] = {"E_design_J": round(En[F0], 4),
                                   "E_design_J_floor_run": rel["design"][F0]["nut_sleeve"]["E_design_J"],
                                   "strain": round(x["strain"], 3), "pin_MPa": round(x["pin_bending_MPa"], 1),
                                   "deepest_deg": round(nd, 2)}
    SD.STOPS["sear"] = {"a": spec["a"], "w": spec["w"], "R_part": spec["R_part"]}
    res["release_at_floor"] = rel
    print("floor", {k: v for k, v in res.items() if k != "release_at_floor"}, flush=True)
    return res


def bench(window):
    """Sleeve squeezed between two flats on its Ø3 dowel: two contacts in series, each F = C delta^1.5,
    C = 4/3 E_c L sqrt(d_o) / t. Total approach 2 delta (the dowel is carried by the sleeve over its length: no
    bending). Test sleeve: OD 6.5, ID 3.0, 10.0 mm long, printed as the real ones. Rows: the reject floor, TPU 95A as
    assumed, the window's two ends."""
    L, do, t = 10.0, LEAD["d_sleeve"], (LEAD["d_sleeve"] - 3.0) / 2
    rows = {}
    for E_c in (window["max_0.60_at_600N"], 60.0, window["long_life_0.40_at_408N"], window["pin_743_at_408N"]):
        C = 4.0 / 3.0 * E_c * L * math.sqrt(do) / t
        rows[str(E_c)] = {str(F): round(2.0 * (F / C) ** (2.0 / 3.0), 3) for F in (50.0, 100.0, 150.0, 200.0)}
    return {"sleeve": {"OD_mm": do, "ID_mm": 3.0, "L_mm": L, "wall_mm": t},
            "formula": "E_c = 3 F t / (4 L sqrt(d_o) (a/2)^1.5), a = total approach between the flats (mm), F in N",
            "total_approach_mm_by_E_c_and_F_N": rows}


def main():
    out = {"_labels": "geometry, dynamics simulated; spring data, elastomer data, restitution assumed; stock spring size "
                      "from HW-BUY (shop listing); leg push direction frictionless (assumed)"}
    out["coil"], u = coil()
    out["springs"], curve, sig = springs(u)
    fin = out["springs"]["final"]
    reach = fin["reach_shortest_leg_deg"]                       # the shortest leg the +-0.1 mm cut allows
    st = json.loads((HERE / "stops_recommended.json").read_text(encoding="utf-8"))["statics"]["nut"]
    ns = (st["angle_sleeve"], st["contact_arm_mm"])
    cn, _, _ = SR.sleeve_law(SR.REC["nut"])
    lead = json.loads((HERE / "sear_stepped_lobe.json").read_text(encoding="utf-8"))["variants"]["OD6.5_w7.7_wire7.0_d1.3"]
    a_open, arm = lead["a_open_deg"], lead["contact_arm_mm"]
    out["trim"] = trim(a_open)
    out["lead"] = {"c_B": list(LEAD["c_B"]), "d_sleeve": LEAD["d_sleeve"], "w_mm": W_SLEEVE, "a_open_deg": a_open,
                   "contact_arm_mm": arm, "nut_stop": {"angle_deg": ns[0], "arm_mm": ns[1]},
                   "reach_used_deg": reach, "reach_nominal_leg_deg": fin["reach_deg"]}
    SSL.patch_release_spring(curve, fin["reach_deg"])
    out["release"] = {}
    for tag, (E_c, band) in MODULI.items():
        out["release"][tag] = release(tag, E_c, band, reach, cn, ns, a_open, arm, curve, sig)
    # the measured-modulus window for this sleeve (one piece, 8.1 mm): the E_c that brings 408 N to 0.40, the E_c at
    # which the pin reaches 743 MPa at 408 N, and the softest E_c that keeps 600 N under 0.60 (design energies of the
    # runs above; they do not depend on the sleeve's modulus: the sear's energy is set before it meets the stop)
    from scipy.optimize import brentq
    dz = out["release"]["TPU95A_assumed"]["design"]
    sol = lambda E, F0: SD.solve_sleeve(dz[F0]["E_design_J"], 3.0, LEAD["d_sleeve"], "TPU95A", "sear", E_c=E)
    out["window_measured_E_c_MPa"] = {
        "long_life_0.40_at_408N": round(brentq(lambda E: sol(E, "408.0")["strain"] - STRAIN_LONG, 10.0, 2000.0), 1),
        "pin_743_at_408N": round(brentq(lambda E: sol(E, "408.0")["pin_bending_MPa"] - PIN_LIMIT, 10.0, 2000.0), 1),
        "max_0.60_at_600N": round(brentq(lambda E: sol(E, "600.0")["strain"] - STRAIN_MAX, 5.0, 2000.0), 1)}
    print("window", out["window_measured_E_c_MPa"], flush=True)
    # the nut's sleeve (design F) printed from the same reel and measured: the largest nut design energy of the three
    # runs per load, at the window's two ends (no band)
    rn = SR.REC["nut"]
    SD.STOPS["nut"] = {"a": rn["a"], "w": rn["w"], "R_part": rn["R_part"]}
    out["nut_sleeve_at_window"] = {}
    for E_c in (out["window_measured_E_c_MPa"]["long_life_0.40_at_408N"], out["window_measured_E_c_MPa"]["pin_743_at_408N"]):
        row = {}
        for F0 in ("331.0", "408.0", "600.0"):
            En = max(r["design"][F0]["nut_sleeve"]["E_design_J"] for r in out["release"].values())
            x = SD.solve_sleeve(En, rn["d_pin"], rn["d_sleeve"], rn["mat"], "nut", E_c=E_c)
            row[F0] = {"E_design_J": round(En, 4), "strain": round(x["strain"], 3), "pin_MPa": round(x["pin_bending_MPa"], 1)}
        out["nut_sleeve_at_window"][str(E_c)] = row
    print("nut sleeve at window", out["nut_sleeve_at_window"], flush=True)
    out["floor_measured_E_c"] = floor(out, reach, cn, ns, a_open, arm, curve, sig)
    out["bench"] = bench(out["window_measured_E_c_MPa"])
    (HERE / "sear_session4.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8",
                                            newline="\n")


if __name__ == "__main__":
    main()
