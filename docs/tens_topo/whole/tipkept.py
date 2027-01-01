"""TENS-TOPO: Fusion's tip B held as it is, only its sharp edges rolled round (Gabriel, 1 January 2027: "the same look at the tip as the version that was ruined by blending"); the arm behind it is wholeopt.py's.

    python -m docs.tens_topo.whole.tipkept cad <fusion_full.step>      -> tip/cad_heights.npz, once: the heights of the tip as it is in his CAD (TENS-TIP-CONFIG on main), the one he saw: there the land and its rib are one true flat, the mesh is rounder
    python -m docs.tens_topo.whole.tipkept tip                         -> scratch/tens_topo/whole/tip.npz: the tip's two height surfaces, along (u) and across (w) the pull
    python -m docs.tens_topo.whole.wholeopt run <name> <g> 19 card=1 tip=1 ...
    python -m docs.tens_topo.whole.tipkept solid <name> [key=value]    -> scratch/tens_topo/smooth/<name>.step, Tensioner_<name>.step, the map of what moved

A ball is rolled over the heights from inside and from outside the metal: an edge sharper than the ball gets its radius, everything rounder stays where it was. No averaging."""
from __future__ import annotations

import sys

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import smooth as Sm
from docs.tens_topo import tip as T

OUT = B.G.REPO / "scratch/tens_topo/whole"
MESH = B.HERE / "tip/fusion/tip_02_3axis_7075_it18.stl"
HEIGHTS = B.HERE / "tip/cad_heights.npz"
UJ, H = -19.0, 0.2                                               # the tip is his ahead of UJ (along the pull, from the knob's axis); behind it the mesh still has the old arm's stub in it
# ledge: the foot of the crest behind the knob is cut this far out first, so that its hollow does not grow towards the cable; balls: hollow and round on top, hollow and round underneath; rim: least height of the outline's edge
TIP = dict(ledge=15.2, top_in=2.0, top_out=1.0, low_in=3.0, low_out=0.8, rim=1.8, steep=8.0, sweep=7.0)


def local(xy):
    d = np.asarray(xy, float) - B.S
    return np.stack([d @ T.U, d @ T.W], -1)


def ball(r):
    n = int(r / H)
    i = np.arange(-n, n + 1) * H
    return np.sqrt(np.maximum(r * r - i[:, None] ** 2 - i[None] ** 2, 0)) - r, (i[:, None] ** 2 + i[None] ** 2) <= r * r


def rolled(z, r_in, r_out):
    """Height surface with metal below it: hollows of at least r_in, then outer edges of at least r_out."""
    from scipy.ndimage import grey_closing, grey_opening
    s, f = ball(r_in)
    z = grey_closing(z, footprint=f, structure=np.where(f, s, 0), mode="nearest")
    s, f = ball(r_out)
    return grey_opening(z, footprint=f, structure=np.where(f, s, 0), mode="nearest")


def swept(z, u, w, r, deg):
    """The crest behind the knob evened out along its own arc only, so that it keeps its section."""
    from scipy.ndimage import gaussian_filter1d, map_coordinates
    R, A = np.arange(11, 24, 0.1), np.radians(np.arange(90, 270.1, 0.5))
    P = map_coordinates(z, [(R[:, None] * np.cos(A) - u[0]) / H, (R[:, None] * np.sin(A) - w[0]) / H], order=1, mode="nearest")
    P = gaussian_filter1d(P, deg / 0.5, axis=1, mode="nearest")
    a = np.degrees(np.arctan2(w[None], u[:, None])) % 360
    v = map_coordinates(P, [(r - R[0]) / 0.1, (a - 90) / 0.5], order=1, mode="nearest")
    t = np.clip((r - 12) / 1.5, 0, 1) * np.clip((21 - r) / 3, 0, 1) * np.clip((a - 100) / 15, 0, 1) * np.clip((260 - a) / 15, 0, 1)
    return z + t * (v - z)


