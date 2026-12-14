"""TRIG-STOPS session 3: can a soft sear open stop keep the sear spring working? (answer: not in today's layout)

Session 2 found the sear stop decided by the sear spring: the 7.0 mm working leg loses the lobe at -38.75 deg, and lead
L's lobe trim (Ø3 + TPU OD 6 at B(-202.0, 14.5)) took away the leg seat. Its plan for session 3 was a 7.5 mm leg, a
sleeve clear of the leg seat and a small Tensioner corner relief. This script checks that plan and the alternatives:
  part1     the 7.5 mm leg on the untrimmed sear (TRIG-HW leg model: straight leg from pin D on the sear's centre band):
            where it loses the lobe, the preload for TRIG-HW's 28.13 N mm closing at the latch (same spring: d 1.2,
            D 4.2, 3 coils, 9.2453 N mm/deg), torque and wire stress, TRIG-HW's cocking balance (sear closing >= 1.5 x
            the trigger's opening push, -31..-19 deg) with the new closing curve;
  scan      every Ø3 + TPU sleeve (OD 7.0 / 6.5 / 6.0 / 5.5) under the plates' edge that meets the head at -32..-36.5 deg
            (>= 0.2 mm to coil, trigger, nut, midarm, pin C; Ø3 hole walls >= 1.5 mm; Tensioner relief up to 1.0 mm
            allowed and reported), lobe trimmed where the sleeve sweeps it over [first contact, +2.0]; on the trimmed
            sear the leg (7.0 / 7.5 / 8.0 mm) is FOLLOWED angle by angle (leg_track: a jump of the leg to another face
            or a lost contact ends it), and the preload / wire stress the cocking balance then needs (spring_need);
  concepts  the other ways out, each reduced to its deciding number: the coil pin moved inside its free pocket (legs
            6.0-8.5 mm on lead L's trim); a captive leg (tip held in a notch on the lobe flank); a stop that needs no
            lobe trim (largest free sleeve and first contact, grid over the latch); a pad on the Tensioner's own front
            corner (gap to the head by sear angle); a cross pin through the sear in an arc slot of MidPlateV2; and the
            lead left for session 4, a stepped lobe (corner kept as a rib in the leg's plane, sleeve shortened): bare Ø3
            dowel at lead L's centre against the untrimmed sear and the 7.5 mm seat.
    python docs/trig_stops/sear_seat_scan.py   -> docs/trig_stops/sear_seat_scan.json   (about 4 min)
Labels: geometry simulated (2D outlines, TRIG-HW snapshots; the Tensioner outline is the 2026-11-30 trigger-zone
snapshot's centre plate, z 17.9-23.0, which TENS-ROOT2 did not move); spring rate, wire data and the 1.5 cocking rule
assumed (TRIG-HW); the 600 N overtravel past first contact (10.9 deg) is lead L's (stops_recommended.json).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import stop_search as SS  # noqa: E402
import sear_lobe_scan as SL  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

LEG = 7.5
PD = T.PIN_D["c"]
PS = H.PIV["sear"]
SV = H.sear_vs_nut_B()
HW = json.loads((ROOT / "docs" / "trigger_hw" / "trig_hw.json").read_text(encoding="utf-8"))
HWS = HW["sear_spring"]
RATE = HWS["rate_Nmm_per_deg"]
T_LATCH = [r for r in HWS["curve"] if r["sear_deg"] == 0.0][0]["sear_closing_Nmm"]     # 28.13 N mm (TRIG-HW)
SIG_PER_NMM = HWS["Ki"] * 32.0 / (math.pi * T.SEAR_SPRING["d"] ** 3)                    # 7.49 MPa per N mm
SWEEP_DEEP = -47.0          # sear angle the seat check sweeps to (leg reach -47.75 minus margin)


def leg_curve(L=LEG, s_from=2.5, s_to=-50.0, step=0.25):
    rows = []
    for s in np.arange(s_from, s_to - 1e-9, -step):
        s = round(float(s), 3)
        a, p = T.leg_contact(tuple(PD), L, H.place(SV, "sear", s), -60.0, 15.0)
        if a is None:
            rows.append({"sear_deg": s, "leg_deg": None})
            break
        lev = math.hypot(p[0] - PD[0], p[1] - PD[1])
        nrm = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
        r = (p[0] - PS[0], p[1] - PS[1])
        ratio = -(r[0] * nrm[1] - r[1] * nrm[0]) / lev
        q = H.place(Point(p), "sear", -s)
        rows.append({"sear_deg": s, "leg_deg": round(a, 3), "contact_B": [round(p[0], 3), round(p[1], 3)],
                     "seat_sear_frame": [round(q.x, 3), round(q.y, 3)], "lever_mm": round(lev, 3),
                     "ratio": round(ratio, 4)})
    return rows


def spring_rows(rows, T0):
    s0 = [r for r in rows if r["sear_deg"] == 0.0][0]
    out = []
    for r in rows:
        if r.get("leg_deg") is None:
            continue
        Tsp = T0 + RATE * (s0["leg_deg"] - r["leg_deg"])
        out.append({**r, "spring_Nmm": round(Tsp, 2), "sear_closing_Nmm": round(Tsp * r["ratio"], 2),
                    "sigma_MPa": round(SIG_PER_NMM * Tsp, 0)})
    return out


def part1():
    rows = leg_curve()
    lost = next((r["sear_deg"] for r in rows if r.get("leg_deg") is None), None)
    s0 = [r for r in rows if r["sear_deg"] == 0.0][0]
    T0 = T_LATCH / s0["ratio"]
    sp = spring_rows(rows, T0)
    old = {r["sear_deg"]: r for r in HWS["curve"]}
    cmp_ = []
    for s in (2.5, 2.0, 0.0, -5.0, -10.0, -20.0, -25.0, -30.5, -31.0, -36.0, -40.0, -44.0, -46.0, -47.0):
        n = next((r for r in sp if r["sear_deg"] == s), None)
        o = old.get(s)
        cmp_.append({"sear_deg": s, "closing_7.5": n and n["sear_closing_Nmm"], "closing_7.0": o and o["sear_closing_Nmm"],
                     "spring_7.5": n and n["spring_Nmm"], "spring_7.0": o and o["spring_Nmm"],
                     "leg_7.5": n and n["leg_deg"], "leg_7.0": o and o["leg_deg"]})
    # approach balance (cocking): TRIG-HW's opening torque from the trigger, the new closing curve
    close_at = {r["sear_deg"]: r["sear_closing_Nmm"] for r in sp}
    ab, worst = [], None
    for r in HW["approach_balance"]["rows"]:
        op = r.get("sear_opening_Nmm")
        c = close_at.get(r["sear_deg"])
        if op is None or c is None or op <= 1e-6:
            continue
        row = {"sear_deg": r["sear_deg"], "opening_Nmm": op, "closing_7.5": c, "ratio_7.5": round(c / op, 3),
               "ratio_7.0": r.get("ratio_closing_to_opening")}
        ab.append(row)
        if worst is None or row["ratio_7.5"] < worst["ratio_7.5"]:
            worst = row
    deep = [r for r in sp if r["sear_deg"] >= SWEEP_DEEP]
    Tmax = max(r["spring_Nmm"] for r in deep)
    free_leg_7 = HWS["curve"][[r["sear_deg"] for r in HWS["curve"]].index(0.0)]["leg_deg"] + T.SEAR_SPRING["T0"] / RATE
    return {"leg_mm": LEG, "loses_lobe_at_sear_deg": lost, "T0_spring_at_latch_Nmm": round(T0, 2),
            "closing_at_latch_Nmm": round(T0 * s0["ratio"], 2), "leg_deg_at_latch": s0["leg_deg"],
            "preload_deg_at_latch": round(T0 / RATE, 2), "free_leg_deg_B": round(s0["leg_deg"] + T0 / RATE, 2),
            "trig_hw_7.0": {"T0_Nmm": T.SEAR_SPRING["T0"], "preload_deg": round(T.SEAR_SPRING["T0"] / RATE, 2),
                            "free_leg_deg_B": round(free_leg_7, 2), "T_max_Nmm": HWS["T_max"],
                            "sigma_max_MPa": HWS["sigma_max_MPa"]},
            "T_max_Nmm_to_-47": Tmax, "sigma_max_MPa_to_-47": round(SIG_PER_NMM * Tmax, 0), "Rm_MPa": HWS["Rm_MPa"],
            "compare": cmp_, "approach_balance_worst": worst, "approach_balance": ab, "curve": sp}


def seat_and_leg(sp):
    seat_pts = [tuple(r["seat_sear_frame"]) for r in sp if r["sear_deg"] >= SWEEP_DEEP - 0.5]
    seat = LineString(seat_pts)
    legs = [r["leg_deg"] for r in sp if r["sear_deg"] >= SWEEP_DEEP - 0.5]
    a_lo, a_hi = min(legs) - 1.0, max(legs) + 1.0
    sweep = unary_union([LineString([PD, (PD[0] + (LEG + 0.6) * math.cos(math.radians(a)),
                                          PD[1] + (LEG + 0.6) * math.sin(math.radians(a)))]).buffer(0.6, 16)
                         for a in np.arange(a_lo, a_hi + 0.01, 0.5)])
    coil = Point(PD).buffer(5.4 / 2, 64)
    return seat, sweep, coil, (round(a_lo, 2), round(a_hi, 2))


def env(sweep, coil):
    E = SS.env()
    E.pop("pin_D")
    ten = E.pop("tensioner")
    E["nut_sweep"] = H.sweep(SS.N, "nut", -15.0, 62.0, 1.0)
    E["spring_coil"], E["spring_leg_sweep"] = coil, sweep
    return E, ten


def evaluate(c, d_sl, E, ten, seat, d_pin=3.0):
    sl = Point(c).buffer(d_sl / 2, 96)
    a_open = T.first_contact_deg(SL.HEAD, "sear", sl, 0.0, -40.0, 0.02)
    out = {"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "d_pin": d_pin, "a_open_head": a_open,
           "head_touch_closing": T.first_contact_deg(SL.HEAD, "sear", sl, 0.0, 2.5, 0.02),
           "a_bare_pin_head": T.first_contact_deg(SL.HEAD, "sear", Point(c).buffer(d_pin / 2, 64), 0.0, -70.0, 0.05)}
    if a_open is None:
        return out
    sw = SL.sweep_in_sear_frame(sl, a_open, 2.0)
    trim = SL.LOBE.intersection(sw)
    out["lobe_trim_mm2"] = round(trim.area, 3)
    if not trim.is_empty:
        P = shapely.get_coordinates(trim)
        out["lobe_trim_depth_mm"] = round(max(SL.S.exterior.distance(Point(p)) for p in P), 3)
        out["trim_to_seat_mm"] = round(trim.distance(seat), 3)
        out["head_cut_mm2"] = round(SL.HEAD.intersection(sw).area, 4)
    out["sweep_to_seat_mm"] = round(SL.sweep_in_sear_frame(sl, SWEEP_DEEP, 2.0).distance(seat), 3)
    lig = T.ligament(c, d_pin / 2)
    vals = [v["any_edge"] for v in lig.values() if v is not None]
    out["lig_min"] = round(min(vals), 3) if len(vals) == 3 else None
    out["clear"] = {k: round(sl.distance(g), 3) for k, g in E.items()}
    cl = sl.buffer(0.2, 96)
    ov = ten.intersection(cl)
    out["tensioner_clear_mm"] = round(sl.distance(ten), 3)
    out["tensioner_relief"] = None if ov.is_empty else {
        "depth_mm": round(d_sl / 2 + 0.2 - Point(c).distance(ten), 3), "area_mm2": round(ov.area, 4),
        "polygon_B": [[round(x, 3), round(z, 3)] for x, z in shapely.get_coordinates(ov.convex_hull)]}
    return out


def leg_track(St, L, s_from=2.5, s_to=-50.0, step=0.5, win=4.0, da=0.02):
    """Follow the leg on the (trimmed) sear: at each sear angle search the leg angle only within +-win of the last one.
    Contact lost or a jump (the leg springs off to another face) ends the track. Returns rows like leg_curve."""
    rows, prev = [], None
    for s in np.arange(s_from, s_to - 1e-9, -step):
        s = round(float(s), 3)
        sp = H.place(St, "sear", s)
        lo, hi = (-60.0, 15.0) if prev is None else (prev - win, prev + win)
        a, p = T.leg_contact(tuple(PD), L, sp, lo, hi, da if prev is not None else 0.05)
        if a is None or (prev is not None and a <= lo + 1e-6):
            rows.append({"sear_deg": s, "leg_deg": None})
            break
        prev = a
        lev = math.hypot(p[0] - PD[0], p[1] - PD[1])
        nrm = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
        r = (p[0] - PS[0], p[1] - PS[1])
        q = H.place(Point(p), "sear", -s)
        rows.append({"sear_deg": s, "leg_deg": round(a, 3), "seat_sear_frame": [round(q.x, 3), round(q.y, 3)],
                     "ratio": round(-(r[0] * nrm[1] - r[1] * nrm[0]) / lev, 4)})
    return rows


def spring_need(rows):
    """Preload so that closing >= 1.5 x TRIG-HW's cocking push (-31..-19 deg) and >= 28.13 N mm at the latch; the
    resulting latch closing torque and the largest spring torque / wire stress over the tracked travel."""
    s0 = next(r for r in rows if r["sear_deg"] == 0.0)
    by = {r["sear_deg"]: r for r in rows if r.get("leg_deg") is not None}
    T0 = T_LATCH / s0["ratio"]
    for r in HW["approach_balance"]["rows"]:
        op, q = r.get("sear_opening_Nmm"), by.get(r["sear_deg"])
        if op and op > 1e-6 and q:
            T0 = max(T0, 1.5 * op / q["ratio"] - RATE * (s0["leg_deg"] - q["leg_deg"]))
    Tmax = max(T0 + RATE * (s0["leg_deg"] - r["leg_deg"]) for r in by.values())
    return {"T0_Nmm": round(T0, 2), "latch_closing_Nmm": round(T0 * s0["ratio"], 2), "T_max_Nmm": round(Tmax, 1),
            "sigma_max_MPa": round(SIG_PER_NMM * Tmax, 0)}


OVERTRAVEL_600_SOFT = 10.9      # deg past first contact, lead L at 600 N, soft end of the TPU band (stops_recommended)


def scan(E, ten, legs=(7.0, 7.5, 8.0)):
    res = []
    head_rest, head_close = SL.HEAD, H.place(SL.HEAD, "sear", 2.5)
    for d_sl in (7.0, 6.5, 6.0, 5.5):
        n0 = len(res)
        for x in np.arange(-204.0, -199.99, 0.25):
            for z in np.arange(13.0, 17.01, 0.25):
                c = (float(x), float(z))
                sl = Point(c).buffer(d_sl / 2, 64)
                if any(sl.distance(E[k]) < 0.2 for k in E if k != "spring_leg_sweep"):
                    continue
                depth = d_sl / 2 + 0.2 - Point(c).distance(ten)
                if depth > 1.0:
                    continue
                if sl.intersects(head_rest) or sl.intersects(head_close):
                    continue
                lig = T.ligament(c, 1.5)
                vals = [v["any_edge"] for v in lig.values() if v is not None]
                if len(vals) < 3 or min(vals) < 1.5:
                    continue
                a = T.first_contact_deg(SL.HEAD, "sear", sl, -31.5, -36.5, 0.05)
                if a is None or a > -32.0:
                    continue
                a = T.first_contact_deg(SL.HEAD, "sear", sl, a + 0.1, a - 0.2, 0.01)
                sw = SL.sweep_in_sear_frame(sl, a, 2.0)
                St = SV.difference(sw)
                row = {"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "a_open_head": a,
                       "lig_min": round(min(vals), 3), "tensioner_relief_depth_mm": round(max(depth, 0.0), 3),
                       "lobe_trim_mm2": round(SL.LOBE.intersection(sw).area, 3),
                       "head_cut_mm2": round(SL.HEAD.intersection(sw).area, 4),
                       "need_deg": round(a - OVERTRAVEL_600_SOFT - 1.0, 2), "legs": {}}
                for L in legs:
                    tr = leg_track(St, L)
                    ok = [r for r in tr if r.get("leg_deg") is not None]
                    reach = ok[-1]["sear_deg"] if ok else None
                    leg_sw = unary_union([LineString([PD, (PD[0] + (L + 0.1) * math.cos(math.radians(r["leg_deg"])),
                                                           PD[1] + (L + 0.1) * math.sin(math.radians(r["leg_deg"])))])
                                          .buffer(0.6, 12) for r in ok[::2]]) if ok else None
                    row["legs"][str(L)] = {"reach_deg": reach, "leg_sleeve_clear_mm": round(sl.distance(leg_sw), 3) if ok else None,
                                           **(spring_need(ok) if reach is not None and reach <= -31.0 else {})}
                res.append(row)
                print(row["c_B"], d_sl, round(a, 2), "relief", row["tensioner_relief_depth_mm"], "need", row["need_deg"],
                      {k: (v["reach_deg"], v.get("sigma_max_MPa"), v.get("latch_closing_Nmm"), v["leg_sleeve_clear_mm"])
                       for k, v in row["legs"].items()}, flush=True)
        print("OD", d_sl, "evaluated", len(res) - n0, flush=True)
    return res


def concepts(E, ten):
    global PD
    out = {}
    abr = [r for r in HW["approach_balance"]["rows"] if r.get("sear_opening_Nmm") and r["sear_opening_Nmm"] > 1e-6]
    PSa, PDa = np.array(PS), np.array(PD)

    # 1. captive leg: the leg tip held at a fixed point q of the lobe flank (sear frame) over the whole travel
    def kin(q, s):
        p = H.place(Point(q), "sear", s)
        v = np.array([p.x, p.y]) - PDa
        lev, a = float(np.linalg.norm(v)), math.degrees(math.atan2(v[1], v[0]))
        n = np.array([-math.sin(math.radians(a)), math.cos(math.radians(a))])
        r = np.array([p.x, p.y]) - PSa
        return a, lev, -(r[0] * n[1] - r[1] * n[0]) / lev
    cap = []
    for q in [(-201.373, 9.766), (-201.5, 10.2), (-201.6, 10.6), (-201.7, 11.0), (-201.75, 11.4), (-201.6, 12.0),
              (-201.3, 12.5), (-200.95, 12.85)]:
        for coils in (3, 4, 5):
            rate = RATE * 3.0 / coils
            K = {round(float(s), 2): kin(q, float(s)) for s in np.arange(2.5, -47.01, -0.5)}
            a0, _, r0 = K[0.0]
            T0 = T_LATCH / r0
            for r in abr:
                a, _, rt = K[r["sear_deg"]]
                T0 = max(T0, 1.5 * r["sear_opening_Nmm"] / rt - rate * (a0 - a))
            Tm = max(T0 + rate * (a0 - k[0]) for k in K.values())
            cap.append({"notch_sear_frame": list(q), "coils": coils, "wind_max_deg": round(max(a0 - k[0] for k in K.values()), 2),
                        "lever_max_mm": round(max(k[1] for k in K.values()), 2), "T0_Nmm": round(T0, 1),
                        "latch_closing_Nmm": round(T0 * r0, 2), "T_max_Nmm": round(Tm, 1), "sigma_max_MPa": round(SIG_PER_NMM * Tm)})
    out["captive_leg"] = {"rows": cap, "best_sigma_MPa": min(r["sigma_max_MPa"] for r in cap)}
    print("captive leg: best sigma", out["captive_leg"]["best_sigma_MPa"], flush=True)

    # 2. coil pin moved inside its free pocket, legs 6.0-8.5 mm, on lead L's trimmed lobe (and its two neighbours)
    pd_keep = PD
    leads = {}
    for c in [(-202.0, 14.5), (-201.75, 14.5), (-202.25, 14.5)]:
        sl = Point(c).buffer(3.0, 96)
        a = T.first_contact_deg(SL.HEAD, "sear", sl, -31.5, -36.5, 0.01)
        leads[c] = (sl, a, SV.difference(SL.sweep_in_sear_frame(sl, a, 2.0)))
    rows = []
    for px in (-208.6, -208.0, -207.4, -206.8, -206.4):
        for pz in (11.5, 12.0, 12.5):
            coil = Point(px, pz).buffer(2.7, 64)
            blk = {k: round(coil.distance(E[k]), 2) for k in ("trigger_sweep", "pin_C", "midarm")}
            if min(blk.values()) < 0.2:
                rows.append({"pin_D": [px, pz], "blocked": blk})
                continue
            PD = (px, pz)
            for c, (sl, a, St) in leads.items():
                if coil.distance(sl) < 0.2:
                    continue
                for L in (6.0, 6.5, 7.0, 7.5, 8.0, 8.5):
                    ok = [r for r in leg_track(St, L) if r.get("leg_deg") is not None]
                    if not ok or ok[0]["sear_deg"] != 2.5:
                        continue
                    sp = spring_need(ok) if ok[-1]["sear_deg"] <= -31.0 else {}
                    rows.append({"pin_D": [px, pz], "sleeve_c_B": list(c), "a_open": round(a, 2), "leg_mm": L,
                                 "reach_deg": ok[-1]["sear_deg"], "need_deg": round(a - OVERTRAVEL_600_SOFT - 1.0, 2),
                                 "sigma_max_MPa": sp.get("sigma_max_MPa"), "latch_closing_Nmm": sp.get("latch_closing_Nmm")})
    PD = pd_keep
    good = [r for r in rows if r.get("reach_deg") is not None and r["reach_deg"] <= r["need_deg"]]
    out["coil_moved"] = {"rows": rows, "reach_ok": good,
                         "best_sigma_with_reach_MPa": min((r["sigma_max_MPa"] for r in good if r["sigma_max_MPa"]), default=None)}
    print("coil moved: reach ok", len(good), "best sigma", out["coil_moved"]["best_sigma_with_reach_MPa"], flush=True)

    # 3. a stop that needs no lobe trim: largest sleeve clear of the sear's free swing (-31.5..+2.5, 0.1 mm) and of
    #    the parts (0.2 mm, Tensioner left out), its first contact, the plates' walls and the Tensioner overlap
    S = SS.S
    swS = H.sweep(S, "sear", -31.5, 2.5, 0.25)
    rows = []
    for x in np.arange(-206.0, -196.9, 0.5):
        for z in np.arange(10.0, 23.01, 0.5):
            c = Point(float(x), float(z))
            r = min(c.distance(swS) - 0.1, min(c.distance(g) for g in E.values()) - 0.2)
            if r < 2.0:
                continue
            lig = T.ligament((float(x), float(z)), 1.5)
            vals = [v["any_edge"] for v in lig.values() if v is not None]
            a_big = T.first_contact_deg(S, "sear", c.buffer(r, 64), -31.5, -45.0, 0.05)
            a65 = T.first_contact_deg(S, "sear", c.buffer(3.25, 64), -31.5, -45.0, 0.05) if r >= 3.25 else None
            rows.append({"c_B": [float(x), float(z)], "free_OD": round(2 * r, 2), "open_free_OD": a_big,
                         "open_OD6.5": a65, "inside_tensioner": bool(ten.contains(c)),
                         "plate_walls_min": round(min(vals), 2) if len(vals) == 3 else None})
    usable = [r for r in rows if r["plate_walls_min"] is not None and r["plate_walls_min"] >= 1.5 and not r["inside_tensioner"]
              and r["open_OD6.5"] is not None and -36.5 <= r["open_OD6.5"] <= -32.0]
    out["no_trim_stop"] = {"rows": rows, "usable_OD6.5_with_plate_walls": usable,
                           "with_first_contact_32_36.5": [r for r in rows if r["open_free_OD"] is not None
                                                          and -36.5 <= r["open_free_OD"] <= -32.0]}
    print("no-trim stop: usable", len(usable), flush=True)

    # 4. pad on the Tensioner's own front corner: gap from the sear to the Tensioner by sear angle
    out["tensioner_pad_gap_mm"] = {str(s): round(H.place(S, "sear", s).distance(ten), 3)
                                   for s in (-31.07, -32.0, -34.0, -36.0, -38.0, -40.0)}
    out["tensioner_bare_contact_deg"] = T.first_contact_deg(S, "sear", ten, 0.0, -70.0, 0.02)

    # 5. cross pin through the sear running in an arc slot of MidPlateV2 (slot = TPU-sleeved pin end, width 6.4)
    MP = H.plates()["SliderBody_MidPlateV2-1"]
    from shapely.geometry import Polygon
    rows = []
    for x in np.arange(-204.5, -189.0, 0.5):
        for z in np.arange(-2.0, 18.5, 0.5):
            p = Point(float(x), float(z))
            if not S.contains(p) or S.boundary.distance(p) < 3.0 or math.hypot(x - PS[0], z - PS[1]) < 5.5:
                continue
            slot = unary_union([H.place(p, "sear", float(s)).buffer(3.2, 32) for s in np.arange(2.5, -38.76, -0.5)])
            if Polygon(MP.exterior).contains(slot):
                rows.append({"pin_sear_frame": [float(x), float(z)], "R_mm": round(math.hypot(x - PS[0], z - PS[1]), 2),
                             "slot_wall_mm": round(MP.boundary.distance(slot), 2)})
    out["arc_slot"] = {"rows": rows, "best_wall_mm": max((r["slot_wall_mm"] for r in rows), default=None)}
    print("arc slot: best wall", out["arc_slot"]["best_wall_mm"], flush=True)

    # 6. lead for session 4, a stepped lobe: the corner kept only as a rib in the leg's plane, the sleeve shortened to
    #    the rest of the width. Bare Ø3 dowel at lead L's centre against the untrimmed sear and the 7.5 mm seat.
    dow = Point(-202.0, 14.5).buffer(1.5, 64)
    seat75 = LineString([tuple(r["seat_sear_frame"]) for r in leg_curve(step=0.5) if r.get("leg_deg") is not None])
    by = {str(s): round(H.place(dow, "sear", -float(s)).distance(SV), 3) for s in (2.0, 0.0, -5.0, -10.0, -20.0, -30.0, -33.98)}
    out["stepped_lobe_lead"] = {"bare_dowel_to_sear_by_angle_mm": by,
                                "bare_dowel_sweep_to_7.5_seat_mm": round(SL.sweep_in_sear_frame(dow, -33.98, 2.0).distance(seat75), 3),
                                "bare_dowel_sweep_to_sear_mm": round(SL.sweep_in_sear_frame(dow, -33.98, 2.0).distance(SV), 3)}
    print("stepped lobe lead", out["stepped_lobe_lead"], flush=True)
    return out


def main():
    p1 = part1()
    print("leg 7.5: loses lobe at", p1["loses_lobe_at_sear_deg"], "T0", p1["T0_spring_at_latch_Nmm"], "Tmax",
          p1["T_max_Nmm_to_-47"], "sigma", p1["sigma_max_MPa_to_-47"], "approach worst", p1["approach_balance_worst"],
          flush=True)
    for r in p1["compare"]:
        print("  ", r, flush=True)
    seat, sweep, coil, leg_rng = seat_and_leg(p1["curve"])
    E, ten = env(sweep, coil)
    res = scan(E, ten)
    out = {"_labels": "geometry simulated (2D outlines); spring rate, wire data assumed (TRIG-HW)",
           "spring_7.5": p1, "seat_sear_frame": [list(p) for p in seat.coords], "leg_sweep_deg": leg_rng,
           "candidates": res, "concepts": concepts(E, ten)}
    (HERE / "sear_seat_scan.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8",
                                              newline="\n")
    ok = [(r, L, v) for r in res for L, v in r["legs"].items() if v["reach_deg"] is not None
          and v["reach_deg"] <= r["need_deg"] and (v["leg_sleeve_clear_mm"] or 0) >= 0.2]
    print("candidates meeting reach and leg clearance:", len(ok), flush=True)
    for r, L, v in sorted(ok, key=lambda t: t[2].get("sigma_max_MPa", 9e9))[:20]:
        print(r["c_B"], r["d_sleeve"], L, r["a_open_head"], v, "relief", r["tensioner_relief_depth_mm"], flush=True)


if __name__ == "__main__":
    main()
