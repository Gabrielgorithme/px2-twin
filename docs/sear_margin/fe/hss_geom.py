"""SEAR-MARGIN: geometry of the hardened-steel backer candidate for FE-PLATES-1219's 3D contact model (copy of
docs/fe/plates1219/backer_geom.py, branch run2/FE-PLATES-1219 commit 55704412, mesh set px2_2026-12-20):

  bar      stock HSS flat t 2.0 x h 4.0, 14.8 long (y -7.4 .. 7.4), its long faces parallel to today's BackerBar7075's long
           faces (direction U in x-z), back face on today's seat line (P_BACK), u from U0 to U0 + 4.0; seated on the slot's
           back wall and on its +U end wall (the block force pushes it along +U: n.U = 0.578), as under load
  chunks   FE-PLATES-1219's two MidPlateV2 chunks (cut to x -215..-193, z 6..20 round the slot), today's slot filled
           (today's bar outline + 0.06, y 5.5..7.5 / -7.5..-5.5) and the new slot cut: the bar's rectangle + 0.05 on the
           front face and the -U end, with a dog-bone relief r 0.75 (his r 0.75 end mill) centred on each corner

    python docs/sear_margin/fe/hss_geom.py  -> docs/sear_margin/fe/geom/*.stl + geom.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
GEOM = HERE / "geom"
SRC = REPO / "scratch/fp/geom"      # FE-PLATES-1219's chunk STLs (git show run2/FE-PLATES-1219:docs/fe/plates1219/geom/...)
OLD_CAD = np.array([[-206.848, 11.76], [-206.611, 11.633], [-203.349, 10.78], [-201.434, 12.386], [-204.696, 13.24],
                    [-204.933, 13.367], [-205.07, 14.231], [-206.986, 12.624]])
U = np.array([-0.96743641, 0.25311418])
P = np.array([0.25311418, 0.96743641])
P_BACK = -41.042
T, H, U0, L = 2.0, 4.0, 199.0, 14.8
FIT, R_DOG = 0.05, 0.75
LOAD_DIR = np.array([-0.766, 0.0, -0.643])
N_BACK = np.array([-P[0], 0.0, -P[1]])          # bar back face outward normal
N_END = np.array([U[0], 0.0, U[1]])             # bar +U end outward normal
N_FRONT = np.array([P[0], 0.0, P[1]])
BAR_STL = GEOM / "hss_bar.stl"
CHUNK_STL = {"plus": GEOM / "chunk_plus_hss.stl", "minus": GEOM / "chunk_minus_hss.stl"}


def xz(u, p):
    return tuple(u * U + p * P)


def bar_rect(t=T, h=H, u0=U0):
    return [xz(u0, P_BACK), xz(u0 + h, P_BACK), xz(u0 + h, P_BACK + t), xz(u0, P_BACK + t)]


def prism(poly_xz, y0, y1):
    """Extrude a polygon given in (x, z) along y from y0 to y1."""
    import trimesh
    from shapely.geometry import Polygon
    m = trimesh.creation.extrude_polygon(Polygon(poly_xz), y1 - y0)      # local (x, z, y-y0)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    m.apply_transform(M)
    if m.volume < 0:
        m.invert()
    return m


def slot_poly():
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    u0, u1, p0, p1 = U0 - FIT, U0 + H, P_BACK, P_BACK + T + FIT
    rect = Polygon([xz(u0, p0), xz(u1, p0), xz(u1, p1), xz(u0, p1)])
    dogs = [Point(xz(a, b)).buffer(R_DOG, 32) for a in (u0, u1) for b in (p0, p1)]
    return unary_union([rect] + dogs)


def build() -> dict:
    import trimesh
    from shapely.geometry import Polygon
    GEOM.mkdir(parents=True, exist_ok=True)
    bar = prism(bar_rect(), -L / 2, L / 2)
    bar.export(BAR_STL)
    fill_poly = Polygon(OLD_CAD).buffer(0.06, join_style=2)
    sp = slot_poly()
    out = {"T": T, "H": H, "U0": U0, "L": L, "P_BACK": P_BACK, "U": U.tolist(), "P": P.tolist(), "fit": FIT,
           "dogbone_r": R_DOG, "bar_volume_mm3": round(float(bar.volume), 3), "bar_bounds": np.round(bar.bounds, 3).tolist(),
           "bar_watertight": bool(bar.is_watertight), "slot_xz": [list(map(float, c)) for c in sp.exterior.coords]}
    for k, (y0, y1) in (("plus", (5.5, 7.5)), ("minus", (-7.5, -5.5))):
        ch = trimesh.load(SRC / f"midplateV2_chunk_{k}.stl")
        filled = ch.union(prism(list(fill_poly.exterior.coords)[:-1], y0, y1), engine="manifold")
        cut = filled.difference(prism(list(sp.exterior.coords)[:-1], y0 - 0.5, y1 + 0.5), engine="manifold")
        cut.export(CHUNK_STL[k])
        out[f"chunk_{k}"] = dict(volume_before=round(float(ch.volume), 3), volume_after=round(float(cut.volume), 3),
                                 watertight=bool(cut.is_watertight), bounds=np.round(cut.bounds, 3).tolist())
        # wall from the new slot to the plate's own edges in this chunk section (mid-plane)
    (GEOM / "geom.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "slot_xz"}, indent=1))
    return out


if __name__ == "__main__":
    build()
