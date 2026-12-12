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


def publish():
    """Put the re-solved base rows in results.json["tip"] (what the twin pack and its test read) and keep LIMB-ROOT's
    s-182 rows, sensitivity rows included, under results.json["tip_s182"] (never deleted). Adds the beam check at
    a = -15 on the new frame (tip2d's own check reads the profile at the fixed s 167, which is a = -45 here)."""
    res_p = HERE / "results.json"
    res = json.loads(res_p.read_text(encoding="utf-8"))
    new = json.loads(OUT_RES.read_text(encoding="utf-8"))["tip"]
    L = json.loads(OUT_LOADS.read_text(encoding="utf-8"))
    if "tip_s182" not in res:
        res["tip_s182"] = res["tip"]
    rows = []
    for o in new:
        o = dict(o)
        o.pop("geo", None)  # the base geometry (CAD), now at the CAD mouth: exit_s says where a = 0 is
        prof = L["states"][o["state"]]["profile"]
        s_chk = EXIT_CAD - 15.0
        tw = float(np.interp(s_chk, prof["s"], prof["top_pct"]))
        fe = float(np.interp(-15.0, o["profile"]["a_top"], o["profile"]["eps_top"]))
        o["beam_check_a-15"] = dict(s=s_chk, twin_top_pct=tw, fe_top_pct=fe, diff_pct=float((fe - tw) / tw * 100) if tw else None,
                                    note="TWIN-GAB5: at s exit - 15 on the straight tip (beam M(182) - Fn (s - 182))")
        # at the CAD mouth the moment is near zero and each face has both signs (the exit-round contact compresses the top
        # face at a 1.5): the exit-zone extremes are taken over both faces, with the face named; LIMB-ROOT's face-only
        # values (top face max, bottom face min) are kept as exit_zone_faces
        pr, ez = o["profile"], dict(o["exit_zone"])
        o["exit_zone_faces"] = ez
        cand = []
        for face in ("top", "bot"):
            a, e = np.array(pr[f"a_{face}"]), np.array(pr[f"eps_{face}"])
            z = (a >= -3.0) & (a <= 17.0)
            i, j = int(np.argmax(np.where(z, e, -np.inf))), int(np.argmin(np.where(z, e, np.inf)))
            cand.append((face, float(e[i]), float(a[i]), float(e[j]), float(a[j])))
        mx = max(cand, key=lambda c: c[1])
        mn = min(cand, key=lambda c: c[3])
        # the profile stores a to 3 decimals: a peak on the first exit-zone column (a -2.66295) reads -2.663; put it back
        snap = lambda a: -2.66295 if -2.6635 < a < -2.66295 else a  # noqa: E731
        mx, mn = (mx[0], mx[1], snap(mx[2]), mx[3], mx[4]), (mn[0], mn[1], mn[2], mn[3], snap(mn[4]))
        o["exit_zone"] = dict(ez, top_max_pct=mx[1], top_at=mx[2], max_face=mx[0], bot_min_pct=mn[3], bot_at=mn[4], min_face=mn[0],
                              note="TWIN-GAB5: max and min over both faces in a -3..17 (top_max_pct / bot_min_pct keep their "
                                   "names for the readers; max_face / min_face say which face)")
        rows.append(o)
    res["tip"] = rows
    res["tip_note"] = (f"TWIN-GAB5 (12-12): tip re-solved with the loads at the CAD clamp mouth s {EXIT_CAD} "
                       "(docs/fe/limb_root/tip_cad.py); LIMB-ROOT's rows at s 182 (with its mu / material / mesh rows) "
                       "are under tip_s182")
    res_p.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return rows


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "loads"
    if what == "solve":
        solve()
    elif what == "publish":
        for o in publish():
            print(o["state"], o["exit_zone"]["top_max_pct"], o["exit_zone"]["bot_min_pct"], o["beam_check_a-15"]["diff_pct"])
    else:
        L = build_loads()
        old = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))["states"]
        for n, st in L["states"].items():
            c = L["slope_check"][n]
            print(f"{n:14s} M(182) {old[n]['tip_exit']['M_Nmm']:9.1f}  M(157) {old[n]['tip_cut']['M_Nmm']:9.1f}  ->  "
                  f"M(cut {L['s_cut_tip']:.2f}) {st['tip_cut']['M_Nmm']:9.1f}  M(mouth) {st['tip_exit']['M_Nmm']:8.1f} Nmm; "
                  f"M = 0 at s {st['m_zero_s']:.2f}; slope elastica/(-Fn) {c['ratio']:.3f}")