def cad(step):
    import hashlib

    import trimesh

    from docs.tens_topo import blend_picture as P
    c = B.G.REPO / f"scratch/tens_topo/mesh_{hashlib.sha256(open(step, 'rb').read()).hexdigest()[:12]}.ply"      # made by tipcard.py: with today's mount
    m = trimesh.load(str(c)) if c.exists() else P.raw(step)
    G = places()[2]
    lo, hi = crossings(m, B.S + G[..., :1] * T.U + G[..., 1:] * T.W)
    np.savez_compressed(HEIGHTS, lo=lo.astype(np.float32), hi=hi.astype(np.float32), sha=hashlib.sha256(open(step, "rb").read()).hexdigest())


def places():
    u, w = np.arange(-25, 14, H) + 0.0137, np.arange(-18, 18, H) + 0.0137
    return u, w, np.stack(np.meshgrid(u, w, indexing="ij"), -1)


def crossings(m, G):
    """Lowest and highest place where an upright line meets a closed surface."""
    o = np.c_[G.reshape(-1, 2), np.zeros(G[..., 0].size)]
    p, i, _ = m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)))
    lo, hi = np.full(len(o), np.inf), np.full(len(o), -np.inf)
    np.minimum.at(lo, i, p[:, 2])
    np.maximum.at(hi, i, p[:, 2])
    return lo.reshape(G.shape[:2]), hi.reshape(G.shape[:2])


def tip(**kw):
    import trimesh
    from scipy.interpolate import griddata
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    from shapely import contains_xy
    g = TIP | kw
    m = trimesh.load(str(MESH))
    m.merge_vertices()
    m.vertices = np.c_[local(m.vertices[:, :2]), m.vertices[:, 2]]
    u, w, G = places()
    o = G.reshape(-1, 2)
    c = np.load(HEIGHTS)
    lo, hi = c["lo"].astype(float), c["hi"].astype(float)
    pol = Sm.outline(m, g)
    from shapely.geometry import Polygon
    pol = Polygon(max(getattr(pol, "geoms", [pol]), key=lambda q: q.area).exterior)
    inside, r = contains_xy(pol, *o[:, :2].T).reshape(lo.shape), np.hypot(*G.transpose(2, 0, 1))
    lo[r < 8.4], hi[r < 8.4] = 9.0, 19.0
    hole = (np.hypot(G[..., 0] + 10.1, G[..., 1] - 0.0) < 2.0) & inside      # a 1.4 mm pinhole Fusion left behind the knob: closed
    for z, v in ((lo, None), (hi, 19.0)):
        z[hole] = v if v else np.nan
    k = np.isfinite(lo) & ~hole
    lo[hole] = griddata(G[k], lo[k], G[hole], "linear")
    old = lo.copy(), hi.copy()
    lo[G[..., 0] < UJ - 0.6] = np.nan                            # the stub's corner would run into the tip
    ok = inside & np.isfinite(lo) & np.isfinite(hi)
    edge = distance_transform_edt(inside) * H                    # the mesh's own rounded rim is left out: heights run on flat to the outline
    near = tuple(distance_transform_edt(~(ok & (edge > 0.5)), return_distances=False, return_indices=True))
    lo, hi = lo[near], hi[near]
    hi = np.where(r < g["ledge"], np.minimum(hi, 19.0), hi)
    hi = rolled(hi, g["top_in"], g["top_out"])
    hi = swept(hi, u, w, r, g["sweep"])
    lo = np.minimum(lo, np.maximum(hi - g["rim"], 9.0))
    lo = Sm.eased(lo, lo.shape, dict(steep=g["steep"], grid=H), 1).reshape(lo.shape)
    lo = -rolled(-lo, g["low_in"], g["low_out"])
    # behind UJ: run on in the tip's own direction
    j = int(np.argmin(abs(u - UJ)))
    back = {}
    for n, z in (("hi", hi), ("lo", lo)):
        a = u[j:j + 18]                                          # slope over the last 3.5 mm
        s = gaussian_filter(((a - a.mean())[:, None] * (z[j:j + 18] - z[j:j + 18].mean(0))).sum(0) / ((a - a.mean()) ** 2).sum(), 1.5 / H)
        back[n] = np.stack([z[j], s])
    xy = np.array(pol.exterior.coords)
    ends = []
    for s in (1, -1):                                            # the two flanks at UJ, and their direction
        q = [max(s * b for a, b in np.array(pol.exterior.segmentize(0.1).coords) if abs(a - t) < 0.1) * s for t in (UJ, UJ + 3)]
        ends.append([q[0], (q[1] - q[0]) / 3])
    np.savez_compressed(OUT / "tip.npz", u=u, w=w, lo=lo, hi=hi, lo0=old[0], hi0=old[1], ok=ok, edge=edge, outline=xy, hi_back=back["hi"], lo_back=back["lo"], ends=np.array(ends))
    far = ok & (edge > 1.0) & (r > 9) & (G[..., 0] > UJ)
    for n, z, q in (("top", hi, old[1]), ("underside", lo, old[0])):
        e = abs(z - q)[far]
        print(n, "moved by: median", np.median(e).round(3), "90 %", np.percentile(e, 90).round(2), "most", e.max().round(2), "| over 0.3 mm:", round(100 * (e > 0.3).mean(), 1), "%")
    print("flanks at the join", np.round(ends, 2).tolist())


