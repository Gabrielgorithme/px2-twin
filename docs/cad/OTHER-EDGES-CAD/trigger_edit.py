"""OTHER-EDGES on the trigger halves. TriggerLeft's Sketch1: the R1.05 corner and its R0.1 edge break between the R26 front edge and the web's lower edge become one R3.0.
Three places hung on that corner's own decimals (D51, D52, D56, D61, FrontArcLow_X): the web's edge is now level at 17.0 and ends at 7.45, the place D61 held gets its own size.
Chamfer4 (0.5 x 45) takes two more edges behind the shoulder, no tangent propagation. TriggerRight must follow. For run_edit.py. Sizes: docs/handoffs/OTHER-EDGES.md."""
EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]
DV, WEB_R, WEB_X, WEB_Y = 11.23, 3.0, 7.45, 17.0
C_FRONT, R_FRONT = (24.10336, 30.071914), 26.0
# name, (far end, end the section stands on), way out of the metal in the outline
BACK = [("Back", ((-12.84, 16.015, 0.0), (-10.806, 6.449, 0.0)), (-0.978, -0.208)), ("Blade", ((-17.618, 24.911, -1.5), (-14.159, 21.511, -1.5)), (-0.743, -0.669))]
MOVES = {("Arc21", "p0"), ("Line6", "p0"), ("Line6", "p1"), ("Line7", "p0")}


