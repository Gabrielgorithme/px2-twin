"""TRIG-STOPS: where a sleeved stop pin fits (frame B, mm, twin deg). Reuses TRIG-HW's geometry and checks.

For a pin of diameter d_pin carrying a sleeve of outer diameter d_sl, at centre c:
  angle with the sleeve (first contact), angle with the bare pin (sleeve worn through or left out), ligament of the
  pin hole to every plate edge (all three plates must hold it), clearances of the SLEEVE to the other moving parts
  and pins (sear sweep, nut sweep, trigger sweep, midarm sweep with the R4.75 eye, Tensioner, pins C and D).
    python docs/trig_stops/stop_search.py   -> docs/trig_stops/stop_search.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

N, S = H.nut_B(), H.sear_B()
_PL = H.plates()
H.plates = lambda: _PL          # cache: trig_hw.ligament re-reads the snapshot on every call otherwise
_PL3 = T.plates()
T.plates = lambda: _PL3


def env():
    Ten = T.tensioner()
    mid = T.midarm_sweep().buffer(T.MIDARM_EYE_GROWTH)
    swT = H.sweep(H.trigger_B(), "trigger", -1.7, 22.4, 0.5)
    pins = {k: Point(v["c"]).buffer(v["d"] / 2, 64) for k, v in (("pin_C", T.PIN_C), ("pin_D", T.PIN_D))}
    return {"tensioner": Ten, "midarm": mid, "trigger_sweep": swT, **pins}


def check(part, c, d_pin, d_sl, E, lo, hi, swept_other):
    sl = Point(c).buffer(d_sl / 2, 128)
    geom = N if part == "nut" else S
    a_sl = T.first_contact_deg(geom, part, sl, 0.0, hi, 0.02)
    a_bare = T.first_contact_deg(geom, part, Point(c).buffer(d_pin / 2, 128), 0.0, hi, 0.02)
    a_back = T.first_contact_deg(geom, part, sl, 0.0, lo, 0.1)
    lig = T.ligament(c, d_pin / 2)
    clear = {k: round(sl.distance(g), 3) for k, g in E.items()}
    clear["other_part_sweep"] = round(sl.distance(swept_other), 3)
    return {"c_B": [round(c[0], 3), round(c[1], 3)], "d_pin": d_pin, "d_sleeve": d_sl, "angle_sleeve": a_sl,
            "angle_bare": a_bare, "angle_other_way": a_back, "ligament": lig, "clear_sleeve_mm": clear}


def ok_lig(lig, need=2.0):
    vals = [v["any_edge"] for v in lig.values() if v is not None]
    return len(vals) == 3 and min(vals) >= need, (min(vals) if vals else None)


def main():
    E = env()
    swS = H.sweep(S, "sear", -50.0, 2.5, 0.5)          # sear out to 50 deg open: a bare sear stop may let it go there
    swN = H.sweep(N, "nut", -15.0, 60.0, 1.0)
    out = {"nut": [], "sear": [], "notes": "angles twin deg (nut + = opening; sear - = opening)"}
    # nut stop candidates: sleeve contact 40-50 deg, bare <= 58 deg (sear rides the rim to 60), all walls >= 2.0
    N45 = H.place(N, "nut", 45.0)
    for d_pin, d_sl in ((3.0, 7.0), (3.0, 6.0)):
        for x in np.arange(-200.0, -176.0, 0.25):
            for z in np.arange(8.0, 32.0, 0.25):
                c = (float(x), float(z))
                if abs(N45.distance(Point(c)) - d_sl / 2) > 0.6:
                    continue
                if N.buffer(0.2).intersects(Point(c).buffer(d_sl / 2)):
                    continue
                lig_ok, lig_min = ok_lig(T.ligament(c, d_pin / 2))
                if not lig_ok:
                    continue
                sl = Point(c).buffer(d_sl / 2, 64)
                if sl.distance(swS) < 0.3 or any(sl.distance(g) < 0.3 for g in E.values()):
                    continue
                a = T.first_contact_deg(N, "nut", sl, 0.0, 70.0, 0.25)
                if a is None or not (40.0 <= a <= 50.0):
                    continue
                r = check("nut", c, d_pin, d_sl, E, -15.0, 70.0, swS)
                if r["angle_bare"] is None or r["angle_bare"] > 58.0 or r["angle_other_way"] is not None:
                    continue
                r["lig_min"] = lig_min
                out["nut"].append(r)
        print("nut", d_pin, d_sl, sum(1 for r in out["nut"] if r["d_pin"] == d_pin and r["d_sleeve"] == d_sl), flush=True)
    # sear stop candidates: sleeve contact at -33.5..-36 deg (sear rest on the nut rim -31.07 kept clear), bare as found
    S35 = H.place(S, "sear", -34.7)
    for d_pin, d_sl in ((3.0, 7.0), (3.0, 6.0)):
        for x in np.arange(-210.0, -190.0, 0.25):
            for z in np.arange(4.0, 24.0, 0.25):
                c = (float(x), float(z))
                if abs(S35.distance(Point(c)) - d_sl / 2) > 0.3:
                    continue
                if S.buffer(0.2).intersects(Point(c).buffer(d_sl / 2)):
                    continue
                lig_ok, lig_min = ok_lig(T.ligament(c, d_pin / 2))
                if not lig_ok:
                    continue
                sl = Point(c).buffer(d_sl / 2, 64)
                if sl.distance(swN) < 0.3 or any(sl.distance(g) < 0.3 for g in E.values()):
                    continue
                a = T.first_contact_deg(S, "sear", sl, 0.0, -50.0, 0.25)
                if a is None or not (-36.0 <= a <= -33.5):
                    continue
                r = check("sear", c, d_pin, d_sl, E, 6.0, -60.0, swN)
                r["lig_min"] = lig_min
                out["sear"].append(r)
        print("sear", d_pin, d_sl, sum(1 for r in out["sear"] if r["d_pin"] == d_pin and r["d_sleeve"] == d_sl), flush=True)
    (HERE / "stop_search.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