def read(xy, wall=0.0, till=3.5):
    """`wall`: no nearer to the axis of the knob's hole than this: Fusion's flanks come within 8.3 mm of it, 1.8 mm beside the hole, under the knob's 11 mm rim. At places in frame B, left hand: how far along the pull, the tip's heights (run on behind it), inside the tip's outline (run on by its flanks), and mm inside that outline."""
    from scipy.ndimage import map_coordinates
    from shapely import contains_xy, distance, points
    from shapely.geometry import LineString, Polygon
    q = np.load(OUT / "tip.npz")
    p = local(xy)
    u, w = p[..., 0], p[..., 1]
    at = np.stack([(np.clip(u, UJ, None) - q["u"][0]) / H, (w - q["w"][0]) / H])
    z = {}
    d = np.maximum(UJ - u, 0)
    (a, sa), (b, sb) = q["ends"]
    run = 6 * (1 - np.exp(-d / 6))                               # the tip's slopes fade out over about 6 mm
    wc = np.clip(w, b + 1.0, a - 1.0)
    for n in ("hi", "lo"):
        v = map_coordinates(q[n], at, order=1, mode="nearest")
        s = np.interp(wc, q["w"], q[n + "_back"][1])
        z[n] = np.where(d > 0, np.interp(wc, q["w"], q[n + "_back"][0]) - np.clip(s, -0.5, 0.5) * run, v)
    o = q["outline"].copy()
    if wall:
        from shapely.geometry import box
        own = Polygon(o).buffer(0)                               # the flanks beside the hole carry the pull; from `till` mm ahead of its axis they run straight to Fusion's slim nose
        new = own.union(own.intersection(box(0, -20, 20, 20)).union(points(0.0, 0.0).buffer(wall, quad_segs=90).intersection(box(0, -20, till, 20))).convex_hull).union(points(0.0, 0.0).buffer(wall, quad_segs=90).intersection(box(-20, -20, till, 20)))
        o = np.array(new.buffer(-4, quad_segs=90).buffer(4, quad_segs=90).buffer(8, quad_segs=90).buffer(-8, quad_segs=90).union(own).exterior.coords)
    pol = Polygon(o).buffer(0)
    wide = np.minimum(a - sa * run - w, w - (b - sb * run))        # mm inside the flanks carried on
    far = distance(points(p), LineString(pol.exterior.coords))
    return u, z["hi"], z["lo"], np.where(d > 0, wide, np.where(contains_xy(pol, u, w), far, -far))


if __name__ == "__main__":
    kw = {k: v if k == "out" else float(v) for k, v in (q.split("=") for q in sys.argv[2:] if "=" in q)}
    if sys.argv[1] == "cad":
        cad(sys.argv[2])
    elif sys.argv[1] == "tip":
        tip(**kw)
    else:
        from docs.tens_topo.whole import tipsolid
        tipsolid.main(sys.argv[2], **kw)
