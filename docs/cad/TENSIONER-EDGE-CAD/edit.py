"""TENSIONER-EDGE-CAD: the hidden low rear edge of the Tensioner's rear corners becomes one smooth broken edge. Both hands. Nothing visible moves.

Part frame, mm: X forward, Y up (0 = the plate's top), Z sideways. Today the rib under the corner starts just beside the middle's rounded underside and leaves a
0.2 mm ledge at the corner's wall; the wall ends below in a sharp edge. In the dry fire's ringing both spots pass yield.

1. Boss_CornerRib, corrected at its two sketches (six dimensions, all named and there today): it starts further in under the middle, falls steeper towards the arm
   and climbs steeper forward, so it leaves the middle's underside without a ledge and stays clear of the body's plates. It is made shorter, so its top stays inside the plate.
2. Fillet_RibValley (Valley_R): the hollow line where the rib leaves the middle's underside. A ball end mill leaves a round there anyway.
3. Chamfer_LowRear (LowEdge_W x LowEdge_A): the low edge of the corner's wall, from the middle to the arm. It stops short of his own Chamfer1 and does not touch it.
Order matters: with the ledge or the sharp hollow still there, SolidWorks refuses a chamfer along this edge.

For tools/cad_rehearse.py: opens nothing but the part, saves nothing itself. Runs unchanged on his file."""
import math

EDITS = ["Components/Tensioner.SLDPRT"]
NEEDS = []
V_START = 28532.888
V_END = 28526.920
DIMS = [("Block_Z@Sketch_CornerRib", 10.55, 9.55), ("Slope_A@Sketch_CornerRib", 116.5, 135.0), ("Rib_R@Sketch_CornerRib", 4.0, 5.5),
        ("Rib_Y@Sketch_CornerRib", 6.65, 6.0), ("Climb_A@Sketch_RibDirection", 19.5, 28.0), ("Rib_L@Boss_CornerRib", 14.0, 10.5)]
VALLEY_R = 3.0
EDGE_W = 1.3
EDGE_A = 45.0
CORNER = (21.783, 17.55, 8.0)                      # the rear corner's wall: axis X, |Z|, radius
KEEP_OUT = (20.6, 37.5, -14.01, -4.5, 6.5, 19.0)   # only here, all of it under the plate, may corner points of the solid change: X from, to, Y from, to, |Z| from, to
RIB = ("Boss_CornerRib", "Mirror1")
MIDDLE = "Boss-Extrude1"


def ends(e):
    p = cast(e.GetCurveParams3(), "ICurveParamData")
    return [[v * 1e3 for v in q] for q in (p.StartPoint, p.EndPoint)]


def edge_list(d):
    """(edge, its two ends, its two faces, the features that made them)."""
    out = []
    for e in cast(bodies(d)[0], "IBody2").GetEdges():
        e = cast(e, "IEdge")
        fs = [cast(f, "IFace2") for f in e.GetTwoAdjacentFaces2() if f is not None]
        if len(fs) == 2:
            out.append((e, ends(e), fs, [cast(f.GetFeature(), "IFeature").Name for f in fs]))
    return out


def corner_wall(f):
    s = cast(f.GetSurface(), "ISurface")
    if not s.IsCylinder():
        return False
    p = s.CylinderParams
    return abs(abs(p[4]) - 1) < 1e-6 and abs(p[6] * 1e3 - CORNER[2]) < 1e-3 and abs(p[0] * 1e3 - CORNER[0]) < 0.01 and abs(abs(p[2] * 1e3) - CORNER[1]) < 0.01


def pick(d, es):
    d.ClearSelection2(True)
    for e in es:
        assert cast(e, "IEntity").Select4(True, None), "edge not selected"


def sides(rows):
    return [sum(1 for r in rows if s * r[1][0][2] > 0) for s in (1, -1)]


def valley(d):
    """The hollow line between the middle's rounded underside and the rib, from the corner's wall forward: one edge a side."""
    out = []
    for r in edge_list(d):
        x = sorted(p[0] for p in r[1])
        if MIDDLE in r[3] and any(n in RIB for n in r[3]) and 24.8 < x[0] < 25.75 < x[1] < 31.0 and min(p[1] for p in r[1]) < -6.0 \
                and all(8.5 < abs(p[2]) < 11.0 for p in r[1]):
            out.append(r)
    assert sides(out) == [1, 1], ("hollow line", [r[1] for r in out])
    return [r[0] for r in out]


