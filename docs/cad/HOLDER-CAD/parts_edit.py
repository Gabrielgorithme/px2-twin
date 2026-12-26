"""HOLDER-CAD, the parts: his rear limb holder and the riser master, his own sketches and features corrected (shape m8l of HOLDER-SHARE with a stock 8 x 12 dowel).

Holder frame: x = back along the limb (0 at the old front end), y = out of the riser edge, z across. Run through apply.py."""


NOTE = ("Per holder: 2 screws M4x8 ISO 4762, grade 12.9 ONLY (8.8 is over its limit in a dry fire), medium threadlocker on both; 1 dowel 8 m6 x 12 hardened. "
        "Screw on, push the holder forward until its lip is hard against the riser's rear end, tighten, open the middle hole to 7.8 through both parts in one set-up, "
        "ream 8 H7 through both; take apart, break the two edges 0.1 mm; dowel glued into the riser with retaining compound, 0.2 mm under the holder's outer face.")


def last(d, name):
    f = feature(d, name)
    assert f is not None, name
    return f


def in_sketch(d, name, fn):
    """Opens one of his sketches, runs fn(sketch manager, sketch), closes it, checks it is still fully defined."""
    d.ClearSelection2(True)
    assert last(d, name).Select2(False, 0)
    d.EditSketch()
    sm = d.SketchManager
    sk = cast(sm.ActiveSketch, "ISketch")
    fn(sm, sk)
    d.ClearSelection2(True)
    st = sk.GetConstrainedStatus()
    sm.InsertSketch(True)
    assert st == 3, (name, "status", st)


def arc_at(sk, u, v, r, cons=False):
    """The circle of radius r centred at (u, v) mm in the sketch."""
    out = []
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1 and bool(s.ConstructionGeometry) == cons:
            a = cast(s, "ISketchArc")
            c = cast(a.GetCenterPoint2(), "ISketchPoint")
            if abs(c.X * 1e3 - u) < 0.01 and abs(c.Y * 1e3 - v) < 0.01 and abs(a.GetRadius() * 1e3 - r) < 0.01:
                out.append(s)
    assert len(out) == 1, (u, v, r, len(out))
    return out[0]


def free_diameter(d, u, v, r, new, name):
    """Takes the 'equal' relation off one circle and gives it its own named diameter."""
    def fn(sm, sk):
        s = arc_at(sk, u, v, r)
        n = 0
        for rel in (s.GetRelations() or ()):
            rel = cast(rel, "ISketchRelation")
            if rel.GetRelationType() == 14:                       # swConstraintType_SAMELENGTH, "equal"
                assert sk.RelationManager.DeleteRelation(rel)
                n += 1
        print(name, "equal relations taken off:", n)
        d.ClearSelection2(True)
        assert s.Select4(False, None)
        with dim_input_off():
            dd = cast(d.AddDiameterDimension2(u * 1e-3 + 0.004, v * 1e-3 + 0.006, 0), "IDisplayDimension")
        q = cast(dd.GetDimension2(0), "IDimension")
        q.Name = name
        q.SetSystemValue3(new * 1e-3, 1, None)
    return fn


def names(d, table):
    for f, (new, dims) in table.items():
        for a, b in dims.items():
            rename_dim(d, a + "@" + f, b)
        if new:
            last(d, f).Name = new


def rename_dim(d, old, new):
    q = cast(d.Parameter(old), "IDimension")
    q.Name = new


def chamfer(d, edges, size, name):
    d.ClearSelection2(True)
    for i, e in enumerate(edges):
        assert cast(e, "IEntity").Select4(i > 0, None)
    f = d.FeatureManager.InsertFeatureChamfer(4, 1, size * 1e-3, math.radians(45), 0, 0, 0, 0)       # 4 tangent propagation, 1 angle-distance
    assert f is not None, name
    cast(f, "IFeature").Name = name
    d.ForceRebuild3(False)
    rename_dim(d, "D1@" + name, "Break")
    return f


def ring(d, x, z, r, y, axis=1):
    """The full-circle edge of radius r (mm) centred at (x, z) at height y."""
    hit = []
    for b in cast(d, "IPartDoc").GetBodies2(0, True):
        for e in cast(b, "IBody2").GetEdges():
            c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
            if c.IsCircle():
                p = c.CircleParams
                if abs(p[6] * 1e3 - r) < 0.01 and abs(p[0] * 1e3 - x) < 0.02 and abs(p[1] * 1e3 - y) < 0.02 and abs(p[2] * 1e3 - z) < 0.02:
                    hit.append(e)
    assert len(hit) == 1, (x, z, r, y, len(hit))
    return hit[0]


