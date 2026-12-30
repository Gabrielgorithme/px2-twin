"""RISER-CORNER-CAD: the inside corner of the riser's window nearest the body goes from R3 to R6, on both halves.

Both halves are drawn in RiserStock (RiserLeft is a copy of its body, RiserRight the same body mirrored), and all window corners share one size there:
Sketch4, D1 = 3 on Arc33, handed on arc to arc by "equal" relations. Arc36 is the corner by the body, between Line50 (the rib) and Line52 (the window's floor).
The edit takes Arc36 out of that chain (Arc35 = Arc37 closes it again) and gives it its own dimension, BodyCorner_R = 6.0. The rib's direction hung on that
corner as well: "Line42 = Line52", the straight floors of two windows equally long, so a larger corner turned the rib by 3 degrees and pulled five other windows along
(seen on the copy). So that relation now holds a construction line and a construction circle that stand where the corner stood, with the size all others share: the same
sketch as before underneath, and D1 still drives everything it drove (an angle dimension on the rib instead broke at D1 = 3.5). No feature is added or removed:
Cut-Extrude1 cuts the window from that sketch, Chamfer10 and Fillet22 (the 1 mm edges) run along the new arc, and Fillet18, the R6 clearance over the
handle's nose, comes before the cut in the tree, so the added metal is already cleared.
The window's upper edge break (Chamfer10, picked on the rib's wall) never came out at its nominal 1.0: SolidWorks works it out from that wall's curved upper
edge, which the larger corner makes a little shorter. It goes from 0.81 x 0.91 to 0.73 x 0.87 all round this one window. Picking another wall gives 1.0 x 1.0, a larger change: left alone.
Sketch4 also holds one loose point that belongs to nothing (no line, no relation): it is put on the post's axis, so that the sketch ends fully defined.

Frame: RiserStock's own, mm. For tools/cad_rehearse.py: opens, rebuilds, saves and closes nothing itself beyond the three files. Runs unchanged on his files."""
import math

EDITS = ["Components/RiserStock.SLDPRT", "Components/RiserLeft.SLDPRT", "Components/RiserRight.SLDPRT"]
NEEDS = []
SKETCH = "Sketch4"
CORNER = "Arc36"
RIB = "Line50"
FLOOR = "Line52"
OTHER_FLOOR = "Line42"                 # the next window's floor, tied to FLOOR by "equal"
BEFORE = "Arc35"
NEXT = "Arc37"
TINY = 1e-5                            # mm
OLD_R = 3.0
NEW_R = 6.0
NAME = "BodyCorner_R"
POST_RING = "Arc49"
CENTRE_OLD = (10.7864, -25.7)
VOLUME_START = {"RiserStock": 34400.608, "RiserLeft": 34400.608, "RiserRight": 34400.920}
VOLUME_ADDED = (152.0, 156.0)          # rehearsed: 153.95 (Right 153.90): 15.3 mm2 more in the corner x about 9.8 of wall height, and 5 at the window's upper rim
RIM = 0.25                             # further out only corner points on this window's upper edge break may differ, by less than this (0.14 where it runs out over the round of the web)
RIM_BOX = (5.0, 31.2, -64.6, -16.0, 2.9)     # that edge break: x from, to, y from, to, z from
REACH = 13.0                           # no corner point of the solid further than this from the old one may change (tangent points sit 9.4 from the walls' crossing)


def outline(d):
    """Sketch4 in part mm: {name: (radius, end points)}, and its status (3 = fully defined)."""
    sk = cast(feature(d, SKETCH).GetSpecificFeature2(), "ISketch")
    out = {}
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if g.GetType() == 1:
            a = cast(g, "ISketchArc")
            pts = [cast(p, "ISketchPoint") for p in (a.GetStartPoint2(), a.GetEndPoint2(), a.GetCenterPoint2())]
            r = a.GetRadius() * 1e3
        else:
            a = cast(g, "ISketchLine")
            pts = [cast(p, "ISketchPoint") for p in (a.GetStartPoint2(), a.GetEndPoint2())]
            r = 0.0
        out[g.GetName()] = (r, [(p.X * 1e3, -p.Y * 1e3) for p in pts])
    return out, sk.GetConstrainedStatus()


