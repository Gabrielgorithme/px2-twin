"""TWIN-GAB5 section 2: LIMB-ROOT's 2D tip re-solved with the section resultants at the CAD clamp's mouth.

LIMB-ROOT put the tip model's exit edge (a = 0) at s = 182, the sizing model's free length, and loaded its cut (a = -25)
with the resultants at s = 157. In the CAD (px2_2026-12-12) the LimbClamp's mouth is 30.158 mm further along the
limb's straight tip, at s = 212.158, and the limb end is 16.85 mm inside it (LIMB-ROOT's slot floor a = 17: 0.15 mm off)
(scratch/gab5_clamp.py: the GLB's limb and clamp vertices projected on the straight tip's own axis, the same on all four
limbs). Between s 182 and the mouth the limb is straight and carries the same end force, so the moment there is
M(s) = M(182) + dM/ds (s - 182) with dM/ds = -Fn (Fn: the end force's component normal to the straight tip, per limb,
in tip2d's convention); the slope is checked against the elastica's own M(157) -> M(182) below.
This file builds those loads (no solve) and, with `solve`, runs tip2d's base case (nominal material, mu 0.2, base mesh)
for the six states on them (one deck at a time through tip2d / root2d.run_deck's Winder queue; cached by deck hash).
Run: PYTHONPATH=. python docs/fe/limb_root/tip_cad.py [loads|solve]
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))

EXIT_CAD = 212.158  # s of the LimbClamp mouth on the CAD limb (182 + 30.158), simulated geometry from the CAD GLB
END_CAD = 229.009   # s of the limb end (182 + 47.009)
FREE = 182.0
STATES = ["brace", "full", "rear_stop", "shot", "full_E40", "rear_stop_E40"]
OUT_LOADS = HERE / "loads_tip_cad.json"
OUT_RES = HERE / "results_tip_cad.json"


def _fn(st):
    th = math.radians(st["tip_exit"]["th_deg"])
    f1 = np.array(st["f_two_limbs_B"]) / 2.0
    return float(f1 @ [math.cos(th), math.sin(th)]), float(f1 @ [-math.sin(th), math.cos(th)])


def m_at(st, s):
    """Moment per limb at s on the straight tip (s >= 182), from M(182) and the end force."""
    ft, fn = _fn(st)
    return st["tip_exit"]["M_Nmm"] - fn * (s - FREE)


def build_loads():
    from tip2d import CUT
    L = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))
    out = copy.deepcopy(L)
    out["note"] = (f"TWIN-GAB5: tip loads at the CAD clamp mouth s {EXIT_CAD} (was s 182): tip_cut at s {EXIT_CAD - CUT:.3f}, "
                   f"tip_exit at s {EXIT_CAD}; M(s) = M(182) - Fn (s - 182) on the straight tip; profile extended to the mouth")
    out["tip_exit_s"] = EXIT_CAD
    out["s_cut_tip"] = EXIT_CAD - CUT
    chk = {}
    for name, st in out["states"].items():
        if str(st.get("src", "")).startswith("rear_stop x 40/35"):
            # LIMB-ROOT scaled this state's moments and section forces by 40/35 but not f_two_limbs_B (the end force tip2d
            # loads its cut with): scaled here too, so the end force and the moments are the same state (TWIN-GAB5)
            st["f_two_limbs_B"] = [v * 40.0 / 35.0 for v in st["f_two_limbs_B"]]
            L["states"][name]["f_two_limbs_B"] = st["f_two_limbs_B"]
        ft, fn = _fn(st)
        # sign / size check of dM/ds = -Fn against the elastica's own 157 -> 182 slope (curved there, so a few %)
        slope = (st["tip_exit"]["M_Nmm"] - st["tip_cut"]["M_Nmm"]) / (FREE - st["tip_cut"]["s"])
        chk[name] = dict(slope_elastica=slope, minus_Fn=-fn, ratio=slope / -fn if fn else None)
        m182 = st["tip_exit"]["M_Nmm"]
        for key, s in (("tip_cut", EXIT_CAD - CUT), ("tip_exit", EXIT_CAD)):
            m = m_at(st, s)
            k = m / m182 if m182 else 0.0
            st[key] = dict(st["tip_exit"], s=s, M_Nmm=m, top_pct=st["tip_exit"]["top_pct"] * k, bot_pct=st["tip_exit"]["bot_pct"] * k,
                           note="straight tip beyond s 182: M(182) - Fn (s - 182); strains scaled with M (bending)")
        p = st["profile"]
        top182, bot182 = st["tip_exit"]["top_pct"], st["tip_exit"]["bot_pct"]
        ss = [round(FREE + d, 3) for d in np.arange(2.0, EXIT_CAD - FREE + 2.0, 2.0)]
        for s in ss:
            k = m_at(L["states"][name], s) / L["states"][name]["tip_exit"]["M_Nmm"]
            p["s"].append(s)
            p["M_Nmm"].append(round(m_at(L["states"][name], s), 2))
            p["top_pct"].append(round(L["states"][name]["tip_exit"]["top_pct"] * k, 5))
            p["bot_pct"].append(round(L["states"][name]["tip_exit"]["bot_pct"] * k, 5))
        st["m_zero_s"] = FREE + m182 / fn if fn else float("nan")  # where the end force line crosses the limb
    out["slope_check"] = chk
    OUT_LOADS.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    return out


def solve():
    import tip2d
    L = build_loads()
    rows = []
    for stn in STATES:  # one at a time (Winder runs one solve at a time; tip2d caches by deck hash)
        o = tip2d.solve_tip(stn, loads=L)
        o["geo"] = "cad_exit"
        o["exit_s"] = EXIT_CAD
        rows.append(o)
    OUT_RES.write_text(json.dumps(dict(exit_s=EXIT_CAD, end_s=END_CAD, tip=rows), indent=1), encoding="utf-8", newline="\n")
    return rows


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "loads"
    if what == "solve":
        solve()
    else:
        L = build_loads()
        old = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))["states"]
        for n, st in L["states"].items():
            c = L["slope_check"][n]
            print(f"{n:14s} M(182) {old[n]['tip_exit']['M_Nmm']:9.1f}  M(157) {old[n]['tip_cut']['M_Nmm']:9.1f}  ->  "
                  f"M(cut {L['s_cut_tip']:.2f}) {st['tip_cut']['M_Nmm']:9.1f}  M(mouth) {st['tip_exit']['M_Nmm']:8.1f} Nmm; "
                  f"M = 0 at s {st['m_zero_s']:.2f}; slope elastica/(-Fn) {c['ratio']:.3f}")
