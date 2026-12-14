"""TRIG-STOPS session 2: sear open stop on the sear's TAIL (roller end), where the contact arm is about 10-11 mm.

Why: the sear spring's 7.0 mm working leg loses the sear lobe at -38.75 deg (leg tip runs off the lobe's top-left
corner; TRIG-HW leg model, this task), and the sear rests on the open nut at -31.07 deg, so the sear's open travel
window is -31.07..-38.75 deg. At the head's 5.5 mm arm that window is 0.6 mm of stop travel: too little for TPU to take
0.15-0.40 J. The tail swings on about twice that arm. For each centre and sleeve OD (Ø3 pin): first contact opening,
nothing in the sear's free travel (-32.0..+2.5 deg), bare-pin angle, plate walls, clearances to the trigger sweep, nut
sweep, Tensioner, midarm, pins C and D, the sear spring coil and leg sweep.
    python docs/trig_stops/sear_tail_scan.py   -> docs/trig_stops/sear_tail_scan.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "docs" / "trigger_hw"))
import sear_lobe_scan as SL  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

S = H.sear_B()


def arm_at(c, a):
    P = H.place(S, "sear", a)
    p1, p2 = nearest_points(P, Point(c))
    n = np.array([p2.x - p1.x, p2.y - p1.y]); n /= max(np.linalg.norm(n), 1e-9)
    r = np.array([p1.x - H.PIV["sear"][0], p1.y - H.PIV["sear"][1]])
    return float(abs(r[0] * n[1] - r[1] * n[0])), (round(p1.x, 3), round(p1.y, 3))


def main():
    E = SL.env_all()
    E["pin_D"] = Point(T.PIN_D["c"]).buffer(1.0, 32)
    free = H.sweep(S, "sear", -32.0, 2.5, 0.25)
    res = []
    for d_sl in (7.0, 6.0):
        for x in np.arange(-202.0, -186.0, 0.25):
            for z in np.arange(-10.0, 6.0, 0.25):
                c = (float(x), float(z))
                sl = Point(c).buffer(d_sl / 2, 64)
                if sl.intersects(free):
                    continue
                a = T.first_contact_deg(S, "sear", sl, -32.0, -35.0, 0.05)
                if a is None:
                    continue
                lig = T.ligament(c, 1.5)
                vals = [v["any_edge"] for v in lig.values() if v is not None]
                lmin = min(vals) if len(vals) == 3 else -9.0
                cl = {k: round(sl.distance(g), 3) for k, g in E.items()}
                w = min(cl, key=cl.get)
                arm, pt = arm_at(c, a - 0.02)
                res.append({"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "angle_sleeve": a,
                            "arm_mm": round(arm, 3), "contact_B": pt, "lig_min": round(lmin, 3), "clear": cl,
                            "worst": w, "score": round(min(lmin - 1.5, cl[w] - 0.2), 3)})
        print(d_sl, len([r for r in res if r["d_sleeve"] == d_sl]), flush=True)
    res.sort(key=lambda r: -r["score"])
    return res


if __name__ == "__main__":
    R = main()
    for r in R[:12]:
        print(r["score"], r["c_B"], r["d_sleeve"], r["angle_sleeve"], "arm", r["arm_mm"], "lig", r["lig_min"], r["worst"], r["clear"][r["worst"]])
    (HERE / "sear_tail_scan.json").write_text(json.dumps(R[:60], indent=1), encoding="utf-8", newline="\n")
