"""HANDLE-CONCEPT: load, needed thickness, chosen thickness and margin of every structural part (hand calculations).

u = stress / allowable, target 0.85 (Gabriel 12-21). Needed thickness = the plate thickness at which u reaches 0.85.
Two loads are checked on every part: cocking (21.5 N m on the lock, 25 000 times, fatigue) and one hard knock
(400 N at the grip end = 55.4 N m, yield). Loads and geometry come from interface.json and mechanisms.py.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/sizing.py  -> sizing.json and a printed table
"""
from __future__ import annotations

import json
import math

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
    f = TK / 32
    row(mech, "down stop (flat top of the bone)", "grip pushed forward or bow resting on it, against HandleMiddle (6061)",
        f"{f:.0f} N", f / (t * 14), 0, SY61, 0, t)
    f = TK / r_lock + 400
    row(mech, "folding pin", "lock reaction plus the hand", f"{f:.0f} N", pin_bend(f, outer, inner, M.PIN_D),
        pin_bend(TC / r_lock + 120, outer, inner, M.PIN_D), PIN_SY, PIN_FAT, M.PIN_D, 3, "mm diameter")
    # screws: the short lever (bottom of the plate opening) governs
    fs = (TK + 400 * 25) / 5.0 / 3
    row(mech, "three M6x20 8.8 into today's TopHandle holes", "tip the base plate off the rear face", f"{fs:.0f} N each",
        fs / 20.1, (TC + 120 * 25) / 28 / 3 / 20.1, 640, 100, 6.0, 2, "mm screw")
    f = (TK + 400 * 25) / 28
    row(mech, "base plate", "carries ears or hub to the screws (bent over 15 mm between them)", f"{f:.0f} N",
        KT * f * 15 / 4 / (26 * M.BASE_T ** 2 / 6) + KT * (TK + 1e4) / (47 * 28 * M.BASE_T / 6 * 6 / 2) , 0, SY, FAT, M.BASE_T)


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
    b = lambda q: q * (5.5 / 2 + 0.2) * 32 / math.pi / 8 ** 3
    row("pin", "tapered lock pin (C45)", "all the turning force, bone to left ear", f"{f:.0f} N, {fc:.0f} N cocking", b(f), b(fc), C45_SY, C45_FAT, 8.0, 3, "mm diameter")
    row("pin", "left ear at the lock hole", "bearing of the lock pin", f"{f:.0f} N", 1.27 * f / (5.5 * 8), 1.27 * fc / (5.5 * 8), BEAR, BEAR, 7.0)
    z = 7.0 * (24 ** 3 - 8 ** 3) / 6 / 24
    row("pin", "left ear beside the folding pin", "bent by the lock pin, alone", f"{TK/1e3:.0f} N m", KT * TK / z, KT * TC / z, SY, FAT, 7.0)
    q = SM / 19.4
    row("pin", "ears, sideways", "150 N sideways on the grip", f"{q:.0f} N per ear", KT * q * 20 / (25 * 49 / 6), 0, SY, FAT, 7.0, 2)
    wood("pin", 20)


def rocker():
    t, r = 2 * M.PLATE, 15.0
    common("rocker", t, r, M.PLATE, M.HUB)
    f, fc = TK / r, TC / r
    row("rocker", "tooth of the rocker", "shear and bending, 6 mm long root", f"{f:.0f} N, {fc:.0f} N cocking",
        math.hypot(KT * f * 2.75 * 6 / (14.4 * 36), 3 ** .5 * f / (14.4 * 6)), math.hypot(KT * fc * 2.75 * 6 / (14.4 * 36), 3 ** .5 * fc / (14.4 * 6)), SY, FAT, 14.4)
    row("rocker", "hub at the tooth", "bearing on 4.5 mm of flank", f"{f:.0f} N", f / (14.4 * 4.5), fc / (14.4 * 4.5), BEAR, BEAR, 15.0)
    sb = lambda q: KT * (q * 4 * 6 / (14.4 * 7.2 ** 2) + q / (14.4 * 7.2))
    row("rocker", "bar of the rocker", "pulled or pushed along, 4 mm off its line", f"{f:.0f} N", sb(f), sb(fc), SY, FAT, 14.4)
    row("rocker", "rocker pin", "lock force into the plates", f"{f:.0f} N", pin_bend(f, 5, 14.4, 6), pin_bend(fc, 5, 14.4, 6), PIN_SY, PIN_FAT, 6.0, 3, "mm diameter")
    row("rocker", "side plates at the rocker pin", "bearing, two plates", f"{f:.0f} N", 1.27 * f / (t * 6), 1.27 * fc / (t * 6), BEAR, BEAR, t)
    q = SM / 20.4
    row("rocker", "side plates, sideways", "150 N sideways on the grip", f"{q:.0f} N per plate", q / (5 * 13.3) + KT * 150 * 40 / 2 / (13.3 * 25 / 6), 0, SY, FAT, 5.0, 2)
    wood("rocker", 21)


