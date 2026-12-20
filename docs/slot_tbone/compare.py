import json, math, hashlib
import numpy as np
from shapely.geometry import Polygon
rb = json.load(open("docs/slot_tbone/data/readback_mp.json")); tg = json.load(open("docs/slot_tbone/data/targets.json"))
S = rb["segs"]
B = lambda p: (p[0] and p[1] - 235.8867, -p[0])
def toB(p): return [p[1] - 235.8867, -p[0]]
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
sb = [[-206.778, 11.677], [-202.8598, 10.652], [-202.341, 12.6353], [-206.2592, 13.6603]]   # SEAR-BACKER read-back (seat, A, Dc, Cc)
def inter(l1, l2):
    p, r = np.array(l1[0]), np.array(l1[1]) - np.array(l1[0]); q, s = np.array(l2[0]), np.array(l2[1]) - np.array(l2[0])
    cr = lambda a, b: a[0]*b[1]-a[1]*b[0]; t = cr(q - p, s) / cr(r, s); return list(p + t * r)
Bc = toB(S["Line15"][2]); A = toB(S["Line14"][2]); Dc = toB(S["Line16"][3])
Cc = toB(inter(S["Line15"][2:4], S["Line16"][2:4]))
out = {"corners_B": {"seat_u1p0": Bc, "u0p0": A, "u0p1": Dc, "u1p1_from_walls": Cc}}
out["corner_dev_vs_SEAR_BACKER_mm"] = [round(dist(a, b), 5) for a, b in zip([Bc, A, Dc, Cc], sb)]
out["corner_dev_vs_slot_geom_mm"] = [round(dist(a, b), 5) for a, b in zip([Bc, A, Dc, Cc], [tg["corners_B"][1], tg["corners_B"][0], tg["corners_B"][3], tg["corners_B"][2]])]
cen = {"c1_bearing_back (Arc14)": toB(S["Arc14"][1]), "c2_bearing_front (Arc15)": toB(S["Arc15"][1]), "c3_free_back (Arc17)": toB(S["Arc17"][1]), "c4_free_front (Arc16)": toB(S["Arc16"][1])}
out["relief_centres_B"] = cen
out["relief_dia_mm"] = [round(2 * S[k][2], 6) for k in ("Arc14", "Arc15", "Arc16", "Arc17")]
out["centre_dev_vs_slot_poly_tbone_mm"] = [round(dist(c, t), 5) for c, t in zip(cen.values(), tg["tb_centres_B"])]
out["end_wall_flat_planar_mm"] = round(dist(*S["Line15"][2:4]), 5)
out["back_wall_flat_mm"] = round(dist(*S["Line14"][2:4]), 5)
out["front_wall_flat_mm"] = round(dist(*S["Line16"][2:4]), 5)
# arc c2 deviation from the end-wall line up to the front wall (the 2.00..2.05 stretch)
c2 = np.array(S["Arc15"][1]); e0, e1 = np.array(S["Line15"][2]), np.array(S["Line15"][3]); pd = (e1 - e0) / np.linalg.norm(e1 - e0)
ud = np.array([pd[1], -pd[0]]);
if np.dot(ud, e0 - c2) < 0: ud = -ud
dp = 0.05; out["end_wall_dev_at_p2.05_mm"] = round(0.75 - math.sqrt(0.75**2 - dp**2), 5)
# outline polygon in sketch coords (order: Line14 A->B15, Arc14 B15->Bc, Line15 Bc->T2, Arc15 T2->X, Line16 X->Dc, Arc16 Dc->K, Arc17 K->A)
def arcpts(c, r, a, b, mid_out):
    a0 = math.atan2(a[1]-c[1], a[0]-c[0]); b0 = math.atan2(b[1]-c[1], b[0]-c[0])
    best = None
    for sgn in (1, -1):
        sweep = ((b0 - a0) * sgn) % (2 * math.pi)
        ts = a0 + sgn * np.linspace(0, sweep, 4000)
        pts = np.c_[c[0] + r * np.cos(ts), c[1] + r * np.sin(ts)]
        best = pts if best is None or (mid_out(pts) > mid_out(best)) else best
    return best
rect = Polygon([S["Line15"][2], S["Line14"][2], S["Line16"][3], inter(S["Line15"][2:4], S["Line16"][2:4])])
from shapely.geometry import Point
outside = lambda pts: 0 if rect.contains(Point(pts[len(pts)//2])) else 1
ring = [S["Line14"][2]]
for nm, a, b in (("Arc14", S["Line14"][3], S["Line15"][2]), ("Arc15", S["Line15"][3], S["Line16"][2]), ("Arc16", S["Line16"][3], S["Arc17"][3]), ("Arc17", S["Arc16"][4], S["Line14"][2])):
    if nm == "Arc14": ring += [S["Line14"][3]]
    pts = arcpts(S[nm][1], S[nm][2], a, b, outside); ring += pts.tolist()
poly = Polygon(ring)
out["slot_area_sketch_mm2"] = round(poly.area, 4); out["slot_area_sharp_geom_eb250tb_mm2"] = 11.2811
out["poly_valid"] = poly.is_valid
json.dump(out, open("docs/slot_tbone/data/compare.json", "w", newline="\n"), indent=1); print(json.dumps(out, indent=1))
