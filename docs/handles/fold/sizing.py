"""HANDLE-CONCEPT: load, needed thickness, chosen thickness and margin of every structural part (hand calculations).

u = stress / allowable, target 0.85 (Gabriel 12-21). Needed thickness = the plate thickness at which u reaches 0.85.
Two loads are checked on every part: cocking (21.5 N m on the lock, 25 000 times, fatigue) and one hard knock
(400 N at the grip end = 55.4 N m, yield). Loads and geometry come from interface.json and mechanisms.py.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/sizing.py  -> sizing.json and a printed table
"""
from __future__ import annotations

import json
import math

import numpy as np

import interface as I
import mechanisms as M
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA as FAT, SY_7075_MPA as SY

L = json.loads((I.HERE / "interface.json").read_text(encoding="utf-8"))
TC = L["loads"]["cocking_unfold_torque_same_stroke_at_120N_peak_Nm"] * 1e3
TK = L["loads"]["knock_torque_Nm"] * 1e3
SM = L["loads"]["side_moment_at_pivot_Nm"] * 1e3
DEPTHS = {float(k): v for k, v in L["checks"]["neck_depth_mm_at_r"].items()}
SY61, BEAR = 276.0, 250.0          # 6061-T6; 7075 bearing guideline (rules table row 9)
PIN_SY, PIN_FAT = 1300.0, 500.0    # hardened dowel ISO 8734, assumed as in docs/twin/effort_model.md
C45_SY, C45_FAT = 370.0, 300.0     # unhardened bright bar, assumed
MAPLE = 10.1 / 2                   # crushing across the grain, half the Wood Handbook mean
KT = 1.5                           # curved neck, hole edges (assumed)
ROWS = []


def row(mech, part, carries, load, s_knock, s_cock, a_knock, a_cock, t, power=1, unit="mm thick"):
    """power: how stress falls with thickness (1 = in the plane or bearing, 2 = plate bent sideways, 3 = pin)."""
    uk, uc = s_knock / a_knock, (s_cock / a_cock if a_cock else 0.0)
    u = max(uk, uc)
    ROWS.append({"mech": mech, "part": part, "carries": carries, "load": load, "stress_knock_MPa": round(s_knock, 1),
                 "stress_cocking_MPa": round(s_cock, 1), "u": round(u, 2), "margin": round(1 / u, 1),
                 "governs": "knock" if uk >= uc else "cocking",
                 "needed_mm": round(t * (u / 0.85) ** (1 / power), 1), "chosen_mm": t, "of": unit})


def pin_bend(f, a, b, d):
    """Pin through a middle member of thickness b between two outer ones of thickness a (load f)."""
    m = f / 2 * (b / 4 + 0.2 + a / 4)
    return m * 32 / math.pi / d ** 3


