"""SEAR-CAD session 9: where the sear's Ø7 roller passes Gabriel's REAL trigger nose after the break.

hook.py (and SEAR-7075D's hook) place the hook's liner channel for an impact with the trigger at 2.0..5.0 deg (break ..
"impact window"). They never had the trigger in their obstacle list: the twin outline (CAD-D3, hw_geom) predates
SEAR-BUSH's roller pocket and overlaps the roller even when latched, so the check could not be made on it.

On the read-back of the untouched TriggerLeft (trigL_faces_rb_s9.json, split-face level: the roller spans y -3..+3,
inside both halves) this script finds, for each sear angle a (opening, negative), the smallest trigger angle theta_c(a)
at which the roller (R3.5 about the sear axle, design_point.AXLE) does not overlap the trigger, the contact force
direction on the trigger at first touch (does the roller push the trigger toward pull or toward rest), and
theta_pass = the trigger angle the sear needs to reach the liner (A_CONTACT -34 deg) past the nose.

    python docs/sear_cad/roller_nose_s9.py   -> docs/sear_cad/roller_nose_s9.json
Labels: trigger outline read from the CAD (12-18), sear axle and roller from the CAD read-back (roller centre at latch
B(-202.273, 0.969) = AXLE rotated by the latch 2.8 deg, checked); kinematics simulated (2D, rigid, quasi-static).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hook as HK  # noqa: E402
import partb_geom as PG  # noqa: E402
from design_point import A_LATCH, AXLE, TH_OVER, TH_REST  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import nearest_points, unary_union  # noqa: E402


def trigger(level="-5.25"):
    F = json.loads((HERE / "trigL_faces_rb_s9.json").read_text(encoding="utf-8"))
    return unary_union([Polygon([PG.to_B(q) for q in lp["edges"][0]]).buffer(0) for lp in F[level]
                        if lp["outer"] and len(lp["edges"][0]) > 3])


def overlap(T, a, th):
    return HK.unplace_T(HK.sear_at(Point(AXLE), a), th).buffer(HK.R_B, 64).intersection(T).area


def main():
    T = trigger()
    rows = []
    for a in np.arange(A_LATCH, HK.A_DEEP - 1e-6, -1.0):
        th_c = None
        for th in np.arange(TH_REST, TH_OVER + 1e-6, 0.05):
            if overlap(T, a, th) <= 1e-4:
                th_c = round(float(th), 2)
                break
        rows.append({"sear_deg": round(float(a), 2), "theta_clear_deg": th_c})
    pushes = []
    for th in (TH_REST, 2.0, 3.7, 6.0, 10.0, 14.0):
        a = A_LATCH
        while a > HK.A_DEEP and overlap(T, a, th) <= 1e-4:
            a -= 0.05
        c = HK.unplace_T(HK.sear_at(Point(AXLE), a), th)
        p, _ = nearest_points(T.boundary, c)
        n = (p.x - c.x, p.y - c.y)
        L = math.hypot(*n)
        n = (n[0] / L, n[1] / L)
        r = (p.x - HK.PT[0], p.y - HK.PT[1])
        tz = r[0] * n[1] - r[1] * n[0]   # z-torque per newton on the trigger; twin pull (+) is clockwise in B
        pushes.append({"trigger_deg": th, "first_touch_sear_deg": round(a, 2), "contact_B": [round(p.x, 3), round(p.y, 3)],
                       "torque_mm_per_N": round(abs(tz), 2), "sense": "pull" if tz < 0 else "toward rest"})
    upto = [r["theta_clear_deg"] for r in rows if r["sear_deg"] >= HK.A_CONTACT and r["theta_clear_deg"] is not None]
    th_pass = max(upto)
    out = {"_labels": "trigger outline read from the CAD 12-18; kinematics simulated (2D rigid, quasi-static)",
           "level": "TriggerLeft split face (y_B 0; the roller spans y -3..+3)", "theta_clear_by_sear_angle": rows,
           "roller_push_on_trigger": pushes, "theta_pass_deg": th_pass,
           "impact_window_deg": [th_pass, TH_OVER],
           "hook_py_window_deg": [HK.TH_BREAK_LO, HK.TH_IMP_HI],
           "reading": "after the break the roller pushes the trigger toward pull at every first touch: the opening sear "
                      "cams the trigger forward and passes the nose only with the trigger at theta_pass or beyond, so the "
                      "opening stop is hit with the trigger between theta_pass and its overtravel stop, not 2..5 deg"}
    for r in rows:
        print(r)
    for p in pushes:
        print(p)
    print("theta_pass", th_pass, "window", out["impact_window_deg"], "hook.py window", out["hook_py_window_deg"])
    (HERE / "roller_nose_s9.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
