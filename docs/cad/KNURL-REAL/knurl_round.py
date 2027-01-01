"""KNURL-REAL: the side woods' knurl as the 2 mm ball leaves it. Runs inside SolidWorks (sw_run_script); edits the OPEN part `d`, saves nothing.
Every pass is a rod: a 2 mm round swept along the ball centre's path (the pass line laid on the skin moved Ball_D/2 - Depth outwards). The ends of each rod are rounded, then all rods are taken from the wood at once.
Kept: Plane_Passes, Sketch_PassBorder, Sketch_PassesDown, Sketch_PassesUp (Pitch, middle lines). Gone: the flat-bottomed cuts and their floor.
Traps (1 January 2027): a path on two faces is two edges SolidWorks won't join, so the skin is lofted with its seam at the front corner, off the knurl;
a multi-contour projected curve gives one edge per pass, and each can be a path by itself; the border (arcs and corners) needs a 3D sketch of its curve and contour selection;
rounds at the foot of crossed cuts are refused, on a separate rod they are not (one fillet feature per rod: it stays in one body)."""
exec(compile(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/grip_loft.py", encoding="utf-8").read().split("def half_grip")[0], "grip_loft", "exec"), globals())
BALL, DEPTH, END_R = 2.0, 0.8, 0.98
T0 = time.time()
sm, fm, skm = cast(d.SelectionManager, "ISelectionMgr"), cast(d.FeatureManager, "IFeatureManager"), cast(d.SketchManager, "ISketchManager")
names = lambda: [f.Name for f in features(d)]
segs = lambda n: list(cast(feature(d, n).GetSpecificFeature2(), "IReferenceCurve").GetSegments())
solids = lambda: [cast(b, "IBody2") for b in cast(d, "IPartDoc").GetBodies2(C.swSolidBody, False) or ()]


def say(*a):
    print("%5.1f s" % (time.time() - T0), *a)


def rm(n):
    d.ClearSelection2(True)
    assert feature(d, n).Select2(False, 0) and d.Extension.DeleteSelection2(0), n


def new(fn, name):
    a = set(names())
    fn()
    n = [x for x in names() if x not in a and not x.endswith("EndTag___")]
    assert n, "refused: " + name
    feature(d, n[0]).Name = name
    return feature(d, name)


def mark(obj, m, add=False):
    sd = sm.CreateSelectData()
    sd.Mark = m
    return cast(obj, "IEntity").Select4(add, sd)


def name_dim(feat, new_name, value):
    dd = feature(d, feat).GetFirstDisplayDimension()
    while dd:
        q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if "@" + feat + "@" in q.FullName and abs(q.Value - value) < 1e-6:
            q.Name = new_name
            return new_name + "@" + feat
        dd = feature(d, feat).GetNextDisplayDimension(dd)
    raise LookupError((feat, value))


def rod(name, dia=BALL):
    f = fm.InsertProtrusionSwept4(False, False, 0, False, False, 0, 0, False, 0, 0, 0, 0, False, False, True, 0, False, True, dia / 1e3, 0)
    assert f is not None, "rod refused: " + name
    cast(f, "IFeature").Name = name
    return name


def body(n):
    return cast(cast(feature(d, n).GetFaces()[0], "IFace2").GetBody(), "IBody2")


def combine(op, main, tools, name):
    d.ClearSelection2(True)
    f = fm.InsertCombineFeature({"cut": 15902, "add": 15903}[op], main, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, tools))
    assert f is not None, "combine refused " + name
    cast(f, "IFeature").Name = name


SD = 1 if mass(d)["com_mm"][1] > 0 else -1
with quiet():
    for n in ("Cut_PassesUp", "Cut_PassesDown", "Cut_PassBorder", "Move_KnurlFloor", "Surface_Skin", "Knurl"):
        rm(n)
    say("old knurl out", mass(d)["volume_mm3"], len(solids()), rebuild(d))
    smooth = mass(d)["volume_mm3"]
    d.ClearSelection2(True)
    for u, v0, v1, b, Rs, Re, Rc in GRIP:
        n = ("Up%d" % -u) if u < 0 else ("Down%d" % u)
        A, c = (v1 - v0) / 2, (v1 + v0) / 2
        X, Y = corner_centre(A, b, Rs, Re, Rc)
        k = Re / (Re - Rc)
        assert d.Extension.SelectByID2("Sketch_" + n, "SKETCH", (c + (A - Re) + (X - (A - Re)) * k) / 1e3, SD * Y * k / 1e3, -u / 1e3, True, 1, None, 0), n
    new(lambda: d.InsertLoftRefSurface2(False, True, True, 1.0, 0, 0), "Surface_Skin")
    big = lambda: max((cast(q, "IFace2") for q in feature(d, "Surface_Skin").GetFaces()), key=lambda q: q.GetArea())
    ymax = lambda f: max(abs(f.GetBox()[1]), abs(f.GetBox()[4]))
    for flip in (False, True):
        mark(big(), 0)
        new(lambda: d.InsertOffsetSurface((BALL / 2 - DEPTH) / 1e3, flip), "Surface_BallPath")
        if ymax(cast(feature(d, "Surface_BallPath").GetFaces()[0], "IFace2")) > ymax(big()):
            break
        rm("Surface_BallPath")
    off = name_dim("Surface_BallPath", "CentreOut", BALL / 2 - DEPTH)
    for sk, n in (("Sketch_PassBorder", "Curve_Border"), ("Sketch_PassesDown", "Curve_Down"), ("Sketch_PassesUp", "Curve_Up")):
        def go():
            d.ClearSelection2(True)
            feature(d, sk).Select2(False, 0)
            mark(feature(d, "Surface_BallPath").GetFaces()[0], 0, True)
            d.InsertProjectedSketch2(1 if SD > 0 else 0)
        new(go, n)
        say(n, len(segs(n)), rebuild(d))

    def path():
        d.ClearSelection2(True)
        skm.Insert3DSketch(True)
        mark(segs("Curve_Border")[0], 0)
        skm.SketchUseEdge3(False, False)
        d.ClearSelection2(True)
        skm.Insert3DSketch(True)
    new(path, "Path_Border")
    con = lambda: [cast(c, "ISketchContour") for c in cast(feature(d, "Path_Border").GetSpecificFeature2(), "ISketch").GetSketchContours()]
    say("Path_Border contours", len(con()), "status", cast(feature(d, "Path_Border").GetSpecificFeature2(), "ISketch").GetConstrainedStatus())
    assert len(con()) == 2

    def round_ends(name):
        """both ends of one rod, round as the ball: on a body of its own no neighbour can spoil it"""
        d.ClearSelection2(True)
        n = 0
        for q in (cast(x, "IFace2") for x in body(name).GetFaces()):
            if cast(q.GetSurface(), "ISurface").IsPlane():
                for e in q.GetEdges():
                    n += bool(mark(e, 1, True))
        assert n == 2, (name, n)
        f = fm.FeatureFillet3(2, END_R / 1e3, END_R / 1e3, 0, 0, 0, 0, em, em, em, em, em, em, em)
        assert f is not None, "ends refused: " + name
        k = name.replace("Pass", "Ends")
        cast(f, "IFeature").Name = k
        return name_dim(k, "End_R", END_R)
    em = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [])
    rods, dims, ends = ([], []), {}, []
    for i, t in enumerate(("Back", "Front")):
        sm.EnableContourSelection = True
        d.ClearSelection2(True)
        sd = sm.CreateSelectData()
        sd.Mark = 4
        con()[i].Select2(False, sd)
        n = rod("Pass_Border" + t)
        sm.EnableContourSelection = False
        rods[i].append(n)
    for fam in ("Down", "Up"):
        for i in range(len(segs("Curve_" + fam))):
            e = segs("Curve_" + fam)[i]
            if fam == "Up" and i == 0:
                continue                                       # 2 mm long, inside the border's corner: it cuts nothing of its own
            x = cast(cast(e, "IEdge").GetCurveParams3(), "ICurveParamData").StartPoint[0]
            d.ClearSelection2(True)
            mark(e, 4)
            rods[int(x > .018)].append(rod("Pass_%s%02d" % (fam, i + 1)))
    say(*(len(r) for r in rods), "rods, bodies", len(solids()), rebuild(d))
    for n in rods[0] + rods[1]:
        dims[n] = name_dim(n, "Ball_D", BALL)
        ends.append(round_ends(n))
    say("ends round", len(ends), rebuild(d))
    # border and first direction, then the second: all crossed rods in one cut is refused at some pitches
    for i, tag in enumerate(("Back", "Front")):
        for name, fam in (("Cut_Down" + tag, lambda n: "_Up" not in n), ("Cut_Up" + tag, lambda n: "_Up" in n)):
            big = sorted((b for b in solids() if b.GetMassProperties(1)[3] > 6e-7), key=lambda b: b.GetBodyBox()[0])
            assert len(big) == 2, len(big)
            main = big[i]
            combine("cut", main, [body(n) for n in rods[i] if fam(n)], name)
            say(name, mass(d)["volume_mm3"], "bodies", len(solids()), rebuild(d))
    # three shared values drive it all
    globals_set(d, {"Ball_D": BALL, "Depth": DEPTH, "Pitch": 4.4})
    em_ = cast(d.GetEquationMgr(), "IEquationMgr")
    eq = {off: '"Ball_D" / 2 - "Depth"', "Pitch@Sketch_PassesDown": '"Pitch"', "Pitch@Sketch_PassesUp": '"Pitch"'}
    eq.update({q: '"Ball_D"' for q in dims.values()})
    eq.update({q: '"Ball_D" * 0.49' for q in ends})
    for q, v in eq.items():
        assert em_.Add2(-1, '"%s" = %s' % (q, v), False) >= 0, q
    em_.EvaluateAll()
    say("equations", em_.GetCount(), "status", em_.Status, rebuild(d), mass(d)["volume_mm3"])
    for b in cast(d, "IPartDoc").GetBodies2(C.swSheetBody, False) or ():
        cast(b, "IBody2").HideBody(True)
    d.ClearSelection2(True)
allf = names()
i0, i1 = allf.index("Surface_Skin"), allf.index("Cut_UpFront")
d.ClearSelection2(True)
for n in ["Surface_Skin", "Surface_BallPath"] + [n for n in allf[i0:i1 + 1] if n.split("_")[0] in ("Curve", "Path", "Pass", "Ends", "Cut")]:
    feature(d, n).Select2(True, 0)
f = fm.InsertFeatureTreeFolder2(C.swFeatureTreeFolder_Containing)
if f is not None:
    cast(f, "IFeature").Name = "Knurl"
d.ClearSelection2(True)
t = time.time()
d.ForceRebuild3(False)
say("rebuild %.1f s" % (time.time() - t), "volume", mass(d)["volume_mm3"], "smooth wood", smooth, "bodies", len(solids()), whats_wrong(d))
pm = d.Extension.CustomPropertyManager("")
note = pm.Get2("Note")[0]
assert note.count("0.8 deep (drawn flat-bottomed)") == 1
pm.Set("Note", note.replace("0.8 deep (drawn flat-bottomed)", "0.8 deep, drawn as the ball leaves them"))
