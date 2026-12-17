"""SEAR-BUSH session 2: the cheek tail lug as built (R2.0) against session 1's R2.5.

The CAD's cheeks follow the old centre-plate tail outline, whose lug round the axle is R2.0, not the R2.5 hull that
session 1's hand checks assumed. This re-runs hand_checks.layout_checks("L2") at the chosen design's N_st for both
radii and writes cheek_lug_r20.json: the tail stress, the axle compliance at 517 N and the break correction against
the compliance the latch twin used (bush_twin.L2_EXTRA_517).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bush_twin as BT  # noqa: E402
import hand_checks as H  # noqa: E402

DESIGN, REST = "l2_v-0.52_c2.8_s-14.0", -0.8
KEYS = {"d600_mu030": "600", "d517_mu030": "517", "r408_mu030": "408", "r331_mu030": "331"}


def main():
    rows = json.loads((HERE / "bush_twin.json").read_text(encoding="utf-8"))["rows"]
    nst = {}
    for r in rows:
        k = KEYS.get(r.get("load"))
        if k and r.get("mc") is None and r.get("design") == DESIGN and r.get("rest") == REST:
            nst[k] = float(r["N_st"])
    v = BT.design(DESIGN)["v"]
    out = {}
    lug0 = H.LUG_R
    try:
        for lug in (2.5, 2.0):
            H.LUG_R = lug
            o = H.layout_checks("L2", nst, v)
            dv = float((np.array(o["compliance_517"]["vector_B_mm"]) - np.array(BT.L2_EXTRA_517)) @ H.D_LINE)
            out[str(lug)] = {"cheek_tails": o["cheek_tails"], "compliance_517": o["compliance_517"],
                             "vs_twin_um": round(dv * 1000, 2), "break_corr_deg": round(dv * H.DVDEG, 4)}
    finally:
        H.LUG_R = lug0
    res = {"what": "cheek tail lug as built (R2.0) vs session 1's R2.5, hand_checks.layout_checks at the design's N_st",
           "design": DESIGN, "rest_deg": REST, "N_st": nst, "lug": out}
    with open(HERE / "cheek_lug_r20.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