def segments(d, name="Sketch1"):
    import sketch_intent as SI
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)
    xy = lambda i: tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in (0, 1))  # noqa: E731
    return {s["name"]: {"r": (s.get("r") or 0) * 1e3, **{k: xy(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw}, sk.GetConstrainedStatus()


def drop_dim(d, name):
    """a size of a sketch can only be deleted with the sketch open"""
    d.ClearSelection2(True)
    assert feature(d, "Sketch1").Select2(False, 0)
    d.EditSketch()
    try:
        d.ClearSelection2(True)
        assert cast(d.Extension, "IModelDocExtension").SelectByID2("%s@Sketch1@%s" % (name, os.path.basename(d.GetPathName())), "DIMENSION", 0, 0, 0, False, 0, None, 0), (name, "not selected")
        d.EditDelete()
    finally:
        d.ClearSelection2(True)
        cast(d.SketchManager, "ISketchManager").InsertSketch(True)
    assert not any(t.startswith(name + " = ") for t in sketch_describe(d, "Sketch1")["cotes"]), (name, "still there")


def ends(e):
    e = cast(e, "IEdge")
    return [tuple(c * 1e3 for c in cast(v, "IVertex").GetPoint()) for v in (e.GetStartVertex(), e.GetEndVertex()) if v]


def bevel(d, tag, far_end, at, out, w=0.5):
    """0.5 x 45 bevel on one edge: plane square to the edge at its end, a triangle on the edge, swept along that edge only"""
    fm = cast(d.FeatureManager, "IFeatureManager")
    v0 = mass(d)["volume_mm3"]

    def edge():
        got = [e for b in bodies(d) for e in cast(b, "IBody2").GetEdges() if len(ends(e)) == 2
               and min(max(math.dist(ends(e)[0], x), math.dist(ends(e)[1], y)) for x, y in ((far_end, at), (at, far_end))) < 0.02]
        assert len(got) == 1, (tag, len(got))
        return cast(got[0], "IEdge")
    sel = cast(d.SelectionManager, "ISelectionMgr")

    def pick(x, mark, add):
        sd = cast(sel.CreateSelectData(), "ISelectData")
        sd.Mark = mark
        assert cast(x, "IEntity").Select4(add, sd)
    e = edge()
    vx = min((e.GetStartVertex(), e.GetEndVertex()), key=lambda v: math.dist([c * 1e3 for c in cast(v, "IVertex").GetPoint()], at))
    P = [c * 1e3 for c in cast(vx, "IVertex").GetPoint()]
    on_path = tuple(c * 1e3 for c in e.GetClosestPointOn(*[(x + y) / 2e3 for x, y in zip(far_end, at)])[:3])
    d.ClearSelection2(True)
    pick(e, 0, False)
    pick(vx, 1, True)
    pl = fm.InsertRefPlane(C.swRefPlaneReferenceConstraint_Perpendicular, 0, C.swRefPlaneReferenceConstraint_Coincident, 0, 0, 0)
    assert pl is not None, (tag, "plane refused")
    pl = [f for f in features(d) if ftype(f) == "RefPlane"][-1]
    pl.Name = "Plane_Bevel" + tag
    n = math.hypot(*out)
    q = (P[0] - out[0] / n * w, P[1] - out[1] / n * w, P[2])
    low = (P[0], P[1], P[2] - w)
    side = [(a + b) / 2 for a, b in zip(P, (P[0], P[1], -5.25))]
    s = sketch_from_intent(d, "Sketch_Bevel" + tag, "Plane_Bevel" + tag, points={"E": tuple(P), "In": q, "Down": low},
                           entities={"Top": ("line", "E", "In"), "Side": ("line", "E", "Down"), "Slope": ("line", "Down", "In")},
                           refs={"Corner": tuple(side), "Path": on_path},
                           relations=[("collinear", "Side", "Corner"), ("pierce", "E", "Path"), ("perpendicular", "Top", "Side"), ("equal", "Top", "Side")],
                           dims={"Bevel%s_W" % tag: ("len", "Top", w)})
    d.ClearSelection2(True)
    assert feature(d, "Sketch_Bevel" + tag).Select2(False, 1)
    pick(edge(), 4, True)
    f = fm.InsertCutSwept5(False, True, 0, False, False, 0, 0, False, 0, 0, 0, 0, True, True, 0, True, True, False, False, False, 0, 0)
    assert f is not None, (tag, "sweep refused")
    f = cast(f, "IFeature")
    f.Name = "Bevel_" + tag
    return {"status": s["status"], "volume": mass(d)["volume_mm3"] - v0, "errors": whats_wrong(d)}


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    v0 = [mass(d)["volume_mm3"] for d in (left, right)]
    assert abs(v0[0] - 3346.922) < 0.01 and abs(v0[1] - 3236.178) < 0.01, v0
    activate(left)
    old, st = segments(left)
    assert st == 3
    # ---- outline: first the place D61 held, then the corner
    drop_dim(left, "D61")
    ex = old["Arc32"]["p1"][0]
    r = sketch_edit(left, "Sketch1", dims={"LowerArcEnd_X": ("x", "O", "Arc32.end", ex)}, why={"LowerArcEnd_X": "where it was: was measured from the front corner"})
    print("place", {k: r[k] for k in ("status", "moved_mm")})
    drop_dim(left, "FrontArcLow_X")
    cy = WEB_Y + WEB_R
    cx = C_FRONT[0] - math.sqrt((R_FRONT - WEB_R) ** 2 - (cy - C_FRONT[1]) ** 2)
    k = R_FRONT / (R_FRONT - WEB_R)
    a = (C_FRONT[0] + (cx - C_FRONT[0]) * k, C_FRONT[1] + (cy - C_FRONT[1]) * k)
    r = sketch_edit(left, "Sketch1", remove=["Arc28", "Arc29"],
                    points={"Arc21.start": (*a, 0), "Line6.start": (cx, WEB_Y, 0), "Line6.end": (WEB_X, WEB_Y, 0), "WC": (cx, cy, 0)},
                    entities={"WebCorner": ("arc", "WC", "Arc21.start", "Line6.start", "ccw")},
                    relations=[("along_x", "Line6"), ("tangent", "WebCorner", "Arc21"), ("tangent", "WebCorner", "Line6"), ("equal", "Arc30", "Arc31")],
                    dims={"Web_Y": ("y", "O", "Line6.end", WEB_Y), "Web_X": ("x", "O", "Line6.end", WEB_X), "WebCorner_R": ("rad", "WebCorner", WEB_R)})
    print("corner", {q: r[q] for q in ("status", "moved_mm", "relations_not_added") if q in r})
    assert not rebuild(left), whats_wrong(left)
    new, st = segments(left)
    assert st == 3, st
    far = {n + q: math.dist(s[q], new[n][q]) for n, s in old.items() if n in new for q in s if q != "r" and (n, q) not in MOVES}
    top = max(far.items(), key=lambda q: q[1])
    print("rest of the outline moved most", top, "web's end", new["Line6"], "before", old["Line6"])
    assert top[1] < 0.001, sorted(far.items(), key=lambda q: -q[1])[:8]
    v1 = mass(left)["volume_mm3"]
    print("corner adds", v1 - v0[0], "(solved shape 13.08)")

    # ---- the bevel
    # Chamfer4 can't take these two edges (tried on the copy): both run on smoothly into the next curve, and without propagation SolidWorks extends the bevel straight
    # through the trigger, 22.6 mm3 instead of 1.8. So the pass gets its own section, swept along each edge and ending square where the edge ends. They stand just
    # before Fillet7 (R20, blade floor into the step), which splits the blade's edge and lifts its last 1.9 mm by up to 0.07.
    fm = cast(left.FeatureManager, "IFeatureManager")
    v1 = mass(left)["volume_mm3"]
    assert fm.EditRollback(C.swMoveRollbackBarToBeforeFeature, "Fillet7")
    try:
        for tag, (far_end, at), out in BACK:
            r = bevel(left, tag, far_end, at, out)
            print(tag, r)
    finally:
        fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    assert not rebuild(left), whats_wrong(left)
    print("bevels take off", mass(left)["volume_mm3"] - v1, "(solved shape -1.85)")
    for c in ("RightBlank", "Default"):
        assert left.ShowConfiguration2(c) and not rebuild(left), (c, whats_wrong(left))
        assert not any(feature(left, n).IsSuppressed() for n in ("Chamfer4", "Bevel_Back", "Bevel_Blade")), c
        print(c, mass(left)["volume_mm3"])
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    v2 = [mass(d)["volume_mm3"] for d in (left, right)]
    print("changes", [y - x for x, y in zip(v0, v2)])
    assert all(abs(y - x - DV) < 0.25 for x, y in zip(v0, v2)), (v0, v2)
    activate(left)
    return {"volume_mm3": [v0, v2]}
