"""TENS-ROOT: clearance of the material each root option ADDS, by volume sampling (replaces clearance.py's surface
sampling, whose 0.06 mm minimum came from re-triangulated faces of today's part, not from the added material).

Points are sampled inside (option - new-wing half model) on a 0.2 mm grid,
mirrored to -Y (the -Y wing is the mirror about y -0.05); distance = exact point-to-triangle
distance to every other part of the CAD export pack, Load and Preload poses (the Tensioner's neighbours do not move
between them: the slider body plates are the body). Also reported: today's Tensioner to the same parts, for reference.

    python docs/tens_root/clearance2.py [options...]   -> docs/tens_root/clearance2.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))


def added_points(opt, h=0.2):
    """Grid points inside the added material: z slices of the manifold (even-odd rings), shapely point tests."""
    import geom as G
    import shapely
    from shapely.geometry import Polygon
    add = G.build(G.SPECS[opt]) - G.new_wing_half()
    (x0, y0, z0), (x1, y1, z1) = np.asarray(add.bounding_box()[:3]), np.asarray(add.bounding_box()[3:])
    pts = []
    for z in np.arange(z0 + h / 2, z1, h):
        rings = add.slice(float(z)).to_polygons()
        if not len(rings):
            continue
        area = None
        for r in rings:
            q = Polygon(np.asarray(r)).buffer(0)
            area = q if area is None else area.symmetric_difference(q)
        X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h), indexing="ij")
        ins = shapely.contains_xy(area, X.ravel(), Y.ravel())
        pts.append(np.column_stack([X.ravel()[ins], Y.ravel()[ins], np.full(ins.sum(), z)]))
    return np.vstack(pts), float(add.volume())


def added_points_occ(prm, h=0.2):
    """Grid points in the material a geom_occ root option adds (its plan layers minus today's plate slice / the
    force-line wing), on z levels through each layer (the fillets lie inside the corners they fill: not sampled)."""
    import shapely
    import geom_occ as O
    import wing_geom as W
    pl, p = O.plans(prm)
    plate0 = O._slice(20.45)
    wing0 = W.new_outline()[0].difference(W.new_outline()[1])
    layers = [(pl["upper"].difference(plate0), np.arange(17.95, 23.0, 0.5)),
              (pl["lower"].difference(wing0), np.arange(12.95, 18.0, 0.5))]
    pts, vol = [], 0.0
    for area, zs in layers:
        vol += area.area * 5.1
        x0, y0, x1, y1 = area.bounds
        X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(y0, y1, h), indexing="ij")
        ins = shapely.contains_xy(area, X.ravel(), Y.ravel())
        for z in zs:
            pts.append(np.column_stack([X.ravel()[ins], Y.ravel()[ins], np.full(ins.sum(), z)]))
    return np.vstack(pts), vol


def dist_to_parts(P, skip=("Tensioner-1",)):
    import importlib.util
    spec = importlib.util.spec_from_file_location("tr_clearance", HERE / "clearance.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pt_tri_dist = mod.pt_tri_dist
    from load import world, T
    lo, hi = P.min(0) - 3, P.max(0) + 3
    res = {}
    for cfg in ("Load", "Preload"):
        for n, c in T["components"].items():
            if c["kind"] != "part" or any(n.endswith(s) for s in skip) or c[cfg].get("suppressed") or c[cfg].get("hidden"):
                continue
            tri = world(n, cfg)
            v = tri.reshape(-1, 3)
            if (v.min(0) > hi).any() or (v.max(0) < lo).any():
                continue
            tc = tri[((tri.min(1) < hi).all(1)) & ((tri.max(1) > lo).all(1))]
            if not len(tc):
                continue
            near = P[(P > tc.reshape(-1, 3).min(0) - 3).all(1) & (P < tc.reshape(-1, 3).max(0) + 3).all(1)]
            if not len(near):
                continue
            d = np.concatenate([pt_tri_dist(near[i:i + 1500], tc) for i in range(0, len(near), 1500)])
            k = n.split("/")[-1]
            j = int(np.argmin(d))
            if d[j] < res.get(k, (99.0,))[0]:
                res[k] = (round(float(d[j]), 3), [round(float(u), 2) for u in near[j]], cfg)
    return dict(sorted(res.items(), key=lambda kv: kv[1][0]))


def main():
    import geom as G
    opts = sys.argv[1:] or ["O2", "O3", "O3w"]
    out = {}
    # reference: today's Tensioner surface near the root
    tt = G._tm(G.today_half())
    P = tt.sample(60000)
    P = P[(P[:, 0] > -224) & (P[:, 0] < -192) & (P[:, 1] > 7) & (P[:, 1] < 25)]
    out["today's part (surface), reference"] = dict(list(dist_to_parts(P).items())[:6])
    print("today", list(out["today's part (surface), reference"].items())[:4], flush=True)
    prev = json.loads((HERE / "clearance2.json").read_text(encoding="utf-8")) if (HERE / "clearance2.json").exists() else {}
    out = {**prev, **out}
    import converge
    for opt in opts:
        import root2  # TENS-ROOT2's series (root fix + wing options)
        if opt in root2.SERIES:
            p, vol = added_points_occ(root2.SERIES[opt]["geom"])
        else:
            p, vol = added_points_occ(converge.OCC[opt]["occ"]) if opt in converge.OCC else added_points(opt)
        mir = p * np.array([1, -1, 1]) + np.array([0, 2 * G.Y_SYM, 0])
        allp = np.vstack([p, mir])
        r = dist_to_parts(allp)
        out[opt] = dict(added_volume_mm3_half=round(vol, 1), n_points=int(len(p)), nearest=dict(list(r.items())[:6]))
        print(opt, round(vol, 1), list(r.items())[:4], flush=True)
    (HERE / "clearance2.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
