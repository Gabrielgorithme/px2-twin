"""AXLE-CAP-FLUSH: room round the two new feet in his whole CAD (27 December export, 266 parts), and the way off the limbs for a whole tip.

Distances are from sampled surface points of the new solid to the other part's triangles (points 0.5 apart or closer), mm; the string and cables as drawn there.
Way off: cam, bearing, axle, both clamps, both cross pins out of the way, moved together along the limbs in 3 mm steps.
Eyes: see eyes().
    python -m docs.axle_cap_flush.fit      -> fit.json"""
import json
import pickle
from pathlib import Path

import gmsh
import numpy as np
import shapely
import trimesh
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
CAD = pickle.load(open("C:/PX2work/scratch/handle_pics/cad.pkl", "rb"))
REF = json.loads((HERE.parents[1] / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
T = np.array(REF["LimbClamp"]["instances"][0]["transform"], float)
R, O = T[:9].reshape(3, 3), T[9:12]
ZM = 23.4                                        # middle of the cam: both clamps 0.4 from it
SET = ("LimbClamp", "ExtLimbClamp", "LimbClampSpacer", "M3x8 Countersunk", "M4x14", "M4 Nut", "M4 Washer", "6X25", "HK0608", "LeftCam", "3x10 Dowel")


def tess(f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.5)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    tri = gmsh.model.mesh.getElementsByType(2)[1].reshape(-1, 3)
    gmsh.finalize()
    v = xyz.reshape(-1, 3)
    m = dict(zip(tags.astype(int), range(len(tags))))
    return v, np.array([[m[int(a)] for a in t] for t in tri])


def gap(c, P):
    """least distance from the points to a part: the part's own vertices and surface samples 0.15 apart find the near ones, triangles settle it"""
    m = trimesh.Trimesh(c["v"].astype(float), c["f"], process=False)
    tri = m.triangles
    lo, hi = P.min(0) - 12, P.max(0) + 12
    k = ((tri.min(1) < hi) & (tri.max(1) > lo)).all(1)
    if not k.any():
        return 99.0
    q = trimesh.Trimesh(tri[k].reshape(-1, 3), np.arange(3 * k.sum()).reshape(-1, 3), process=False)
    s = np.vstack([q.vertices, trimesh.sample.sample_surface(q, int(min(4e5, 200 + 40 * q.area)), seed=1)[0]])
    d = cKDTree(s).query(P)[0]
    n = P[np.argsort(d)[:300]]
    t = q.triangles[np.unique(np.concatenate(cKDTree(q.triangles_center).query(n, k=min(60, len(q.faces)))[1].reshape(len(n), -1)))]
    a = np.repeat(n, len(t), 0)
    b = np.tile(t, (len(n), 1, 1))
    return min(float(d.min()), float(np.linalg.norm(trimesh.triangles.closest_point(b, a) - a, axis=1).min()))


def shadow(tri, up):
    """footprint along the axle of the triangles on one side of the cam (its outer face 4.2 from the middle)"""
    t = tri[(tri[:, :, 2].max(1) > ZM + 4.25) if up else (tri[:, :, 2].min(1) < ZM - 4.25)][:, :, :2]
    u, w = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    a = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]
    return unary_union([Polygon(q) for q in t[abs(a) > 1e-4]]).buffer(2e-3).simplify(0.01)


def eyes(shapes, others):
    """Can each eye be lifted straight off its post past the clamp? The cam is turned about its axle in 1 degree steps; what has to clear the footprint of the
    clamp and of every other part on that side (limb included) is the eye opened over the post's flange, one cord thick all round, and, stiff with serving, its two legs
    down to the closed throat, in the cord's own direction or swung up to 45 degrees on the post. Room = least distance in the plane, negative = overlap
    along the axle. Posts, throats and served cords: docs/cam_dryproof/cutter.py. 0 = cocked as drawn in his CAD; rest = CAD-A3's Preload pose less the limb tip's own turn."""
    c = REF["LeftCam"]["instances"][0]["transform"]
    Rc, axle = np.array(c[:9]).reshape(3, 3), np.array(c[9:11])
    posts = {"string post": dict(c=(12.5805, 8.5594), R=4.0, D=12.0, pull=266.1, rc=1.4225, up=True), "cable post": dict(c=(-8.1149, 21.3320), R=8.0, D=12.2, pull=262.9, rc=1.261, up=False)}
    clamp_now = float(np.degrees(np.arctan2(-R[0][1], -R[0][0])))
    rest = (273.597 - 174.902) - (10.232 - clamp_now)
    out = {"label": "geometry on CAD solids and the solved shapes; cam angles about the axle, 0 = cocked as drawn", "rest_at_deg": round(rest, 1),
           "strings_loose": "BUILD_STRINGS section 8: limbs strapped to 240-250 axle to axle"}
    for name, tri in shapes.items():
        rows = {}
        for post, p in posts.items():
            for clamp, up in (("upper", True), ("lower", False)):
                S = unary_union([shadow(tri[clamp], up), others[clamp]])
                d, D = 2 * p["rc"], p["D"]
                res = {}
                for how, swing in (("eye alone", None), ("with its legs, straight", (0,)), ("with its legs, swung up to 45", range(-45, 46, 5))):
                    things = []                                    # in the cam's own frame, one per swing
                    for sw in swing or (0,):
                        ring = Point(p["c"]).buffer(p["R"] + d, 24)
                        e = np.radians(p["pull"] + sw)
                        end = Point(np.array(p["c"]) + D * np.array([np.cos(e), np.sin(e)])).buffer(d, 12)
                        things.append(unary_union([ring, end]).convex_hull if swing else ring)
                    room = []
                    for a in range(360):
                        k = np.radians(a)
                        turn = Rc[:2, :2] @ np.array([[np.cos(k), np.sin(k)], [-np.sin(k), np.cos(k)]])
                        q = shapely.transform(things, lambda v: v @ turn + axle)  # noqa: B023
                        g = shapely.distance(q, S)
                        room.append(float(g.max()) if g.max() > 0 else -float(shapely.area(shapely.intersection(q, S)).min()) ** 0.5)
                    room = np.array(room)
                    ok = np.flatnonzero(room > 0.3)
                    near = min(ok, key=lambda x: abs((x - rest + 180) % 360 - 180)) if len(ok) else None
                    res[how] = dict(best_room_mm=round(float(room.max()), 1), at_deg=int(room.argmax()), clear_over_deg=len(ok), room_at_rest_mm=round(float(room[round(rest)]), 1),
                                    nearest_clear_turn_from_rest_deg=None if near is None else round(float((near - rest + 180) % 360 - 180), 1), clear_deg=runs(ok))
                rows[f"{post}, {clamp} clamp" + ("" if up == p["up"] else " (not its side)")] = res
        out[name] = rows
    return out


def runs(a):
    if not len(a):
        return []
    cut = np.flatnonzero(np.diff(a) > 1)
    return [[int(a[i]), int(a[j])] for i, j in zip([0, *(cut + 1)], [*cut, len(a) - 1])]


def main():
    side = [c for c in CAD if c["asm"] == "A. Cam" or c["product"].startswith(SET) and c["v"][:, 1].min() > 0]
    names = {c["name"] for c in side}
    others = [c for c in CAD if c["name"] not in names]
    mine = {}
    for n, fs in (("closed", ["closed_clamp.step"]), ("keyed", ["keyed_clamp.step", "keyed_insert.step"]), ("sunk", ["sunk_clamp.step", "sunk_cap.step"])):
        up = np.vstack([tess(HERE / f)[0] @ R + O for f in fs])
        mine[n] = {"upper": up, "lower": up * [1, 1, -1] + [0, 0, 2 * ZM]}
    out = {"label": "from his CAD, pose as exported", "clamp_axis_x_in_B": R[0].round(4).tolist()}
    cam = next(c for c in side if c["product"].startswith("LeftCam"))
    out["cam_z_mm"] = [round(float(x), 2) for x in (cam["v"][:, 2].min(), cam["v"][:, 2].max())]
    for n, d in mine.items():
        rows = {}
        for k, v in d.items():
            box = np.array([v.min(0) - 12, v.max(0) + 12])
            for c in others + [cam]:
                if (c["v"].min(0) > box[1]).any() or (c["v"].max(0) < box[0]).any():
                    continue
                foot = v[((v - O) @ R.T)[:, 1] < -5.0] if k == "upper" else v[((v * [1, 1, -1] + [0, 0, 2 * ZM] - O) @ R.T)[:, 1] < -5.0]
                g = gap(c, foot)
                rows[f"{k}: {c['name']}"] = round(g, 2)
        out[f"{n}: foot to"] = dict(sorted(rows.items(), key=lambda t: t[1])[:12])
        out[f"{n}: z of the feet"] = [round(float(d["upper"][:, 2].min()), 2), round(float(d["lower"][:, 2].max()), 2)]
    out["today: caps to"] = {}
    for c in [*others, cam]:
        g = min(gap(c, trimesh.Trimesh(e["v"].astype(float), e["f"], process=False).sample(6000)) for e in side if e["product"].startswith("ExtLimbClamp"))
        if g < 5:
            out["today: caps to"][c["name"]] = round(g, 2)
    cords = [c for c in CAD if c["cls"] == "dyneema"]
    out["cords near the tip, z range"] = {c["name"]: [round(float(x), 2) for x in (lambda q: (q.min(), q.max()) if len(q) else (0, 0))(c["v"][np.hypot(*(c["v"][:, :2] - cam["v"][:, :2].mean(0)).T) < 60][:, 2])] for c in cords}
    # way off the limbs
    keep = [c for c in others if c["cls"] != "dyneema"]
    P = np.vstack([mine["closed"]["upper"], mine["closed"]["lower"], cam["v"].astype(float)])
    lim = [c for c in keep if (c["v"].max(0) > P.min(0) - 25).all() and (c["v"].min(0) < P.max(0) + 25).all()]
    out["parts within 25 mm of the tip"] = [c["name"] for c in lim]
    out["way off, least gap to anything but the limbs"] = {}
    step = -R[0]
    for s in np.arange(0, 24.1, 3.0):
        g = {c["name"]: round(gap(c, P + s * step), 2) for c in lim if c["cls"] != "gfrp"}
        out["way off, least gap to anything but the limbs"][f"{s:g} mm"] = min(g.items(), key=lambda t: t[1]) if g else "nothing within 25 mm"
    # the eyes past the clamps
    rest = [c for c in keep if (c["v"][:, :2].max(0) > cam["v"][:, :2].min(0) - 15).all() and (c["v"][:, :2].min(0) < cam["v"][:, :2].max(0) + 15).all()]
    far = {k: unary_union([shadow(c["v"].astype(float)[c["f"]], u) for c in rest]) for k, u in (("upper", True), ("lower", False))}
    solid = {}
    for n, fs in (("closed", ["closed_clamp.step"]), ("keyed", ["keyed_clamp.step", "keyed_insert.step"])):
        t = np.vstack([(v @ R + O)[f] for v, f in (tess(HERE / x) for x in fs)])
        solid[n] = {"upper": t, "lower": t * [1, 1, -1] + [0, 0, 2 * ZM]}
    t = np.vstack([c["v"].astype(float)[c["f"]] for c in side if c["product"].startswith(("LimbClamp", "ExtLimbClamp", "M3x8"))])
    solid["today"] = {"upper": t[t[:, :, 2].min(1) > ZM], "lower": t[t[:, :, 2].max(1) < ZM]}
    # A: the string need not leave its posts. Cable eyes off (clear at rest), dowels out, both tips slid 24 along the limbs (10.2 deg outwards at rest) with the string on
    spread = 2 * 24 * float(np.sin(np.radians(10.232)))
    out["both tips slid off with the string on"] = {"axles_further_apart_mm": round(spread, 1), "string_goes_straight_at_mm": 256.0,
                                                    "axle_to_axle_at_the_end_mm": {f"strapped to {a}": round(a + spread, 1) for a in (240, 245, 250)}, "label": "hand, cams held still; a cam turned the drawing way lets out more string"}
    out["eyes off their posts"] = {"other parts over the cam": [c["name"] for c in rest], **eyes(solid, far)}
    (HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


main()