def common(mech, t, r_lock, outer, inner):
    k = TC / TK
    dep = min(DEPTHS.values())
    s = KT * TK / (t * dep ** 2 / 6)
    row(mech, "neck of the bone", "bends between pivot and grip", f"{TK/1e3:.0f} N m once, {TC/1e3:.1f} N m cocking", s, s * k, SY, FAT, t)
    f = TK / 21.5
    row(mech, "folded stop (shoulder on the bone)", "over-folding knock, pressed on the base", f"{f:.0f} N", 
        f * 8.5 * 6 / (t * 9 ** 2) * KT, 0, SY, FAT, t) if mech != "key" else None
    # the flat starts at x -298.9; a 12 mm bone in the middle only finds HandleMiddle, which ends at -295.6; plates reach the cheeks
    f, land = TK / 37, 2.8 if mech == "pin" else 14
    if mech != "key":                            # the key takes both directions itself, its handle never lands on the flat
        row(mech, "down stop (flat top of the bone)", "grip pushed forward or bow resting on it, against the cut face (6061)",
            f"{f:.0f} N", f / (t * land), 0, SY61, 0, t)
    f = TK / r_lock + 400
    row(mech, "folding pin", "lock reaction plus the hand", f"{f:.0f} N", pin_bend(f, outer, inner, M.PIN_D),
        pin_bend(TC / r_lock + 120, outer, inner, M.PIN_D), PIN_SY, PIN_FAT, M.PIN_D, 3, "mm diameter")
    c, w = plate_tips(400.0), plate_tips(120.0)
    row(mech, "three M6x20 8.8 into today's TopHandle holes", f"{c['case']}: the plate tips about its {c['edge']} edge, {c['lever_mm']:.1f} mm from the screws",
        f"{c['per_screw_N']:.0f} N each", c["per_screw_N"] / 20.1, 0, 580, 0, 6.0, 2, "mm screw")
    row(mech, "threads in the bow's parts, 12 mm deep", "the screw's tightening force (the knock adds less)", f"{PRELOAD:.0f} N each",
        max(PRELOAD, c["per_screw_N"]) / (0.5 * math.pi * 5.35 * 12), 0, 0.577 * SY61, 0, 12.0, unit="mm of thread")
    # across the screw line: 47 mm wide less three 6.6 mm holes, and 11 mm counterbores 4 mm deep; everything beyond pushes back here
    T, deep = M.SCREW_T, 4.0
    A = [(47 - 33.0, T, T / 2), (33 - 19.8, T - deep, (T - deep) / 2)]
    y0 = sum(q * h * m for q, h, m in A) / sum(q * h for q, h, _ in A)
    z = sum(q * h ** 3 / 12 + q * h * (m - y0) ** 2 for q, h, m in A) / max(T - y0, y0)
    mb = lambda q: KT * q["push_back_N"] * q["lever_mm"] / z
    row(mech, "base plate across the screws", "bent by the push at its top edge", f"{c['push_back_N']:.0f} N", mb(c), mb(w), SY, FAT, T, 2)


PRELOAD = 9000.0        # M6 8.8 tightened to about 9 N m (assumed)


def plate_tips(force):
    """The base plate under `force` at the grip end, square to the handle: which edge it tips about, and the pull per
    screw. Lowered, only the rearward knock counts: the forward one lands on the down stop. Coordinates: s up along the
    bow's face, o out of it. The push at the edge is spread over the strip the bow's 6061 needs (0.85 of yield)."""
    n, up = M.N, M.S
    s6 = float(M.face_pt(I.M6_Z) @ up)
    end = np.array(I.g(I.U_END, 21))
    best = None
    for pos, deg, signs in (("lowered grip knocked rearward", 0.0, (1,)), ("folded grip knocked towards the bow", I.FOLD, (1,)),
                            ("folded grip pulled rearward", I.FOLD, (-1,))):
        q = np.array(I.fold(I.Point(end), deg).coords[0])
        v = q - M.P
        for sg in signs:                                # +1 folds
            F = force * sg * np.array([v[1], -v[0]]) / np.linalg.norm(v)
            Fs, Fo, qs, qo = float(F @ up), float(F @ n), float(q @ up), float(q @ n) - I.FACE_D
            for edge, se, way, width in (("top", float(M.face_pt(I.PLATE_TOP_Z) @ up), 1.0, 30.0), ("bottom", float(M.face_pt(-7.0) @ up), -1.0, 40.0)):
                strip = 0.0
                for _ in range(30):
                    e = se - way * strip / 2
                    m = way * (Fs * qo + Fo * (e - qs))
                    t = m / abs(e - s6)
                    push = max(t - Fo, 0.0)
                    strip = push / (0.85 * SY61 * width)
                if m > 0 and (best is None or t / 3 > best["per_screw_N"]):
                    best = {"case": pos, "edge": edge, "per_screw_N": t / 3, "push_back_N": push, "lever_mm": abs(e - s6),
                            "tipping_Nm": m / 1000, "holds_without_gap_up_to_Nm": 3 * PRELOAD * abs(e - s6) / 1000}
    return best


