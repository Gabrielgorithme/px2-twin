"""HSS-FATIGUE: MidPlateV2 slot with its real edge break, for the slot-edge contact FE (slot_fe.py).

Starts from SEAR-MARGIN's chunks (docs/sear_margin/fe/geom/chunk_*_hss.stl: FE-PLATES-1219's MidPlateV2 chunks with the
saved 4.05 x 2.05 slot and its four r 0.75 reliefs, equal to SEAR-BACKER's read-back of Sketch19 to 0.0007 mm) and cuts
the edge break a deburred milled edge gets (assumed): a round of radius R_EB on
  (a) the convex vertical edges where each r 0.75 relief meets the slot wall (2D closing of the slot outline), and
  (b) the slot's edge on the plate's INNER face (y = +-5.5), where the bending bar bears (lofted round).
The plate's outer-face edge (y = +-7.5) stays sharp: the bar lifts off there (beam slope at the support).
The HSS flat (hss_bar.stl) is used as bought; its stoned long edges sit in the reliefs, off the contact (not modelled).

    python docs/hss_fatigue/slot_geom.py [R_EB] [dog|tb]  -> docs/hss_fatigue/geom/chunk_{plus,minus}_eb<R>[tb].stl + geom_eb<R>[tb].json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))
import hss_geom as G  # noqa: E402

GEOM = HERE / "geom"
SLOT = {"dog": G.slot_poly}   # "tb" added below: the candidate fix (T-bone reliefs), estimate


def slot_poly_tbone():
    """Candidate fix (HSS-FATIGUE Decision 9, estimate): the same 4.05 x 2.05 slot and r 0.75 end mill, the four reliefs
    moved so the walls the flat bears on stay flat. Bearing end u1 (end wall, carries the U force): reliefs centred on
    the back / front wall lines at u1 - R, tangent to the end wall, so the end wall is flat over its full 2.05 mm
    (today 0.55 mm between two diagonal reliefs). Free end u0 (0.05 gap): reliefs centred on the u0 end wall at
    p0 + R / p1 - R, so the back wall runs flat from u0 to u1 - 2R (2.45 mm, today 2.55)."""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    R = G.R_DOG
    u0, u1, p0, p1 = G.U0 - G.FIT, G.U0 + G.H, G.P_BACK, G.P_BACK + G.T + G.FIT
    rect = Polygon([G.xz(u0, p0), G.xz(u1, p0), G.xz(u1, p1), G.xz(u0, p1)])
    cen = [(u1 - R, p0), (u1 - R, G.P_BACK + G.T), (u0, p0 + R), (u0, p1 - R)]
    return unary_union([rect] + [Point(G.xz(a, b)).buffer(R, 64) for a, b in cen])


SLOT["tb"] = slot_poly_tbone
N_RING = 240
N_LAYERS = 6


def _resample(ring, n, ref):
    """Closed ring -> n points by arc length, starting at the point nearest ref, counter-clockwise."""
    from shapely.geometry import LinearRing
    lr = LinearRing(ring)
    if not lr.is_ccw:
        lr = LinearRing(list(lr.coords)[::-1])
    s0 = lr.project(__import__("shapely.geometry", fromlist=["Point"]).Point(ref))
    L = lr.length
    return np.array([lr.interpolate((s0 + L * k / n) % L).coords[0] for k in range(n)])


def cutter(r: float, y_face: float, sign: float, variant: str = "dog"):
    """Solid removed from the plate: the closed slot outline through the plate plus the lofted round at y_face.
    sign +1: plate on y_face..y_face+2 (plus side); -1: plate on y_face-2..y_face (minus side)."""
    import trimesh
    sp = SLOT[variant]()
    spc = sp.buffer(r, join_style=1, resolution=32).buffer(-r, join_style=1, resolution=32)   # relief/wall edges rounded
    ref = np.asarray(sp.centroid.coords[0]) + 10.0 * np.array([1.0, 0.0])
    # (depth into the plate d, offset e): round of radius r tangent to the wall and the face
    th = np.linspace(0.0, np.pi / 2, N_LAYERS + 1)
    d = r * (1.0 - np.cos(th))[::-1]          # 0 .. r  (theta from face to wall)
    d = r - r * np.sin(th)                     # d(theta): theta 0 -> d r (wall), pi/2 -> d 0 (face)
    e = r - r * np.cos(th)                     # e: 0 at the wall, r at the face
    order = np.argsort(d)
    d, e = d[order], e[order]                  # d ascending from the face
    levels = [(-0.6, r)] + list(zip(d, e)) + [(2.6, 0.0)]
    rings = []
    for dd, ee in levels:
        poly = spc if ee < 1e-9 else spc.buffer(ee, join_style=1, resolution=32)
        rings.append((y_face + sign * dd, _resample(list(poly.exterior.coords)[:-1], N_RING, ref)))
    V, F = [], []
    for yv, xz in rings:
        V += [[p[0], yv, p[1]] for p in xz]
    n = N_RING
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            F += [[a + i, a + j, b + j], [a + i, b + j, b + i]]
    V = np.array(V)
    # caps: a fan from the outline centroid (the slot outline is star-shaped from it; caps lie outside the plate)
    for k, flip in ((0, True), (len(rings) - 1, False)):
        yv, xz = rings[k]
        c = len(V)
        V = np.vstack([V, [[xz[:, 0].mean(), yv, xz[:, 1].mean()]]])
        a = k * n
        for i in range(n):
            j = (i + 1) % n
            F.append([c, a + j, a + i] if flip else [c, a + i, a + j])
    m = trimesh.Trimesh(V, np.array(F), process=True)
    m.merge_vertices(digits_vertex=7)
    trimesh.repair.fix_normals(m)
    if m.volume < 0:
        m.invert()
    return m, spc


def build(r: float = 0.25, variant: str = "dog") -> dict:
    import trimesh
    GEOM.mkdir(parents=True, exist_ok=True)
    tag = f"eb{int(round(r * 1000)):03d}" + ("" if variant == "dog" else variant)
    out = {"R_EB_mm": r, "tag": tag, "source_chunks": "FE-PLATES-1219 docs/fe/plates1219/geom/midplateV2_chunk_*.stl (git show run2/FE-PLATES-1219:..., into scratch/fp/geom), old slot filled as hss_geom.py",
           "assumption": "deburred milled slot edges, a round of radius R_EB (assumed, 0.2-0.3 mm edge break, CAD-A3 F1 size)"}
    for k, y_face, sign in (("plus", 5.5, 1.0), ("minus", -5.5, -1.0)):
        # as hss_geom.build(): FE-PLATES-1219's chunk, the old 8-sided slot filled, then the new slot cut (here with
        # the edge break); no face of the cutter is coplanar with a face of the chunk
        from shapely.geometry import Polygon
        src = G.SRC / f"midplateV2_chunk_{k}.stl"
        y0, y1 = (5.5, 7.5) if sign > 0 else (-7.5, -5.5)
        raw = trimesh.load(src, force="mesh")
        fill = G.prism(list(Polygon(G.OLD_CAD).buffer(0.06, join_style=2).exterior.coords)[:-1], y0, y1)
        ch = raw.union(fill, engine="manifold")
        cu, spc = cutter(r, y_face, sign, variant)
        res = ch.difference(cu, engine="manifold")
        p = GEOM / f"chunk_{k}_{tag}.stl"
        res.export(p)
        out[f"chunk_{k}"] = dict(cutter_watertight=bool(cu.is_watertight), cutter_volume=round(float(cu.volume), 4),
                                 volume_before=round(float(ch.volume), 4), volume_after=round(float(res.volume), 4),
                                 removed_mm3=round(float(ch.volume - res.volume), 4), watertight=bool(res.is_watertight),
                                 n_bodies=len(res.split(only_watertight=False)), stl=str(p.relative_to(REPO)).replace("\\", "/"))
    out["variant"] = variant
    out["slot_area_sharp_mm2"] = round(float(SLOT[variant]().area), 4)
    out["slot_area_rounded_mm2"] = round(float(spc.area), 4)
    (GEOM / f"geom_{tag}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    build(float(sys.argv[1]) if len(sys.argv) > 1 else 0.25, sys.argv[2] if len(sys.argv) > 2 else "dog")