def key():
    t, r = 2 * M.PLATE, 16.7
    common("key", t, r, M.PLATE, M.HUB)
    f, fc = TK / r, TC / r
    row("key", "key (tooth between the plates)", "bearing on 6 mm of flank", f"{f:.0f} N, {fc:.0f} N cocking", f / (14.4 * 6), fc / (14.4 * 6), BEAR, BEAR, 14.4)
    b = lambda q: math.hypot(KT * q * 4 * 6 / (14.4 * 100), 3 ** .5 * q / (14.4 * 10))
    row("key", "key root", "shear and bending, 10 mm wide", f"{f:.0f} N", b(f), b(fc), SY, FAT, 14.4)
    row("key", "two 5 mm dowels, key to plates", "lock force, half each", f"{f/2:.0f} N", pin_bend(f / 2, 5, 14.4, 5), pin_bend(fc / 2, 5, 14.4, 5), PIN_SY, PIN_FAT, 5.0, 3, "mm diameter")
    row("key", "side plates at the pivot slot", "bearing on the folding pin", f"{f+400:.0f} N", 1.27 * (f + 400) / (t * 8), 1.27 * (fc + 120) / (t * 8), BEAR, BEAR, t)
    row("key", "catch behind the folding pin", "keeps the key in when the handle is pulled straight down", "400 N", 1.27 * 400 / (5 * 6.8), 0, BEAR, 0, 5.0)
    q = SM / 20.4
    row("key", "side plates, sideways", "150 N sideways on the grip", f"{q:.0f} N per plate", q / (5 * 13.3) + KT * 150 * 40 / 2 / (13.3 * 25 / 6), 0, SY, FAT, 5.0, 2)
    wood("key", 21)


def snug():
    """Spring, wedge and thumb forces. mu 0.08 greasy, 0.15 dry (assumed)."""
    w = math.radians(M.WEDGE)
    out = {}
    rend = L["loads"]["pivot_to_grip_end_mm"]
    for n, spring, r, lever, reserve in (("pin", 15.0, 30.0, 1.0, 2.5), ("rocker", 12.0, 15.0, 40.0 / 19.0, 2.0), ("key", 40.0, 16.7, 1.0, 1.0)):
        flanks = 2 if n == "key" else 1
        nrm = spring / (flanks * (math.sin(w) + 0.15 * math.cos(w)))
        jam = flanks * nrm * (0.15 * math.cos(w) - math.sin(w))
        push_out = TK / r * (math.tan(w) - 0.08)
        out[n] = {
            "spring_N": spring, "sideways_preload_N": round(nrm, 0),
            "force_at_grip_end_before_anything_moves_N": round(nrm * r / rend, 1),
            "release_force_N": round((spring + jam) * lever, 0),
            "wedge_push_out_in_a_knock_greasy_N": round(push_out, 1),
            "wedge_sinks_for_0.1_mm_wear_mm": round(0.1 / math.tan(w) / flanks, 2),
            "wear_or_error_it_can_take_up_mm": round(reserve * math.tan(w) * flanks, 2),
            "play_at_grip_end_without_the_wedge_for_0.1_mm_mm": round(0.1 * rend / r, 2),
            "wear_5000_cycles_mm": round(1e-4 * nrm * 5000 * 2 * 4 / 1700 / 60, 4),
        }
    out["key"]["pull_at_full_8_mm_N"] = 40 + 8 * 3.0
    out["key"]["left_after_fit"] = "0.02-0.05 mm of slot clearance on the pin = 0.15-0.4 mm at the grip end (not taken up by the key)"
    return out


def flex():
    """Movement of the grip end for 100 N at mid-grip, neck bending only (15 mm deep, 35 mm long)."""
    r = {}
    for n, t in (("pin", 12.0), ("rocker", 10.0), ("key", 10.0)):
        i = t * 14.0 ** 3 / 12
        r[n] = round(L["loads"]["aim_torque_Nm"] * 1e3 * 35 / (71700 * i) * L["loads"]["pivot_to_grip_end_mm"], 2)
    return r


if __name__ == "__main__":
    pin(), rocker(), key()
    fe = I.HERE / "fe_check.json"
    if fe.exists():                                # the solved value replaces the hand estimate of the same section
        for k, m, p in (("hc_bone_pin", "pin", "neck at the lock-pin hole"), ("hc_plate_rocker", "rocker", "neck of the bone")):
            v = json.loads(fe.read_text(encoding="utf-8")).get(k)
            for q in ROWS:
                if v and q["mech"] == m and q["part"] == p:
                    q.update(hand_u=q["u"], stress_knock_MPa=v["peak_vm_MPa"], stress_cocking_MPa=round(v["peak_vm_MPa"] * TC / TK, 1),
                             u=round(v["u_yield_460"], 2), margin=round(1 / v["u_yield_460"], 2), governs="knock",
                             needed_mm=round(q["chosen_mm"] * v["u_yield_460"] / 0.85, 1), label="simulated, converged" if v["converged"] else "simulated")
    out = {"labels": "hand calculations; cocking load simulated and scaled to his 120 N, knock and side loads assumed; "
                     "7075 460/338 MPa, others assumed", "cocking_Nm": TC / 1e3, "knock_Nm": TK / 1e3, "rows": ROWS,
           "snug": snug(), "grip_end_moves_mm_at_100N": flex()}
    (I.HERE / "sizing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for q in ROWS:
        print(f"{q['mech']:7s}{q['part']:46s} u {q['u']:.2f} x{q['margin']:<5} {q['governs']:8s} need {q['needed_mm']:5} chosen {q['chosen_mm']:5} {q['of']:18s} {q['load']}")
    print(json.dumps(out["snug"], indent=1), out["grip_end_moves_mm_at_100N"])
