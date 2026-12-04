"""TENS-ROOT: Tensioner geometry for the root FE, as triangle meshes (frame B, mm), built from the CAD export.

- today: the CAD's Tensioner (export pack data/cad_exports/2026-11-30_v1, Tensioner-1, Load pose), cut at the mirror
  plane y -0.05 (the part and its two cables are mirror-symmetric about it: a half model, +Y wing).
- new wing: today's part with the wing plate (z 12.9-18.0) replaced, outside the S-joggle's span, by TENS-OPT's
  force-line outline T2' (docs/tens_opt/wing_geom.py new_outline: dog-leg slot F-C-L, nose R7.45). Over the joggle
  span (x -216.6 .. -199.4, y < 20.0) today's S and wing are kept as drawn.
- root options (redesign): a solid root block added to the part (union), see `root_block`.

Booleans by manifold3d (exact mesh booleans), meshes written as binary STL for gmsh.

    python docs/tens_root/geom.py   -> scratch/tens_root/*.stl, prints volumes and masses
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
OUT = ROOT / "scratch" / "tens_root"

Y_SYM = -0.05
Z_WB, Z_WT = 12.9, 18.0  # wing plate bottom, top
Z_CB, Z_CT = 17.9, 23.0  # central plate bottom, top
X_JOG = (-216.6, -199.4)  # S-joggle span (CAD: -216.54 .. -199.5), kept as drawn
Y_JOG_KEEP = 20.0  # today's wing kept up to here over the joggle span (the S's underside reaches z 12.9 at y 19.92)
EPS = 0.05  # level-set faces kept this far inside the part where they overlap it
RHO = {"6061-T6": 2.70e-3, "7075-T6": 2.81e-3}  # g/mm3, assumed handbook


def _tm(m):
    import manifold3d as mf
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


def _mf(t: trimesh.Trimesh):
    import manifold3d as mf
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                               tri_verts=np.asarray(t.faces, np.uint32)))


def prism_z(poly: Polygon, z0: float, z1: float):
    """Plan polygon (with holes) extruded along z, as a manifold."""
    import manifold3d as mf
    rings = [np.asarray(poly.exterior.coords)[:-1]]
    if not poly.exterior.is_ccw:
        rings[0] = rings[0][::-1]
    for r in poly.interiors:
        c = np.asarray(r.coords)[:-1]
        rings.append(c[::-1] if r.is_ccw else c)
    cs = mf.CrossSection(rings, mf.FillRule.EvenOdd)
    return mf.Manifold.extrude(cs, z1 - z0).translate((0, 0, z0))


def prism_x(profile_yz: Polygon, x0: float, x1: float):
    """(y, z) profile extruded along x from x0 to x1, as a manifold."""
    import manifold3d as mf
    ring = np.asarray(profile_yz.exterior.coords)[:-1]
    if not profile_yz.exterior.is_ccw:
        ring = ring[::-1]
    m = mf.Manifold.extrude(mf.CrossSection([ring]), x1 - x0)  # along local z: (y, z, x)
    # local (a, b, c) = (y, z, x) -> world (x, y, z) = (c, a, b)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def today_full():
    from load import world
    tri = world("A. Handles-1/Tensioner-1")
    t = trimesh.Trimesh(tri.reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3), process=True)
    t.merge_vertices(digits_vertex=5)
    t.fix_normals()
    return t


def today_half():
    big = box(-300, Y_SYM, -150, 60)
    return _mf(today_full()) ^ prism_z(big, 0, 40)


def new_wing_half(nose_r=None, base=None):
    import wing_geom as W
    outline, slot = W.new_outline(nose_r)
    m = base if base is not None else today_half()
    keep = box(X_JOG[0], 0, X_JOG[1], Y_JOG_KEEP)
    region = box(-260, 17.0, -150, 60).difference(keep)
    m = m - prism_z(region, Z_WB - 0.5, Z_WT + 0.5)  # remove today's wing plate outside the joggle span (nothing of
    # today's part is above z 18.0 there; a cutter top flush with the wing top would leave a zero-thickness skin)
    plate = outline.difference(slot).intersection(region)
    return m + prism_z(plate, Z_WB, Z_WT)


def mass_g(m, mat="6061-T6"):
    return float(m.volume()) * RHO[mat]


def save(m, name):
    OUT.mkdir(parents=True, exist_ok=True)
    t = _tm(m)
    p = OUT / f"{name}.stl"
    t.export(p)
    return p, t


def main():
    t = today_full()
    print("today full: watertight", t.is_watertight, "volume", round(t.volume, 1), "mm3, mass 6061",
          round(t.volume * RHO["6061-T6"], 2), "g")
    h = today_half()
    p, th = save(h, "today_half")
    print("today half:", round(h.volume(), 1), "mm3", th.is_watertight, len(th.faces), "tris", p)
    nw = new_wing_half()
    p, tn = save(nw, "newwing_half")
    print("new wing half:", round(nw.volume(), 1), "mm3", tn.is_watertight, len(tn.faces), "tris", p)


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------------------------------ redesigned root


def _closing(poly, r):
    """Round the concave plan corners of poly with radius r (morphological closing)."""
    return poly.buffer(r, 128).buffer(-r, 128) if r > 0 else poly


def corner_fillet_yz(cy, cz, r, sy, sz, n=48):
    """(y, z) material of a concave fillet of radius r in the 90-degree corner (cy, cz): the r x r square on the air
    side minus the quarter disc centred at (cy + sy r, cz + sz r); (sy, sz) = direction of the air."""
    from shapely.geometry import Point
    oy, oz = cy + sy * r, cz + sz * r
    sq = Polygon([(cy, cz), (oy, cz), (oy, oz), (cy, oz)])
    return sq.difference(Point(oy, oz).buffer(r, 4 * n))


REAR_ANGLE = 70.654  # the wing's rear edge (TENS-OPT T2'), deg to x, through (-216.54, 17.03)


def _rear_x(y, shift=0.0):
    import math
    return -216.54 + (y - 17.03) / math.tan(math.radians(REAR_ANGLE)) + shift


def root_block(y0=13.9, y1=19.5, r_in=1.6, r_out=1.5, r_plan=1.5, r_wplan=1.5, x_front=-199.5, x_front_in=-201.0,
               base="new"):
    """Option O3, the solid root, machined lying flat (2.5D), as the material added to the part (it overlaps the part by
    EPS wherever they meet; no coincident faces):
    - top part, z 17.9..23 (the central plate carried out to y1 at full thickness over the root): plan from the
      plate's side y 10.5 to y1, rear face on the wing's rear-edge line (70.654 deg) continued down to y 10.5
      (x -218.83), front face x_front for y >= y0 and x_front_in below (inside the plate's own front edge);
    - lower part, z 12.9..18.0, y0 <= y <= y1, same rear line, front face x_front;
    - fillets: r_in along the lower part's inner face under the plate (milled from below), r_out along the top
      part's outer face and front face on the wing's top (milled from above); plan fillets r_plan where the rear
      face meets the plate's side (y 10.5), r_wplan where the lower part's front face meets the wing's inner edge."""
    import wing_geom as W
    ra = EPS  # the rear face EPS inside the wing's rear edge (towards +x)
    yin = 9.0
    top = Polygon([(_rear_x(yin, ra), yin), (x_front_in, yin), (x_front_in, y0), (x_front, y0), (x_front, y1),
                   (_rear_x(y1, ra), y1)])
    low = Polygon([(_rear_x(y0, ra), y0), (x_front, y0), (x_front, y1), (_rear_x(y1, ra), y1)])
    m = prism_z(top, Z_CB + EPS, Z_CT - EPS) + prism_z(low, Z_WB + EPS, Z_CB + 2 * EPS)
    # r_in: along the inner face y0, under the plate (air: y < y0, z < 17.9)
    f_in = corner_fillet_yz(y0, Z_CB + EPS, r_in, -1, -1)
    xa, xb = _rear_x(y0 - r_in, ra) - 1.0, x_front
    m = m + (prism_x(f_in, xa, xb) ^ prism_z(top, 0, 40))
    # r_out: along the outer face y1 and the front face x_front, on the wing's top (air: y > y1 / x > x_front, z > 18)
    wo = (W.new_outline()[0] if base == "new" else W.today_outline()[0]).buffer(-EPS, join_style=2)
    f_out = corner_fillet_yz(y1, Z_WT - EPS, r_out, +1, +1)
    s_y = prism_x(f_out, _rear_x(y1, ra) - 2.0, x_front + r_out + 0.5)
    f_fr = corner_fillet_yz(x_front, Z_WT - EPS, r_out, +1, +1)  # in (x, z): rotate a y-z profile into x-z
    s_x = prism_x(f_fr, 13.0, y1 + r_out + 0.5).transform(np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0]], float))
    mitre = Polygon([(x_front, y1), (x_front + 5, y1 + 5), (x_front - 30, y1 + 5), (x_front - 30, y1)])
    s_y = s_y ^ prism_z(mitre.union(box(x_front - 30, y1, x_front, y1 + 5)), 0, 40)
    s_x = s_x - prism_z(Polygon([(x_front, y1), (x_front + 5, y1 + 5), (x_front + 5, y1 + 30)]).buffer(0)
                        .union(Polygon([(x_front, y1), (x_front + 10, y1 + 10), (x_front + 10, y1 + 40),
                                        (x_front, y1 + 40)])), 0, 40)
    m = m + ((s_y + s_x) ^ prism_z(wo, 0, 40))
    # plan fillets
    rear_pc = Polygon([(-224.0, 0.55), (-224.0, 10.5 - EPS), (_rear_x(10.5, ra), 10.5 - EPS),
                       (_rear_x(y1, ra), y1), (-150, y1), (-150, 0.55)])
    piece = _closing(rear_pc, r_plan).difference(rear_pc).intersection(box(-224, 0, -210, 16))
    if not piece.is_empty:
        m = m + prism_z(piece.buffer(EPS, join_style=2).intersection(_closing(rear_pc, r_plan)), Z_CB + EPS, Z_CT - EPS)
    front_pc = low.union(wo.intersection(box(-216, 16.5, -190, 25)))
    piece = _closing(front_pc, r_wplan).difference(front_pc).intersection(box(x_front - 0.1, y0, x_front + 5, 17.5))
    if not piece.is_empty:
        m = m + prism_z(piece.buffer(EPS, join_style=2).intersection(_closing(front_pc, r_wplan)), Z_WB + EPS,
                        Z_WT - EPS)
    return m


