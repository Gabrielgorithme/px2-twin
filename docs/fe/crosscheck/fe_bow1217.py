"""LIMB-TWIN (12-18, coordinator: fields on parts other tasks reshaped are re-solved, not relabelled): FE-BOW's three
registered Tensioner cases re-solved on the 12-17 Tensioner (BOW-CAD T6 wing: Boss-Extrude5 5.0 -> 7.5 mm down,
Sketch10 R10.45; volume 15 594 -> 19 773 mm3). Same loads, knob points, cable directions, supports, material and mesh
rules as docs/fe/crosscheck/fe_bow.py (tensioner_case); only what the wing moves changes:
  - geometry: bow_geom1217.tensioner_half_1217 (the 12-17 part, frame B, cut at y -0.05; the pose is unchanged: the old
    and new parts coincide within 0.1 mm everywhere except the wing, x -219.8 .. -183);
  - the washer under the knob sits on the wing's new bottom face, z 12.9 -> 10.4 (DRY-FIX 4.1: washer and nut move
    2.5 mm down with the face; M6x20 screw). The couple arm is measured on the new patches as before; the cable stays
    at z 20 and the knob bears on the slot wall at the same height (z 14 .. 16.9), as FE-BOW;
  - the peak windows reach the new bottom (z >= 10.0 instead of 12.5); their x/y limits (bearing zone excluded) are kept.

    python docs/fe/crosscheck/fe_bow1217.py [winder|local]   -> docs/fe/crosscheck/fe_bow1217_tensioner.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import fe_bow as FB
from tools import fe

OUT = HERE / "fe_bow1217_tensioner.json"
CKPT = REPO / "scratch" / "fe_bow1217_ckpt.json"
GEOM = {"py": "docs.fe.crosscheck.bow_geom1217:tensioner_half_1217"}
Z_BOT_1217 = 10.4
Z_PEAK_LO = 10.0


def _builder(gmsh):
    import bow_geom1217 as BG7
    BG7.tensioner_half_1217(gmsh)


def tensioner_case_1217(name, knob, d_vec, Ts_N, peak_in, plastic=False, converge=True):
    """fe_bow.tensioner_case on the 12-17 part: its selectors with the washer plane at z 10.4, its arm measured on
    the 12-17 surface mesh, its case dict with the 12-17 geometry."""
    sel0 = FB._tensioner_selectors

    def sel(k, d):
        d, bear, top, bot = sel0(k, d)
        bot = dict(bot, plane=["z", Z_BOT_1217], ball=[bot["ball"][0], bot["ball"][1], Z_BOT_1217, bot["ball"][3]])
        return d, bear, top, bot

    FB._tensioner_selectors = sel
    tens_half0 = FB.BG.tensioner_half
    FB.BG.tensioner_half = _builder
    FB._ARM_CACHE.clear()
    try:
        c = FB.tensioner_case(name, knob, d_vec, Ts_N, peak_in, plastic=plastic, converge=converge)
        arm = FB._tensioner_couple_arm(knob, np.asarray(d_vec, float) / np.linalg.norm(d_vec))
    finally:
        FB._tensioner_selectors = sel0
        FB.BG.tensioner_half = tens_half0
        FB._ARM_CACHE.clear()
    c["geometry"] = dict(GEOM)
    return c, arm


def _lo(boxes):
    out = []
    for b in boxes:
        (x0, y0, z0), hi = b["box"]
        out.append({"box": [[x0, y0, min(z0, Z_PEAK_LO)], hi]})
    return out


W_ROOT = {"box": [[-220.5, 10.65, 12.5], [-196.5, 21.0, 23.5]]}
W_WING_C = {"box": [[-220.0, 21.0, 12.5], [-202.8, 48.0, 18.5]]}
CASES = [
    # (slot, registered load_case, knob, direction, Ts N, peak windows, plastic, converge)
    ("c_leg2_shot_E40", "shot_peak_154gr_E40_c_leg2", FB.K2, FB.DC["brace"], FB.TENS_LOADS["c_leg2_shot_E40"],
     _lo([W_ROOT, W_WING_C]), False, True),
    ("c_latched_E40", "latched_rear_stop_E40_c", FB.KC, FB.DC["rear stop"], FB.TENS_LOADS["c_latched_E40"],
     _lo([W_ROOT])[0], False, True),
    ("c_leg2_dryfire_2300N_ep", "dry_fire_2300N_ep_c_leg2", FB.K2, FB.DC["brace"], 2300.0,
     _lo([W_ROOT, W_WING_C]), True, False),
]


def main(where="winder"):
    out = {"step": "docs/fe/inputs/fe_bow1217/Tensioner_1217_frameB.step", "material": "7075-T6 (Sy 503 MPa)",
           "washer_plane_z": Z_BOT_1217, "cases": {}}
    old = json.loads((HERE / "fe_bow_tensioner.json").read_text(encoding="utf-8"))["cases"]
    for slot, lc, knob, d_vec, load_N, peak_in, plastic, conv in CASES:
        c, arm = tensioner_case_1217(f"febow1217_tens_{slot}", knob, d_vec, load_N, peak_in, plastic=plastic,
                                     converge=conv)
        if plastic:
            c["refine"] = [{"at": [-217.39, 12.75, 17.86], "r": 1.2, "h": 0.45}]   # as fe_bow (root peak, unchanged)
        print(f"{slot}: Ts {load_N} N, couple arm {arm:.3f} mm", flush=True)
        r = fe.checkpoint_solve(CKPT, slot, c, where=where, timeout_s=3600.0, quiet=True)
        app = np.array(r["applied"], float)
        reac = np.array(r["reaction"], float)
        o = old[slot]
        rec = {
            "load_case": lc,
            "fe_key": r["key"],
            "load_N": load_N,
            "knob_B": knob,
            "dir": d_vec,
            "couple_arm_mm": round(arm, 4),
            "linear": r["linear"],
            "n_nodes": r["n_nodes"],
            "h_at_peak": round(float(r["h_at_peak"]), 4),
            "peak_vm_MPa": round(float(r["peak_vm"]), 2),
            "peak_at_B": [round(float(v), 3) for v in r["peak_at"]],
            "u_503": round(float(r["u"]), 4),
            "margin_7075": round(503.0 / float(r["peak_vm"]), 3),
            "max_disp_mm": round(float(r["max_disp"]), 4),
            "converged": r["converged"],
            "change_pct": round(float(r["change_pct"]), 2) if r.get("change_pct") is not None else None,
            "convergence": r["convergence"],
            "eq_err_x_pct": round(100.0 * abs(app[0] + reac[0]) / max(np.linalg.norm(app[:2]), 1e-6), 4),
            "eq_err_z_pct": round(100.0 * abs(app[2] + reac[2]) / max(np.linalg.norm(app[:2]), 1e-6), 4),
            "max_peeq": round(float(r["max_peeq"]), 5) if r.get("max_peeq") is not None else None,
            "old_12_04": {"fe_key": o["fe_key"], "peak_vm_MPa": o["peak_vm_MPa"], "peak_at_B": o.get("peak_at_B"),
                          "margin_7075": o["margin_7075"]},
        }
        out["cases"][slot] = rec
        print(f"  {r['key']} peak {rec['peak_vm_MPa']} MPa at {rec['peak_at_B']} (old {o['peak_vm_MPa']}), "
              f"{rec['convergence']}", flush=True)
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "winder")
