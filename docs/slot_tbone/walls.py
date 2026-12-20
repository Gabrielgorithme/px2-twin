import json, math, numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
fl = json.load(open("docs/slot_tbone/data/loops_mp_after.json"))
def ring(l): return np.vstack([np.array(e)[:, :2] for e in l["edges"]])
slot_c = np.array([-12.15, 31.33])
loops = [(l, ring(l)) for l in fl["loops"]]
outer = [r for l, r in loops if l["outer"]][0]
slot = [r for l, r in loops if len(l["edges"]) == 7][0]
pin = min([(np.linalg.norm(r.mean(0) - np.array([-12.25, 25.3867])), r) for l, r in loops if not l["outer"]], key=lambda t: t[0])[1]
toB = lambda p: (p[1] - 235.8867, -p[0])
def mind(a, b):
    from scipy.spatial import cKDTree
    t = cKDTree(b); dd, i = t.query(a); k = dd.argmin(); return float(dd[k]), toB(a[k]), toB(b[i[k]])
out = {"pin_loop_r_mm": float(np.linalg.norm(pin - pin.mean(0), axis=1).mean()), "pin_centre_B": toB(pin.mean(0))}
out["after"] = {"slot_to_pinD": mind(slot, pin), "slot_to_outline": mind(slot, outer)}
# before: the SEAR-BACKER slot (rect + four r 0.75 reliefs on the corners), same sketch rectangle
S = json.load(open("docs/slot_tbone/data/readback_mp.json"))["segs"]
A = np.array(S["Line14"][2]); Bc = np.array(S["Line15"][2]); Dc = np.array(S["Line16"][3]); Cc = Bc + (Dc - A)
old = unary_union([Polygon([A, Bc, Cc, Dc])] + [Point(c).buffer(0.75, 512) for c in (A, Bc, Cc, Dc)])
oldr = np.array(old.exterior.coords)
dense = lambda r: np.vstack([np.linspace(r[i], r[i+1], 20) for i in range(len(r)-1)])
out["before"] = {"slot_to_pinD": mind(dense(oldr), pin), "slot_to_outline": mind(dense(oldr), outer)}
json.dump(out, open("docs/slot_tbone/data/walls.json", "w", newline="\n"), indent=1); print(json.dumps(out, indent=1))
