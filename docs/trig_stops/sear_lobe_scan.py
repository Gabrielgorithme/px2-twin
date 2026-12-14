"""TRIG-STOPS session 2: sear open stop = Ø3 hardened dowel + printed TPU 95A sleeve, moved left of today's Ø2 pin so
the sear HEAD (nose dowel to pivot, SEAR-7075's upper cheek) is not cut; the sear's LOBE top (the close face, not in
the latch load path) is trimmed where the sleeve sweeps it. The sleeve then also gives the close stop (+2 deg, soft).

For each centre and sleeve OD: first contact of the head opening (0 -> -36 deg; target -35..-33, rim rest -31.07),
head free from a_open to +2.5 deg, lobe trim = lobe material swept by the sleeve over [a_open, +2.0] (area, depth,
distance to the sear-spring seat on the lobe's left flank), Ø3 hole walls in all three plates, sleeve clearances to
the Tensioner, trigger sweep, nut sweep, midarm, pin C, the sear spring coil on pin D (OD 5.4) and its working leg
swept over its travel (leg -34..-16 deg, Ø1.2 wire), and the bare-pin angle (sleeve worn or left out).
    python docs/trig_stops/sear_lobe_scan.py   -> docs/trig_stops/sear_lobe_scan.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "docs" / "trigger_hw"))
import stop_search as SS  # noqa: E402
import hw_geom as H  # noqa: E402
import trig_hw as T  # noqa: E402

S, N = SS.S, SS.N
PD = T.PIN_D["c"]
LOBE_BOX = box(-203.0, 10.3, -197.3, 14.0)          # rest frame: lobe top and valley floor (allowed to trim)
LOBE = S.intersection(LOBE_BOX)
HEAD = S.difference(LOBE_BOX)
# sear-spring leg seat in the SEAR's rest frame: the 7.0 mm leg tip's path on the lobe from +2.5 to -38.5 deg
# (stops_recommended.leg_reach). The first run of this scan used TRIG-HW's frame-B contact points here by mistake.
SEAT = LineString([(-201.322, 9.695), (-201.501, 9.978), (-201.683, 10.43), (-201.772, 11.06), (-201.634, 11.845),
                   (-201.408, 12.301), (-200.953, 12.82), (-200.669, 13.023)])


def spring_env():
    coil = Point(PD).buffer(5.4 / 2, 64)
    legs = unary_union([LineString([PD, (PD[0] + 7.6 * math.cos(math.radians(a)), PD[1] + 7.6 * math.sin(math.radians(a)))])
                        .buffer(0.6, 16) for a in np.arange(-34.0, -15.9, 0.5)])
    return coil, legs


def sweep_in_sear_frame(ob, a0, a1, step=0.25):
    n = max(1, int(math.ceil(abs(a1 - a0) / step)))
    return unary_union([H.place(ob, "sear", -(a0 + (a1 - a0) * k / n)) for k in range(n + 1)])


def evaluate(c, d_sl, d_pin=3.0, E=None):
    E = E or env_all()
    sl = Point(c).buffer(d_sl / 2, 96)
    a_open = T.first_contact_deg(HEAD, "sear", sl, 0.0, -40.0, 0.02)
    a_head_close = T.first_contact_deg(HEAD, "sear", sl, 0.0, 2.5, 0.02)
    a_bare = T.first_contact_deg(HEAD, "sear", Point(c).buffer(d_pin / 2, 64), 0.0, -70.0, 0.05)
    out = {"c_B": [round(c[0], 3), round(c[1], 3)], "d_sleeve": d_sl, "d_pin": d_pin, "a_open_head": a_open,
           "head_touch_closing": a_head_close, "a_bare_pin_head": a_bare}
    if a_open is None:
        return out
    sw = sweep_in_sear_frame(sl, a_open, 2.0)
    trim = LOBE.intersection(sw)
    out["lobe_trim_mm2"] = round(trim.area, 3)
    if not trim.is_empty:
        import shapely
        P = shapely.get_coordinates(trim)
        out["lobe_trim_depth_mm"] = round(max(S.exterior.distance(Point(p)) for p in P), 3)
        out["trim_to_spring_seat_mm"] = round(trim.distance(SEAT), 3)
        out["trim_to_head_mm"] = round(trim.distance(HEAD.difference(sw)) if not HEAD.difference(sw).is_empty else 0.0, 3)
        out["head_cut_mm2"] = round(HEAD.intersection(sw).area, 4)
    lig = T.ligament(c, d_pin / 2)
    vals = [v["any_edge"] for v in lig.values() if v is not None]
    out["lig_min"] = round(min(vals), 3) if len(vals) == 3 else None
    out["clear"] = {k: round(sl.distance(g), 3) for k, g in E.items()}
    return out


def env_all():
    E = SS.env()
    E.pop("pin_D")
    E["nut_sweep"] = H.sweep(N, "nut", -15.0, 62.0, 1.0)
    E["spring_coil"], E["spring_leg_sweep"] = spring_env()
    return E


def main():
    E = env_all()
    res = []
    for d_sl in (7.0, 6.5, 6.0):
        for x in np.arange(-204.5, -200.4, 0.25):
            for z in np.arange(12.5, 16.6, 0.25):
                c = (float(x), float(z))
                sl = Point(c).buffer(d_sl / 2, 64)
                if any(sl.distance(E[k]) < 0.2 for k in E):
                    continue
                lig = T.ligament(c, 1.5)
                vals = [v["any_edge"] for v in lig.values() if v is not None]
                if len(vals) < 3 or min(vals) < 1.5:
                    continue
                if sl.intersects(H.place(HEAD, "sear", 2.5)) or sl.intersects(HEAD):
                    continue
                a = T.first_contact_deg(HEAD, "sear", sl, -32.0, -36.0, 0.05)
                if a is None or a > -33.0:
                    continue
                r = evaluate(c, d_sl, E=E)
                if r.get("head_cut_mm2", 0) > 0.05:
                    continue
                res.append(r)
        print(d_sl, len([r for r in res if r["d_sleeve"] == d_sl]), flush=True)
    res.sort(key=lambda r: (-r["d_sleeve"], -min(r["lig_min"] - 1.5, min(r["clear"].values()) - 0.2,
                                               r.get("trim_to_spring_seat_mm", 9) - 1.0)))
    return res


if __name__ == "__main__":
    R = main()
    for r in R[:15]:
        print(r["c_B"], r["d_sleeve"], "open", r["a_open_head"], "bare", r["a_bare_pin_head"], "lig", r["lig_min"],
              "trim", r.get("lobe_trim_mm2"), r.get("lobe_trim_depth_mm"), "seat", r.get("trim_to_spring_seat_mm"),
              "minclr", min(r["clear"], key=r["clear"].get), min(r["clear"].values()))
    (HERE / "sear_lobe_scan.json").write_text(json.dumps(R, indent=1), encoding="utf-8", newline="\n")
