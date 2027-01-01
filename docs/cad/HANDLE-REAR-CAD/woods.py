"""HandleWoodLeft / HandleWoodRight (the grip's outer wood): the tip at the junction goes on to the metal (docs/handles/rear/CAD.md).
The tip was there all along: Boss_Grip's skin reaches it, and the room for the side plates (Sketch_PlateRoom, up to 11.0 from the middle) cut it off. That sketch now ends 2.6 in front of the part's zero, square to the top edge, with the cutter's round.
state["rear_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
A18, A24 = math.radians(18), math.radians(24.8)
U, M = (math.cos(A18), math.sin(A18)), (-math.sin(A24), math.cos(A24))
for NAME in ("HandleWoodLeft", "HandleWoodRight"):
    d = begin(NAME)
    v0 = mass(d)["volume_mm3"]
    s = "Sketch_PlateRoom"
    sk = cast(cast(feature(d, s), "IFeature").GetSpecificFeature2(), "ISketch")
    T = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    at = lambda p: tuple((p.X * T[i] + p.Y * T[3 + i] + T[9 + i]) * 1e3 for i in (0, 2))
    L_ = []
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        k = cast(g, "ISketchLine")
        L_.append((g.GetName(), at(cast(k.GetStartPoint2(), "ISketchPoint")), at(cast(k.GetEndPoint2(), "ISketchPoint"))))
    near = lambda p: next(n + (".start" if math.dist(a, p) < .1 else ".end") for n, a, b_ in L_ if n != rear and min(math.dist(a, p), math.dist(b_, p)) < .1)
    rear = next(n for n, a, b_ in L_ if abs(a[0] + 40) < .1 and abs(b_[0] + 40) < .1)
    low = next(p for n, a, b_ in L_ if n == rear for p in (a, b_) if p[1] < 0)
    lo, hi = near(low), near((-40, 35))
    X = lambda u, m: ((u * M[1] - m * U[1]) / (U[0] * M[1] - M[0] * U[1]), (U[0] * m - M[0] * u) / (U[0] * M[1] - M[0] * U[1]))
    c = X(2.6 + 1.1, 2.2 + 1.1)
    with quiet():
        d.ClearSelection2(True)                                       # the old rear end's own dimension
        activate(d)
        assert feature(d, s).Select2(False, 0)
        d.EditSketch()
        assert cast(d.Extension, "IModelDocExtension").SelectByID2("Rear_X@" + s, "DIMENSION", 0, 0, 0, False, 0, None, 0)
        d.EditDelete()
        cast(d.SketchManager, "ISketchManager").InsertSketch(False)
        done(sketch_edit(d, s, remove=[rear], points={lo: (c[0] - M[0] * 1.1, 0, c[1] - M[1] * 1.1), hi: ((2.6 - 35 * U[1]) / U[0], 0, 35), "c": (c[0], 0, c[1]), "t": (c[0] - U[0] * 1.1, 0, c[1] - U[1] * 1.1)},
                         entities={"Corner": cw("c", lo, "t"), "TipEnd": ("line", "t", hi)},
                         relations=[("tangent", lo.split(".")[0], "Corner"), ("tangent", "Corner", "TipEnd"), ("perpendicular", "TipEnd", "TopEdge")],
                         dims={"Cutter_R": ("rad", "Corner", 1.1), "TipEnd_D": ("dist", "O", "TipEnd", 2.6)}, refs={"TopEdge": sk_line(d, "Sketch_Top", (-60, 0, -13.71), (60, 0, 25.28))}))
    print(NAME, v0, "->", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    q = sketch_quality(d)
    print(q["editable"], q["agent_ok"], q["why"], q["agent_why"])
    step_out(NAME, "_a")
    if state.get("rear_save"):
        save(d, add_note("The tip at the junction runs on to the metal (1 January 2027): the room for the side plates ends before it, with a 2 mm cutter's round."), strict=False)
