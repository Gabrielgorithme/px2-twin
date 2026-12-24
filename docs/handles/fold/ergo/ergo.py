"""HANDLE-ERGO: reads the solved cases and writes result.json, plus the aiming check (step 4). Seconds, no solve.
Run: python docs/handles/fold/ergo/ergo.py      (arms.py = the model, run.py = the cases, clearance.py = the room)
"""
import json
import math
from pathlib import Path

import numpy as np

import arms as A

HERE = Path(__file__).resolve().parent
load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
C1, C2, C3, C4, C5, CLR = load("cases.json"), load("cases2.json"), load("cases3.json"), load("cases4.json"), load("cases5.json"), load("clearance.json")
UP, FREE = ("level", "nose down"), ("level", "nose down", "nose up", "on its side")


def pick(cs, **k):
    return [c for c in cs if all(c.get(a) == v for a, v in k.items())]


def worst(cs, **k):
    v = [c["r"]["worst_share"] for c in pick(cs, **k)]
    return round(min(v), 2) if v else None


def curve(post):
    """Best of every search made (2 to 6 starts) at each fold angle, median man, thumb at the free end."""
    out = {}
    for f in range(110, 201, 10):
        v = [x for x in (worst(C1, group="main", posture=post, fold=f, thumb_free_end=1), worst(C2, group="again", posture=post, fold=f)) if x]
        out[f] = min(v)
    return out


