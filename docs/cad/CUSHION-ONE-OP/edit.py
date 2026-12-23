"""CUSHION-ONE-OP: the flange of `2x1 Oblong Slider` and `2x2 Oblong Slider` covers the whole oblong body.

At each end four things close the notch: the body's end round and two straight sides, tangent to it and to the round flange.
- `2x1`: the straight sides are in Sketch1 and Boss-Extrude1 (the flange) takes the areas they close.
- `2x2`: Boss-Extrude1 is left alone, because four mates of A. Slider sit on its end face and SolidWorks gives that face a new identity when the
  areas change (tried on a copy: all four broke at the next rebuild). Each end is its own extrusion, `Flange-End1` and `Flange-End2`, merged into
  the flange. `Flange-End2` is suppressed in RearPin_D5, where that body end already lies inside the round flange and no tangent side exists.
edit(root) changes, rebuilds and checks; it saves nothing. `root` is the CAD folder (his, or a copy).
"""
EDITS = ["Bearings/2x1 Oblong Slider.SLDPRT", "Bearings/2x2 Oblong Slider.SLDPRT"]


def expected(R, r, ends, bore, flange, body, flat=3e-3):
    """volume, mm3: flange area (round flange and body end joined by tangent sides) and oblong body, less the bore"""
    a = math.pi * R * R
    for c in ends:
        k = math.acos((R - r) / c)                       # half angle of the arc the end replaces
        a += c * math.sin(k) * (R + r) - k * R * R + k * r * r
    return 1e9 * (a * flange + (math.pi * r * r + 2 * r * flat) * body - math.pi * bore * bore * (flange + body))


VOLUME = {(False, "Default"): expected(3e-3, 2.05e-3, (1.5e-3, 1.5e-3), 1.5e-3, 1e-3, 4e-3),
          (True, "Default"): expected(3e-3, 2.05e-3, (1.5e-3, 1.5e-3), 1.5e-3, 2e-3, 2e-3),
          (True, "RearPin_D5"): expected(4e-3, 3.05e-3, (2.5e-3,), 2.5e-3, 2e-3, 2e-3)}


def segs(sk):
    return {cast(s, "ISketchSegment").GetName(): cast(s, "ISketchSegment") for s in sk.GetSketchSegments()}


def relate(d, kind, *ents):
    d.ClearSelection2(True)
    for i, e in enumerate(ents):
        assert e.Select4(i > 0, None), f"{kind}: entity {i} not selected"
    d.SketchAddConstraints(kind)
    d.ClearSelection2(True)


def join(d, a, b):
    """one point of two; a line drawn onto an existing end already shares it"""
    a, b = cast(a, "ISketchPoint"), cast(b, "ISketchPoint")
    if tuple(a.GetID()) != tuple(b.GetID()):
        relate(d, "sgMERGEPOINTS", a, b)


def tangent_ends(R, c, r):
    """the two points (upper half, m) of the straight side between circle (0, R) and circle (c, r)"""
    k = (R - r) / abs(c)
    n = (math.copysign(k, c), math.sqrt(1 - k * k))
    return (R * n[0], R * n[1]), (c + r * n[0], r * n[1])


def side_line(d, R, c, r, up, circle, end):
    (x0, y0), (x1, y1) = tangent_ends(R, c, r)
    ln = cast(d.SketchManager.CreateLine(x0, up * y0, 0, x1, up * y1, 0), "ISketchSegment")
    l = cast(ln, "ISketchLine")
    relate(d, "sgCOINCIDENT", cast(l.GetStartPoint2(), "ISketchPoint"), circle)
    relate(d, "sgCOINCIDENT", cast(l.GetEndPoint2(), "ISketchPoint"), end)
    relate(d, "sgTANGENT", ln, circle)
    relate(d, "sgTANGENT", ln, end)
    return ln


def open_sketch(d, f):
    d.ClearSelection2(True)
    assert f.Select2(False, 0)
    d.EditSketch()
    d.SketchManager.AddToDB = True


def close_sketch(d):
    d.SketchManager.AddToDB = False
    d.SketchManager.InsertSketch(True)
    d.ClearSelection2(True)


def flange_areas(d, R):
    """Boss-Extrude1 keeps the areas it had and takes those of Sketch1 outside the round flange (radius R): at each end the body's cap and the
    two slivers under the straight sides"""
    boss, sk = feature(d, "Boss-Extrude1"), cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch")

    def outside(r):
        ps = [cast(e, "IEdge").GetCurveParams2() for e in r.GetEdges()]
        return min(math.hypot(p[k], p[k + 1]) for p in ps for k in (0, 3)) > R - 1e-7

    x = cast(boss.GetDefinition(), "IExtrudeFeatureData2")
    assert x.AccessSelections(d, None)
    had = list(x.Contours)
    new = [r for r in (cast(r, "ISketchRegion") for r in sk.GetSketchRegions()) if outside(r)]
    assert len(new) == 6, len(new)
    x.Contours = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, had + new)
    assert boss.ModifyDefinition(x, d, None), "Boss-Extrude1 not modified"