def wood(mech, length):
    r = 400 * (I.U_END - 33) / 51
    s = r / (10 * length)
    row(mech, "wooden grip at its two M5 sleeves", "knock at the grip end, crushing across the grain", f"{r:.0f} N",
        s, r * 0.3 / (10 * length), MAPLE, MAPLE, 10.0, 1, "mm sleeve diameter")


def pin():
    t, r = M.CORE, 30.0
    common("pin", t, r, 7.0, t)
    f, fc = TK / r, TC / r
    d = 14.0
    z = t * (d ** 3 - 8 ** 3) / 6 / d
    row("pin", "neck at the lock-pin hole", "same bending, 8 mm hole in 14 mm depth", f"{TK/1e3:.0f} N m", KT * TK * 0.78 / z, KT * TC * 0.78 / z, SY, FAT, t)
    # the pin is held by the left ear alone: force 1.5 mm inside the ear, pressure in a straight line over the bone
    e, g_ = M.EAR0 + M.ENGAGED / 2, M.EAR0 + M.ENGAGED / 2 - t / 2
    q0, slope = (1 + 6 * e / t) / t, 12 * e / t ** 3               # pressure at the bone's left face and its fall, per N
    x = min(np.roots([slope / 2, -q0, 1]).real)                    # no shear there: the pin's largest bending
    arm = g_ + x - (q0 * x ** 2 / 2 - slope * x ** 3 / 6)
    b = lambda q: q * arm * 32 / math.pi / 8 ** 3
    row("pin", "lock pin (C45, tapered)", f"all the turning force, bone to left ear, {arm:.1f} mm lever", f"{f:.0f} N, {fc:.0f} N cocking", b(f), b(fc), C45_SY, C45_FAT, 8.0, 3, "mm diameter")
    row("pin", "bone at the lock pin", "bearing, pressed hardest at its left face", f"{f:.0f} N", 1.27 * f * q0 / 8, 1.27 * fc * q0 / 8, BEAR, BEAR, t)
    row("pin", "left ear at the lock hole", "bearing of the lock pin, 3 mm deep", f"{f:.0f} N", 1.27 * f / (M.ENGAGED * 7.6), 1.27 * fc / (M.ENGAGED * 7.6), BEAR, BEAR, M.ENGAGED, unit="mm of pin in the ear")
    z = 7.0 * (24 ** 3 - 8 ** 3) / 6 / 24
    off = (M.EAR0 + M.EAR1) / 2 - e                                # the pin presses 2 mm inside the ear's middle
    z2 = 24 * 7.0 ** 2 / 6
    row("pin", "left ear beside the folding pin", "bent by the lock pin, alone and 2 mm off its middle", f"{TK/1e3:.0f} N m",
        KT * (TK / z + f * off / z2), KT * (TC / z + fc * off / z2), SY, FAT, 7.0)
    q = SM / 19.4
    row("pin", "left ear, lowered: inside corner on the bow, R4", "bent by the lock pin, which it carries alone", f"{f:.0f} N", KT * f * 30 * 6 / (7 * 24 ** 2), KT * fc * 30 * 6 / (7 * 24 ** 2), SY, FAT, 7.0)
    row("pin", "left ear, folded", "same load at the second hole", f"{f:.0f} N", KT * f * 30 * 6 / (7 * 24 ** 2), KT * fc * 30 * 6 / (7 * 24 ** 2), SY, FAT, 7.0)
    row("pin", "ears, sideways", "150 N sideways on the grip", f"{q:.0f} N per ear", KT * q * 20 / (25 * 49 / 6), 0, SY, FAT, 7.0, 2)
    row("pin", "yoke", "carries the thumb's push 36 mm across to the pin", "35 N", 35 * 36 * 6 / (10 * 9), 35 * 36 * 6 / (10 * 9), 235.0, 160.0, 3.0, 2)
    wood("pin", 20)


