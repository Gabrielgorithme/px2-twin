"""CAM-STRONGER-CAD: shape s13 on the ACTIVE part (LeftCam or a copy), run inside SolidWorks. Nothing is saved here.
Part frame, mm, +z = string side. The added metal is built as separate bodies, so the run-out cuts and trims are
scoped to them and cannot touch the hub or the hook boss; one Combine joins them at the end.
Set `STEPS` (a set of step names) before exec to run some of them only."""
import numpy as np

d = active_doc()
m = cast(d, "IModelDoc2")
part = cast(d, "IPartDoc")
fm = cast(m.FeatureManager, "IFeatureManager")
sm = cast(m.SketchManager, "ISketchManager")
MU = cast(swApp.GetMathUtility(), "IMathUtility")
BLIND, THRU2 = C.swEndCondBlind, C.swEndCondThroughAllBoth
H1, POST, LOBE = (-8.1149, 21.3320), (12.5805, 8.5594), (0.864509, 11.467459)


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


def boss(skf, name, depth, flip, scope=None, start=0.0):
    """flip False: along the sketch normal. scope None: a new body; else merged with these bodies only."""
    pick(skf, scope or ())
    return done(fm.FeatureExtrusion3(True, False, flip, BLIND, 0, depth / 1e3, 0, False, False, False, False, 0, 0, False, False,
                                     False, False, scope is not None, scope is not None, False,
                                     C.swStartOffset if start else C.swStartSketchPlane, start / 1e3, False), name)


def cut(skf, name, scope, outside=False):
    """Through all, both ways, on these bodies only; outside = remove what lies outside the profile."""
    pick(skf, scope)
    return done(fm.FeatureCut4(False, outside, False, C.swEndCondThroughAll, C.swEndCondThroughAll, 0.01, 0.01, False, False, False, False, 0, 0,
                               False, False, False, False, False, True, False, False, False, False, 0, 0, False, False), name)


