"""TENSIONER-CORNER: 1 mm x 45 deg break of the handle nose's inner edge, the last feature Cut_TensionerCornerRelief
of HandleLeft / HandleRight; run inside SolidWorks with A. Handles open (so the parts' in-context cuts resolve), on
the ACTIVE part document. Needs `sgn`: -1 HandleLeft, +1 HandleRight (side of the inner face in the assembly) and
`T`, the component's transform (16 numbers). Nothing is saved here."""
NOSE = "Cut_TensionerCornerRelief"
m = cast(swApp.ActiveDoc, "IModelDoc2")
d = as_specific(active_doc())
XN, YI, LEG, OVER = -29.759, 10.55, 1.0, 0.5        # assembly mm: nose tip x, inner face |y|, break, overshoot


def to_part(p):
    v = [p[i] / 1e3 - T[9 + i] for i in range(3)]
    return [sum(v[j] * T[3 * i + j] for j in range(3)) for i in range(3)]


def run():
    v0 = mass(d)["volume_mm3"]
    top = None
    for b in d.GetBodies2(0, True):
        for f in b.GetFaces():
            s = f.GetSurface()
            if s.IsPlane() and abs(f.Normal[2]) > .9999 and abs(f.GetBox()[2] - to_part([0, 0, 0])[2]) < 2e-5 and f.GetArea() > 3e-4:
                top = f
    edge = None
    for e in top.GetEdges():
        c = e.GetCurveParams2()
        x = to_part([0, sgn * YI, 0])[0]
        if abs(c[0] - x) < 1e-6 and abs(c[3] - x) < 1e-6:
            edge = e
    assert top is not None and edge is not None
    m.ClearSelection2(True)
    assert cast(top, "IEntity").Select4(False, None)
    sm = m.SketchManager
    sm.AddToDB = True
    sm.InsertSketch(True)
    sk = sm.ActiveSketch
    mt = swApp.GetMathUtility()
    X = cast(sk.ModelToSketchTransform, "IMathTransform")

    def pt(p):
        q = cast(mt.CreatePoint(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, to_part(p))), "IMathPoint")
        return cast(q.MultiplyTransform(X), "IMathPoint").ArrayData

    a, b, c = pt([XN + LEG, sgn * YI, 0]), pt([XN - OVER, sgn * YI, 0]), pt([XN - OVER, sgn * (YI + LEG + OVER), 0])
    L = [cast(sm.CreateLine(p[0], p[1], 0, q[0], q[1], 0), "ISketchLine") for p, q in ((a, b), (b, c), (c, a))]
    sm.AddToDB = False
    S = [cast(x, "ISketchSegment") for x in L]
    P = lambda i: cast(L[i].GetStartPoint2(), "ISketchPoint")
    # merge corners, leg on the inner edge, square corner, 45 deg by equal legs, two lengths
    for i, j in ((0, 1), (1, 2), (2, 0)):
        e_, s_ = cast(L[i].GetEndPoint2(), "ISketchPoint"), P(j)
        if tuple(e_.GetID()) != tuple(s_.GetID()):
            m.ClearSelection2(True)
            e_.Select4(False, None)
            s_.Select4(True, None)
            m.SketchAddConstraints("sgMERGEPOINTS")
    m.ClearSelection2(True)
    S[0].Select4(False, None)
    cast(edge, "IEntity").Select4(True, None)
    m.SketchAddConstraints("sgCOLINEAR")
    m.ClearSelection2(True)
    S[0].Select4(False, None)
    S[1].Select4(True, None)
    m.SketchAddConstraints("sgPERPENDICULAR")
    m.ClearSelection2(True)
    S[0].Select4(False, None)
    S[1].Select4(True, None)
    m.SketchAddConstraints("sgSAMELENGTH")
    old = swApp.GetUserPreferenceToggle(C.swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle(C.swInputDimValOnCreate, False)
    try:
        q = to_part([XN - 3, sgn * (YI + 3), 0])
        m.ClearSelection2(True)
        S[0].Select4(False, None)
        assert m.AddDimension2(*q) is not None
        m.ClearSelection2(True)
        P(0).Select4(False, None)
        m.Extension.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
        q = to_part([XN / 2, sgn * (YI + 6), 0])
        sm_ok = m.AddVerticalDimension2(*q) or m.AddHorizontalDimension2(*q)
        assert sm_ok is not None
    finally:
        swApp.SetUserPreferenceToggle(C.swInputDimValOnCreate, old)
    st = sk.GetConstrainedStatus()
    sm.InsertSketch(True)
    skf = features(d)[-1]                 # the sketch just closed
    skf.Name = "Sk_TensionerCornerRelief"
    m.ClearSelection2(True)
    skf.Select2(False, 0)
    f = m.FeatureManager.FeatureCut4(True, False, False, C.swEndCondBlind, 0, 0.012, 0, False, False, False, False, 0, 0,
                                     False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    assert f is not None, "cut refused"
    f = cast(f, "IFeature")
    f.Name = NOSE
    print("status (3 = fully defined)", st, "volume", v0, "->", mass(d)["volume_mm3"])
    for x in f.GetFaces():
        print([round(1e3 * t, 2) for t in cast(x, "IFace2").GetBox()], round(cast(x, "IFace2").GetArea() * 1e6, 3))
