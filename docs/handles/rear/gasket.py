"""The soft strip all round the seam, closed state: everything between the lower and the upper handle inside a band along the visible edge -> scratch/rear/keep_soft/HandleSeal{Left,Right}.stl and gasket.json.
Cut against the real solids, so it touches above and below and ends flush with the lower handle's skin. Two pieces; they meet on the line where the left metal half meets the middle wood. Simulated geometry."""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import manifold3d as mf
import numpy as np
import shapely as sp
import shapely.affinity as sa
import trimesh
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union
from sheet import scene_of

BAND = 4.0
o = scene_of("keep_soft")
M = lambda m: mf.Manifold(mf.Mesh(np.asarray(m.points, np.float32), m.triangulate().faces.reshape(-1, 4)[:, 1:].astype(np.uint32)))
LOW = [k for k in o if k.startswith(("HandleBone", "HandleWoodLeft", "HandleWoodRight", "HandleWoodMiddle"))]
UPP = [k for k in o if k.startswith(("HandleLeft", "HandleRight", "HandleCheek", "HandleMiddle", "SliderBody_MidPlate", "SliderBody_OutPlate", "MirrorSliderBody", "HandleBowPiece"))]
S = {k: M(o[k]) for k in LOW + UPP}


def cut(k, z):
    p = [Polygon(np.asarray(c)) for c in S[k].slice(z).to_polygons() if len(c) > 3]
    r = Polygon()
    for q in p:
        r = r.symmetric_difference(q.buffer(0))
    return r


low = unary_union([cut(k, z) for k in LOW for z in (-3.55, -4.6)] + [cut("HandleBoneLeft#1", -5.2), cut("HandleBoneRight#1", -5.2), cut("HandleWoodMiddle#1", -6.0)])
# the left half's bevel and the lever's pocket: below the top only the flat wall counts
low = low.intersection(unary_union([cut(k, -3.55) for k in LOW] + [box(-300, -9.25, -250, 9.15)]))
low = unary_union([low, box(-300, 4.15, -252.0, 9.15), box(-300, -9.25, -252.0, -4.25), box(-286, 9.0, -274.7, 11.2)])      # their hollow tops are filled: the band bridges them
low = Polygon(low.buffer(.15).buffer(-.15).geoms[0].exterior if low.buffer(.15).buffer(-.15).geom_type == "MultiPolygon" else low.buffer(.15).buffer(-.15).exterior)
side_ = unary_union([cut(k, -2.9) for k in UPP if k.startswith(("HandleLeft", "HandleRight", "HandleCheek"))])
plates = unary_union([cut(k, z).intersection(box(-300, -10.56, -240, 10.46)) for k in UPP if "SliderBody" in k for z in (1.0, 2.0)]).buffer(-.03)
mid = box(-300, -7.6, -265.4, 7.5)
up = unary_union([side_, plates, mid]).buffer(.15).buffer(-.15)
F = low.intersection(up).intersection(box(-330, -30, -252.0, 30))
F = max(F.geoms, key=lambda q: q.area) if F.geom_type == "MultiPolygon" else F
F = Polygon(F.exterior)
print("seam area", round(F.area), "edge mm", round(F.exterior.length, 1), "box", np.round(F.bounds, 1))
seen = F.exterior.difference(box(-330, -9.3, -290.0, 9.2))           # the rear end between the sides lies behind the filler
band = seen.buffer(BAND, cap_style="flat").intersection(F)
tongue = [box(-312.9, 7.73, -294.0, 9.14), box(-312.9, -9.24, -294.0, -7.83)]


def prism(g, z0, z1):
    r = mf.Manifold()
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        if q.geom_type != "Polygon" or q.area < .05:
            continue
        c = mf.CrossSection([np.asarray(r_.coords)[:-1] for r_ in (sp.geometry.polygon.orient(q).exterior, *sp.geometry.polygon.orient(q).interiors)], mf.FillRule.EvenOdd)
        r = r + c.extrude(z1 - z0).translate([0, 0, z0])
    return r


