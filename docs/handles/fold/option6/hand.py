"""HANDLE-DESIGN-6: the small sums (hand calc.) -> numbers.json, "hand_calc".

What keeps a pin in if its glue fails, and under the sideways push; cocking 25 000 times, scaled from the knock's solves; play at the grip end; how hard
the springs close the last bit against the bow's weight; the thumb's force. Friction, glue, springs and clearances are assumed.
Run after fe.py and check.py: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/hand.py
"""
import json
import math

import numpy as np
from shapely import affinity

import links as L
import loads as Q
from links import A0, B0, A, B, D, HERE, U, V, cr, pose, pt_on_bow, unit

MU = {"greased": 0.12, "dry": 0.2}
SPRING = (17.0, 25.0)                                             # N, both springs together: key home, key pulled out (assumed, as option 5)
WEIGHT = {"held level": 0.11, "worst way up": 0.31}               # N m, the bow's weight against closing (HANDLE-WORRIES, hand calc.)
FAT = 338.0


def pins():
    """The set screw alone, no glue: its tip stands 0.5 mm deep in a flat 3.6 mm long; along the pin it meets the flat's end wall."""
    contact = D["grub_in"] * 1.5                                   # mm2, a round tip on a flat wall 0.5 high: 1.5 mm wide assumed
    screw = contact * 640.0                                        # yield of an 8.8 screw, the softer of the two
    shear = 5.03 * 0.6 * 640.0
    T = Q.table()
    most = lambda g, k: max(float(np.linalg.norm(r[k])) for c, r in T.items() if c.startswith(g))
    o = {"one_set_screw_holds_N": round(min(screw, shear)), "its_core_in_shear_N": round(shear), "friction_pushes_A0_out_with_N": {g: {m: round(mu * most(g, "A0")) for m, mu in MU.items()} for g in ("cocking", "knock folded")}}
    glue = math.pi * D["pin_d"] * 2 * D["short_half"] * 3.25
    o["sideways_150_N_all_on_one_pin"] = {"glue_u": round(150 / glue, 2), "set_screw_u": round(150 / screw, 2)}
    return o


def cocking(fe):
    """Stress under cocking = knock's solve x (cocking's load / knock's load), for the load that governs the spot."""
    T = Q.table()
    n = lambda c, k: float(np.linalg.norm(T[c][k]))
    ck = [c for c in T if c.startswith("cocking")]
    o = {}
    for case, knock in (("bow_folded", "knock folded 35"), ("bow_folded_turn", "knock folded 55"), ("bow_folded_back", "knock folded 240")):
        if case in fe:                                             # the larger of the two scales: pin force and foot moment
            k = max(max(n(c, "A0") for c in ck) / n(knock, "A0"), max(abs(Q.foot(T[c])) for c in ck) / abs(Q.foot(T[knock])) if case != "bow_folded" else 0)
            s = max(v[0] for v in fe[case]["parts"]["bow piece"]["MPa_at_x_y_z"])
            o[case] = {"knock_MPa": s, "scale": round(k, 2), "cocking_MPa": round(s * k), "u_of_338": round(s * k / FAT, 2)}
    if "arm_folded" in fe:
        k = max(n(c, "A") for c in ck) / n("knock folded 35", "A")
        for p, v in fe["arm_folded"]["parts"].items():
            s = v["MPa_at_x_y_z"][0][0]
            o[f"arm_folded, {p}"] = {"knock_MPa": s, "scale": round(k, 2), "cocking_MPa": round(s * k), "u_of_338": round(s * k / FAT, 2)}
    F = max(n(c, "A") for c in ck)                                 # short link: pull through the metal beside the hole
    net = (2 * D["short_r"] - D["pin_d"]) * 2 * D["short_half"]
    o["short link beside its hole"] = {"cocking_MPa": round(2.5 * F / net), "u_of_338": round(2.5 * F / net / FAT, 2), "knock_u_of_460": round(2.5 * n("knock folded 35", "A") / net / 460, 2)}
    return o