def rocker():
    t, r = 2 * M.PLATE, min(v["arm_mm"] for v in M.hook_geometry()[4].values())
    common("rocker", t, r, M.PLATE, M.HUB)
    f, fc = TK / r, TC / r
    row("rocker", "tooth of the rocker", "shear and bending, 6 mm wide root", f"{f:.0f} N, {fc:.0f} N cocking",
        math.hypot(KT * f * 2.75 * 6 / (14.4 * 36), 3 ** .5 * f / (14.4 * 6)), math.hypot(KT * fc * 2.75 * 6 / (14.4 * 36), 3 ** .5 * fc / (14.4 * 6)), SY, FAT, 14.4)
    row("rocker", "hub at the tooth", "bearing on 4.2 mm of flank", f"{f:.0f} N", f / (14.4 * 4.2), fc / (14.4 * 4.2), BEAR, BEAR, 15.0)
    row("rocker", "hub at the foot of the folded notch", "pulled between the notch and the folding pin's hole", f"{f:.0f} N",
        KT * f / (5.5 * 15) * 2.5, KT * fc / (5.5 * 15) * 2.5, SY, FAT, 15.0)      # placeholder by hand, the solve replaces it
    row("rocker", "hub, lowered: inside corner on the bow, R4", "bent by the rearward knock", f"{f:.0f} N", KT * f / (5.5 * 15) * 2.5, KT * fc / (5.5 * 15) * 2.5, SY, FAT, 15.0)
    off = M._rocker()[1]["bar_off_load_line_mm"]
    sb = lambda q: KT * (q * off * 6 / (14.4 * 9.0 ** 2) + q / (14.4 * 9.0))
    row("rocker", "bar of the rocker", f"pulled or pushed along, {off:.1f} mm off its line", f"{f:.0f} N", sb(f), sb(fc), SY, FAT, 14.4)
    row("rocker", "rocker pin", "lock force into the plates", f"{f:.0f} N", pin_bend(f, 5, 14.4, 6), pin_bend(fc, 5, 14.4, 6), PIN_SY, PIN_FAT, 6.0, 3, "mm diameter")
    row("rocker", "side plates at the rocker pin", "bearing, two plates", f"{f:.0f} N", 1.27 * f / (t * 6), 1.27 * fc / (t * 6), BEAR, BEAR, t)
    q = SM / 20.4
    row("rocker", "side plates, sideways", "150 N sideways on the grip", f"{q:.0f} N per plate", q / (5 * 13.3) + KT * 150 * 40 / 2 / (13.3 * 25 / 6), 0, SY, FAT, 5.0, 2)
    wood("rocker", 21)