wall = box(-290, -10.7, -250, 9.16).union(box(-286, 9.0, -273.72, 10.96))      # only here does the seam go deeper than the rim's flat top (-3.474)
deep = band.intersection(wall)
inn, corner = box(-330, -7.56, -240, 7.46), box(-256, 8.2, -240, 12)       # only under the middle does it reach higher than the plates' underside
raw = prism(deep.intersection(inn), -5.95, -.001) + prism(deep.difference(inn).difference(corner), -5.95, -1.85) + prism(deep.intersection(corner), -4.85, -1.85) + prism(band.difference(wall), -3.48, -2.995) + prism(tongue[0], -3.2, 5.2) + prism(tongue[1], -3.2, 5.2)
for k in LOW + UPP:
    raw = raw - S[k]
for k in UPP:                                                        # nothing above an upper part's underside
    for h in np.arange(.4, 6.5, .4):
        raw = raw - S[k].translate([0, 0, float(h)])
JOINT = 4.1                                                          # left half against the middle wood
out = {"label": "simulated geometry, closed state", "seam edge mm": round(F.exterior.length, 1)}
for n, h in (("Left", mf.Manifold.cube([200, 60, 60]).translate([-400, JOINT, -30])), ("Right", mf.Manifold.cube([200, 60 + JOINT, 60]).translate([-400, -60, -30]))):
    q = raw ^ mf.Manifold.cube([200, 64 if n == "Right" else 60, 60]).translate([-400, -60 + (JOINT - 4 if n == "Right" else 60 + JOINT), -30])
    ps = sorted(q.decompose(), key=lambda p: -p.volume())
    print(n, "pieces", [(round(p.volume(), 2), np.round(p.bounding_box(), 1).tolist()) for p in ps if p.volume() > .3][:8])
    keep = mf.Manifold()
    for p in ps:
        if p.volume() > 1.0:
            keep = keep + p
    m = keep.to_mesh()
    t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True)
    t.export(f"scratch/rear/keep_soft/HandleSeal{n}.stl")
    out[n] = {"mm3": round(keep.volume(), 1), "box": np.round(keep.bounding_box(), 2).tolist(), "pieces": sum(p.volume() > 1 for p in ps)}
print(out)
json.dump(out, open("docs/handles/rear/gasket.json", "w", encoding="utf-8", newline="\n"), indent=1)
if "plot" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 1, figsize=(17, 13))
    d = np.load("scratch/rear/seam.npz", allow_pickle=True)
    g = np.where(np.isfinite(d["up"]) & np.isfinite(d["lo"]), d["up"] - d["lo"], np.nan)
    plt.colorbar(ax.imshow(g.T, origin="lower", extent=[d["X"][0], d["X"][-1], d["Y"][0], d["Y"][-1]], vmin=0, vmax=4, cmap="turbo", alpha=.5))
    for q, c in ((low, "k"), (up, "b"), (band, "r")):
        for r in (q.geoms if hasattr(q, "geoms") else [q]):
            for e in (r.exterior, *r.interiors):
                ax.plot(*np.array(e.coords).T, c, lw=1.6)
    ax.set_xlim(-318, -248); ax.set_ylim(-25, 25); ax.grid(alpha=.4); plt.tight_layout(); plt.savefig("scratch/rear/gk.png", dpi=60)
# closing force, hand calculation: the outer edge is a flap 0.33 thick that bends over 1.2 mm (low seam) or a wall 0.4 thick leaning 0.8 over its height (high seam); 98A, 120 MPa assumed; friction left out
from kin import where  # noqa: E402
E98, SQ = 120.0, 0.1
k_flap = E98 * .33 ** 3 / (4 * 1.2 ** 3)
pts = []                                                             # x, y, seam height under it
d = np.load("scratch/rear/seam.npz", allow_pickle=True)
ht = np.where(np.isfinite(d["up"]) & np.isfinite(d["lo"]), d["up"] - d["lo"], np.nan)
edge = [(seen.interpolate(t), .25) for t in np.arange(0, seen.length, .25)] + [(sp.geometry.Point(x, y), .25 * 1.2) for x in np.arange(-312.9, -296, .25) for y in (8.9, -9.0)]
inner = F.buffer(-.5)
tot = {"low": 0.0, "high": 0.0}
Fz = Mo = Lg = 0.0
a = where("handle", .004)
for p, w in edge:
    q = sp.ops.nearest_points(inner, p)[0] if p.x > -296 else p
    g = ht[np.argmin(abs(d["X"] - q.x)), np.argmin(abs(d["Y"] - q.y))]
    g = .5 if not np.isfinite(g) else float(g)
    if g < .75:
        k, t = k_flap, "low"
    else:
        L = np.hypot(g, .8); sn = .8 / L; th = .4 * g / L
        k, t = E98 / (sn ** 2 * 4 * L ** 3 / th ** 3 + (1 - sn ** 2) * L / th), "high"
    f = k * SQ * w
    z = -3.0 if p.x > -296 else 1.0
    v = (a @ np.array([p.x, 0, z, 1]))[:3] - np.array([p.x, 0, z])
    Fz += f; Mo += f * abs(v[2]); Lg += w; tot[t] += w
