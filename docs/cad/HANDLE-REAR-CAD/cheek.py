"""HandleCheekLeft / HandleCheekRight (the upper wood): its curved face becomes one smooth surface on today's own edges (docs/handles/rear/CAD.md).
Cut_Flow (loft through eleven level sections, the cause of the bumps) still makes the edges; its face is taken off and filled by one surface led by upright guide curves, each one conic.
state["rear_save"]: save at the end; state["cheek_sides"]: default both; state["guides"]: for trying."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
# name: x of the cut, aim point of the end tangents (from the middle, up), bulge
GUIDES = state.get("guides") or [("A", -6, 21, 6.75, .5), ("B", 6, 20.75, 2.6, .75)]
DISP = lambda q: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, q)
INTS = lambda q: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, q)


def flow_face():
    F = [cast(f, "IFace2") for b_ in SI._H().body_list(d) for f in b_.GetFaces()]
    return max((f for f in F if cast(f.GetFeature(), "IFeature").Name == "Cut_Flow" and not cast(f.GetSurface(), "ISurface").IsPlane()), key=lambda f: f.GetArea())


def cross(e, x, lo, hi):
    """where an edge crosses the plane at x, part mm; None if it does not"""
    a = e.GetCurveParams3()
    P = [e.Evaluate2(a.UMinValue + (a.UMaxValue - a.UMinValue) * i / 400, 0)[:3] for i in range(401)]
    P = [tuple(v * 1e3 for v in p) for p in P]
    for p, q in zip(P, P[1:]):
        if (p[0] - x) * (q[0] - x) <= 0 and p[0] != q[0]:
            t = (x - p[0]) / (q[0] - p[0])
            return tuple(p[i] + t * (q[i] - p[i]) for i in range(3))


for SD in state.get("cheek_sides") or (1, -1):
    NAME = "HandleCheekLeft" if SD > 0 else "HandleCheekRight"
    d = begin(NAME)
    FRONT = plane_facing(d, "x")
    v0 = mass(d)["volume_mm3"]
    fm = cast(d.FeatureManager, "IFeatureManager")
    with quiet():
        f = flow_face()
        E0 = [cast(e, "IEdge") for e in f.GetEdges()]
        mid = []
        for e in E0:
            a = e.GetCurveParams3()
            mid.append(e.Evaluate2((a.UMinValue + a.UMaxValue) / 2, 0)[:3])
        for k, x, ay, az, bulge in GUIDES:
            hit = sorted((p[2], p, i) for i, e in enumerate(E0) if (p := cross(e, x, 0, 0)))
            (_, p0, i0), (_, p1, i1) = hit[0], hit[-1]
            plane_new("Plane_Guide" + k, FRONT, abs(x), "Guide%s_X" % k, flip=x < 0)
            r = sketch_from_intent(d, "Sketch_Guide" + k, "Plane_Guide" + k, {"lo": (x, p0[1] + .2 * SD, p0[2] + .3), "aim": (x, ay * SD, az), "hi": (x, p1[1] - .2 * SD, p1[2] - .3)}, {"Guide": ("conic", "lo", "aim", "hi", bulge)}, [("pierce", "lo", "Low"), ("pierce", "hi", "High")],
                                   {"Aim_Y": ("y", "O", "aim", ay), "Aim_Z": ("z", "O", "aim", az), "Bulge": ("rho", "Guide", bulge)}, refs={"Low": SI._Ref(E0[i0], "IEntity"), "High": SI._Ref(E0[i1], "IEntity")})
            assert r["status"] == 3 and not r["free"], r                # the helper reports "pierce lo" as not added although it holds: both ends are read back instead
            for p in (p0, p1):
                q = cast(sk_point(d, "Sketch_Guide" + k, p).obj, "ISketchPoint")
                T = cast(cast(cast(feature(d, "Sketch_Guide" + k), "IFeature").GetSpecificFeature2(), "ISketch").ModelToSketchTransform, "IMathTransform").ArrayData
                uv = [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1e3 for j in (0, 1)]
                assert math.dist(uv, (q.X * 1e3, q.Y * 1e3)) < .01, ("end off its edge", k, p, uv, q.X * 1e3, q.Y * 1e3)
        at = lambda e: [sum(v) for v in zip(*(e.Evaluate2(u, 0)[:3] for u in (e.GetCurveParams3().UMinValue, e.GetCurveParams3().UMaxValue)))]
        rear, front = min(E0, key=lambda e: at(e)[0]), max((e for e in E0 if abs(at(e)[2]) > 1e-4), key=lambda e: at(e)[0])
        top = max((e for e in E0 if e not in (rear, front)), key=lambda e: at(e)[2])
        low = sorted((e for e in E0 if e not in (rear, front, top)), key=lambda e: at(e)[0])
        sd = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
        for name, es in (("Curve_Seam", low), ("Curve_Crease", [top]), ("Curve_Rear", [rear]), ("Curve_Front", [front])):
            d.ClearSelection2(True)
            sd.Mark = 1
            for e in es:
                assert cast(e, "IEntity").Select4(True, sd), name
            d.InsertCompositeCurve()
            g = features(d)[-1]
            assert g.GetTypeName2() == "CompositeCurve", (name, g.GetTypeName2())
            g.Name = name
        d.ClearSelection2(True)
        assert cast(flow_face(), "IEntity").Select4(False, None)
        assert cast(d.Extension, "IModelDocExtension").InsertDeleteFace(0), "face not taken off"
        features(d)[-1].Name = "Delete_FlowFace"
        d.ClearSelection2(True)
        ext = cast(d.Extension, "IModelDocExtension")
        for name, mark in [("Curve_Rear", 1)] + [("Sketch_Guide" + k[0], 1) for k in GUIDES] + [("Curve_Front", 1), ("Curve_Seam", 2), ("Curve_Crease", 2)]:
            kind = "SKETCH" if name.startswith("Sk") else "REFERENCECURVES"
            assert ext.SelectByID2(name, kind, 0, 0, 0, True, mark, None, 0), name
        n0 = len(features(d))
        d.InsertLoftRefSurface2(False, True, False, 1, 0, 0)
        assert len(features(d)) > n0, ("loft refused", whats_wrong(d))
        features(d)[-1].Name = "Loft_Flow"
        d.ClearSelection2(True)
        sd.Mark = 1
        for b_ in cast(d, "IPartDoc").GetBodies2(C.swSheetBody, False):
            assert cast(b_, "IBody2").Select2(True, sd)
        g = fm.InsertSewRefSurface(True, True, True, 2e-5, 1e-4)
        assert g is not None, "knit refused"
        cast(g, "IFeature").Name = "Knit_Flow"
    print(NAME, v0, "->", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    q = sketch_quality(d)
    print(q["editable"], q["agent_ok"], q["why"], q["agent_why"])
    step_out(NAME, "_a")
    if state.get("rear_save"):
        save(d, strict=False)
