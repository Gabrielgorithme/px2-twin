"""TRIG-STOPS session 2: nut open stop = Ø3 hardened dowel + printed TPU 95A sleeve above the nut's tail, held by a
local boss on the top edge of the three frame plates on each side (today's top edge is z 23.0 there).

The nut is frozen (DESIGN_LOCK 3), so the stop goes where the nut's tail arrives at 40-50 deg, which is above the
plates' top edge. For each centre and sleeve OD: first contact of the nut (0 -> 70 deg) with the sleeve and with the
bare pin, no contact closing (0 -> -15 deg), sleeve clearances to the sear sweep out to the new sear stop's bare-pin
angle (-48 deg, sear_lobe_scan), the Tensioner, midarm (R4.75 eye), trigger sweep and the new sear sleeve, and the
boss top z the Ø3 hole needs for 1.5 and 2.0 mm walls. The boss is plate material outside the latch gap, so it is
checked against the carriage and string path in the CAD (not in this envelope).
    python docs/trig_stops/nut_boss_scan.py   -> docs/trig_stops/nut_boss_scan.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "docs" / "trigger_hw"))
import stop_search as SS  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

S, N = SS.S, SS.N
SEAR_NEW = {"c": (-202.0, 14.5), "d_sleeve": 6.0}


def env():
    E = SS.env()
    E["sear_sweep_to_-48"] = H.sweep(S, "sear", -48.0, 2.5, 0.5)
    E["sear_sleeve_new"] = Point(SEAR_NEW["c"]).buffer(SEAR_NEW["d_sleeve"] / 2, 64)
    return E


def evaluate(c, d_sl, d_pin=3.0, E=None):
    E = E or env()
    sl = Point(c).buffer(d_sl / 2, 96)
    out = {"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "d_pin": d_pin,
           "angle_sleeve": T.first_contact_deg(N, "nut", sl, 0.0, 70.0, 0.02),
           "angle_bare": T.first_contact_deg(N, "nut", Point(c).buffer(d_pin / 2, 64), 0.0, 75.0, 0.02),
           "angle_closing": T.first_contact_deg(N, "nut", sl, 0.0, -15.0, 0.1),
           "clear": {k: round(sl.distance(g), 3) for k, g in E.items()},
           "boss_top_z_for_wall_1.5": round(c[1] + d_pin / 2 + 1.5, 2), "boss_top_z_for_wall_2.0": round(c[1] + d_pin / 2 + 2.0, 2)}
    return out


def main():
    E = env()
    res = []
    for d_sl in (7.0, 6.5, 6.0):
        for x in np.arange(-195.0, -189.4, 0.2):
            for z in np.arange(21.0, 24.01, 0.2):
                c = (float(x), float(z))
                sl = Point(c).buffer(d_sl / 2, 64)
                if N.intersects(sl) or any(sl.distance(g) < 0.2 for g in E.values()):
                    continue
                a = T.first_contact_deg(N, "nut", sl, 38.0, 52.0, 0.1)
                if a is None or a > 50.0:
                    continue
                r = evaluate(c, d_sl, E=E)
                if r["angle_closing"] is not None or r["angle_bare"] is None or r["angle_bare"] > 58.0:
                    continue
                res.append(r)
        print(d_sl, len([r for r in res if r["d_sleeve"] == d_sl]), flush=True)
    res.sort(key=lambda r: (-r["d_sleeve"], r["boss_top_z_for_wall_1.5"]))
    return res


if __name__ == "__main__":
    R = main()
    for d in (7.0, 6.5, 6.0):
        for r in [q for q in R if q["d_sleeve"] == d][:5]:
            print(r["c_B"], d, "sleeve", r["angle_sleeve"], "bare", r["angle_bare"], "boss z", r["boss_top_z_for_wall_1.5"],
                  "minclr", min(r["clear"], key=r["clear"].get), min(r["clear"].values()), "sear48", r["clear"]["sear_sweep_to_-48"])
    (HERE / "nut_boss_scan.json").write_text(json.dumps(R, indent=1), encoding="utf-8", newline="\n")
