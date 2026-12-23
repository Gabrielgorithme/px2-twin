"""CAM-DRYPROOF-CAD: shape d13 (d12 with its rib tip off the groove cutter's head) on the ACTIVE part (LeftCam or a copy), run inside
SolidWorks. Nothing is saved here. Part frame, mm, +z = string side. The window by the string's dead end and the string post's foot blend
are edits of his own sketches; the added metal is built as separate bodies from loops.json and joined by one Combine at the end.
Helpers from docs/cad/CAM-STRONGER-CAD/edit.py. Set `STEPS` (a set of step names) before exec to run some of them only."""
import numpy as np

d = active_doc()
m = cast(d, "IModelDoc2")
part = cast(d, "IPartDoc")
fm = cast(m.FeatureManager, "IFeatureManager")
sm = cast(m.SketchManager, "ISketchManager")
MU = cast(swApp.GetMathUtility(), "IMathUtility")
BLIND, THRU2 = C.swEndCondBlind, C.swEndCondThroughAllBoth
POST = (12.5805, 8.5594)


def last():
    return features(d)[-1]


def solids():
    return {cast(b, "IBody2").Name: cast(b, "IBody2") for b in part.GetBodies2(0, True)}


def vol(b):
    return cast(b, "IBody2").GetMassProperties(1.0)[3] * 1e9


def edge_at(p, kind=None, tol=2e-3):
    """The edge through part point p (mm)."""
    best = None
    q = [x / 1e3 for x in p]
    for b in solids().values():
        for e in b.GetEdges():
            e = cast(e, "IEdge")
            c = cast(e.GetCurve(), "ICurve")
            if kind == "line" and not c.IsLine() or kind == "circle" and not c.IsCircle():
                continue
            r = e.GetClosestPointOn(*q)
            dist = math.dist(r[:3], q) * 1e3
            if best is None or dist < best[0]:
                best = (dist, e)
    assert best[0] < tol, (p, best[0])
    return best[1]


def sketch(plane, name, loops, pin=None):
    """loops: closed lists of (start, end | None = next start, centre | None, on-edge probe | None), part mm. Fully defined by relations to
    the probed edges first, then by sketch_define's dimensions. pin: (part point of a corner, vertex it sits on)."""
    m.ClearSelection2(True)
    pf = plane if not isinstance(plane, str) else feature(d, plane)
    was = {x.Name for x in features(d)}
    pf.Select2(False, 0)
    sm.InsertSketch(True)
    sk = cast(sm.ActiveSketch, "ISketch")
    X = cast(sk.ModelToSketchTransform, "IMathTransform")

    def pt(p):
        v = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x / 1e3 for x in p])
        return cast(cast(MU.CreatePoint(v), "IMathPoint").MultiplyTransform(X), "IMathPoint").ArrayData

    rel = []
    try:
        sm.AddToDB = True
        for loop in loops:
            S = []
            for i, (a, c, probe) in enumerate(loop):
                b = loop[(i + 1) % len(loop)][0]
                A, B = pt(a), pt(b)
                if c is None:
                    s = sm.CreateLine(A[0], A[1], 0, B[0], B[1], 0)
                else:
                    Z = pt(c)
                    cr = (A[0] - Z[0]) * (B[1] - Z[1]) - (A[1] - Z[1]) * (B[0] - Z[0])
                    s = sm.CreateArc(Z[0], Z[1], 0, A[0], A[1], 0, B[0], B[1], 0, 1 if cr > 0 else -1)
                assert s is not None, (name, i)
                S.append((s, A, B))
                if probe:
                    rel.append((s, probe, c is not None))
            sm.AddToDB = False

            def ends(s):
                g = cast(s, "ISketchLine" if cast(s, "ISketchSegment").GetType() == 0 else "ISketchArc")
                return cast(g.GetStartPoint2(), "ISketchPoint"), cast(g.GetEndPoint2(), "ISketchPoint")

            for i in range(len(S)):
                B = S[i][2]
                p1 = min(ends(S[i][0]), key=lambda p: math.hypot(p.X - B[0], p.Y - B[1]))
                p2 = min(ends(S[(i + 1) % len(S)][0]), key=lambda p: math.hypot(p.X - B[0], p.Y - B[1]))
                if tuple(p1.GetID()) != tuple(p2.GetID()):
                    m.ClearSelection2(True)
                    p1.Select4(False, None)
                    p2.Select4(True, None)
                    m.SketchAddConstraints("sgMERGEPOINTS")
            sm.AddToDB = True
        sm.AddToDB = False
        for s, probe, arc in rel:
            m.ClearSelection2(True)
            cast(s, "ISketchSegment").Select4(False, None)
            cast(edge_at(probe), "IEntity").Select4(True, None)
            m.SketchAddConstraints("sgCORADIAL" if arc else "sgCOLINEAR")
        if pin:
            A = pt(pin[0])
            p1 = min((p for s, _, _ in S for p in ends(s)), key=lambda p: math.hypot(p.X - A[0], p.Y - A[1]))
            m.ClearSelection2(True)
            p1.Select4(False, None)
            cast(pin[1], "IEntity").Select4(True, None)
            m.SketchAddConstraints("sgCOINCIDENT")
    finally:
        sm.AddToDB = False
        m.ClearSelection2(True)
        sm.InsertSketch(True)
    f = next(x for x in features(d) if x.Name not in was)        # not last(): the rollback bar may be up
    f.Name = name
    r = sketch_define(d, sketches=[name])
    st = cast(f.GetSpecificFeature2(), "ISketch").GetConstrainedStatus()
    print(name, "status (3 = fully defined)", st, "" if st == 3 else r)
    return f


