"""BOLTGUIDE-WALLS: slope both ends of the BoltGuide's front cradle, inside its own top-cut sketch (Sketch_ZoneA).

Runs inside SolidWorks (sw_run_script path=...), on the active BoltGuide document. Part frame, mm: X along the bar from
the origin near its rear end, z above the trough bottom. Sketch x = -X, sketch y = z. It does not save.
1. the square step at X 149.101 becomes a 20 deg line that leaves the zone A plane at X 147.6;
2. a second contour cuts the front end: today's R5 round up to z 0.20, then a 20 deg line up to the wall top.
The chamfer on the old step edge goes with the edge; Fillet1 (R5) then rounds the four new top edges.
"""
ANG = 20.0
X0, X_FACE, R, Z_TOP, Z_LOW, H = 147.6, 161.46, 5.0, 1.78, 0.20, 2.2
mm = 1e-3
d = active_doc()
ext = cast(d.Extension, "IModelDocExtension")
sm = cast(d.SketchManager, "ISketchManager")
t = math.tan(math.radians(ANG))
cx, cz = X_FACE - R, Z_TOP - R
x1 = cx + math.sqrt(R * R - (Z_LOW - cz) ** 2)  # where today's R5 is at z Z_LOW


def segs(sk):
    return {cast(s, "ISketchSegment").GetName(): cast(s, "ISketchSegment") for s in sk.GetSketchSegments() or []}


def ends(s):
    ln = cast(s, "ISketchLine")
    return [cast(p, "ISketchPoint") for p in (ln.GetStartPoint2(), ln.GetEndPoint2())]


def pick(*objs):
    d.ClearSelection2(True)
    for o in objs:
        if o == "origin":
            assert ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
        else:
            o.Select4(True, None)


def rel(kind, *objs):
    pick(*objs)
    d.SketchAddConstraints(kind)


def add(how, val, at, *objs):
    """Dimension that must already read `val` (the lines are drawn at their exact places)."""
    pick(*objs)
    dd = getattr(d, how)(at[0] * mm, at[1] * mm, 0)
    assert dd is not None, (how, val)
    dm = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
    v = dm.GetSystemValue2("")
    v /= mm
    print("dim", dm.Name, round(v, 5), "want", val, "driven" if dm.DrivenState == 1 else "")
    assert abs(v - val) < 1e-3, (how, v, val)


def angle(x, y, s1, s2):
    pick(s1, s2)
    dd = d.AddDimension2(x * mm, y * mm, 0)
    dm = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
    v = math.degrees(dm.GetSystemValue2(""))
    print("angle", dm.Name, round(v, 5))
    assert min(abs(v - ANG), abs(180 - v - ANG)) < 1e-3, v


def line(xa, ya, xb, yb):
    return cast(sm.CreateLine(xa * mm, ya * mm, 0, xb * mm, yb * mm, 0), "ISketchSegment")


with quiet():
    ch = feature(d, "Chamfer1")
    ch.Select2(False, 0)
    d.EditDelete()
    feature(d, "Sketch_ZoneA").Select2(False, 0)
    d.EditSketch()
    sk = cast(sm.ActiveSketch, "ISketch")
    segs(sk)["Line2"].Select4(False, None)
    d.EditDelete()  # its distance dimension goes with it
    s = segs(sk)
    cast(d.Parameter("D3@Sketch_ZoneA"), "IDimension").SetSystemValue3(H * mm, 1, None)
    lid = min(ends(s["Line1"]), key=lambda p: p.X)
    topp = min(ends(s["Line3"]), key=lambda p: p.X)
    xt = X0 + (H - 0.15) / t
    print("move", lid.SetCoords(-X0 * mm, 0.15 * mm, 0), topp.SetCoords(-xt * mm, H * mm, 0))
    sm.AddToDB = True
    r_ramp = line(-X0, 0.15, -xt, H)
    f_ramp = line(-x1, Z_LOW, -(x1 - (H - Z_LOW) / t), H)
    f_top = line(-(x1 - (H - Z_LOW) / t), H, -(X_FACE + 1), H)
    f_end = line(-(X_FACE + 1), H, -(X_FACE + 1), cz)
    f_bot = line(-(X_FACE + 1), cz, -X_FACE, cz)
    arc = cast(sm.CreateArc(-cx * mm, cz * mm, 0, -X_FACE * mm, cz * mm, 0, -x1 * mm, Z_LOW * mm, 0, -1), "ISketchSegment")
    sm.AddToDB = False
    pc = cast(cast(arc, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
    for u, v in ((r_ramp, lid), (r_ramp, topp), (f_ramp, f_top), (f_top, f_end), (f_end, f_bot), (f_bot, arc), (f_ramp, arc)):
        pu = ends(u)
        pv = [v] if v in (lid, topp) else (ends(v) if v is not arc else [
            cast(q, "ISketchPoint") for q in (cast(arc, "ISketchArc").GetStartPoint2(), cast(arc, "ISketchArc").GetEndPoint2())])
        a, b = min(((a, b) for a in pu for b in pv), key=lambda c: math.hypot(c[0].X - c[1].X, c[0].Y - c[1].Y))
        assert math.hypot(a.X - b.X, a.Y - b.Y) < 1e-8
        rel("sgCOINCIDENT", a, b)
    for q in (f_top, f_bot):
        rel("sgHORIZONTAL2D", q)
    rel("sgVERTICAL2D", f_end)
    rel("sgCOLINEAR", f_top, s["Line3"])
    rel("sgHORIZONTALPOINTS2D", pc, ends(f_bot)[1])
    print("status after relations", sk.GetConstrainedStatus())
    add("AddHorizontalDimension2", X0, (-75, -4), "origin", lid)
    angle(-X0 - 2, 0.4, r_ramp, s["Line3"])
    angle(-x1 + 2, 0.5, f_ramp, f_top)
    add("AddDimension2", R, (-X_FACE - 2, -5), arc)
    add("AddHorizontalDimension2", cx, (-80, -6), "origin", pc)
    add("AddVerticalDimension2", -cz, (-150, -1), "origin", pc)
    add("AddVerticalDimension2", Z_LOW, (-164, 0.1), "origin", ends(f_ramp)[0])
    add("AddHorizontalDimension2", X_FACE + 1, (-80, 5), "origin", ends(f_end)[0])
    print("status", sk.GetConstrainedStatus())
    assert sk.GetConstrainedStatus() == 3
    sm.InsertSketch(True)
    d.ForceRebuild3(False)
    print("whats wrong", whats_wrong(d))
