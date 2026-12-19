"""SEAR-CAD session 20: read-back of the Sear working copy after the one-contour edit (scratch/s19/wc/Sear.SLDPRT):
the cheek_m takes the centre plate's material in the lug zone (Sketch_LugZone x Sketch1 at cheek level, combined) and
one R1.5 foot fillet through both layers (Sketch_FootR15). Faces: SolidWorks tessellation of the z-normal planar faces
(docs/sear_cad/sear_rb_faces_s20.json, part mm). Rows as session 19 (scratch/s19/rb_check.py): lug-zone sweep
clearances (+3.5 to -48.5 deg) against flatface_s18.setup's obstacles, CAD vs FE outline, added material vs Gabriel's
original sear (scratch/s19/sear_orig_faces.json, read 12-19), and the centre/cheek outline difference in the lug zone.
    python docs/sear_cad/rb_s20.py -> docs/sear_cad/sear_rb_s20.json, docs/sear_cad/sear_rb_s20_outlines.json
Labels: geometry measured (CAD read-back); clearances simulated 2D.
"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, "docs/sear_cad"); sys.path.insert(0, ".")
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
import flatface_fe_s18 as F, flatface_fe_s17 as B, flatface_s18 as S
R = np.array([[-0.998814, 0.0, 0.048689], [-0.048689, 0.0, -0.998814], [-0.0, -1.0, -0.0]]); t = np.array([-327.873, 5.25, 9.59])
def p2b(xy):
    P = np.c_[xy, np.zeros(len(xy))] @ R + t
    return np.c_[P[:, 0] + 132.44, P[:, 2]]
def layer(J, body, z, biggest=True):
    """union of the planar faces of `body` at height z (mm), B frame"""
    ks = [k for k in J[body] if abs(float(k.split("_")[0]) - z) < 0.03]
    g = unary_union([Polygon(p2b(tr)) for k in ks for tr in np.array(J[body][k]).reshape(-1, 3, 2) if Polygon(tr).area > 1e-9])
    g = g.buffer(0.0005).buffer(-0.0005)
    return Polygon(max(getattr(g, "geoms", [g]), key=lambda q: q.area).exterior)
J = json.load(open("docs/sear_cad/sear_rb_faces_s20.json"))
cheek = unary_union([layer(J, "m", 10.5), layer(J, "m", 10.68)]).buffer(0.0005).buffer(-0.0005)
cheek = Polygon(max(getattr(cheek, "geoms", [cheek]), key=lambda q: q.area).exterior)
centre = layer(J, "m", 5.25)
SC, PS, base, sear0, pre = S.setup()
dz = F.design(); p1, p2, n, er = B.face_frame(dz)
th = math.radians(dz["theta_deg"] + B.A0)
zone = Point(PS).buffer(10.8).difference(Point(PS).buffer(4.0)).intersection(
    Polygon([PS, (PS[0] + 20 * math.cos(th - 0.45), PS[1] + 20 * math.sin(th - 0.45)), (PS[0] + 20 * math.cos(th + 0.12), PS[1] + 20 * math.sin(th + 0.12))]))
out = {"_labels": "geometry measured (CAD read-back of the working copy after the session 20 one-contour edit, SolidWorks tessellation); clearances simulated 2D", "layers": {}}
F.R_IN = 1.0; pcF, pkF = F.profiles(dz)
for nm, g, gF in (("cheek_m", cheek, pkF), ("centre", centre, pcF)):
    lz = g.intersection(zone)
    sw = unary_union([affinity.rotate(lz, a, origin=tuple(PS)) for a in np.arange(-3.5, 48.51, 0.5)])
    X = np.array(g.exterior.coords); rr = (X - PS) @ er; dl = (X - p1) @ n
    on = (np.abs(dl) < 0.003) & (rr > 5.0) & (rr < 10.0)
    ex = g.intersection(zone).difference(gF.buffer(0.02)); ms = gF.intersection(zone).difference(g.buffer(0.02))
    out["layers"][nm] = {"lug_zone_sweep_clearance_mm": {k: round(sw.distance(v), 3) for k, v in base.items()},
                         "face_on_outline_r_mm": [round(float(rr[on].min()), 3), round(float(rr[on].max()), 3)],
                         "cad_beyond_fe_mm2": round(ex.area, 3), "fe_beyond_cad_mm2": round(ms.area, 3)}
    print(nm, json.dumps(out["layers"][nm]))
lugz = zone.buffer(2.0)
d1 = centre.difference(cheek).intersection(lugz).buffer(-0.02, 4).buffer(0.02, 4)
d2 = cheek.difference(centre).intersection(lugz).buffer(-0.02, 4).buffer(0.02, 4)
out["layer_difference_in_lug_zone_mm2"] = {"centre_proud_of_cheek": round(d1.area, 4), "cheek_proud_of_centre": round(d2.area, 4),
    "cheek_proud_pieces": [(round(q.area, 3), np.round(q.centroid.coords[0], 2).tolist()) for q in getattr(d2, "geoms", [d2]) if q.area > 0.01]}
print("layer difference", out["layer_difference_in_lug_zone_mm2"])
o0 = Path("scratch/s19/sear_orig_faces.json")
if o0.is_file():
    J0 = json.load(open(o0))
    ck0 = unary_union([layer(J0, "m", 10.5), layer(J0, "m", 10.68)]).buffer(0.0005).buffer(-0.0005)
    ck0 = Polygon(max(getattr(ck0, "geoms", [ck0]), key=lambda q: q.area).exterior)
    ce0 = layer(J0, "m", 5.25)
    res = {}
    for nm, g, g0 in (("cheek_m", cheek, ck0), ("centre", centre, ce0)):
        add = g.difference(g0.buffer(0.005)); rem = g0.difference(g.buffer(0.005))
        rows = []
        for q in [q for q in getattr(add, "geoms", [add]) if q.area > 0.002]:
            sw = unary_union([affinity.rotate(q, a, origin=tuple(PS)) for a in np.arange(-3.5, 48.51, 0.5)])
            rows.append({"area_mm2": round(q.area, 3), "at_B": np.round(q.centroid.coords[0], 2).tolist(), "sweep_clearance_mm": {k: round(sw.distance(v), 3) for k, v in base.items()}})
        res[nm] = {"added_vs_gabriel_mm2": round(add.area, 3), "removed_vs_gabriel_mm2": round(rem.area, 4), "pieces": rows}
        print(nm, json.dumps(res[nm]))
    out["vs_gabriel_original"] = res
open("docs/sear_cad/sear_rb_s20.json", "w", newline="\n").write(json.dumps(out, indent=1) + "\n")
json.dump({"_labels": "measured: CAD read-back of scratch/s19/wc/Sear.SLDPRT after the session 20 edit (cheek one contour with the centre in the lug zone, R1.5 foot fillet through both layers), B frame, part pose; exteriors only",
           "centre": np.round(np.array(centre.exterior.coords), 4).tolist(), "cheek_m": np.round(np.array(cheek.exterior.coords), 4).tolist()},
          open("docs/sear_cad/sear_rb_s20_outlines.json", "w", newline="\n"))
print("outlines saved", len(centre.exterior.coords), len(cheek.exterior.coords))