def pick(skf, scope=()):
    m.ClearSelection2(True)
    skf.Select2(False, 0)
    sd = cast(m.SelectionManager, "ISelectionMgr").CreateSelectData()
    sd = cast(sd, "ISelectData")
    sd.Mark = 8
    for b in scope:
        cast(b, "IBody2").Select2(True, sd)


def done(f, name):
    assert f is not None, name + " refused"
    f = cast(f, "IFeature")
    f.Name = name
    print(name, {k: round(vol(b), 3) for k, b in solids().items()}, whats_wrong(d))
    return f


def boss(skf, name, z0, z1, scope=None):
    """From the Top Plane, z0..z1 (mm). scope None: a new body; else merged with these bodies only."""
    pick(skf, scope or ())
    two, flip = z0 < 0 < z1, z1 <= 0
    near, far = sorted((abs(z0), abs(z1)))
    depth, start = (z1, 0.0) if two else (far - near, near)
    f = done(fm.FeatureExtrusion3(not two, False, flip, BLIND, BLIND if two else 0, depth / 1e3, -z0 / 1e3 if two else 0, False, False, False, False, 0, 0, False,
                                  False, False, False, scope is not None, scope is not None, False,
                                  C.swStartOffset if start else C.swStartSketchPlane, start / 1e3, flip), name)
    q = [v * 1e3 for x in f.GetFaces() for v in (cast(x, "IFace2").GetBox()[2], cast(x, "IFace2").GetBox()[5])]
    print("   z", round(min(q), 3), round(max(q), 3))
    return f


def cut(skf, name, scope, outside=False):
    """Through all, both ways, on these bodies only; outside = remove what lies outside the profile."""
    pick(skf, scope)
    return done(fm.FeatureCut4(False, outside, False, C.swEndCondThroughAll, C.swEndCondThroughAll, 0.01, 0.01, False, False, False, False, 0, 0,
                               False, False, False, False, False, True, False, False, False, False, 0, 0, False, False), name)


def body_near(p):
    """The smallest body whose box holds p (bodies are renamed after each feature)."""
    for b in sorted(solids().values(), key=vol):
        x = [v * 1e3 for v in b.GetBodyBox()]
        if vol(b) < 1000 and all(x[i] - .01 <= p[i] <= x[i + 3] + .01 for i in range(3)):
            return b
    raise LookupError(p)


L = json.load(open(globals().get("LOOPS", r"C:\PX2work\wt2\w5\docs\cad\CAM-DRYPROOF-CAD\loops.json")))
ALL = ["window", "blend", "neckwall", "arm", "low", "rib", "combine"]
STEPS = globals().get("STEPS") or ALL


def loop(k, i):
    return [((x, y, 0.0), None if c is None else (c[0], c[1], 0.0), None) for x, y, c in L[k][i]["loop"]]


def value(q, v):
    cast(cast(q, "IDisplayDimension").GetDimension2(0), "IDimension").SetSystemValue3(v, 1, None)


def entities(r):
    out = []
    for e in r.GetEntities() or []:
        try:
            out.append(cast(e, "ISketchSegment").GetName())
        except Exception:
            p = cast(e, "ISketchPoint")
            out.append((round(p.X * 1e3, 2), round(-p.Y * 1e3, 2)))
    return out


def body_box(b):
    return [round(v * 1e3, 2) for v in b.GetBodyBox()]


