"""HANDLE-DESIGN-2: does the lock hold? Slip zone when pulled too early, the hand sliding along the folded grip, wear, friction.

The slip zone uses the catalogue's own test (check/halflock/engine.py, read only) on this design's bolt and hub.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option2/lock.py   -> numbers.json, "lock"
"""
import contextlib
import io
import json
import math
import os
import sys
import tempfile

import numpy as np
from shapely import affinity

from shape import D_, DV, HERE, I, KW, NV, P, bolt_side, folded_at, hub_side

sys.path[:0] = ["C:/PX2work/scratch/handle_catalogue/check/halflock"]
import engine as E  # noqa: E402

F0, F1 = 15.0, 27.0                 # two springs, locked and open, N (assumed, as the catalogue card)
XS = tuple(round(0.05 * i, 2) for i in range(1, 91)) + tuple(4.5 + 0.25 * i for i in range(1, 19))
OUT = {}


def slip(edge):
    M_, G = E.slider(DV)
    dg = math.degrees(1 / 138.4)
    a, h = E.brk(bolt_side(), edge), E.brk(hub_side(), edge)
    ends = {}
    for e, end, sg in (("folded", I.FOLD, -1), ("down", 0.0, 1)):
        ends[e] = E.Lock([(a, h)], lambda x, end=end, sg=sg: E.Ro(-(end + sg * x * dg), P), M_, D_["travel"], lambda v: F0 + (F1 - F0) * v / D_["travel"], G, b=12)
    cwd = os.getcwd()
    os.chdir(tempfile.mkdtemp())
    with contextlib.redirect_stdout(io.StringIO()):
        o = E.run("x", ends, xs=XS)
    os.chdir(cwd)
    r = {}
    for e, q in o.items():
        s, c = q["sum"], [k for k in q["rows"] if k["k"] == "C"]
        r[e] = {"slips_mm_short_of_home": s["C"], "lets_go_from_Nm": s["C_from_Nm"], "holds_the_full_pull_to_mm": s["D_to"],
                "bolt_still_out_mm": [c[0]["v"], c[-1]["v"]] if c else None, "spring_closes_with_Nm": {m: s[f"close{m}"] for m in (0.08, 0.15, 0.3)}}
    return r


OUT["slip_zone_edges_0.2_mm"] = slip(0.2)
OUT["slip_zone_edges_0.1_mm"] = slip(0.1)

# a hand pressing 105 N along the folded grip towards the hinge: what of it acts along the bolt (+ opens)
along = float(-I.AX @ DV)
OUT["hand_105N_to_the_hinge_on_the_pad_N"] = round(105 * along, 1)
# skin drag across the grip while pulling: pad flush with the wood, pressure of a 100 N grip over 60 cm2, five times that at a hot spot
area = math.pi * D_["pad_r"] ** 2 + 2 * D_["pad_r"] * D_["pad_len"]
OUT["skin_drag_on_the_pad_opening_way_N"] = round(0.5 * 5 * 100 / 6000 * area, 1)
OUT["spring_holds_the_pad_with_N"] = F0
# friction against the slope, both walls, at the nose and in the groove
RN = (D_["nose_tip_r"] + 1.4 + D_["hub_r"]) / 2
RA, RB = D_["slope_end_r"] + 1.7, 35.0
for tag, T in (("cocking_23.6Nm", 23.6e3), ("jammed_lever_35.2Nm", 35.2e3), ("knock_55.4Nm", 55.4e3)):
    N = T / RN
    r1 = N * (RB - RN) / (RB - RA)
    OUT[tag] = {"force_on_the_bolt_N": round(N), "slope_pushes_it_out_with_N": round(N * KW), "greasy_friction_holds_with_N": round(0.08 * (N + 2 * r1 - N))}
# wear: how deep the bolt can sink before its square corners meet the pocket, and what play that takes up
b, h = bolt_side(), hub_side()
for pos, end, sg in (("down", 0, 1), ("folded", I.FOLD, -1)):
    def need(v):
        q, lo, hi = affinity.translate(b, *(-DV * v)), -0.3, 1.5
        for _ in range(18):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if folded_at(q, end + sg * -m).intersection(h).area > 0.004 else (lo, m)
        return math.radians(hi) * RN
    n0 = need(0.0)
    OUT[f"wear_{pos}"] = {v: [round(need(v) - n0, 3), round(v * KW, 3)] for v in (0.5, 1.0, 1.5)}
w = np.array(I.g(I.U_END, 21)) - P
OUT["grip_end_mm_from_pin"] = round(float(np.linalg.norm(w)), 1)
f = HERE / "numbers.json"
d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
d["lock"] = OUT
f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(OUT, indent=1))
