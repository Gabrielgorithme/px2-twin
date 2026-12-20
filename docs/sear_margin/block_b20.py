"""SEAR-MARGIN: the drawn block (SEAR-CAD s18 pick: face at 130 deg, r 6.00-9.75, lug unchanged) with a 2.0 mm backer
(b along the load: 2.45 for the HSS 2.0 x 4 flat set at 35 deg, 2.0 for reference) in place of 2.5 mm, back face of the backer kept where it is (the rubber grows towards the backer side).
Same law and caps as SEAR-CAD flatface_s18.block_rows (strain 0.40 / 0.60, room end -48.5 deg, W 8.1).
    python docs/sear_margin/block_b20.py  -> docs/sear_margin/block_b20.json
Labels: law estimate (SEAR-CAD's), room simulated 2D (SEAR-CAD s18), 98A moduli sourced / estimate.
"""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw"):
    sys.path.insert(0, str(ROOT / p))
import flatface_s17 as F  # noqa: E402

src = json.loads((ROOT / "docs/sear_cad/flatface_s18.json").read_text())["blocks"]["real_b2.5"]
rs = np.array(src["r"]); t25 = np.array(src["t"])
out = {"_labels": __doc__.split("Labels: ")[1].strip(), "U408_mJ": F.U408, "U600_mJ": F.U600, "rows": {}}
for tag, add in (("b2.5_today", 0.0), ("hss2x4_b2.45", 0.05), ("b2.0_along_load", 0.5)):
    t = t25 + add
    I2 = float(np.trapezoid(rs ** 2 / t, rs))
    d = {"t_mm": [round(float(v), 3) for v in t]}
    for name, E in list(F.E98.items()) + [("floor_35", 35.0)]:
        d[name] = {"E_c_MPa": E}
        for lab, U, cap in (("408", F.U408, 0.40), ("600", F.U600, 0.60)):
            s = math.sqrt(2.0 * U / (E * 8.1 * I2)); e = rs * s / t
            smax = min(cap * float(np.min(t / rs)), math.sin(F.ROOM))
            d[name][lab] = {"strain_max": round(float(e.max()), 3),
                            "deepest_deg": round(F.A0 - math.degrees(math.asin(min(s, 1.0))), 2),
                            "F_N": round(E * 8.1 * float(np.trapezoid(e, rs)), 1),
                            "ratio": round(0.5 * E * 8.1 * smax * smax * I2 / U, 3)}
    wk = min(d["soft_gent"]["408"]["ratio"], d["soft_gent"]["600"]["ratio"]) / F.E98["soft_gent"]
    d["E_c_floor_for_1.25_MPa"] = round(1.25 / wk, 1)
    out["rows"][tag] = d
    print(tag, d["E_c_floor_for_1.25_MPa"], {n: {l: d[n][l] for l in ("408", "600")} for n in ("floor_35", "soft_gent", "stiff_gent", "stiff_secant")})
(HERE / "block_b20.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
