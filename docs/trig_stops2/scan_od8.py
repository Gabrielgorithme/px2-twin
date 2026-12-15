"""TRIG-STOPS2: where an OD 8.0 sleeve (Ø3 dowel, wall 2.5) fits for design S's sear stop. TRIG-STOPS' own checks
(sear_lobe_scan.evaluate: first head contact, bare-dowel angle, lobe trim, Ø3 hole walls in all three plates, sleeve
clearances to the Tensioner, trigger sweep, nut sweep, midarm, pin C) plus design S's seated coil on the Ø3 pin D
(OD 6.0 at B(-208.06, 11.71), TRIG-STOPS §4b). Leg S1 runs in the rib's plane (y +3.65..+4.85), outside the sleeve.
    python docs/trig_stops2/scan_od8.py -> docs/trig_stops2/scan_od8.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trig_stops")); sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import sear_lobe_scan as SL  # noqa: E402
import trig_hw as T  # noqa: E402
import hw_geom as H  # noqa: E402

COIL_S = Point(-208.06, 11.71).buffer(3.0, 64)


def main(d_sl=8.0):
    E = SL.env_all()
    E.pop("spring_coil"); E.pop("spring_leg_sweep")          # the old centred Ø5.4 coil and its legs: design S moved them
    E["coil_designS"] = COIL_S
    res = []
    for x in np.arange(-204.5, -201.9, 0.25):
        for z in np.arange(13.0, 16.01, 0.25):
            c = (round(float(x), 3), round(float(z), 3))
            sl = Point(c).buffer(d_sl / 2, 96)
            if sl.intersects(SL.HEAD):
                continue
            a = T.first_contact_deg(SL.HEAD, "sear", sl, -30.0, -37.0, 0.05)
            if a is None or a > -33.0:
                continue
            r = SL.evaluate(c, d_sl, E=E)
            r["min_clear"] = min(r["clear"].values())
            res.append(r)
            print(c, r["a_open_head"], "lig", r["lig_min"], "minclr", round(r["min_clear"], 3),
                  min(r["clear"], key=r["clear"].get), "trim", r.get("lobe_trim_mm2"), r.get("lobe_trim_depth_mm"),
                  "head_cut", r.get("head_cut_mm2"), "bare", r["a_bare_pin_head"], flush=True)
    (HERE / "scan_od8.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