def solid(d):
    """Corner points of the solid, faces, volume."""
    bs = bodies(d)
    assert len(bs) == 1, (d.GetTitle(), "bodies", len(bs))
    pts = [tuple(v * 1e3 for v in cast(v, "IVertex").GetPoint()) for v in bs[0].GetVertices()]
    return pts, bs[0].GetFaceCount(), bs[0].GetMassProperties(1)[3] * 1e9


def fresh(a, b, tol=2e-3):
    """Points of a that b does not have."""
    return [p for p in a if min(math.dist(p, q) for q in b) > tol]


def names(d):
    return [(f.Name, f.GetTypeName2(), bool(f.IsSuppressed())) for f in features(d)]


def all_dims(d):
    out = {}
    for f in features(d):
        dd = f.GetFirstDisplayDimension()
        while dd is not None:
            m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            out[m.FullName] = round(m.SystemValue, 9)
            dd = f.GetNextDisplayDimension(dd)
    return out


def pick(d, *things):
    d.ClearSelection2(True)
    for i, t in enumerate(things):
        assert t.Select4(i > 0, None), "not selected"


def regroup(d):
    """In Sketch4: the corner leaves the chain of equal radii, its two neighbours are tied to each other, the loose point goes on the post's axis."""
    d.ClearSelection2(True)
    assert feature(d, SKETCH).Select2(False, 0)
    d.EditSketch()
    try:
        sk = cast(cast(d.SketchManager, "ISketchManager").ActiveSketch, "ISketch")
        seg = {}
        for g in sk.GetSketchSegments():
            g = cast(g, "ISketchSegment")
            seg[g.GetName()] = g
        chain = [cast(r, "ISketchRelation") for r in seg[CORNER].GetRelations()]
        chain = [r for r in chain if r.GetRelationType() == 14]
        assert len(chain) == 2, ("equal relations on the corner", len(chain))
        tied = sorted(n for r in chain for n in [cast(e, "ISketchSegment").GetName() for e in r.GetEntities()] if n != CORNER)
        assert tied == sorted((BEFORE, NEXT)), tied
        floors = [cast(r, "ISketchRelation") for r in seg[FLOOR].GetRelations()]
        floors = [r for r in floors if r.GetRelationType() == 14]
        assert len(floors) == 1 and sorted(cast(e, "ISketchSegment").GetName() for e in floors[0].GetEntities()) == sorted((FLOOR, OTHER_FLOOR)), "equal floors"
        man = cast(sk.RelationManager, "ISketchRelationManager")
        for r in chain + floors:
            assert man.DeleteRelation(r), "equal relation not removed"
        pick(d, seg[BEFORE], seg[NEXT])
        d.SketchAddConstraints("sgSAMELENGTH")
        loose = [cast(p, "ISketchPoint") for p in sk.GetSketchPoints2()]
        loose = [p for p in loose if p.Type == 1 and not (p.GetRelations() or ())]
        assert len(loose) == 1, ("loose points", len(loose))
        ring = [g for g in seg.values() if g.ConstructionGeometry and g.GetType() == 1]
        assert len(ring) == 1, "post circle"
        pick(d, loose[0], cast(cast(ring[0], "ISketchArc").GetCenterPoint2(), "ISketchPoint"))
        d.SketchAddConstraints("sgCOINCIDENT")
        d.ClearSelection2(True)
    finally:
        cast(d.SketchManager, "ISketchManager").InsertSketch(True)