def heads(d, sm, sk):
    """Sketch5, the screw heads: the middle circle goes; the front one runs out of the longer front end, open as he drew it, instead of
    leaving a 0.75 mm lip."""
    d.ClearSelection2(True)
    for x in (-15.0, -3.5):
        assert arc_at(sk, x, 0.0, 3.75).Select4(True, None)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    sm.AddToDB = True
    m = 1e-3
    arc = cast(sm.CreateArc(-3.5 * m, 0, 0, -3.5 * m, 3.75 * m, 0, -3.5 * m, -3.75 * m, 0, 1), "ISketchSegment")
    up = cast(sm.CreateLine(-3.5 * m, 3.75 * m, 0, 1.0 * m, 3.75 * m, 0), "ISketchSegment")
    end = cast(sm.CreateLine(1.0 * m, 3.75 * m, 0, 1.0 * m, -3.75 * m, 0), "ISketchSegment")
    low = cast(sm.CreateLine(1.0 * m, -3.75 * m, 0, -3.5 * m, -3.75 * m, 0), "ISketchSegment")
    sm.AddToDB = False

    def pts(s):
        if s.GetType() == 0:
            q = cast(s, "ISketchLine")
        else:
            q = cast(s, "ISketchArc")
        return cast(q.GetStartPoint2(), "ISketchPoint"), cast(q.GetEndPoint2(), "ISketchPoint")

    def rel(kind, *what):
        d.ClearSelection2(True)
        for i, w in enumerate(what):
            assert w.Select4(i > 0, None), kind
        d.SketchAddConstraints(kind)
    for a, b in ((pts(arc)[0], pts(up)[0]), (pts(up)[1], pts(end)[0]), (pts(end)[1], pts(low)[0]), (pts(low)[1], pts(arc)[1])):
        if a.X != b.X or a.Y != b.Y or a.GetID() != b.GetID():
            rel("sgMERGEPOINTS", a, b)
    rel("sgHORIZONTAL2D", up)
    rel("sgHORIZONTAL2D", low)
    rel("sgTANGENT", up, arc)
    rel("sgTANGENT", low, arc)
    rear = arc_at(sk, -26.5, 0.0, 3.75)
    rel("sgSAMELENGTH", arc, rear)
    rel("sgCONCENTRIC", arc, cast(ring(d, 3.5, 0, 2.15, 4.5), "IEntity"))
    front = [e for e in all_edges(d) if ends(e) and all(abs(p[0] + 1) < 0.01 and abs(p[1] - 4.5) < 0.01 for p in ends(e))]
    assert len(front) >= 1, len(front)
    rel("sgCOLINEAR", end, cast(front[0], "IEntity"))
    d.ClearSelection2(True)
    assert rear.Select4(False, None)
    with dim_input_off():
        dd = cast(d.AddDiameterDimension2(-0.022, 0.008, 0), "IDisplayDimension")
    cast(dd.GetDimension2(0), "IDimension").Name = "Head_D"


def mouth(d):
    """His Fillet5 (R1 on the two corners where the front head's cut runs out) on the same two corners of the longer end."""
    f = last(d, "Fillet5")
    g = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
    assert g.AccessSelections(d, None)
    e2 = [e for e in all_edges(d) if ends(e) and all(abs(p[0] + 1) < 0.01 and abs(abs(p[2]) - 3.75) < 0.01 and 3.4 < p[1] < 4.6 for p in ends(e)) and abs(ends(e)[0][2] - ends(e)[1][2]) < 0.01]
    if len(e2) != 2:
        g.ReleaseSelectionAccess()
        raise AssertionError(len(e2))
    g.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [cast(e, "IEntity") for e in e2])
    assert f.ModifyDefinition(g, d, None)
    d.ForceRebuild3(False)


def all_edges(d):
    return [e for b in cast(d, "IPartDoc").GetBodies2(0, True) for e in cast(b, "IBody2").GetEdges()]


def ends(e):
    c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
    if not c.IsLine():
        return None
    p = cast(cast(e, "IEdge").GetCurveParams3(), "ICurveParamData")
    return [[v * 1e3 for v in q] for q in (p.StartPoint, p.EndPoint)]