def concave(body, name, r, test):
    """R r on the body's edges whose box (mm) passes the test."""
    m.ClearSelection2(True)
    got = []
    for e in body.GetEdges():
        e = cast(e, "IEdge")
        p = cast(e.GetCurveParams3(), "ICurveParamData")
        a, b = [v * 1e3 for v in p.StartPoint], [v * 1e3 for v in p.EndPoint]
        if test(a, b):
            got.append([[round(v, 2) for v in a], [round(v, 2) for v in b]])
            cast(e, "IEntity").Select4(True, None)
    print("  edges", got)
    return done(fm.FeatureFillet3(2 | 64 | 128, r / 1e3, 0, 0, 0, 0, 0, None, None, None, None, None, None, None), name)


print("start", mass(d)["volume_mm3"], whats_wrong(d))
with quiet():
    if "window" in STEPS:
        # his Sketch15, window by the string's dead end: rim radius 6.0 -> 5.2, lower edge level at that radius, upper edge at 38.3 deg
        print(set_dim(d, "D8@Sketch15", value_mm=5.6), set_dim(d, "D8@Sketch15", value_mm=5.2))
        swApp.SetUserPreferenceToggle(10, False)
        try:
            m.ClearSelection2(True)
            feature(d, "Sketch15").Select2(False, 0)
            m.EditSketch()
            sk = cast(sm.ActiveSketch, "ISketch")
            S = {cast(s, "ISketchSegment").GetName(): cast(s, "ISketchSegment") for s in sk.GetSketchSegments()}
            rm = cast(sk.RelationManager, "ISketchRelationManager")
            kill = [["Arc14", "Arc15"], ["Arc4", (-6.53, -26.2)], ["Arc5", (-2.35, -15.83)]]
            R_ = [cast(r, "ISketchRelation") for r in rm.GetRelations(0)]
            R_ = [r for r in R_ if entities(r) in kill]
            assert len(R_) == 3, len(R_)
            print("relations removed", [rm.DeleteRelation(r) for r in R_])

            def sel(*n):
                m.ClearSelection2(True)
                for i, k in enumerate(n):
                    S[k].Select4(i > 0, None)
            sel("Line11")
            m.SketchAddConstraints("sgHORIZONTAL2D")
            sel("Arc14")
            m.AddDimension2(0, 0.012, 0)
            sel("Line12", "Line11")
            m.AddDimension2(-0.004, 0.022, 0)
        finally:
            m.ClearSelection2(True)
            sm.InsertSketch(True)
            swApp.SetUserPreferenceToggle(10, True)
        print(set_dim(d, "D16@Sketch15", value_deg=38.3), set_dim(d, "D15@Sketch15", value_mm=2.3))
        print("window", cast(feature(d, "Sketch15").GetSpecificFeature2(), "ISketch").GetConstrainedStatus(), mass(d)["volume_mm3"], whats_wrong(d))
    if "blend" in STEPS:
        # his Sketch_PostBlendTrim: the outline the post's foot blend is kept in now follows the wider arm
        m.ClearSelection2(True)
        f = feature(d, "Sketch_PostBlendTrim")
        f.Select2(False, 0)
        m.EditSketch()
        sk = cast(sm.ActiveSketch, "ISketch")
        X = cast(sk.ModelToSketchTransform, "IMathTransform")

        def pt(p):
            v = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [p[0] / 1e3, p[1] / 1e3, 0.0])
            return cast(cast(MU.CreatePoint(v), "IMathPoint").MultiplyTransform(X), "IMathPoint").ArrayData
        try:
            m.ClearSelection2(True)
            for s in sk.GetSketchSegments():
                cast(s, "ISketchSegment").Select4(True, None)
            m.EditDelete()
            q = L["arm"][0]["loop"]
            a, b = q[3][:2], q[4][:2]                        # the arm's new outer edge, carried on to y -0.48
            P = [b, (a[0] + (a[1] + .48) * (a[0] - b[0]) / (b[1] - a[1]), -.48), (6.0, -.48), (6.0, 11.7995), (12.104, 12.531)]
            sm.AddToDB = True
            S = []
            for i in range(5):
                u, v = pt(P[i]), pt(P[(i + 1) % 5])
                S.append(sm.CreateLine(u[0], u[1], 0, v[0], v[1], 0))
            sm.AddToDB = False
            for i in range(5):
                e1, e2 = cast(S[i], "ISketchLine").GetEndPoint2(), cast(S[(i + 1) % 5], "ISketchLine").GetStartPoint2()
                if tuple(cast(e1, "ISketchPoint").GetID()) != tuple(cast(e2, "ISketchPoint").GetID()):
                    m.ClearSelection2(True)
                    cast(e1, "ISketchPoint").Select4(False, None)
                    cast(e2, "ISketchPoint").Select4(True, None)
                    m.SketchAddConstraints("sgMERGEPOINTS")
        finally:
            sm.AddToDB = False
            m.ClearSelection2(True)
            sm.InsertSketch(True)
        r = sketch_define(d, sketches=["Sketch_PostBlendTrim"])
        m.ForceRebuild3(False)
        print("blend trim", cast(feature(d, "Sketch_PostBlendTrim").GetSpecificFeature2(), "ISketch").GetConstrainedStatus(), mass(d)["volume_mm3"], len(bodies(d)), whats_wrong(d))
    if "neckwall" in STEPS:
        boss(sketch("Top Plane", "Sketch_NeckPlate", [loop("neckwall", 0)]), "Boss_NeckPlate", -.6, .6)
        boss(sketch("Top Plane", "Sketch_NeckWall", [loop("neckwall", 1)]), "Boss_NeckWall_z42", 0.0, 4.2, [body_near((3.0, 12.0, 0.0))])      # bodies are looked up after the sketch: a pointer from before it no longer selects
        nb = body_near((3.0, 12.0, 0.5))
        a1, top = L["neckwall"][1]["loop"][3], L["neckwall"][1]["loop"][5]
        concave(nb, "Fillet_NeckWall_R075", .75, lambda a, b: abs(a[2] - .6) < 1e-3 and abs(b[2] - .6) < 1e-3 and min(a[1], b[1]) > a1[1] - .01 and max(a[1], b[1]) < top[1] + .01 and max(a[0], b[0]) < a1[0] + .01
                and min(a[0], b[0]) > -2.0)
        q = lambda r_, h: (POST[0] - r_, POST[1], h)  # noqa: E731
        sk = sketch("Plane_PostAxis", "Sketch_NeckWallPocket", [[(q(0, .1), None, None), (q(7.5, .1), q(7.5, 1.6), None), (q(9, 1.6), None, None), (q(9, 5), None, None), (q(0, 5), None, None)]])
        m.ClearSelection2(True)
        sk.Select2(False, 0)
        feature(d, "Axis1").Select2(True, 16)
        sd = cast(cast(m.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
        sd.Mark = 1                                          # a revolved cut takes its scope bodies at mark 1, not 8
        body_near((3.0, 12.0, 0.5)).Select2(True, sd)
        done(fm.FeatureRevolveCut2(2 * math.pi, False, 0, 0, 0, True, False, False, False, False), "Cut_NeckWallPocket_R9R15")
    if "arm" in STEPS:
        boss(sketch("Top Plane", "Sketch_ArmWide", [loop("arm", 0)]), "Boss_ArmWide", -4.2, .1)
    if "low" in STEPS:
        boss(sketch("Top Plane", "Sketch_HubNotch", [loop("low2", 0)]), "Boss_HubNotch_z42", 0.0, 4.2)
        boss(sketch("Top Plane", "Sketch_HubShelf", [loop("low2", 1)]), "Boss_HubShelf_z06", 0.0, .6)
    if "rib" in STEPS:
        boss(sketch("Top Plane", "Sketch_Rib", [loop("rib2", 0)]), "Boss_Rib", -4.2, -.6)
        boss(sketch("Top Plane", "Sketch_RibPlate", [loop("rib2", 1)]), "Boss_RibPlate", -.6, -.55, [body_near((2.0, 9.5, -2.0))])
        rb = body_near((2.0, 9.5, -2.0))
        concave(rb, "Fillet_Rib_R2", 2.0, lambda a, b: abs(a[2] + .6) < 1e-3 and abs(b[2] + .6) < 1e-3 and min(a[1], b[1]) > 8.3 and min(a[0], b[0]) > -8.0 and max(a[0], b[0]) < 10.05)
        cut(sketch("Top Plane", "Sketch_RibTrim", [loop("rib2", 2)]), "Cut_RibTrim", [body_near((2.0, 9.5, -2.0))], outside=True)
    if "combine" in STEPS:
        print({k: body_box(b) for k, b in solids().items()})
        done(fm.InsertCombineFeature(15903, None, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, sorted(solids().values(), key=vol))), "Combine_DryProof")
result = dict(volume=mass(d)["volume_mm3"], bodies=len(solids()), errors=whats_wrong(d))
