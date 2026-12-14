"""TRIG-STOPS session 2: a sleeved sear open stop that the sear HEAD's top-left corner meets, sear outline unchanged.

Why: today's Ø2 pin B(-200.05, 14.44) sits in the valley between the sear's lobe (close face, +2.03 deg) and the head's
left flank (open face, -34.69 deg). A Ø3 + TPU sleeve there needs 2.0-2.35 mm cut from the head, the part that carries
the nose dowel to the pivot (SEAR-7075's upper cheek), so the sleeve goes higher, where the head's top-left corner
arrives while opening. Today's Ø2 pin stays as the close stop if the head's flank cannot reach it inside the soft
stop's working range.
For each centre (Ø3 pin, sleeve OD d_sl): first contact opening (0 -> -60 deg) with the sleeve and the bare pin, no
contact closing to +2.5 deg, plate walls of the Ø3 hole, sleeve clearances to the trigger sweep, nut sweep, Tensioner,
midarm, pins C and D, and today's sear pin (kept as the close stop).
    python docs/trig_stops/sear_stop_scan.py   -> docs/trig_stops/sear_stop_scan.json
"""
import json
import math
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


def first(geom, part, ob, a0, a1, step):
    return T.first_contact_deg(geom, part, ob, a0, a1, step)


def main(d_pins=(3.0,), d_sls=(7.0, 6.0), xr=(-205.0, -192.0), zr=(14.0, 24.5), h=0.25):
    E = SS.env()
    E["nut_sweep"] = H.sweep(N, "nut", -15.0, 62.0, 1.0)
    E["sear_pin_today"] = Point(T.SEAR_STOP["c"]).buffer(T.SEAR_STOP["d"] / 2, 64)
    free = H.sweep(S, "sear", -32.4, 2.5, 0.25)          # the sear must move freely over its rim rest -31.07 to +2.5
    out = []
    for d_pin in d_pins:
        for d_sl in d_sls:
            for x in np.arange(*xr, h):
                for z in np.arange(*zr, h):
                    c = (float(x), float(z))
                    sl = Point(c).buffer(d_sl / 2, 64)
                    if sl.intersects(free):
                        continue
                    a = first(S, "sear", sl, -32.4, -36.0, 0.05)
                    if a is None:
                        continue
                    lig = T.ligament(c, d_pin / 2)
                    vals = [v["any_edge"] for v in lig.values() if v is not None]
                    lmin = min(vals) if len(vals) == 3 else -9.0
                    cl = {k: round(sl.distance(g), 3) for k, g in E.items()}
                    worst = min(cl, key=cl.get)
                    out.append({"c_B": [round(c[0], 3), round(c[1], 3)], "d_pin": d_pin, "d_sleeve": d_sl,
                                "angle_sleeve": a, "lig_min": round(lmin, 3), "clear": cl, "worst": worst,
                                "score": round(min(lmin - 1.5, cl[worst] - 0.2), 3)})
            print(d_pin, d_sl, len([r for r in out if r["d_sleeve"] == d_sl]), flush=True)
    out.sort(key=lambda r: -r["score"])
    for r in out[:12]:
        print(r["score"], r["c_B"], r["d_sleeve"], r["angle_sleeve"], r["lig_min"], r["worst"], r["clear"][r["worst"]])
    return out


if __name__ == "__main__":
    res = main()
    (HERE / "sear_stop_scan.json").write_text(json.dumps(res[:60], indent=1), encoding="utf-8", newline="\n")