def flange_end(d, name, R, c, r, end, depth):
    """one end of the 2x2's flange, tied to Sketch1's circle (Arc1) and body end (`end`); its depth equals Boss-Extrude1's"""
    d.ClearSelection2(True)
    flat = [f for f in features(d) if ftype(f) == "RefPlane"
            and abs(cast(cast(f.GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[8]) > 0.999]
    assert flat and flat[0].Select2(False, 0), "no plane across the bore"
    sm = d.SketchManager
    sm.InsertSketch(True)
    sm.AddToDB = True
    base = segs(cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch"))
    # this sketch may have another x axis than Sketch1: its points go through both transforms
    here = cast(d.SketchManager.ActiveSketch, "ISketch")
    old = cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch")
    A, B = list(cast(old.ModelToSketchTransform, "IMathTransform").ArrayData), list(cast(here.ModelToSketchTransform, "IMathTransform").ArrayData)
    assert not any(abs(v) > 1e-9 for v in A[9:12] + B[9:12])

    def to(p):
        m = [sum(A[3 * i + j] * (p + (0,))[j] for j in range(3)) for i in range(3)]       # Sketch1 -> model (rotation only)
        return [sum(m[i] * B[3 * i + j] for i in range(3)) for j in range(2)]

    (x0, y0), (x1, y1) = tangent_ends(R, c, r)
    p, q, q2, p2, cc = to((x0, y0)), to((x1, y1)), to((x1, -y1)), to((x0, -y0)), to((c, 0.0))
    o = to((0.0, 0.0))

    def arc_on(target, ctr, a, b, mid):
        turn = (a[0] - ctr[0]) * (mid[1] - ctr[1]) - (a[1] - ctr[1]) * (mid[0] - ctr[0])
        g = cast(sm.CreateArc(*ctr, 0, *a, 0, *b, 0, 1 if turn > 0 else -1), "ISketchSegment")
        relate(d, "sgCORADIAL", g, target)
        return g

    # closed on the round flange itself, not by a chord: in RearPin_D5 a chord would cut across the bore and fill part of it
    arcs = (arc_on(base["Arc1"], o, p2, p, to((math.copysign(R, c), 0.0))), arc_on(base[end], cc, q2, q, to((c + math.copysign(r, c), 0.0))))
    for u, v in ((p, q), (p2, q2)):
        ln = cast(sm.CreateLine(*u, 0, *v, 0), "ISketchSegment")
        l = cast(ln, "ISketchLine")
        for z, at, g in ((l.GetStartPoint2, u, arcs[0]), (l.GetEndPoint2, v, arcs[1])):
            h = cast(g, "ISketchArc")
            join(d, z(), min((cast(w, "ISketchPoint") for w in (h.GetStartPoint2(), h.GetEndPoint2())),
                             key=lambda w: math.hypot(w.X - at[0], w.Y - at[1])))
            relate(d, "sgTANGENT", ln, g)
    sm.AddToDB = False
    sm.InsertSketch(True)
    sf = features(d)[-1]
    sf.Name = "Sketch-" + name
    assert cast(sf.GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, name + ": sketch not fully defined"
    d.ClearSelection2(True)
    assert sf.Select2(False, 0)
    old_dir = cast(feature(d, "Boss-Extrude1").GetDefinition(), "IExtrudeFeatureData2").ReverseDirection
    f = cast(d.FeatureManager.FeatureExtrusion3(True, False, old_dir, 0, 0, depth, 0, False, False, False, False, 0, 0, False, False, False, False,
                                                True, True, True, 0, 0, False), "IFeature")
    assert f is not None, name + " not made"
    f.Name = name
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    assert eq.Add2(-1, f'"D1@{name}" = "D1@Boss-Extrude1"', True) >= 0, "depth equation refused"
    return f


def edit(root):
    out = {}
    for path in EDITS:
        d = activate(open_doc(root + "/" + path))
        two = "2x2" in path
        start = cast(d.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name
        assert start == "Default" and not whats_wrong(d)
        if two:
            flange_end(d, "Flange-End1", 3e-3, -1.5e-3, 2.05e-3, "Arc3", 2e-3)
            f = flange_end(d, "Flange-End2", 3e-3, 1.5e-3, 2.05e-3, "Arc4", 2e-3)
            for g in (f, feature(d, "Sketch-Flange-End2")):
                assert g.SetSuppression2(0, 3, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, ["RearPin_D5"]))
        else:
            f = feature(d, "Sketch1")
            open_sketch(d, f)
            s = segs(cast(f.GetSpecificFeature2(), "ISketch"))
            for c, end in ((-1.5e-3, "Arc3"), (1.5e-3, "Arc4")):
                for up in (1, -1):
                    side_line(d, 3e-3, c, 2.05e-3, up, s["Arc1"], s[end])
            close_sketch(d)
            flange_areas(d, 3e-3)
        for cfg in d.GetConfigurationNames()[::-1]:          # ends on Default, as he left it
            d.ShowConfiguration2(cfg)
            d.ForceRebuild3(False)
            assert not whats_wrong(d), (path, cfg, whats_wrong(d))
            assert cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, (path, cfg, "Sketch1")
            out[path + " | " + cfg] = m = mass(d)
            assert abs(m["volume_mm3"] - VOLUME[two, cfg]) < 0.01, (path, cfg, m["volume_mm3"])
    return out
