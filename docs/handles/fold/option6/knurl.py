"""HANDLE-DESIGN-6: Gabriel's ball-mill knurl on the two outer woods. Two crossed sets of parallel ball-mill passes in two zones, finger side and back,
a smooth band between them, cut from the side in the same clamping as the wood's outside form.

his    even depth, stops sharp at the border (as on his first prototype)
faded  the same passes, coming up out of the wood over the last millimetres before the border

Sizes: K. The solids stay smooth (STEP); the zones' borders are in the STEP as curves, the grooves only in the drawn meshes.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option6/knurl.py   -> numbers.json, "knurl"
"""
import json
import math
import sys

import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from shapely import contains_xy, distance, points
from shapely.geometry import Polygon
from shapely.ops import unary_union

import links as L
from links import D, HERE, I, O2

# u down the grip, v from its back edge forward, mm
K = {"ball_d": 3.0, "pitch": 3.0, "depth": 0.6, "angle_deg": 45.0, "fade": 3.0, "wood_left": 1.4, "from_holes": 1.5, "from_lever": 3.0, "border_r": 2.0,
     "front_border": ((10, 27.0), (28, 24.5), (50, 23.0), (72, 23.5), (95, 27.0), (115, 34.0)), "back_border": ((32, 3.0), (44, 10.0), (62, 14.0), (84, 15.0), (102, 13.0), (116, 7.0)),
     "feed_mm_min": 800.0, "lift_s": 2.0}
UV = np.linalg.inv(np.array([I.AX, I.NRM]).T)


def uv(xz):
    return (np.asarray(xz) - np.asarray(I.W0)) @ UV.T


def edge(u, side):
    """v where the wood is still K["wood_left"] thick over the bone; side 0 back, 1 front."""
    v0, v1, b, n = O2.grip_at(u)
    k = max(0.0, 1 - ((D["plate_out"] + K["wood_left"]) / b) ** n) ** (1 / n)
    return (v0 + v1) / 2 + (1 if side else -1) * (v1 - v0) / 2 * k


def zones(left):
    """[finger side, back] as polygons in (u, v)."""
    out = []
    for side, name in ((1, "front_border"), (0, "back_border")):
        t = np.array(K[name], float)
        u = np.linspace(t[0, 0], t[-1, 0], 160)
        inner = PchipInterpolator(t[:, 0], t[:, 1])(u)
        q = Polygon([*zip(u, inner), *[(a, edge(a, side)) for a in u[::-1]]]).buffer(0)
        keep = [L.circ(uv(c), D["screw_head_d"] / 2 + 0.3 + K["from_holes"]) for c in L.screw_at()]
        if left:
            keep.append(Polygon(uv(np.array(L.lever_way(D["wood_to_lever"]).exterior.coords))).buffer(K["from_lever"]))
            keep.append(L.circ(uv(L.TAB + (0, -4.0)), 13.0))          # the thumb's hollow
        q = q.difference(unary_union(keep)).buffer(-K["border_r"], 32).buffer(K["border_r"], 32)
        out.append(L.big(q))
    return out


def depth(p, zs, faded):
    """Depth of the grooves at the points p (u, v)."""
    r, h, w, a = K["ball_d"] / 2, K["depth"], K["pitch"], math.radians(K["angle_deg"])
    inside = np.zeros(len(p), bool)
    d = np.zeros(len(p))
    for z in zs:
        m = contains_xy(z, p[:, 0], p[:, 1])
        d[m] = distance(points(p[m]), z.exterior)
        inside |= m
    hh = h * np.clip(d / K["fade"], 0, 1) if faded else np.where(inside, h, 0.0)
    out = np.zeros(len(p))
    for t in (a, a + math.pi / 2):
        s = p @ [-math.sin(t), math.cos(t)]
        s = (s + w / 2) % w - w / 2
        out = np.maximum(out, np.sqrt(np.maximum(r * r - s * s, 0)) - (r - hh))
    return np.where(inside, np.maximum(out, 0), 0)


