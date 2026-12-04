"""TENS-ROOT: the redesigned Tensioner (half model, +Y wing) as an exact OpenCASCADE solid in gmsh, for the FE.

Why a second geometry path: the mesh-boolean path (`geom.py`, manifold3d on the CAD export's triangles) gave sliver
and zero-area triangles where the solid root meets the wing's edges and the r_out fillet runs out; gmsh could not
reparametrise them, or meshed them into 1e-10 mm3 tets that stalled the solver (O4, O4w, O5; 12-04). The redesigned
part is 2.5D (machined lying flat), so it is built here from plan polygons extruded along z, fused, with the two
horizontal fillets made by OCC itself. Today's part is used only through its plan slices away from the root:

- plate: today's slice at z 20.45 (central plate, z 17.9..23, holes included), with today's S-root bump outboard of
  y 10.5 over the root span removed (the new block replaces it);
- rear block: today's slice at z 15.5 behind x -219 (z 13.5..17.9, riser holes included), and the M4x30 cross hole
  (Ø4.08 along y at x -226.39, z 17.67) cut through it;
- wing: TENS-OPT's force-line outline T2' minus the dog-leg slot (wing_geom.new_outline), z 12.9..18.0;
- solid root (`root` parameters): top block z 17.9..23 and lower block z 12.9..18 between the wing's rear-edge line
  and its inner-edge line (exact hull edges), as geom.root_block2 (O4); plan concave corners rounded r_plan;
  r_in along the lower block's inner face y0 under the plate, r_out along the block's outer face y1 on the wing top.

Chamfers (1 x 45 on the wing edges) are not modelled (as TENS-OPT's FE). Frame B, mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))

Z_WB, Z_WT, Z_CB, Z_CT, Z_RB = 12.9, 18.0, 17.9, 23.0, 13.5
Y_SYM = -0.05
X_HOLE, Z_HOLE, R_HOLE = -226.387, 17.668, 2.04  # M4x30 cross hole (measured on the CAD slices: r 2.03-2.04)

QS, EXTRA = 16, 0.9  # plan-arc facets per quarter; lower plan corner radius = r_in + EXTRA
# x_ti / y_ti: the top block's front stays behind x -201.2 up to y 13.0 (the slider out-plate, y <= 12.5, rises to
# z 18.05 in front of x -200.7: 0.5 mm clear), then runs straight to the inner-edge line at y_join, where the 31 deg
# concave turn is rounded r_front; r_rear: the concave plan corner where the block's rear face meets the plate side
# y 10.5 (the handle cheek, x <= -220.89 at y <= 12.47, caps it at R2.0 with 0.6 mm clear); x_low: the lower block's
# front face, 2 mm behind the top block's front at y0 so the r_in fillet has a 2 mm plate ledge to run on (and 3.7 mm
# clear of the M3x35 cross screw head, x >= -197.83 at y <= 15.4)
DEFAULT = dict(y0=13.9, y1=19.5, r_in=1.6, r_out=1.5, r_plan=1.5, yin=9.0, x_ti=-201.2, y_ti=13.0, y_join=15.5,
               r_front=3.0, r_rear=2.0, x_low=-201.5, x_rear=None, nose_r=None, leg_len=None, r_low=None,
               r_cvx=0.0)
# TENS-ROOT2: nose_r may be a triple (R about F, C, L: the nose grown locally), leg_len the take-up leg length,
# r_low the lower layer's concave plan corner radius (default r_in + EXTRA), r_cvx the lower block's convex plan
# corner (x_low, y0) rounded (0: sharp), so the r_in fillet chain under the plate is tangent-continuous


def _slice(z):
    import geom as G
    h = G.today_half()
    tot = None
    for r in h.slice(z).to_polygons():
        q = Polygon(np.asarray(r)).buffer(0)
        tot = q if tot is None else tot.symmetric_difference(q)
    return tot


_CACHE = {}


def today_plans():
    if not _CACHE:
        plate = _slice(20.45).simplify(0.01)
        # today's S bump outboard of the plate side (y 10.5) over the root span goes: the new block replaces it
        # (and the plate outboard of y 9 in front of the wing's rear-edge line: the block's front takes over there)
        import geom as G
        cut = box(-224.0, 10.5, -195.0, 30.0).union(
            Polygon([(G._rear_x(9.0), 9.0), (-195.0, 9.0), (-195.0, 30.0), (G._rear_x(30.0), 30.0)]))
        plate = plate.difference(cut)
        plate = max(getattr(plate, "geoms", [plate]), key=lambda g: g.area)
        rb = _slice(15.5).intersection(box(-260.0, -1.0, -219.0, 10.6)).simplify(0.01)
        rb = max(getattr(rb, "geoms", [rb]), key=lambda g: g.area)
        _CACHE.update(plate=plate, rear_block=rb)
    return _CACHE


def _closing_local(poly, r, where):
    """Round the concave plan corners of poly inside `where` with radius r."""
    if r <= 0:
        return poly
    c = poly.buffer(r, QS).buffer(-r, QS)  # QS facets per quarter (fine arcs left 0.02 mm edges: sliver tets)
    return poly.union(c.difference(poly).intersection(where)).buffer(0)


def _plate_front_x(y):
    from shapely.geometry import LineString
    pl = _slice(20.45).simplify(0.01)
    ix = pl.exterior.intersection(LineString([(-205.0, y), (-195.0, y)]))
    return max(g.x for g in getattr(ix, "geoms", [ix]))


def root_plans(y0, y1, r_plan, yin, x_ti, y_ti, y_join, x_low, x_rear, nose_r=None, leg_len=None, **_):
    import geom as G
    import wing_geom as W
    if isinstance(nose_r, list):
        nose_r = tuple(nose_r)
    if (G.NOSE_R, G.LEG_LEN) != (nose_r, leg_len):  # the block's rear / inner faces follow the outline's edges
        G.NOSE_R, G.LEG_LEN = nose_r, leg_len
        G._EDGES.clear()
    fr = G._inner_x
    if x_rear is None:
        rear_top = [(G._rear_x(y1), y1), (G._rear_x(yin), yin)]
        rear_low = [(G._rear_x(y1), y1), (G._rear_x(y0), y0)]
    else:
        rear_top = [(x_rear, y1), (x_rear, 13.0), (-220.35, 13.0), (-220.35, yin)]
        rear_low = [(x_rear, y1), (x_rear, y0)]
    top = Polygon([(_plate_front_x(yin), yin), (x_ti, y_ti), (fr(y_join), y_join), (fr(y1), y1)] + rear_top)
    low = Polygon([(x_low, y0), (x_low, 17.03), (fr(17.03), 17.03), (fr(y1), y1)] + rear_low)
    wing, slot = W.new_outline(nose_r, leg_len)
    wing = wing.difference(slot)
    if x_rear is not None:  # the wing's rear edge redrawn from the block's rear corner, tangent to the nose about L
        from shapely.geometry import MultiPoint, Point
        circ = np.asarray(Point(W.L).buffer(nose_r or W.NOSE, 256).exterior.coords)
        ext = MultiPoint(list(map(tuple, circ)) + [(x_rear, y1), (x_rear, y1 - 0.5)]).convex_hull
        wing = wing.union(ext.intersection(box(-260, y1 - 0.5, -150, 60)).difference(slot))
    return top, low, wing


def plans(p=None):
    """The three plan layers: upper (z 17.9..23), lower (z 12.9..18.0), rear block (z 13.5..17.9)."""
    p = {**DEFAULT, **(p or {})}
    t = today_plans()
    top, low, wing = root_plans(**p)
    near = box(-224.0, 8.0, -190.0, 30.0)
    import geom as G
    upper = unary_union([t["plate"], top])
    upper = _closing_local(upper, p["r_front"], box(-202.0, 13.0, -194.0, 18.0))
    upper = _closing_local(upper, p["r_rear"], box(-222.0, 10.4, -217.0, 13.0))
    upper = _closing_local(upper, p["r_plan"], near)
    # the lower layer's plan corner at (x_low, 17.03) is rounded larger than r_in (OCC cannot fillet an edge chain
    # round a plan arc tighter than the fillet, and a near-equal one leaves tiny tangent arcs)
    lower = _closing_local(unary_union([wing, low]), p["r_low"] or max(p["r_plan"], 1.1, p["r_in"] + EXTRA), near)
    if p["r_cvx"] > 0:  # convex plan corner of the lower block at (x_low, y0) rounded: opening, local
        r = p["r_cvx"]
        where = box(p["x_low"] - 3 * r, p["y0"] - 1.0, p["x_low"] + 1.0, p["y0"] + 3 * r)
        lower = lower.difference(lower.intersection(where).difference(lower.buffer(-r, QS).buffer(r, QS))).buffer(0)
    upper = max(getattr(upper, "geoms", [upper]), key=lambda g: g.area)
    lower = max(getattr(lower, "geoms", [lower]), key=lambda g: g.area)
    return dict(upper=upper, lower=lower, rear_block=t["rear_block"]), p


def _occ_prism(poly, z0, z1):
    import gmsh
    occ = gmsh.model.occ

    def loop(coords):
        c = np.asarray(coords)[:-1]
        keep = [0]
        for i in range(1, len(c)):  # drop near-duplicate points (OCC dislikes sub-micron edges)
            if np.hypot(*(c[i] - c[keep[-1]])) > 2e-3:
                keep.append(i)
        if np.hypot(*(c[keep[-1]] - c[keep[0]])) <= 2e-3:
            keep.pop()
        pts = [occ.addPoint(float(c[i, 0]), float(c[i, 1]), z0) for i in keep]
        lines = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        return occ.addCurveLoop(lines)
    def prism(coords, za, zb):
        s = occ.addPlaneSurface([loop(coords)])
        occ.translate([(2, s)], 0, 0, za - z0)
        return [e for e in occ.extrude([(2, s)], 0, 0, zb - za) if e[0] == 3]
    body = prism(poly.exterior.coords, z0, z1)
    if poly.interiors:  # holes cut as prisms (OCC added a hole's area when given as an inner curve loop)
        tools = []
        for r in poly.interiors:
            tools += prism(r.coords, z0 - 0.5, z1 + 0.5)
        body, _ = occ.cut(body, tools)
    return body


def build_occ(p=None):
    """Builds the half part in the current gmsh model; returns the volume dimtags and the parameters used."""
    import gmsh
    occ = gmsh.model.occ
    pl, p = plans(p)
    ext = lambda q: Polygon(q.exterior)
    v_up = _occ_prism(ext(pl["upper"]), Z_CB, Z_CT)
    v_lo = _occ_prism(ext(pl["lower"]), Z_WB, Z_WT)
    v_rb = _occ_prism(ext(pl["rear_block"]), Z_RB, Z_CB + 0.05)
    out, _ = occ.fuse(v_up, v_lo + v_rb)
    occ.synchronize()
    # every hole (riser and plate screw holes, the knob slot) cut once through the whole stack after the fuse: cut per
    # layer, the same hole from two slices left micron slivers at the layer joint (1e-14 mm3 tets)
    holes = unary_union([Polygon(r) for q in pl.values() for r in q.interiors])
    tools = []
    for h in getattr(holes, "geoms", [holes]):
        tools += _occ_prism(Polygon(h.exterior), Z_WB - 1.0, Z_CT + 1.0)
    out, _ = occ.cut(out, tools)
    occ.synchronize()
    # M4x30 cross hole along y
    cyl = occ.addCylinder(X_HOLE, -1.0, Z_HOLE, 0, 13.0, 0, R_HOLE)
    out, _ = occ.cut(out, [(3, cyl)])
    occ.synchronize()
    vol = out
    # r_in: the chain of concave edges where the lower block (inner face y0, front face x_low, the wing's root-line
    # face y 17.03 under the plate) meets the plate underside z 17.9; the plate's own convex front edge excluded
    from shapely.geometry import Point
    lb = pl["lower"].exterior

    def on_lower(e):  # edge midpoint on the lower layer's outline (the upper layer's convex front edges excluded)
        b = gmsh.model.getBoundingBox(*e)
        return lb.distance(Point(0.5 * (b[0] + b[3]), 0.5 * (b[1] + b[4]))) < 0.01
    ed = [e for e in gmsh.model.getEntitiesInBoundingBox(-218.5, p["y0"] - 0.1, Z_CB - 1e-3, -195.0, 17.2, Z_CB + 1e-3, 1)
          if on_lower(e)]
    if p["r_in"] > 0:
        vol = occ.fillet([v[1] for v in vol], [e[1] for e in ed], [p["r_in"]], removeVolume=True)
        occ.synchronize()
    # r_out: the block's outer face y1 on the wing top z 18.0
    ed = gmsh.model.getEntitiesInBoundingBox(-230.0, p["y1"] - 1e-3, Z_WT - 1e-2, -190.0, p["y1"] + 1e-3, Z_WT + 1e-2, 1)
    if p["r_out"] > 0:
        if not ed:
            raise RuntimeError("r_out edge not found")
        vol = occ.fillet([v[1] for v in vol], [e[1] for e in ed], [p["r_out"]], removeVolume=True)
        occ.synchronize()
    return vol, p


def mass_g(p=None, rho=2.70e-3):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("m")
    vol, _ = build_occ(p)
    v = sum(gmsh.model.occ.getMass(*e) for e in vol)
    gmsh.finalize()
    return v * rho, v


if __name__ == "__main__":
    for k, prm in (("O4", {}), ("O4w", {"y1": 21.0}), ("O5", {"x_rear": -222.4, "r_plan": 1.1})):
        print(k, [round(x, 2) for x in mass_g(prm)])
