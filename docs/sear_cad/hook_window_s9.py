"""SEAR-CAD session 9, exploratory: hook.py's hook re-placed for the impact window found on Gabriel's real trigger
(roller_nose_s9.json: the roller passes the nose only with the trigger at >= theta_pass, so the sear meets the liner with
the trigger between theta_pass and the overtravel stop), instead of hook.py's 2.0..5.0 deg.

Same sizing as hook.py (liner 4.0, backing 9.0, ext 2.0, drop 2.0, stop_dyn's deflection), same cached forbidden regions
(scratch/searcad_forbidden_v52_r95.pkl; the S3 bush sweep before contact recomputed for the new window), plus the mid
plate check on the CAD read-back (hook_plates_s9's band material) and the cheek-band rule of hook.py.
Does NOT write hook.json.

    python docs/sear_cad/hook_window_s9.py   -> docs/sear_cad/hook_window_s9.json
Labels: geometry simulated (2D, frame B); plates and trigger read from the CAD (12-18); clearances simulated (2D sweeps).
"""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import hook as HK  # noqa: E402
from design_point import AXLE, TH_OVER, TH_REST  # noqa: E402
from shapely import affinity, wkb  # noqa: E402
from shapely.geometry import Point, shape  # noqa: E402
from shapely.ops import unary_union  # noqa: E402


def main():
    from stop_dyn import geometry
    RN = json.loads((HERE / "roller_nose_s9.json").read_text(encoding="utf-8"))
    lo, hi = RN["impact_window_deg"]
    HK.TH_BREAK_LO, HK.TH_IMP_HI = lo, hi
    t_l, h_b, ext, drop = 4.0, 9.0, 2.0, 2.0
    R_s = geometry(t_l * 1e-3)["R_s"] * 1e3
    dyn = json.loads((HERE / "stop_dyn.json").read_text())["cases"]
    d_max = max(v["strain"] for k, v in dyn.items() if k.startswith(f"t{t_l}_") and "static" in k) * t_l
    psi0, psi1, phis, half = HK.contact_window(R_s, t_l, d_max)
    Fb = {k: wkb.loads(v) for k, v in pickle.loads((ROOT / "scratch" / "searcad_forbidden_v52_r95.pkl").read_bytes()).items()}
    Fb["bush_S3_before_contact"] = HK.swept(Point(AXLE).buffer(HK.R_B, 64), (lo, hi), (HK.A_CONTACT + 0.5, HK.A_CLOSE))
    O = HK.outline(R_s, t_l, h_b, psi0, psi1, ext=ext, drop=drop)
    cl = HK.clearances(O, Fb)
    # mid plate (read-back), band y 3.5..5.25, swept over the trigger travel; the cheek-band parts as hook.py splits them
    P = json.loads((HERE / "plates_rb_s9.json").read_text(encoding="utf-8"))["plates"]["SliderBody_MidPlateV2-1"]
    mid = unary_union([shape(q["region_B_xz"]) for q in P["y_faces"] if 3.5 - 1e-6 <= q["y_B"] < 5.25])
    cheek_parts = unary_union([O["lips"], O["backing"], O["belly"]])
    best = min((affinity.rotate(cheek_parts, -th, origin=HK.PT).distance(mid), th)
               for th in np.arange(TH_REST, TH_OVER + 1e-6, 0.25))
    overl = max((affinity.rotate(cheek_parts, -th, origin=HK.PT).intersection(mid).area, th)
                for th in np.arange(TH_REST, TH_OVER + 1e-6, 0.25))
    out = {"_labels": "geometry simulated (2D, frame B); plates and trigger read from the CAD 12-18; clearances "
                      "simulated (2D sweeps); exploratory, hook.json not changed",
           "impact_window_deg": [lo, hi], "contact_dir_deg_B": [round(v, 2) for v in phis],
           "half_width_plus_2_deg": round(half, 2), "psi_deg": [round(psi0, 2), round(psi1, 2)],
           "psi_channel_deg": [round(v, 2) for v in O["psi_ch"]], "hook_json_psi_channel_deg": [-30.6, -1.06],
           "clearance_mm": cl, "min_clearance_mm": min(cl.values()),
           "cheek_band_vs_mid_plate_full_section": {"min_mm": round(float(best[0]), 3), "at_trigger_deg": float(best[1]),
                                                    "max_overlap_mm2": round(float(overl[0]), 2),
                                                    "at_trigger_deg_overlap": float(overl[1])},
           "channel_mid_B_at_rest": [round(HK.PT[0] + 26.963 * math.cos(math.radians(0.5 * sum(O["psi_ch"]) + 0.95)), 2),
                                     round(HK.PT[1] + 26.963 * math.sin(math.radians(0.5 * sum(O["psi_ch"]) + 0.95)), 2)],
           "outline_body_B": [[round(x, 3), round(z, 3)] for x, z in O["body"].exterior.coords]}
    print(json.dumps({k: v for k, v in out.items() if k != "outline_body_B"}, indent=1))
    (HERE / "hook_window_s9.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
