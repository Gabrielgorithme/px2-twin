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
FLUSH = 0.0  # O4/O5: block front/rear faces and the r_out fillet ends flush with the wing's edge faces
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
    """Plan polygon (with holes; a MultiPolygon piece by piece) extruded along z, as a manifold."""
    import manifold3d as mf
    if hasattr(poly, "geoms"):
        parts = [prism_z(g, z0, z1) for g in poly.geoms if g.area > 1e-6]
        out = parts[0]
        for q in parts[1:]:
            out = out + q
        return out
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


def new_wing_half(nose_r=None, base=None, outline=None):
    import wing_geom as W
    o0, slot = W.new_outline(nose_r)
    outline = o0 if outline is None else outline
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


def _edge(kind):
    """The force-line outline's rear / inner edge as the exact hull segment (a, b) of wing_geom.new_outline (the
    rounded angles REAR_ANGLE / INNER_ANGLE differ from it by microns, which left sliver faces in the booleans)."""
    import wing_geom as W
    c = np.asarray(W.new_outline(NOSE_R, LEG_LEN)[0].exterior.coords)
    tgt = (-216.54, 17.03) if kind == "rear" else (-195.50, 17.03)
    for i in range(len(c) - 1):
        a, b = c[i], c[i + 1]
        if np.hypot(*(b - a)) < 5.0:
            continue
        for p, q in ((a, b), (b, a)):
            if np.hypot(p[0] - tgt[0], p[1] - tgt[1]) < 0.01 and q[1] > p[1] + 5:
                return p, q
    raise ValueError(kind)


_EDGES = {}
NOSE_R = None  # wing nose radius about the slot centre line (None: TENS-OPT's R7.45); geom_occ sets it per build
LEG_LEN = None  # take-up leg length (None: TENS-OPT's 5.0); geom_occ sets it per build (TENS-ROOT2)


def _edge_x(kind, y):
    if kind not in _EDGES:
        _EDGES[kind] = _edge(kind)
    p, q = _EDGES[kind]
    return p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1])


def _rear_x(y, shift=0.0):
    return _edge_x("rear", y) + shift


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
    if spec.get("root2") is not None:
        return build2(spec)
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


INNER_ANGLE = 55.761  # the wing's inner edge (TENS-OPT T2'), deg to x, through (-195.50, 17.03)


def _inner_x(y):
    return _edge_x("inner", y)


def rounded_box(lo, hi, r, n=24):
    """Axis-aligned box lo..hi with every edge and corner rounded r: the convex hull of 8 spheres (n-gon)."""
    import manifold3d as mf
    sph = mf.Manifold.sphere(r, 4 * n)
    pts = []
    v = np.asarray(sph.to_mesh().vert_properties)[:, :3]
    for x in (lo[0] + r, hi[0] - r):
        for y in (lo[1] + r, hi[1] - r):
            for z in (lo[2] + r, hi[2] - r):
                pts.append(v + [x, y, z])
    return mf.Manifold.hull_points(np.vstack(pts).astype(np.float32))