def edit(root):
    docs3 = {e.split("/")[-1].split(".")[0]: open_doc(root + "/" + e) for e in EDITS}
    d = docs3["RiserStock"]
    was = {}
    for n, q in docs3.items():
        activate(q)
        assert not rebuild(q), (n, whats_wrong(q))
        was[n] = (*solid(q), names(q), all_dims(q))
        assert abs(was[n][2] - VOLUME_START[n]) < 0.05, (n, "volume at the start", was[n][2])
    activate(d)
    old, status = outline(d)
    assert abs(old[CORNER][0] - OLD_R) < 1e-6 and math.dist(old[CORNER][1][2], CENTRE_OLD) < 1e-3, ("not the corner, or already changed", old[CORNER])
    assert NAME + "@" + SKETCH + "@RiserStock.Part" not in was["RiserStock"][4]

    regroup(d)
    x, y = old[CORNER][1][2]
    # drawn 0.5 beside its place, else its centre grows together with the corner's; the relations bring it there (checked below)
    r = sketch_edit(d, SKETCH, points={"Old": (x + 0.4, y - 0.3, 0.0)},
                    entities={"CornerAsOthers": ("c-circle", "Old", 2 * OLD_R), "FloorAsNext": ("c-line", NEXT + ".center", "Old")},
                    relations=[("equal", "CornerAsOthers", NEXT), ("along_x", "FloorAsNext"), ("tangent", "CornerAsOthers", RIB), ("equal", "FloorAsNext", OTHER_FLOOR)],
                    dims={NAME: ("rad", CORNER, NEW_R)})
    assert r["status"] == 3 and not r["relations_not_added"], r
    assert not rebuild(d), whats_wrong(d)

    # the sketch: only the corner and the ends of its two lines are elsewhere
    new, status = outline(d)
    assert status == 3, ("sketch not fully defined", status)
    assert abs(new[CORNER][0] - NEW_R) < 1e-6 and set(old) < set(new) and len(new) == len(old) + 2, new[CORNER]
    for k in old:
        if k == CORNER:
            continue
        ends = sorted(math.dist(a, b) for a, b in zip(old[k][1], new[k][1]))[:1 if k == POST_RING else None]      # a full circle has no real ends
        assert abs(old[k][0] - new[k][0]) < 1e-6 and ends[0] < TINY and (ends[-1] < TINY or k in (RIB, FLOOR)), (k, "moved", ends)

    out = {"corner": {"R": [old[CORNER][0], new[CORNER][0]], "centre": [old[CORNER][1][2], new[CORNER][1][2]]}, "sketch_status": status}
    for n, q in docs3.items():
        activate(q)
        assert not rebuild(q), (n, whats_wrong(q))
        now = (*solid(q), names(q), all_dims(q))
        added = now[2] - was[n][2]
        assert VOLUME_ADDED[0] < added < VOLUME_ADDED[1], (n, "volume added", added)
        assert now[3] == was[n][3], (n, "feature tree changed")
        diff = {k: (was[n][4].get(k), now[4].get(k)) for k in set(was[n][4]) | set(now[4]) if was[n][4].get(k) != now[4].get(k)}
        assert all(k.startswith(NAME + "@" + SKETCH) and v[0] is None for k, v in diff.items()), (n, "dimensions", diff)
        gone, come = fresh(was[n][0], now[0]), fresh(now[0], was[n][0])
        x0, x1, y0, y1, z0 = RIM_BOX
        rim = [p for p in gone + come if math.dist(p[:2], CENTRE_OLD) > REACH]
        most = max([min(math.dist(p, q) for q in (now[0] if p in gone else was[n][0])) for p in rim] or [0.0])
        far = [p for p in rim if not (x0 < p[0] < x1 and y0 < p[1] < y1 and p[2] > z0)]
        if n != "RiserRight":          # the same solid mirrored: its own frame, judged by volume, faces and count
            assert not far and most < RIM, (n, "changed far from the corner", far[:4], most)
        out[n] = {"volume": [was[n][2], now[2]], "added": added, "faces": [was[n][1], now[1]], "points_gone_come": [len(gone), len(come)], "upper_rim_points_moved": [len(rim) // 2, most] if n != "RiserRight" else "mirrored", "new_dimensions": sorted(diff)}
    activate(d)
    return out