def low_edge(d):
    """The corner wall's low edge from the middle's underside to the arm; not the wall's upright side, not the round where his own chamfer begins."""
    out = []
    for r in edge_list(d):
        w = [corner_wall(f) for f in r[2]]
        if w[0] == w[1]:
            continue
        other = r[3][1] if w[0] else r[3][0]
        (a, b) = r[1]
        if (a[1] + b[1]) / 2 < -4.6 and max(a[0], b[0]) > 23.05 and abs(a[1] - b[1]) < 11 and other not in ("Fillet13", "Boss-Extrude4", "Fillet22", "Chamfer1"):
            out.append(r)
    assert sides(out) == [5, 5], ("low edge", [(r[1], r[3]) for r in out])
    return [r[0] for r in out]


def name_dims(d, f, want):
    """Give the feature's own dimensions their names: {name: (value, is it an angle)}."""
    dd = f.GetFirstDisplayDimension()
    left = dict(want)
    while dd is not None:
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        ang = m.GetType() == 1
        v = math.degrees(m.SystemValue) if ang else m.SystemValue * 1e3
        for k, (x, a) in list(left.items()):
            if a == ang and abs(v - x) < 1e-6:
                m.Name = k
                del left[k]
                break
        dd = f.GetNextDisplayDimension(dd)
    assert not left, ("dimensions not found", left)


def points(d):
    return [tuple(v * 1e3 for v in cast(v, "IVertex").GetPoint()) for v in cast(bodies(d)[0], "IBody2").GetVertices()]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - V_START) < 0.01, ("volume at the start", v0)
    assert len(bodies(d)) == 1
    box0, was = [round(v * 1e3, 4) for v in as_specific(d).GetPartBox(True)], points(d)
    n0 = [f.Name for f in features(d)]
    for k, old, new in DIMS:
        q = dim(d, k)
        have = q["value_deg"] if "_A@" in k else q["value_mm"]
        assert abs(have - old) < 1e-6, (k, have)
    with quiet():
        for k, old, new in DIMS:
            set_dim(d, k, **{"value_deg" if "_A@" in k else "value_mm": new})
        assert not whats_wrong(d), whats_wrong(d)
        man = cast(d.FeatureManager, "IFeatureManager")
        pick(d, valley(d))
        f = man.FeatureFillet3(195, VALLEY_R / 1e3, 0, 0, 0, 0, 0, None, None, None, None, None, None, None)
        assert f is not None, "round in the hollow refused"
        f = cast(f, "IFeature")
        f.Name = "Fillet_RibValley"
        name_dims(d, f, {"Valley_R": (VALLEY_R, False)})
        pick(d, low_edge(d))
        f = man.InsertFeatureChamfer(0, 1, EDGE_W / 1e3, math.radians(EDGE_A), 0, 0, 0, 0)
        assert f is not None, "chamfer refused"
        f = cast(f, "IFeature")
        f.Name = "Chamfer_LowRear"
        name_dims(d, f, {"LowEdge_W": (EDGE_W, False), "LowEdge_A": (EDGE_A, True)})
        d.ClearSelection2(True)
        d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    v1 = mass(d)["volume_mm3"]
    now = points(d)
    assert len(bodies(d)) == 1
    assert [round(v * 1e3, 4) for v in as_specific(d).GetPartBox(True)] == box0, "outer size changed"
    x0, x1, y0, y1, z0, z1 = KEEP_OUT
    moved = [p for a, b in ((was, now), (now, was)) for p in a if min(math.dist(p, q) for q in b) > 2e-3]
    far = [p for p in moved if not (x0 < p[0] < x1 and y0 < p[1] < y1 and z0 < abs(p[2]) < z1)]
    assert not far, ("changed outside the hidden corner", far[:6])
    high = [p for p in moved if p[1] > -4.0]
    new = [f.Name for f in features(d)]
    assert [n for n in new if n not in n0] == ["Fillet_RibValley", "Chamfer_LowRear"] and [n for n in n0 if n not in new] == [], "feature tree"
    assert abs(sum(1 if p[2] > 0 else -1 for p in moved)) == 0, "the two hands differ"
    if V_END:
        assert abs(v1 - V_END) < 0.05, ("volume at the end", v1)
    return {"volume_mm3": [v0, v1], "dims": {k: [a, b] for k, a, b in DIMS}, "corner_points_moved": len(moved), "highest_y_changed": max(p[1] for p in moved), "moved_above_-4": high[:4]}