def key():
    t, r = 2 * M.KPLATE, 16.7
    common("key", t, r, M.KPLATE, M.HUB)
    f, fc = TK / r, TC / r
    row("key", "key (tooth between the plates)", "bearing on 5 mm of flank", f"{f:.0f} N, {fc:.0f} N cocking", f / (14.4 * 5), fc / (14.4 * 5), BEAR, BEAR, 14.4)
    b = lambda q: math.hypot(KT * q * 4 * 6 / (14.4 * 100), 3 ** .5 * q / (14.4 * 10))
    row("key", "key root", "shear and bending, 10 mm wide", f"{f:.0f} N", b(f), b(fc), SY, FAT, 14.4)
    row("key", "two 5 mm dowels, key to plates", "lock force, half each", f"{f/2:.0f} N", pin_bend(f / 2, M.KPLATE, 14.4, 5), pin_bend(fc / 2, M.KPLATE, 14.4, 5), PIN_SY, PIN_FAT, 5.0, 3, "mm diameter")
    row("key", "side plates at the pivot slot", "bearing on the folding pin", f"{f+400:.0f} N", 1.27 * (f + 400) / (t * 8), 1.27 * (fc + 120) / (t * 8), BEAR, BEAR, t)
    # catch pin: 2.5 mm in the hub, 0.2 mm of air, then the plate, taken to carry over its first 2.5 mm
    lever = M.CATCH_IN / 2 + 0.2 + 1.25
    row("key", "catch pin (C45), plate to hub", f"keeps the key in when the handle is pulled straight down, {lever:.1f} mm lever", "400 N",
        400 * lever * 32 / math.pi / 5 ** 3, 120 * lever * 32 / math.pi / 5 ** 3, C45_SY, C45_FAT, 5.0, 3, "mm diameter")
    row("key", "catch pin's hole in the hub", "bearing, pin 2.5 mm deep in a 7.2 mm hole", "400 N", 1.27 * 400 / (5 * M.CATCH_IN), 1.27 * 120 / (5 * M.CATCH_IN),
        BEAR, BEAR, M.CATCH_IN, unit="mm of pin in the hub")
    wall = M.key_hole_wall()
    row("key", "hub's rim outside that hole", f"torn out by the catch pin, {wall:.1f} mm of metal in the pull's direction", "400 N",
        3 ** 0.5 * 400 / (2 * wall * M.CATCH_IN), 3 ** 0.5 * 120 / (2 * wall * M.CATCH_IN), SY, FAT, M.CATCH_IN, unit="mm of pin in the hub")
    for pos in ("lowered", "folded"):
        row("key", f"hub, {pos}", "the key presses one side of its slot", f"{f:.0f} N", KT * f / (5.5 * 15) * 2.5, KT * fc / (5.5 * 15) * 2.5, SY, FAT, 15.0)
    row("key", "catch strip (see-saw)", "thumb's push, 25 mm each side of its middle", "25 N", 25 * 25 * 6 / (8 * 4), 25 * 25 * 6 / (8 * 4), 235.0, 160.0, 2.0, 2)
    q = SM / 20.4
    row("key", "side plates, sideways", "150 N sideways on the grip", f"{q:.0f} N per plate", q / (5 * 13.3) + KT * 150 * 40 / 2 / (13.3 * 25 / 6), 0, SY, FAT, 5.0, 2)
    wood("key", 21)


def snug():
    """Spring, wedge and thumb forces at the contacts seat_check() finds. mu 0.08 greasy, 0.15 dry (assumed)."""
    w, mu = math.radians(M.WEDGE), 0.15
    seat = json.loads((M.OUT / "mechanisms.json").read_text(encoding="utf-8"))
    rend = L["loads"]["pivot_to_grip_end_mm"]
    e = float(np.linalg.norm(np.array(M.BUTTON) - np.array(M._pin()[1]["lock_xz_down"])))
    guide = 1 + 2 * mu * e / M.CORE                  # button: the push is beside the pin, so the pin rubs in its hole
    hook = min(v["arm_mm"] for v in M.hook_geometry()[4].values())
    out = {}
    #    spring (N), what it still gives at the wedge, lock radius, force ratio wedge -> thumb, how much the spring adds when pressed
    for n, spring, axial, r, ratio, adds in (("pin", 22.0, 22.0 / guide, 30.0, guide, 2.35 * M.PRESS),
                                             ("rocker", 12.0, 12.0, hook, 40.0 / 19.0, 3.0), ("key", 40.0, 40.0, 16.7, 1.0, 22.0)):
        flanks = 2 if n == "key" else 1
        lo, hi = 0.0, 0.0
        for pos in ("down", "folded"):
            hi = max(hi, seat[n]["checks"]["seat"][pos]["wedge_deg"][1])
        nrm = axial / (flanks * (math.sin(w) + mu * math.cos(w)))
        jam = flanks * nrm * (mu * math.cos(w) - math.sin(w))
        first = (spring if n == "pin" else axial * ratio) + jam * ratio
        last = (spring if n == "pin" else axial * ratio) + adds * (1 if n == "pin" else ratio)
        reserve = seat[n]["checks"]["seat"]["down"]["sinks_before_anything_else_mm"]
        out[n] = {
            "spring_N": spring, "sideways_preload_N": round(nrm, 0), "wedge_deg_at_contact": hi,
            "force_at_grip_end_before_anything_moves_N": round(nrm * r / rend, 1),
            "release_force_N": round(max(first, last), 0),
            "wedge_push_out_in_a_knock_greasy_N": round(TK / r * (math.tan(math.radians(hi)) - 0.08), 1),
            "wedge_sinks_for_0.1_mm_wear_mm": round(0.1 / math.tan(w) / flanks, 2),
            "wear_or_error_it_can_take_up_mm": round(reserve * math.tan(w) * flanks, 2),
            "play_at_grip_end_without_the_wedge_for_0.1_mm_mm": round(0.1 * rend / r, 2),
            "wear_5000_cycles_mm": round(1e-4 * nrm * 5000 * 2 * 4 / 1700 / 60, 4),
        }
    out["key"]["catch_thumb_force_N"] = 20.0
    out["key"]["left_after_fit"] = "0.02-0.05 mm of slot clearance on the pin = 0.15-0.4 mm at the grip end (not taken up by the key)"
    return out