def cut(mesh, left, faded, size=0.22):
    """The wood's drawn mesh with the grooves pressed in."""
    m = mesh.copy()
    m.merge_vertices()
    zs = zones(left)
    wide = unary_union(zs).buffer(1.5)
    c = m.triangles_center
    near = (abs(c[:, 1]) > D["plate_out"] + 0.3) & (abs(m.face_normals[:, 1]) > 0.15)
    tri = m.triangles[:, :, [0, 2]]
    lo, hi = [np.array(f([uv(tri[:, i]) for i in range(3)], axis=0)) for f in (np.min, np.max)]
    x0, y0, x1, y1 = wide.bounds
    near &= (hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 1] > y0) & (lo[:, 1] < y1)
    n0 = m.vertex_normals
    v, f, idx = trimesh.remesh.subdivide_to_size(m.vertices, m.faces[near], size, max_iter=12, return_index=True)
    tris = m.faces[near][idx]
    bary = trimesh.triangles.points_to_barycentric(m.vertices[tris], v[f].mean(axis=1))
    fn = trimesh.unitize((n0[tris] * bary[:, :, None]).sum(axis=1))
    vn = np.zeros_like(v)
    for i in range(3):
        np.add.at(vn, f[:, i], fn)
    vn = trimesh.unitize(vn + 1e-12)
    v = v - vn * depth(uv(v[:, [0, 2]]), zs, faded)[:, None]
    return trimesh.util.concatenate([trimesh.Trimesh(m.vertices, m.faces[~near], process=False), trimesh.Trimesh(v, f, process=False)])


def dress(tag, faded=True):
    """option6_<tag>_knurl.glb and design_<tag>_knurl.json: the assembled bodies with the knurl on the wood, for the picture only (scratch)."""
    import bodies as S
    out = S.W / ("faded" if faded else "his")
    out.mkdir(parents=True, exist_ok=True)
    sc = trimesh.Scene()
    for n, (_, k) in S.PARTS.items():
        m = trimesh.load(S.W / f"{n}.stl")
        if n in ("wood left", "wood right"):
            m = cut(m, n.endswith("left"), faded)
        sc.add_geometry(m.apply_transform(S.where(k, int(tag == "folded"))), node_name=n, geom_name=n)
    sc.export(out / f"{tag}.glb")
    j = json.loads((S.W / f"design_{tag}.json").read_text(encoding="utf-8"))
    for p in j["parts"]:
        p["mesh"] = f"{tag}.glb"
    (out / f"{tag}.json").write_text(json.dumps(j) + "\n", encoding="utf-8", newline="\n")
    print(out / f"{tag}.json", round((out / f"{tag}.glb").stat().st_size / 1e6, 1), "MB", flush=True)


def numbers():
    """Areas, pass lengths and times (feed and lift time assumed)."""
    out = {}
    h, r, w = K["depth"], K["ball_d"] / 2, K["pitch"]
    g = 2 * math.sqrt(r * r - (r - h) ** 2)
    for side, left in (("left", True), ("right", False)):
        zs = zones(left)
        a = sum(z.area for z in zs)
        n = sum(2 * sum(z.bounds[k + 2] - z.bounds[k] for k in (0, 1)) / w / math.sqrt(2) for z in zs)
        out[side] = {"areas_mm2": [round(z.area) for z in zs], "u_from_to": [[round(z.bounds[0], 1), round(z.bounds[2], 1)] for z in zs], "passes": round(n), "cut_mm": round(2 * a / w),
                     "minutes_assumed": round(2 * a / w / K["feed_mm_min"] + n * K["lift_s"] / 60, 1),
                     "smooth_band_least_mm": round(zs[0].distance(zs[1]), 1)}
    out["groove_width_mm"], out["flat_top_mm"] = round(g, 2), round(w - g, 2)
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["draw"]:
        for t in ("down", "folded"):
            dress(t)
        dress("down", False)
        sys.exit()
    f = HERE / "numbers.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    d["knurl"] = {"sizes": K, **numbers()}
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(d["knurl"], indent=1))