def holder(d):
    v0 = mass(d)["volume_mm3"]
    # 1 mm thicker outward: his height, and the lip's depth measured from the outer face
    for n, v in (("D1@Boss-Extrude2", 10.35), ("D5@Sketch1", 6.0)):       # together: one alone takes the edge of his Fillet7 away
        cast(d.Parameter(n), "IDimension").SetSystemValue3(v * 1e-3, 1, None)
    d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    # 1 mm longer in front: the same extrusion, a second direction; the limb-side round reaches the new end
    f = last(d, "Boss-Extrude1")
    g = cast(f.GetDefinition(), "IExtrudeFeatureData2")
    assert g.AccessSelections(d, None)
    g.BothDirections = True
    g.SetEndCondition(False, 0)
    g.SetDepth(False, 0.001)
    assert f.ModifyDefinition(g, d, None)
    d.ForceRebuild3(False)
    print("after front", whats_wrong(d), mass(d)["volume_mm3"] - v0)
    print(set_dim(d, "D2@Fillet2", value_mm=16.0))
    # outer round at the rear R5 -> R2
    print(set_dim(d, "D1@Fillet3", value_mm=2.0))
    # his R1 on the lip's inner edge and R2 on its outer one fill its 3 mm exactly: no flat left, and the R1 drops out at the next height change
    print(set_dim(d, "D1@Fillet7", value_mm=0.95))
    fil = fillet_record(d)
    cast(d.Parameter("D2@Sketch3"), "IDimension").SetSystemValue3(0.016, 1, None)      # his 15 mm from the front end to the middle hole: the holes stay where they are
    # holes: the middle one becomes the dowel's, its counterbore goes
    in_sketch(d, "Sketch3", free_diameter(d, -15.0, 0.0, 2.05, 8.0, "Dowel_D"))
    print(set_dim(d, "D4@Sketch3", value_mm=4.3))

    in_sketch(d, "Sketch5", lambda sm, sk: heads(d, sm, sk))
    d.ForceRebuild3(False)
    mouth(d)
    now = fillet_record(d)
    assert [(r["feature"], len(r["edges"])) for r in now] == [(r["feature"], len(r["edges"])) for r in fil], now
    assert not whats_wrong(d), whats_wrong(d)
    names(d, {"Sketch1": ("Sketch_Profile", {"D5": "Height", "D1": "Slot_HalfW", "D4": "Slot_FloorUp", "D2": "Arm_W", "D3": "Slot_D", "D7": "SlotRound_R", "D6": "SlotStep"}),
              "Sketch2": ("Sketch_Lip", {"D1": "Lip_T"}), "Boss-Extrude2": (None, {"D1": "Lip_Depth"}), "Fillet2": (None, {"D1": "LimbRound_H", "D2": "LimbRound_L"}),
              "Fillet3": (None, {"D1": "RearRound_R"}), "Fillet7": (None, {"D1": "LipInner_R"}), "Sketch3": ("Sketch_Holes", {"D4": "Screw_D", "D2": "Middle_X", "D3": "MiddleToRear", "D1": "FrontToMiddle"}),
              "Sketch5": ("Sketch_Heads", {})})
    eq = cast(d.GetEquationMgr(), "IEquationMgr")                              # the lip is drawn down from the outer face: its end stays 5.85 under the joint when the height changes
    assert eq.Add2(-1, '"Lip_Depth@Boss-Extrude2" = "Height@Sketch_Profile" + 4.35', True) >= 0
    d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
    pm.Add3("AssemblyNote", 30, NOTE, 2)
    print("before chamfers", whats_wrong(d), mass(d)["volume_mm3"])


def holder_edges(d):
    chamfer(d, [ring(d, x, 0, 2.15, 3.5) for x in (3.5, 26.5)], 0.2, "Chamfer_ScrewSeats")
    chamfer(d, [ring(d, 15.0, 0, 4.0, 0.0)], 0.1, "Chamfer_DowelMouth")


def riser(d):
    def fn(sm, sk):
        free_diameter(d, 32.845, 0.4, 1.65, 8.0, "Dowel_D")(sm, sk)
        d.ClearSelection2(True)                                             # the head outline (construction) of the screw that is gone
        assert arc_at(sk, 32.845, 0.4, 3.5, True).Select4(False, None)
        assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
        d.ClearSelection2(True)
        assert arc_at(sk, 21.345, 0.4, 3.5, True).Select4(False, None) and arc_at(sk, 44.345, 0.4, 3.5, True).Select4(True, None)
        d.SketchAddConstraints("sgSAMELENGTH")
    in_sketch(d, "Sketch6", fn)
    names(d, {"Sketch6": ("Sketch_RearHolderHoles", {"D1": "Tap_D", "D2": "HeadOutline_D", "D3": "FrontToMiddle", "D4": "MiddleToRear"})})
    d.ForceRebuild3(False)
    rings = []
    for e in all_edges(d):
        c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
        if c.IsCircle() and abs(c.CircleParams[6] * 1e3 - 4.0) < 0.001:
            p = [v * 1e3 for v in c.CircleParams[:6]]
            n = (p[1] + 74.0258) * 0.9659258 - (p[0] - 19.835) * 0.2588190              # height off the sketch's plane
            t = (p[0] - 19.835) * 0.9659258 + (p[1] + 74.0258) * 0.2588190
            if abs(t - 32.845) < 0.02 and abs(p[2] - 0.4) < 0.01:
                rings.append((round(n, 3), e))
    print("rings of the dowel hole, height off the sketch plane", [r[0] for r in rings])
    mouth_ = [e for n, e in rings if abs(n) < 0.01]
    assert len(mouth_) == 1
    chamfer(d, mouth_, 0.1, "Chamfer_DowelMouth")