def root_block2(y0=13.9, y1=19.5, r_in=1.6, r_out=1.5, r_plan=1.5, x_low=-199.5, yin=9.0, x_ti=-200.6, x_rear=None,
                nose_L=None):
    """Option O4, the solid root without a front notch (O3's block front face made a re-entrant plan corner with the
    wing's inner edge at (-199.5, 17.03): 1059 MPa per kN there at (c), L0). Machined lying flat (2.5D):
    - top part, z 17.9..23 (the central plate carried out to y1 at full thickness): rear face on the wing's rear-edge
      line (70.654 deg), front face on the wing's INNER-EDGE line (55.761 deg through (-195.50, 17.03)) continued
      down to yin: the inner edge runs straight from the wing into the block, flush from z 12.9 to 23;
    - lower part, z 12.9..18, y0..y1 between the same lines, cut back to x_low below y 17.03 (behind the M3x35 cross
      screw's head, which reaches x -197.83 at y <= 15.4, z 11.6..17.1);
    - the lower part's inner face y0, its front face x_low and the wing's root-line face y 17.03 meet the top part's
      underside z 17.9 with r_in (one rounded cutter each: from below, corner-radius end mill), the plan corner
      (x_low, 17.03) r_in too; r_out along the top part's outer face y1 on the wing top (from above); r_plan where the
      rear face meets the plate side y 10.5."""
    import wing_geom as W
    from shapely.geometry import Point
    ra = FLUSH  # block faces flush with the wing's edges (an EPS step there left micron slivers that stalled CG)
    fr = lambda y: _inner_x(y) - FLUSH
    rr = (lambda y, a=0.0: _rear_x(y, a)) if x_rear is None else (lambda y, a=0.0: x_rear + a)
    # front: behind x_ti below y 13.0 (the slider out-plate, y <= 12.5, curves up from z 17.6 in front of x -200.7),
    # a straight transition to the inner-edge line at y 15.0, then the line; the one concave plan corner rounded r_plan
    # below y 12.0 the block front stays just behind today's central-plate front edge (x -201.5 at y 9, -200.0 at
    # y 12, z 21), so the block adds nothing there and leaves no step
    if x_rear is None:
        rear = [(rr(y1, ra), y1)]
        x_tail = rr(yin, ra)
    else:
        # rear face at x_rear for y >= 13.0 (the space behind the S, between the handle cheek, which reaches x -220.89
        # only at y <= 12.47, and the M4x30 head at x <= -222.9); below y 13.0 the rear stays at -220.35 (0.54 from
        # the cheek); the step's inner corner rounded r_plan by the closing below
        rear = [(x_rear, y1), (x_rear, 13.0), (-220.35, 13.0)]
        x_tail = -220.35
    top = Polygon([(x_tail, yin), (-202.0, yin), (x_ti, 12.0), (x_ti, 13.0), (fr(15.0), 15.0), (fr(y1), y1)] + rear)
    top = _closing(top, r_plan)
    blk = prism_z(top, Z_WB, Z_CT)  # flush with the wing bottom and the plate top (no 0.05 mm steps)
    zc = Z_CB + EPS
    c2 = rounded_box((-262.0, -12.0, -2.0), (-148.0, y0, zc), r_in)  # inner face y0
    c1 = rounded_box((x_low, -12.0, -2.0), (-148.0, 17.03 + EPS, zc), r_in)  # front x_low, root line, corner
    blk = blk - c2 - c1
    wo = W.new_outline()[0]
    if x_rear is not None:
        # the wing's rear edge redrawn: tangent from the block's rear corner (x_rear, y1) to the nose arc about L
        from shapely.geometry import MultiPoint
        circ = np.asarray(Point(W.L).buffer(nose_L or W.NOSE, 256).exterior.coords)
        ext = MultiPoint(list(map(tuple, circ)) + [(x_rear, y1), (x_rear, y1 - 0.5)]).convex_hull
        wo = wo.union(ext.intersection(box(-260, y1 - 0.5, -150, 60)))
    m = new_wing_half(outline=wo) + blk
    wo = wo.buffer(-FLUSH, join_style=2) if FLUSH else wo
    f_out = corner_fillet_yz(y1, Z_WT - EPS, r_out, +1, +1)
    s_y = prism_x(f_out, rr(y1, ra) - 2.0, fr(y1) + 2.0)
    clip = Polygon([(rr(y1 - 1, ra) - 6, y1 - 1), (fr(y1 - 1), y1 - 1), (fr(y1 + r_out + 1), y1 + r_out + 1),
                    (rr(y1 + r_out + 1, ra) - 6, y1 + r_out + 1)])
    m = m + (s_y ^ prism_z(wo.intersection(clip), 0, 40))
    rear_pc = Polygon([(-224.0, 0.55), (-224.0, 10.5 - EPS), (rr(10.5, ra), 10.5 - EPS),
                       (rr(y1, ra), y1), (-150, y1), (-150, 0.55)])
    piece = _closing(rear_pc, r_plan).difference(rear_pc).intersection(box(-224, 0, -210, 16))
    if x_rear is None and not piece.is_empty:
        m = m + prism_z(piece.buffer(EPS, join_style=2).intersection(_closing(rear_pc, r_plan)), Z_CB + EPS, Z_CT - EPS)
    return m


def build2(spec):
    return root_block2(**spec.get("root2", {}))


SPECS.update({
    "O4": {"base": "new", "root2": {}},
    "O4w": {"base": "new", "root2": {"y1": 21.0}},
    "O5": {"base": "new", "root2": {"x_rear": -222.4, "r_plan": 1.1}},
})