h = (a @ np.array([-262, 0, -75, 1]))[:3] - np.array([-262, 0, -75])
out["closing force"] = {"label": "hand calculation, 98A 120 MPa assumed, squeeze 0.1, friction left out, a factor 2 either way", "seam mm, both sides": round(Lg), "of it low (0.4 to 0.75) and high (to 3.7)": [round(v) for v in tot.values()], "N at the seam": round(float(Fz), 1), "N at the hand": round(float(Mo / np.hypot(h[0], h[2])), 1)}
print(out["closing force"])
json.dump(out, open("docs/handles/rear/gasket.json", "w", encoding="utf-8", newline="\n"), indent=1)
# pegs 2.0 across, 2.5 long, pushed into holes drilled from above by hand through a printed template; each checked for solid material 0.6 round it
body = sum((S[k] for k in LOW), mf.Manifold())
mate = sum((mf.Manifold(mf.Mesh(np.asarray(o[k].points, np.float32), o[k].triangulate().faces.reshape(-1, 4)[:, 1:].astype(np.uint32))) for k in o if k.startswith(("HandleKey", "HandleLever", "6x20 Dowel", "4x16 Dowel", "HandleSpring", "M5x20", "HandleSpacer"))), mf.Manifold())
pegs, line = [], F.buffer(-2.7)
ring = line.exterior if line.geom_type == "Polygon" else max(line.geoms, key=lambda q: q.area).exterior
cand = []
for t in np.arange(0, ring.length, .5):
    p = ring.interpolate(t)
    if p.distance(seen) > 3.0 or p.x < -296:
        continue
    i, j = np.argmin(abs(d["X"] - p.x)), np.argmin(abs(d["Y"] - p.y))
    z = d["lo"][i, j]
    if not np.isfinite(z) or z < -6:
        continue
    c_ = lambda r, h: mf.Manifold.cylinder(h, r, r, 24).translate([p.x, p.y, z - h - .05])
    full = (c_(1.6, 2.8) ^ body).volume() / c_(1.6, 2.8).volume()
    if full > .95 and (c_(1.6, 2.8) ^ mate).volume() < .01:
        cand.append((t, round(p.x, 1), round(p.y, 1), round(float(z), 2)))
last = -99
for t, x, y, z in cand:
    if t - last >= 9:
        pegs.append([x, y, z]); last = t
for x, y in ((-257.0, 6.6), (-257.0, -7.4), (-289.5, 13.5), (-291.0, -12.5)):   # the two front arms, and the wood's rear round
    z = float(d["lo"][np.argmin(abs(d["X"] - x)), np.argmin(abs(d["Y"] - y))])
    c_ = mf.Manifold.cylinder(2.8, 1.6, 1.6, 24).translate([x, y, z - 2.85])
    print("   peg", x, y, "solid round it", round((c_ ^ body).volume() / c_.volume(), 2), "other parts", round((c_ ^ mate).volume(), 2))
    if (c_ ^ body).volume() > .95 * c_.volume() and (c_ ^ mate).volume() < .01:
        pegs.append([x, y, round(z, 2)])
out["pegs x y z(top of hole)"] = pegs
out["edge mm farthest from a peg"] = round(max(min([np.hypot(seen.interpolate(t).x - a[0], seen.interpolate(t).y - a[1]) for a in pegs] + [np.hypot(seen.interpolate(t).x + 292.3, abs(seen.interpolate(t).y) - 9)]) for t in np.arange(0, seen.length, 1)), 1)
print("pegs", pegs, "farthest edge from one", out["edge mm farthest from a peg"])
json.dump(out, open("docs/handles/rear/gasket.json", "w", encoding="utf-8", newline="\n"), indent=1)
