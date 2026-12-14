"""TRIG-STOPS: where could a Ø3 dowel with a TPU sleeve (OD 6 or 7) stop the nut or the sear? Scan of pin centres
whose sleeve touches the part at a target angle (nut 40-56 deg, sear -33.5..-42 deg), scored by the worst of
(plate wall - 1.5 mm) and (sleeve clearance - 0.2 mm) to the other sweeps (sear to -46 deg, nut -15..62 deg,
trigger, midarm R4.75, Tensioner, pins C and D). Result 12-14: no centre scores >= 0 (see the TRIG-STOPS handoff).
    python docs/trig_stops/fit_scan.py
"""
import sys, numpy as np
sys.path.insert(0, 'docs/trig_stops'); sys.path.insert(0, 'docs/trigger_hw')
import stop_search as SS
import hw_geom as H, trig_hw as T
from shapely.geometry import Point
E = SS.env()
swS = H.sweep(SS.S, "sear", -46.0, 2.5, 0.5); swN = H.sweep(SS.N, "nut", -15.0, 62.0, 1.0)
jobs = [("nut", SS.N, (40, 56), swS, (-200, -176), (8, 32)), ("sear", SS.S, (-42, -33.5), swN, (-212, -188), (2, 26))]
for part, geom, win, other, xr, zr in jobs:
  for d_pin, d_sl in ((3.0, 7.0), (3.0, 6.0)):
    res = []
    for ang in np.arange(win[0], win[1] + 0.01, 2.0):
      Pa = H.place(geom, part, ang)
      for x in np.arange(*xr, 0.25):
        for z in np.arange(*zr, 0.25):
            c = (float(x), float(z)); sl = Point(c).buffer(d_sl / 2, 48)
            if abs(Pa.distance(Point(c)) - d_sl / 2) > 0.13 or geom.buffer(0.1).intersects(sl): continue
            lig = T.ligament(c, d_pin / 2); vals = [v["any_edge"] for v in lig.values() if v is not None]
            lmin = min(vals) if len(vals) == 3 else -9
            cl = {k: sl.distance(g) for k, g in E.items()}; cl['other'] = sl.distance(other)
            cmin = min(cl.values()); worst = min(cl, key=cl.get)
            res.append((round(min(lmin - 1.5, cmin - 0.2), 3), round(float(ang), 1), c, round(lmin, 2), worst, round(cmin, 2)))
    res.sort(reverse=True)
    print(part, d_pin, d_sl, len(res), res[:4], flush=True)
