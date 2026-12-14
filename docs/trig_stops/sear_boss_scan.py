"""TRIG-STOPS session 2: sear open stop above the lobe on a plate boss (like the nut's), sear outline unchanged.

Constraint found this session: the sear spring's 7.0 mm leg (TRIG-HW) loses the lobe at -38.75 deg and the sear rests
on the open nut at -31.07, so the stop must take the design energy within that window. TPU needs about 0.8-1.0 mm of
travel at the contact, so the contact arm must be about 7.5 mm or more (the head's flank gives 5.5). This scan looks
for centres whose OD 6/7 sleeve is met by the sear head's top-left corner at -32..-34.7 deg, with the WHOLE sear (lobe
and spring seat included) free from -32 to +2.5 deg, clear of the Tensioner, trigger sweep, nut sweep, midarm, pin C,
the spring coil and leg sweep (0.2 mm), and reports the contact arm and the boss top z for a 1.5 mm wall.
    python docs/trig_stops/sear_boss_scan.py   -> docs/trig_stops/sear_boss_scan.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "docs" / "trigger_hw"))
import sear_lobe_scan as SL  # noqa: E402
import sear_tail_scan as ST  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

S = H.sear_B()


def main():
    E = SL.env_all()
    E["pin_D"] = Point(T.PIN_D["c"]).buffer(1.0, 32)
    free = H.sweep(S, "sear", -32.0, 2.5, 0.25)
    res = []
    for d_sl in (7.0, 6.5, 6.0):
        for x in np.arange(-203.0, -194.0, 0.25):
            for z in np.arange(14.0, 25.01, 0.25):
                c = (float(x), float(z))
                sl = Point(c).buffer(d_sl / 2, 64)
                if sl.intersects(free) or any(sl.distance(g) < 0.2 for g in E.values()):
                    continue
                a = T.first_contact_deg(S, "sear", sl, -32.0, -34.7, 0.05)
                if a is None:
                    continue
                arm, pt = ST.arm_at(c, a - 0.02)
                lig = T.ligament(c, 1.5)
                vals = [v["any_edge"] for v in lig.values() if v is not None]
                res.append({"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "angle_sleeve": a,
                            "arm_mm": round(arm, 3), "contact_B": pt,
                            "lig_min_today": round(min(vals), 3) if len(vals) == 3 else None,
                            "boss_top_z_wall_1.5": round(c[1] + 3.0, 2),
                            "clear": {k: round(sl.distance(g), 3) for k, g in E.items()}})
        print(d_sl, len([r for r in res if r["d_sleeve"] == d_sl]), flush=True)
    res.sort(key=lambda r: (-r["arm_mm"]))
    return res


if __name__ == "__main__":
    R = main()
    for r in R[:12]:
        print(r["c_B"], r["d_sleeve"], r["angle_sleeve"], "arm", r["arm_mm"], "contact", r["contact_B"], "lig", r["lig_min_today"],
              "boss z", r["boss_top_z_wall_1.5"], "minclr", min(r["clear"], key=r["clear"].get), min(r["clear"].values()))
    (HERE / "sear_boss_scan.json").write_text(json.dumps(R[:60], indent=1), encoding="utf-8", newline="\n")