def aim(rake, forearm_up, k=1.0, neutral=70.0):
    """Down position, bow level, one hand: sideways wrist bend (+ towards the thumb) and torque from the bow's weight."""
    a = rake * A.RAD
    ax, nrm = np.array([-math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    hand = np.array([-214.2 - A.REACH + 5 * math.tan(a), 0, -30.0]) + ax * (A.HAND_U0 + 48) + nrm * 21
    up = 90 - rake - neutral                                  # direction of the hand, deg above the bow's axis
    wrist = hand - 0.62 * A.SIZE["median"]["palm"] * np.array([math.cos(up * A.RAD), 0, math.sin(up * A.RAD)])
    return round(up - forearm_up, 1), round(A.WEIGHT * (A.COM_DOWN[0] - wrist[0]) / 1000, 2)


if __name__ == "__main__":
    r150 = {p: pick(C1, group="main", posture=p, fold=150, thumb_free_end=1)[0]["r"] for p in A.POST}
    r180 = pick(C1, group="main", posture="level", fold=180, thumb_free_end=1)[0]["r"]
    cur = {p: curve(p) for p in A.POST}
    mean3 = [[f, round(float(np.mean([cur[p][f] for p in ("level", "nose down", "on its side")])), 3)] for f in cur["level"]]
    room = {r["fold"]: {k: r[k] for k in ("hand_to_pulling_hand", "hand_to_bow", "grip_to_arm_sweep")} for r in CLR["rows"] if r["fold"] >= 110}
    parts = lambda r: {k: r[k] for k in ("worst_share", "hold_angles", "hold_torque_peak", "hold_share", "hold_angle_share", "lever_share",
                                         "lever_angle_share", "lever_hand_N", "along_grip_N", "across_grip_N", "off_square_deg", "lock_unfold_Nm", "pose")}
    scene = lambda r, f, title, tone: dict(fold=f, title=title, tone=tone, geom=r["geom"], lever_i=4,
                                           words=f"wrist bent {abs(r['hold_angles']['rad']):.0f}° sideways\npull {r['lever_hand_N']:.0f} N" + (" = your limit" if r["lever_hand_N"] >= 119.5 else ""))
    out = {
        "labels": "simulated with a static arm model on assumed postures; strengths and angle limits sourced (ERGO.md); nothing measured on Gabriel",
        "share": "worst load or angle divided by its own limit: torques against half of a median man's maximum, angles against the red limit. "
                 "1 = at the limit, not comfortable",
        "fold_deg": 150, "band_deg": [130, 165], "keep_away": "under 125 the hands meet; over 170 the lever hand needs 120 N",
        "pin_xz": [-334.0, -16.0], "rake_deg": 18, "tilt_deg": 0, "lean_deg": 0, "stops": 1,
        "comfort": "yes if: at the edge of the limits for a median man who pulls his hands together (share 0.9 to 1.1), over them for a small weak man; better than today's loop with the bow upright, not on its side",
        "share_by_fold": cur, "room_mm": room,
        "size_by_fold": {s: {p: {f: worst(C1, group="size", posture=p, fold=f, size=s) for f in range(110, 201, 10)} for p in A.POST} for s in ("small", "large")},
        "thumb_at_the_pin_by_fold": {p: {f: worst(C1, group="main", posture=p, fold=f, thumb_free_end=-1) for f in range(110, 201, 10)} for p in A.POST},
        "at_150": {p: parts(r) for p, r in r150.items()},
        "options": {p: {"fold 150": cur[p][150], "today's loop": worst(C1, group="other", posture=p, hold="today"),
                        "bar across at the folded hand's place": worst(C1, group="other", posture=p, hold="bar"),
                        "front of the bow": worst(C2, group="nose", posture=p)} for p in A.POST},
        "options_if_the_forearm_may_turn": {str(t): {p: {"fold 150": worst(C2, group="turn", posture=p, turn=t, fold=150),
                                                         "today's loop": worst(C2, group="turn", posture=p, turn=t, hold="today"),
                                                         "bar across": worst(C2, group="turn", posture=p, turn=t, hold="bar")} for p in FREE} for t in (80, 100)},
        "forearm_turn_to_DGUV_limits_40_55": {p: {**{str(f): worst(C4 + C5, posture=p, fold=f) for f in (130, 135, 140, 145, 150, 155, 160, 165, 170, 180)}, "today": worst(C4, posture=p, hold="today")} for p in FREE},
        "holding_arm_alone": {p: {**{str(f): worst(C2, group="holding hand alone", posture=p, fold=f) for f in range(110, 201, 10)},
                                  "today": worst(C2, group="holding hand alone", posture=p, hold="today")} for p in ("level", "nose down", "on its side")},
        "lever_arm_alone_at_150": {p: worst(C2, group="lever arm alone", posture=p, fold=150) for p in ("level", "nose down", "on its side")},
        "pull_off_square": {p: {str(o): {**{str(f): worst(C1, group="off", posture=p, off=o, fold=f) for f in (120, 135, 150, 165, 180)},
                                         "today": worst(C1, group="off", posture=p, off=o, hold="today")} for o in (0, 15, 30, 40, 50)} for p in UP},
        "bow_rolled": {f"{a} to {b}": {**{str(f): worst(C3, group="roll", roll=[a, b], fold=f) for f in (130, 150, 165)},
                                       "today": worst(C3, group="roll", roll=[a, b], hold="today")} for a, b in ((-15, 15), (15, 45), (45, 75))},
        "wrist_held_to_green_limits": {p: {**{str(f): worst(C3, group="green wrist", posture=p, fold=f) for f in (130, 150, 165)},
                                           "today": worst(C3, group="green wrist", posture=p, hold="today")} for p in ("level", "nose down", "on its side")},
        "changes_at_155": {p: {"none": worst(C1, group="main", posture=p, fold=155, thumb_free_end=1),
                               **{f"{k} {v:+d}": worst(C1, group="change", posture=p, **{k: v}) for k, vs in
                                  dict(pinx=(-30, -15, 15, 30), pinz=(-30, -15, 15, 30), lean=(-20, -10, 10, 20), tilt=(-20, -10, 10, 20), slide=(-15, 15), rake=(12, 24)).items() for v in vs}}
                           for p in ("level", "nose down", "hip, pushed against the body")},
        "flips": {p: {f"{k} {v}": {str(f): worst(C1, group="flip", posture=p, fold=f, **{k: v}) for f in (130, 150, 170, 190)} for k, vs in
                      dict(neutral=(62, 78), wrist=(5.8, 11.0), ok=(0.35, 0.7), stroke120=(1,), limit=(100, 135), comx=(-30, 30)).items() for v in vs} for p in UP},
        "lock": {"unfold_Nm_pulled_square": CLR["lock_unfold_square_peak_Nm"], "same_at_120N": CLR["lock_unfold_square_at_120N_Nm"],
                 "unfold_Nm_hands_closing_at_150": {p: max(r["lock_unfold_Nm"]) for p, r in r150.items()},
                 "why": "the bow is in balance, so the turning load at the pin is the lever hand's force times its distance to the pin: the fold angle is not in it"},
        "aim_bend_deg_and_weight_Nm": {str(k): {str(e): aim(k, e) for e in (0, 5, 10)} for k in (10, 14, 18, 22, 26)},
        "picture": {"headline": "Keep 150°. From 130° to 165° it feels the same", "band_words": "feels the same",
                    "curve": mean3, "scenes": [scene(r150["level"], 150, "150°", "good"), scene(r180, 180, "180°: too far", "bad")]},
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    show = {k: v for k, v in out.items() if k not in ("at_150", "picture", "size_by_fold", "thumb_at_the_pin_by_fold")}
    for k, v in show.items():
        print(k, json.dumps(v, ensure_ascii=False)[:1500])
    print(mean3)