def refplane(name, *cons):
    """cons: (entity, constraint) pairs, at most three."""
    m.ClearSelection2(True)
    for i, (e, _) in enumerate(cons):
        if isinstance(e, str):
            feature(d, e).Select2(i > 0, i)
        else:
            sd = cast(cast(m.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
            sd.Mark = i
            cast(e, "IEntity").Select4(i > 0, sd)
    k = [c for _, c in cons] + [0] * (3 - len(cons))
    assert fm.InsertRefPlane(k[0], 0, k[1], 0, k[2], 0) is not None, name
    last().Name = name
    return feature(d, name)


def normal(plane):
    return cast(cast(plane.GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[6:9]


def new_body(before):
    n = [b for k, b in solids().items() if k not in before]
    assert len(n) == 1, (list(before), list(solids()))
    return n[0]


def body_near(p):
    """The smallest body whose box holds p (bodies are renamed after each feature)."""
    for b in sorted(solids().values(), key=vol):
        x = [v * 1e3 for v in b.GetBodyBox()]
        if vol(b) < 1000 and all(x[i] - .01 <= p[i] <= x[i + 3] + .01 for i in range(3)):
            return b
    raise LookupError(p)


W = [-17.3, 13.455829 - (18.761238 - 17.3) * -(6.256611 - 13.455829) / (18.761238 - 13.290100)]      # big-window wall at the run-out's end
W1, W2 = (-13.290100, 6.256611), (-15.2805 + math.sqrt(2.5 ** 2 - (4.7439 - 3.8) ** 2), 3.8)
CW = (-15.2805, 4.7439)
R_HUB, R_BOSS = 10.4, 7.4


def z(p, h=0.0):
    return (p[0], p[1], h)


def on(c, r, p):
    k = r / math.hypot(p[0] - c[0], p[1] - c[1])
    return (c[0] + k * (p[0] - c[0]), c[1] + k * (p[1] - c[1]))


def pad_loop():
    tip, a, b, c1, c2, c3, e = (2.208, 11.344), (1.655, 11.499), (0.434, 12.458), (-1.284, 16.138), (-1.263, 16.798), (-1.211, 17.050), (-0.687, 18.362)
    top = (H1[0] - math.sqrt(R_BOSS ** 2 - (24 - H1[1]) ** 2), 24.0)
    hub = (-math.sqrt(R_HUB ** 2 - 3.8 ** 2), 3.8)
    P = [(tip, (2.1184, 12.0884), (2.208, 11.344, -0.4)), (a, None, (1.2, 11.856, 0.6)), (b, (3.2140, 15.9967), (0.434, 12.458, 0.3)),
         (c1, None, (-1.2735, 16.468, 0.0)), (c2, (-0.5134, 16.7750), None), (c3, None, (-0.687, 18.362, 0.3)),
         (e, None, None), (on(H1, R_BOSS, e), H1, None), (top, None, None), ((-17.3, 24.0), None, None),
         (tuple(W), None, (-16.0257, 9.8562, 1.0)), (W1, CW, None), (W2, None, None), (hub, (0.0, 0.0), None), (on((0, 0), R_HUB, tip), None, None)]
    return [(z(p), None if c is None else z(c), probe) for p, c, probe in P]


ALL = ["lobe", "pad", "strip", "runout", "foot", "blend", "low", "combine", "round"]
STEPS = globals().get("STEPS") or ALL
state.setdefault("cam", {})
with quiet():
    if "lobe" in STEPS:
        # the raised floor's R0.5 round along the lobe wall becomes variable: a split line puts vertices on the wall's arc (its
        # faces lie inside the round and disappear), then Fillet_Floor_R05 keeps its straight edge only
        fm.EditRollback(C.swMoveRollbackBarToBeforeFeature, "Fillet_Floor_R05")

        def pol(r_, a):
            return (LOBE[0] + r_ * math.cos(math.radians(a)), LOBE[1] + r_ * math.sin(math.radians(a)))

        def at(a, probe=0.6):
            return (*pol(4.0, a), probe)
        loops = []
        for a0, a1 in ((182.7, 215.5), (240.0, 248.0)):
            loops.append([(z(pol(4.3, a0)), None, None), (z(pol(3.7, a0)), z(LOBE), None), (z(pol(3.7, a1)), None, None), (z(pol(4.3, a1)), z(LOBE), None)])
        # radius 3.7 and 4.3 arcs share the wall's centre
        sk = sketch("Top Plane", "Sketch_LobeRoundEnds", loops)
        face = next(cast(f_, "IFace2") for b in solids().values() for f_ in b.GetFaces()
                    if cast(cast(f_, "IFace2").GetSurface(), "ISurface").IsPlane() and abs(cast(f_, "IFace2").Normal[2] - 1) < 1e-6
                    and math.dist(cast(f_, "IFace2").GetClosestPointOn(*[v / 1e3 for v in at(200.0)])[:3], [v / 1e3 for v in (*pol(3.0, 200.0), .6)]) < 1.1e-3
                    and abs(cast(f_, "IFace2").GetClosestPointOn(0, .01, .0006)[2] - .0006) < 1e-7)
        n0 = len(features(d))
        m.ClearSelection2(True)
        sd = cast(cast(m.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
        sk.Select2(False, 4)
        sd.Mark = 1
        cast(face, "IEntity").Select4(True, sd)
        m.InsertSplitLineProject(False, False)
        sp = [f_ for f_ in features(d) if ftype(f_) in ("PLine", "SplitLine")]
        print("split", [(f_.Name, ftype(f_)) for f_ in sp], whats_wrong(d))
        sp[-1].Name = "Split_LobeRoundEnds"
        A = [170.0, 200.0, 228.0, 244.0, 252.0]
        E = [edge_at(at(a), "circle") for a in A] + [edge_at((-2.40, 14.0778, 0.6), "line", 0.01)]
        m.ClearSelection2(True)
        for i, e in enumerate(E):
            sd.Mark = 1
            cast(e, "IEntity").Select4(i > 0, sd)
        V = {}
        for e in E:
            for v in (e.GetStartVertex(), e.GetEndVertex()):
                p = cast(v, "IVertex").GetPoint()
                V[round(math.degrees(math.atan2(p[1] * 1e3 - LOBE[1], p[0] * 1e3 - LOBE[0])) % 360, 1)] = v
        print("vertices at", sorted(V))
        rr = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.5e-3] * len(V))
        f = fm.FeatureFillet3(4 | 64 | 128, 0.5e-3, 0, 0, 1, 0, 0, rr, None, None, None, None, None, None)
        assert f is not None, "variable round refused"
        f = cast(f, "IFeature")
        f = [x for x in features(d) if ftype(x) == "VarFillet"][-1]
        f.Name = "Fillet_LobeRound_R05_R15"

        def ang(v):
            p_ = cast(v, "IVertex").GetPoint()
            if math.hypot(p_[0] * 1e3 - LOBE[0], p_[1] * 1e3 - LOBE[1]) > 4.05:
                return 0.0                                  # the far end of the straight edge
            return math.degrees(math.atan2(p_[1] * 1e3 - LOBE[1], p_[0] * 1e3 - LOBE[0])) % 360
        for _ in range(4):                                  # one ModifyDefinition moves one end of a shared vertex only
            da = cast(f.GetDefinition(), "IVariableFilletFeatureData2")
            da.AccessSelections(d, None)
            got = []
            for i in range(da.FilletEdgeCount):
                e = cast(da.GetFilletEdgeAtIndex(i), "IEdge")
                for v in (e.GetStartVertex(), e.GetEndVertex()):
                    want = 1.5e-3 if 180 < ang(v) < 218 else 0.5e-3
                    got.append((round(ang(v), 1), round(da.GetRadius(v) * 1e3, 3), abs(da.GetRadius(v) - want) < 1e-9))
                    da.SetRadius(v, want)
            print("radii", got, "propagate", da.PropagateToTangentFaces, "transition", da.TransitionType)
            if all(g_[2] for g_ in got) and not da.PropagateToTangentFaces:
                da.ReleaseSelectionAccess()
                break
            da.PropagateToTangentFaces = False
            assert f.ModifyDefinition(da, d, None), "variable round not modified"
        print("lobe round", whats_wrong(d), mass(d)["volume_mm3"])
        # tangent, so SolidWorks runs the round on along the straight edge too: the one feature carries both edges, and the old
        # Fillet_Floor_R05 (the same two edges at a constant R0.5) has nothing left to do
        fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Fillet_Floor_R05")
        m.ClearSelection2(True)
        feature(d, "Fillet_Floor_R05").Select2(False, 0)
        print("old round deleted", m.Extension.DeleteSelection2(0), whats_wrong(d), mass(d)["volume_mm3"])
        fm.EditRollback(C.swMoveRollbackBarToEnd, "")
        da = cast(feature(d, "Fillet_LobeRound_R05_R15").GetDefinition(), "IVariableFilletFeatureData2")
        da.AccessSelections(d, None)
        da.TransitionType = 0                               # smooth; refused before the radii are set
        assert feature(d, "Fillet_LobeRound_R05_R15").ModifyDefinition(da, d, None)
        m.ForceRebuild3(False)
        print("to the end", whats_wrong(d), mass(d)["volume_mm3"])
    if "pad" in STEPS:
        boss(sketch("Top Plane", "Sketch_NeckPad", [pad_loop()]), "Boss_NeckPad_z06", 0.6, True)
    PADP = (-10.0, 12.0, -0.3)
    if "strip" in STEPS:
        r2 = 2.5 + 1.2
        n = (0.7961, 0.6051)
        A2 = (W[0], W[1] + 1.2 / n[1])
        loop = [(tuple(W), None), (W1, CW), (W2, None), ((CW[0] + math.sqrt(r2 ** 2 - (CW[1] - 3.8) ** 2), 3.8), CW), ((W1[0] + 1.2 * n[0], W1[1] + 1.2 * n[1]), None), (A2, None)]
        boss(sketch("Top Plane", "Sketch_NeckPadEdge", [[(z(p), None if c is None else z(c), None) for p, c in loop]]), "Boss_NeckPad_Edge", 1.0, False, [body_near(PADP)])
    if "runout" in STEPS:
        def x_(x, h):
            return (x, 0.0, h)
        lo = [(x_(-17.3, 0), x_(-17.3, -3), None), (x_(-15.5, -.6), None, None), (x_(-15.5, -1.5), None, None), (x_(-18, -1.5), None, None), (x_(-18, 0), None, None)]
        hi = [(x_(1.15, -.6), x_(2.95, -3), None), (x_(2.95, 0), None, None), (x_(3.5, 0), None, None), (x_(3.5, -1.5), None, None), (x_(1.15, -1.5), None, None)]
        cut(sketch("Right Plane", "Sketch_PadRunoutX", [lo, hi]), "Cut_PadRunoutX_R3", [body_near(PADP)])
        lo = [((0, 3.8, 0), (0, 3.8, -3), None), ((0, 5.6, -.6), None, None), ((0, 5.6, -1.5), None, None), ((0, 3, -1.5), None, None), ((0, 3, 0), None, None)]
        cut(sketch("Front Plane", "Sketch_PadRunoutY", [lo]), "Cut_PadRunoutY_R3", [body_near(PADP)])
    if "foot" in STEPS:
        e = edge_at((0.163, 11.0985, -0.6), "line")
        p = cast(e.GetCurveParams3(), "ICurveParamData")
        V, V2 = sorted(([v * 1e3 for v in p.StartPoint], [v * 1e3 for v in p.EndPoint]))
        L = math.dist(V, V2)
        u = [(b - a) / L for a, b in zip(V, V2)]
        vx = min((cast(x, "IVertex") for x in (e.GetStartVertex(), e.GetEndVertex())), key=lambda x: x.GetPoint()[0])
        pl = refplane("Plane_HubFoot", (e, 2), (vx, 4))
        R, r = 4.0, 0.4
        RC = r + math.sqrt((R - r) ** 2 - (R - .6) ** 2)
        T = (RC + R * (r - RC) / (R - r), -R + R * (R - .6) / (R - r))

        def q(o, h):
            return (V[0] - u[1] * o, V[1] + u[0] * o, h)
        sk = sketch(pl, "Sketch_HubFoot", [[(q(RC, 0), q(RC, -R), None), (q(*T), q(r, -.6), None), (q(0, -.6), None, None), (q(-.3, -.6), None, None), (q(-.3, 0), None, None)]], pin=(q(0, -.6), vx))
        boss(sk, "Boss_HubFoot", 3.5, sum(a * b for a, b in zip(u, normal(pl))) < 0)
        cut(feature(d, "Sketch_NeckPad"), "Cut_HubFootTrim", [body_near((0.0, 11.1, -0.3))], outside=True)
    if "blend" in STEPS:
        R, r = 8.0, 0.2
        RC = 4 + r + math.sqrt((R - r) ** 2 - (R - .5) ** 2)
        T = (RC + R * (4 + r - RC) / (R - r), .1 + R - R * (R - .5) / (R - r))
        pl = refplane("Plane_PostAxis", ("Right Plane", 1), ("Axis1", 4))

        def q(o, h):
            return (POST[0] - o, POST[1], h)
        sk = sketch(pl, "Sketch_PostBlend", [[(q(RC, .1), q(RC, .1 + R), None), (q(*T), q(4 + r, .6), None), (q(4, .6), None, None), (q(3.6, .6), None, None), (q(3.6, .05), None, None), (q(RC, .05), None, None)]])
        m.ClearSelection2(True)
        sk.Select2(False, 0)
        feature(d, "Axis1").Select2(True, 16)
        done(fm.FeatureRevolve2(True, True, False, False, False, False, 0, 0, 2 * math.pi, 0, False, False, 0, 0, 0, 0, 0, False, False, False), "Revolve_PostBlend_R8R02")
        P = [((12.628, 4.560), (12.6455, 3.0598), (11.628, 4.161, 0.1)), ((11.147, 3.125), None, (11.0685, 1.3225, 0.1)), ((10.990, -0.480), None, None),
             ((6.0, -0.480), None, None), ((6.0, 11.7995), None, (6.0, 11.7995, 0.1)), ((12.104, 12.531), None, None)]
        sk = sketch("Top Plane", "Sketch_PostBlendTrim", [[(z(p), None if c is None else z(c), pr) for p, c, pr in P]])
        cut(sk, "Cut_PostBlendTrim", [body_near((9.0, 8.56, 0.09))], outside=True)
    if "low" in STEPS:
        y1 = -6 + math.sqrt(2 * 3 * .5 - .25)
        P = [((6.633, -8.775), (0, 0), (10.990, -0.480, 0.1)), ((math.sqrt(121 - y1 * y1), y1), None, None), ((5.5, y1), None, None), ((4.3, -5.3), None, None),
             ((4.3, -9.4), None, None), ((6.008, -11.546), (7.9598, -10.5300), (6.633, -8.775, 0.1))]
        sk = sketch("Top Plane", "Sketch_PocketEnd", [[(z(p), None if c is None else z(c), pr) for p, c, pr in P]])
        boss(sk, "Boss_PocketEnd_z06", 0.55, False, start=0.05)
        lo = [((0, y1, .1), (0, y1, 3.1), None), ((0, -6, .6), None, None), ((0, -6, 1.2), None, None), ((0, -3.5, 1.2), None, None), ((0, -3.5, .1), None, None)]
        cut(sketch("Front Plane", "Sketch_PocketRunout", [lo]), "Cut_PocketRunout_R3", [body_near((8.0, -8.0, 0.3))])
    if "combine" in STEPS:
        B = sorted(solids().values(), key=vol)
        arr = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, B)
        done(fm.InsertCombineFeature(15903, None, arr), "Combine_Stronger")
    if "round" in STEPS:
        m.ClearSelection2(True)
        cast(edge_at((-14.5, 6.256611 + (14.5 - 13.2901) * 1.31585, -0.6)), "IEntity").Select4(False, None)
        done(fm.FeatureFillet3(1 | 2 | 64 | 128, 1e-3, 0, 0, 0, 0, 0, None, None, None, None, None, None, None), "Fillet_NeckPad_R1")
