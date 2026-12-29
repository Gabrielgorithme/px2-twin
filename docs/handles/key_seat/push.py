"""HANDLE-KEY-SEAT: do the springs push the key home? (hand calc.) -> push.json
Assumed: both springs together 17 N with the key at its drawn place, 25 N pulled 5.4 mm (option6/hand.py: not bought yet); friction 0.1 to 0.2; a drag for lever, crank and wood.
The wedge has 4.0 degrees between its two faces: the key's low face slides on the halves' slot, the high one on the long links. Moments about pin B, key at 14.0 mm.
Run: python docs/handles/key_seat/push.py"""
import json
import math
from pathlib import Path

TAN, ARM, HOOK_ARM = math.tan(math.radians(4.0)), 14.0, 24.0       # mm: key to pin B, folded; the hook to pin B, down (the handle turns about a point nearby)
F0, F1, WAY = 17.0, 25.0, 5.4
G = 9.81e-3
KEY_G, LEVER_G = 3070.6e-3 * 2.81, 6.0                             # g: the key's solid x 2.81 g/cm3; the lever, assumed
WEIGHT = {"bow held level": 0.11, "worst way up": 0.31}            # N m against closing (HANDLE-WORRIES, hand calc.)


def at(d, k=1.0):
    """both springs, key d mm past its drawn place"""
    return k * (F0 - (F1 - F0) / WAY * d)


def drag(mu, S):
    """what the way itself costs, N, before the wedge touches: key and lever lifted straight up, the front spring's 9.4 mm offset pressing the key into its guides 30 mm apart, the crank pin at half its load"""
    lift = (KEY_G + LEVER_G) * G
    tilt = mu * 2 * (S / 2 * 9.4) / 30.0
    crank = mu * 0.5 * S * 3.0 / 8.0                               # the lever turns on its 6 mm pin, crank 8
    return lift + tilt + crank


o = {"label": "hand calc.; springs, friction, lever mass assumed", "cases": []}
for place, d in (("folded, drawn place to seated", 0.67), ("folded, 1 mm past drawn: the end of the slots", 1.0), ("down, drawn place to seated", 0.08), ("down, end of the way", 1.0)):
    for mu in (0.1, 0.15, 0.2):
        S = at(d)
        free = drag(mu, S)
        # the key goes on until the wedge's push balances what is left: push N on each face, S - drag = N (tan 4 + 2 mu)
        N = (S - free) / (TAN + 2 * mu)
        q = {"place": place, "key_past_drawn_mm": d, "friction": mu, "springs_N": round(S, 1), "drag_on_the_way_N": round(free, 1), "times_enough_on_the_way": round(S / free, 1), "wedge_presses_with_N": round(N)}
        if place.startswith("folded"):
            q["closing_Nm"] = round(N * ARM / 1e3, 2)
            q["over_bow_weight"] = {k: round(N * ARM / 1e3 / w, 1) for k, w in WEIGHT.items()}
        o["cases"].append(q)
o["dirt"] = {"drag_that_would_stop_it_0.67_past_N": round(at(0.67) - drag(0.2, at(0.67)), 1)}
o["key_travel_per_mm_of_gap"] = round(1 / TAN, 1)
f = Path(__file__).with_name("push.json")
f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(o, indent=0)[:3500])
