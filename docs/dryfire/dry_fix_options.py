"""DRY-FIX: the options screen (one table), from the FE results of this task and hand checks.

Inputs: cam1212_trial7.json (FE-1212 trial 7, 154 gr shot, three meshes, simulated), dry_fix_fe.json (cam elastic at
the dry-fire peak on two meshes, Tensioner EP), dry_fix_clamp.json, dry_fix_peeq.json, stop_study2.json (DRY-LOADS).
Every number carries its label. Writes dry_fix_options.json.

Cam spot attribution: each spot's von Mises is split as a*Tp + b*Ts from two solves on the same p0 mesh (the 154 gr
shot of FE-1212, Tp 652.0 / Ts 1404.0 N, brace cord directions; and the dry fire here, 1389.96 / 2749.17 N, cord
directions at the peak pose). It is then evaluated at the stop pair's loads. Linear in the loads; the directions differ
by a few degrees between the two poses, so the split is a screen (labelled 'scaled').

  python docs/dryfire/dry_fix_options.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SY = 503.0


def j(name):
    p = HERE / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def main():
    t7 = j("cam1212_trial7.json")["E35"]
    fx = j("dry_fix_fe.json")
    out = {"label_note": "simulated = FE of this task or FE-1212; scaled = linear from those; assumed = hand inputs"}

    # ---- cam: attribution on the p0 mesh (identical mesh: geometry and mesh fields do not depend on the loads)
    shot = dict(Tp=652.0011340348245, Ts=1403.9984819227923)
    dry = dict(Tp=1389.96, Ts=2749.17)
    stop = dict(Tp=1119.0, Ts=1574.0)          # DRY-LOADS stop pair (tip pads 2000/3 + string stopper 2000/4), b E35
    stop_worst = dict(Tp=1135.0, Ts=1626.0)    # same, C E40
    s0, d0 = t7["spots_pass0"], (fx.get("cam_lin_p0") or {}).get("post") or {}
    s2 = t7["spots_pass2"] if "spots_pass2" in t7 else {}
    d1 = (fx.get("cam_lin_p1") or {}).get("post") or {}
    cam = {}
    det = shot["Tp"] * dry["Ts"] - shot["Ts"] * dry["Tp"]
    for k, v in s0.items():
        if k not in d0:
            continue
        vs, vd = v["vm_MPa"], d0[k]["vm_MPa"]
        a = (vs * dry["Ts"] - vd * shot["Ts"]) / det
        b = (vd * shot["Tp"] - vs * dry["Tp"]) / det
        fine_ratio = (s2[k]["vm_MPa"] / vs) if k in s2 else None   # converged/p0 on the shot (FE-1212)
        e = dict(shot_p0=vs, dry_p0=vd, dry_p1=d1.get(k, {}).get("vm_MPa"), ratio_dry_to_shot=round(vd / vs, 3),
                 a_MPa_per_kN_Tp=round(1000 * a, 2), b_MPa_per_kN_Ts=round(1000 * b, 2),
                 shot_converged=s2.get(k, {}).get("vm_MPa"))
        for tag, L in (("stop_b_E35", stop), ("stop_C_E40", stop_worst)):
            vm = a * L["Tp"] + b * L["Ts"]
            if fine_ratio:
                vm *= fine_ratio
            e[tag + "_MPa"] = round(vm, 1)
            e[tag + "_margin"] = round(SY / vm, 3)
        best = d1.get(k, {}).get("vm_MPa") or vd
        e["dry_margin_b_E35"] = round(SY / best, 3)
        e["dry_margin_C_E40_scaled"] = round(SY / (best * (a * 1480.97 + b * 3098.78) / (a * dry["Tp"] + b * dry["Ts"])), 3)
        cam[k] = e
    out["cam_spots"] = cam

    # ---- FE screens (dry_fix_screens.py, p0 mesh, cord directions at the peak pose): each option against the baseline
    scr = j("dry_fix_screens.json")
    keys = ["corner1_new", "floor_lobe_R02", "h1_root_R05", "hub_step_R05", "post_root_R05", "post_root_any",
            "r22_corner2"]
    screens = {}
    for slot, e in scr.items():
        if e.get("status") != "ok":
            screens[slot] = dict(status=e.get("status"), error=e.get("error"))
            continue
        var, tag = slot.split("_", 1)   # tag: dry | stop | stop_p1 (variant names have no "_")
        base = (scr.get(f"base_{tag}") or {}).get("post") or {}
        row = {}
        for k in keys:
            if k in e["post"]:
                v = e["post"][k]["vm_MPa"]
                row[k] = dict(vm_MPa=v, margin=round(SY / v, 3),
                              vs_base=(round(v / base[k]["vm_MPa"], 3) if k in base else None))
        cam_keys = [k for k in row if k != "post_root_R05" or "post_root_any" not in row]
        row["worst"] = min(((row[k]["margin"], k) for k in cam_keys), default=None)
        row["label"] = "simulated (p0 mesh screen)"
        screens[slot] = row
    out["fe_screens"] = screens

    # ---- steel in the cam (hand, perfect bond, beam share of bending stiffness at the section; assumed E 200 / 71.7)
    n = 200.0 / 71.7
    def drop(R_out, r_core):  # bonded core: aluminium outer-fibre stress drop = 1 - I_full / (I_al + n I_core)
        I_full = math.pi / 4 * R_out ** 4
        I_c = math.pi / 4 * r_core ** 4
        return 1 - I_full / (I_full - I_c + n * I_c)
    out["steel_hand"] = {
        "main_post_R4_core_d3_drop": round(drop(4.0, 1.5), 3),
        "main_post_R4_core_d4_drop": round(drop(4.0, 2.0), 3),
        "main_post_groove_R2.5_core_d3_drop": round(drop(2.5, 1.5), 3),
        "stadium_post_two_d3_pins_note": "an oval post 3.2 mm long fits two d3 cores; same per-pin share",
        "H1_boss_R8_insert_d6.97_drop": round(drop(8.0, 3.485), 3),
        "note": "stress drop in the aluminium at the outer fibre for a bonded core (beam, assumed). It acts on the post's "
                "own section; the FE peaks sit in the plate round the post and boss roots (spot coordinates), which a "
                "core does not reach.",
    }
    # ---- bolt energy (DRY-LOADS stop study: 49.209 m/s with and without the pads, simulated)
    m154 = 154 * 0.06479891e-3
    out["bolt_154gr_J"] = round(0.5 * m154 * 49.209 ** 2, 2)
    # ---- stop bracket hand sizing: 7075 cantilever arm from the riser, 3.4 kN at the pad (C E40), L 30 mm, b 10 mm
    F, L, b = 3380.0, 30.0, 10.0
    h = math.sqrt(6 * F * L / (b * SY / 1.2))
    out["tip_stop_arm_hand"] = dict(F_N=F, L_mm=L, b_mm=b, h_mm_for_margin_1p2=round(h, 1),
                                   mass_g_pair=round(2 * b * h * (L + 10) * 2.81e-3, 1), label="assumed (hand beam)")
    out["string_stopper_hand"] = dict(F_N=3125.0, note="two pads, 1.56 kN each into the BoltGuide front / mid plates; "
                                      "bearing on a 10 x 8 mm PU pad 19.5 MPa (PU 90A limit ~20-30 MPa, assumed)")
    (HERE / "dry_fix_options.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