def flex():
    """Movement of the grip end for 100 N at mid-grip, neck bending only (15 mm deep, 35 mm long)."""
    r = {}
    for n, t in (("pin", 12.0), ("rocker", 10.0), ("key", 13.0)):
        i = t * 14.0 ** 3 / 12
        r[n] = round(L["loads"]["aim_torque_Nm"] * 1e3 * 35 / (71700 * i) * L["loads"]["pivot_to_grip_end_mm"], 2)
    return r


if __name__ == "__main__":
    pin(), rocker(), key()
    fe = I.HERE / "fe_check.json"
    if fe.exists():                                # the solved value replaces the hand estimate of the same section
        for k, m, p in (("hc2_bone_pin", "pin", "neck at the lock-pin hole"), ("hc2_plate_rocker", "rocker", "neck of the bone"),
                        ("hc3_plate_key", "key", "neck of the bone"),
                        ("hc3_hub_folded", "rocker", "hub at the foot of the folded notch"),
                        ("hc3_hub_down", "rocker", "hub, lowered: inside corner on the bow, R4"),
                        ("hc3_ear_down", "pin", "left ear, lowered: inside corner on the bow, R4"), ("hc3_ear_folded", "pin", "left ear, folded"),
                        ("hc3_keyhub_down", "key", "hub, lowered"), ("hc3_keyhub_folded", "key", "hub, folded")):
            v = json.loads(fe.read_text(encoding="utf-8")).get(k)
            for q in ROWS:
                if v and q["mech"] == m and q["part"] == p:
                    q.update(hand_u=q["u"], stress_knock_MPa=v["peak_vm_MPa"], stress_cocking_MPa=round(v["peak_vm_MPa"] * TC / TK, 1),
                             u=round(max(v["u_yield_460"], v["peak_vm_MPa"] * TC / TK / FAT), 2), margin=round(1 / v["u_yield_460"], 2), governs="knock",
                             needed_mm=round(q["chosen_mm"] * v["u_yield_460"] / 0.85, 1), label="simulated, converged" if v["converged"] else "simulated, NOT converged")
    out = {"labels": "hand calculations; cocking load simulated and scaled to his 120 N, knock and side loads assumed; "
                     "7075 460/338 MPa, others assumed", "cocking_Nm": TC / 1e3, "knock_Nm": TK / 1e3, "rows": ROWS,
           "snug": snug(), "base_plate_knock": {k: v if isinstance(v, str) else round(v, 1) for k, v in plate_tips(400.0).items()}, "grip_end_moves_mm_at_100N": flex()}
    (I.HERE / "sizing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for q in ROWS:
        print(f"{q['mech']:7s}{q['part']:46s} u {q['u']:.2f} x{q['margin']:<5} {q['governs']:8s} need {q['needed_mm']:5} chosen {q['chosen_mm']:5} {q['of']:18s} {q['load']}")
    print(json.dumps(out["snug"], indent=1), out["grip_end_moves_mm_at_100N"])
