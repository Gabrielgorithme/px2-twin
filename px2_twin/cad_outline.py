"""Sim outlines built from the CAD export, and the test that keeps them on the CAD (audit 12-21, a06 F5).

Two stale-geometry misses in Run 3 had the same cause: a 2D outline typed or frozen once, then left behind by a CAD
edit (12-18, the 12-03 trigger outline ~1 mm off after SEAR-BUSH; 12-21, the trigger contact outline 0.8 mm off the
CAD insert). The standard: a sim outline is **cut from the CAD export** (one source), and a test asserts it **within
0.05 mm of that export** (machined-length precision, Gabriel 12-21 answer 6). The export is the mesh set the twin
draws (``data/meshes/<set>/px2.glb``, frame B, one node per component), whose row in ``data/cad_sync/derived.json``
records the CAD hashes it was exported from, so ``python -m px2_twin.cad_stale`` sees when the CAD moves on. Give that
row a ``governing`` entry for the sim when the outline decides a margin.

One tool for one job: TRIG-INSERT (12-21) built the latch's trigger and sear outlines this way in
``px2_twin/sims/latch_contact/cad_contact.py``, plus exact-arc fitting that only the latch needs. This module is the
same route without the latch specifics, for every other sim: ``silhouette`` is cad_contact's projection, and
``outline_deviation()["max"]`` is the symmetric Hausdorff distance cad_contact's test uses (to the densify step).

The pattern for a sim (copy it):

    from px2_twin import cad_outline as co

    def cam_outline_B():                                         # what the sim uses, built at load (or cached)
        return co.silhouette("px2_2027-01-01_rear", ["LeftCam#1"])     # frame B (x, z), mm

    def test_cam_outline_matches_cad():                          # when the sim keeps its own generator
        co.assert_outline_matches(sim_cam_outline_B(), cam_outline_B(), tol=0.05, region=((x0, z0), (x1, z1)))

``region`` limits the comparison to the zone that matters (a contact face), and the message names the worst point.
Numbers are in mm. No SolidWorks.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
TOL_MM = 0.05


def _project_y(vertices: np.ndarray, faces: np.ndarray):
    """Union of the triangles projected along y (frame B x, z): the outline a 2D sim sees."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    tri = np.asarray(vertices, float)[np.asarray(faces)][:, :, [0, 2]]
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    keep = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > 1e-10
    return unary_union([Polygon(t) for t in tri[keep]]).buffer(0)


def outline_of(geom, simplify: float = 2e-3) -> np.ndarray:
    """Outer boundary (N, 2), counter-clockwise, of the largest piece of a shapely area."""
    from shapely.geometry import Polygon

    g = max(geom.geoms, key=lambda q: q.area) if hasattr(geom, "geoms") else geom
    g = Polygon(g.exterior).simplify(simplify, preserve_topology=True)
    xy = np.asarray(g.exterior.coords)[:-1]
    return xy if Polygon(xy).exterior.is_ccw else xy[::-1]


def silhouette(mesh_set: str, nodes: list[str], simplify: float = 2e-3) -> np.ndarray:
    """Outline in frame B (x, z) of the named components of a CAD mesh export, projected along y together."""
    import trimesh
    from shapely.ops import unary_union

    sc = trimesh.load(REPO / "data" / "meshes" / mesh_set / "px2.glb", force="scene")
    areas = []
    for node in nodes:
        if node not in sc.graph.nodes:
            raise ValueError(f"{node!r} is not in mesh set {mesh_set} (nodes like {sorted(sc.graph.nodes)[:5]})")
        T, g = sc.graph[node]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        areas.append(_project_y(m.vertices, m.faces))
    return outline_of(unary_union(areas), simplify)


def transform(pts, rot_deg: float = 0.0, offset=(0.0, 0.0), mirror_x: bool = False, scale: float = 1.0) -> np.ndarray:
    """Part frame -> sim frame: optional mirror (x -> -x), rotation about the origin, scale, then offset."""
    p = np.asarray(pts, dtype=float).copy()
    if mirror_x:
        p[:, 0] = -p[:, 0]
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    p = p @ np.array([[c, s], [-s, c]]) * scale
    return p + np.asarray(offset, dtype=float)