def play():
    """Grip end, up and down in the side view, from end to end. c: slack of each turning joint (hole minus pin). Folded: key and long links are one body on
    B0; only the short link's two slacks and B0's let it turn. Down: the wedge clamps the bones between lip and bow body, so nothing is left."""
    b0, a, e = B0, pt_on_bow(A, 1), pt_on_bow(Q.END, 1)
    arm = abs(cr(a - b0, unit(A0 - a)))
    o = {}
    for c in (0.01, 0.02):
        o[f"folded_mm_slack_{c}"] = round(2 * c / arm * float(np.linalg.norm(e - b0)) + c, 2)
    o["folded_arm_mm"] = round(arm, 1)
    wide = 2 * D["plate_out"]                                      # the ears guide the pins over this width
    for c in (0.01, 0.02):
        o[f"sideways_folded_mm_slack_{c}"] = round(2 * c / wide * float(np.linalg.norm(e - b0)) , 2)
    x = [q[0] for q in Q.STOP]
    o["down"] = {"lip_x": round(float(Q.HOOK[0]), 1), "bow_body_presses_from_x_to_x": [min(x), max(x)], "lip_between": bool(min(x) < Q.HOOK[0] < max(x)), "wedge_takes_up_mm": round(D["slot_gap_tip"] * L.TW, 3)}
    return o


def out_down(s):
    """How far the tongue's lip holds the key out, the grip s short of down."""
    t = L.on_handle(L.tongue(), s)
    lo, hi = 0.0, D["travel"]
    if L.bar_nose().intersection(t).area < 1e-3:
        return 0.0
    for _ in range(18):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if affinity.translate(L.bar_nose(), *(U * m)).intersection(t).area > 1e-3 else (lo, m)
    return hi


def closing():
    """Least closing moment of the springs over the last bit, about the grip's own turn, N m."""
    o = {}
    turn = lambda s: abs(pose(s)[1])
    end = lambda s: pt_on_bow(Q.END, s)
    short = lambda s: float(np.linalg.norm(end(s) - end(round(s))))       # mm short of home at the grip end

    def alone(r, k, need):
        """from how many mm short the springs finish by themselves against the moment need"""
        far = 0.0
        for q in sorted(r, key=lambda q: q[1]):
            if q[k] < need:
                break
            far = q[1]
        return round(far, 1)
    def rows(S, out, h, dh_dturn):
        v, r = [out(s) for s in S], []
        for i in range(len(S) - 1):
            dv, dh = abs(v[i + 1] - v[i]), abs(h(S[i + 1]) - h(S[i]))
            if dv < 1e-3 or dh < 1e-5:
                continue
            q = SPRING[0] + (SPRING[1] - SPRING[0]) * (v[i] + v[i + 1]) / 2 / D["travel"]
            b, arm = math.atan2(dh, dv), dh / abs(turn(S[i + 1]) - turn(S[i])) if dh_dturn is None else dh_dturn
            r.append((v[i], short(S[i + 1]), *(q / (math.tan(b + math.atan(m)) + m) * arm / 1e3 if b + math.atan(m) < 1.5 else 0.0 for m in (0.08, 0.15, 0.3))))
        return r
    hook = lambda s: float((L.on_handle(L.Point(*Q.HOOK), s).coords[0] - B) @ V)
    S0 = np.linspace(0.0005, 0.03, 60)
    S1 = 1 - np.linspace(0.0005, 0.03, 60)
    rel = lambda s: (pose(s)[3] - pose(s)[1]) * Q.key_r()
    for n, r in (("down", rows(S0, out_down, hook, None)), ("folded", rows(S1, L.lift, rel, None))):
        o[n] = {"least_Nm_friction_0.08_0.15_0.3": [round(min(q[k] for q in r), 2) for k in (2, 3, 4)], "key_out_from_to_mm": [round(min(q[0] for q in r), 2), round(max(q[0] for q in r), 2)], "steps": len(r),
                "finish_alone_from_mm_short_friction_0.15": {w: alone(r, 3, m) for w, m in WEIGHT.items()}, "looked_at_to_mm_short": round(max(q[1] for q in r), 1)} if r else "no contact in the last 3 %"
    o["bow_weight_against_it_Nm"] = WEIGHT
    return o


def thumb():
    """On the pad, square to the lever. Start: springs plus freeing the wedge, which only the springs pushed in; end: springs fully pressed. 20 % for the lever's own friction."""
    k = D["lever_arm"] / D["crank"]
    t, m = L.TW, 0.4                                               # friction 0.2 on both faces
    start = SPRING[0] * (1 + (m - t) / (m + t))
    f = lambda z: [round(1.2 * z * start / k), round(1.2 * z * SPRING[1] / k)]
    way = D["lever_arm"] * math.radians(abs(L.lever_turn(D["travel"])))
    return {"pad_way_mm": round(way, 1), "N_start_end": f(1.0), "N_start_end_springs_half_as_strong_again": f(1.5)}


if __name__ == "__main__":
    fe = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    o = {"set_screws": pins(), "cocking_25000": cocking(fe), "play_at_the_grip_end": play(), "springs_close_with": closing(), "thumb": thumb()}
    print(json.dumps(o, indent=1))
    f = HERE / "numbers.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d["hand_calc"] = o
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