def under_fill(y0=13.9, r_in=1.6, x_span=(-216.54, -199.5)):
    """Option O2 (the simple one): the S's underside filled from y0 out to the wing (bottom z 12.9), its top kept as
    drawn; the inner corner where the fill's face meets the S's underside rounded r_in (2D closing of the CAD's S
    section at x -208, constant along the joggle), extruded over the joggle span. Returned as the new material only,
    overlapping the part by EPS (no coincident faces)."""
    from load import world, section
    g = section(world("A. Handles-1/Tensioner-1"), -208.0, axis=0)
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    S = Polygon(g.exterior).intersection(box(8.0, Z_WB, 24.0, Z_CT))
    Si = S.buffer(-EPS, join_style=2)
    fill = box(y0, Z_WB, 21.5, 17.5)  # bottom on the wing's bottom plane, overlapping the wing to y 21.5
    C = _closing(Si.union(fill), r_in)
    new = C.difference(Si).intersection(box(y0 - r_in - 1.0, Z_WB, 21.5, Z_CB))
    new = max(getattr(new, "geoms", [new]), key=lambda q: q.area)
    m = prism_x(new.simplify(0.005), x_span[0] + EPS, x_span[1] - EPS)
    # plan clip: behind the wing's rear edge (the line at 70.654 deg through (-216.54, 17.03)), EPS inside it
    import math
    k = 1 / math.tan(math.radians(70.654))
    clip = Polygon([(-216.54 + EPS + k * (yy - 17.03), yy) for yy in (0.0, 40.0)] + [(-150, 40.0), (-150, 0.0)])
    return m ^ prism_z(clip, 0, 40)


def build(spec):
    """spec: {"base": "today" | "new", "root": None | dict (see root_block)}"""
    m = today_half() if spec.get("base", "today") == "today" else new_wing_half()
    if spec.get("root") is not None:
        m = m + root_block(base=spec.get("base", "today"), **spec["root"])
    if spec.get("fill") is not None:
        m = m + under_fill(**spec["fill"])
    return m


SPECS = {
    "today": {"base": "today"},
    "new": {"base": "new"},
    "O2": {"base": "new", "fill": {}},  # the S's underside filled from y 13.9, top kept
    "O3": {"base": "new", "root": {}},  # solid 2.5D root, defaults of root_block (outer face y 19.5)
    "O3w": {"base": "new", "root": {"y1": 21.0}},  # same, outer face y 21.0
}