def densify(pts, step: float = TOL_MM / 2, closed: bool = True) -> np.ndarray:
    p = np.asarray(pts, dtype=float)
    q = np.vstack([p, p[:1]]) if closed else p
    out = []
    for a, b in zip(q[:-1], q[1:]):
        n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        out.append(a + (b - a) * np.linspace(0.0, 1.0, n, endpoint=False)[:, None])
    if not closed:
        out.append(q[-1:])
    return np.vstack(out)


def _dist_to_polyline(pts: np.ndarray, poly: np.ndarray, closed: bool = True) -> np.ndarray:
    """Distance from each point to the polyline (segments), chunked to bound memory."""
    q = np.vstack([poly, poly[:1]]) if closed else poly
    a, b = q[:-1], q[1:]
    ab = b - a
    L2 = np.maximum((ab ** 2).sum(1), 1e-30)
    out = np.empty(len(pts))
    for i in range(0, len(pts), 512):
        P = pts[i:i + 512, None, :]
        t = np.clip(((P - a) * ab).sum(2) / L2, 0.0, 1.0)
        d = np.hypot(*(P - (a + t[..., None] * ab)).transpose(2, 0, 1))
        out[i:i + 512] = d.min(1)
    return out


def _in_region(pts: np.ndarray, region) -> np.ndarray:
    if region is None:
        return np.ones(len(pts), bool)
    (x0, y0), (x1, y1) = region
    return (pts[:, 0] >= min(x0, x1)) & (pts[:, 0] <= max(x0, x1)) & (pts[:, 1] >= min(y0, y1)) & (pts[:, 1] <= max(y0, y1))


def outline_deviation(sim, cad, step: float = TOL_MM / 2, region=None, closed: bool = True) -> dict:
    """Largest and mean distance both ways between two outlines (each densified to ``step``), optionally only for
    points inside ``region`` ((x0, y0), (x1, y1)). Returns the worst points too."""
    s, c = np.asarray(sim, float), np.asarray(cad, float)
    ds, dc = densify(s, step, closed), densify(c, step, closed)
    ms, mc = _in_region(ds, region), _in_region(dc, region)
    if not ms.any() and not mc.any():
        raise ValueError(f"no outline point inside region {region}")
    res = {}
    for name, pts, mask, other in (("sim_to_cad", ds, ms, c), ("cad_to_sim", dc, mc, s)):
        if mask.any():
            d = _dist_to_polyline(pts[mask], other, closed)
            k = int(d.argmax())
            res[name] = {"max": float(d.max()), "mean": float(d.mean()), "at": pts[mask][k].round(4).tolist()}
        else:
            res[name] = {"max": 0.0, "mean": 0.0, "at": None}
    res["max"] = max(res["sim_to_cad"]["max"], res["cad_to_sim"]["max"])
    return res


def assert_outline_matches(sim, cad, tol: float = TOL_MM, region=None, what: str = "sim outline",
                           closed: bool = True) -> dict:
    """AssertionError when the sim outline and the CAD outline differ by more than ``tol`` mm anywhere (both ways,
    so a missing feature on either side fails). Returns the deviation report."""
    r = outline_deviation(sim, cad, region=region, closed=closed)
    if r["max"] > tol:
        worst = max(("sim_to_cad", "cad_to_sim"), key=lambda k: r[k]["max"])
        side = "a sim point is off the CAD" if worst == "sim_to_cad" else "a CAD point is missing from the sim"
        raise AssertionError(f"{what}: {r[worst]['max']:.3f} mm from the CAD (tolerance {tol} mm): {side} at "
                             f"{r[worst]['at']} (mean {r[worst]['mean']:.3f} mm). Build it from the CAD export, "
                             "don't adjust it by hand.")
    return r
