"""TENS-BAR-CAD: the new cable bar in Tensioner.SLDPRT. Runs inside SolidWorks (sw_run_script) with nothing open; state["tb_root"] = a PX2 folder (a copy, or his own for the replay), state["tb_save"] = True to save.
His mount is corrected in its own sketches, everything that only made the old arms goes out, the sculpted arms come in as one fixed body (Skin_Arms.step), his own knob and screw sketches cut them."""
ROOT = state["tb_root"]
T0, J = time.time(), 21.8
GONE = """Join_Tip_B_Fusion Import_Tip_B_Fusion Join_Tip_B_clean Import_Tip_B_clean Cut_KeepOld Sketch_KeepOld Chamfer_LowRear Fillet_RibValley Mirror_WideEdge Cut_WideEdgeUnder Cut_WideEdgeTop Sketch_WideEdge
Chamfer1 Fillet23 Fillet22 Fillet24 Fillet13 Mirror1 Boss_CornerRib Sketch_RibDirection Sketch_CornerRib Plane_CornerRib Fillet_RootOut Fillet_RootIn Boss-Extrude5 Boss-Extrude4 Sketch_Arm Sketch_Plate Boss-Extrude3 Sketch4 Boss-Extrude2 Sketch3""".split()
say = lambda *a: print("%5.1f" % (time.time() - T0), *a)  # noqa: E731
DISP = lambda v: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, v)  # noqa: E731

assert not docs(), [x.GetTitle() for x in docs()]
src = open_doc(r"C:\PX2work\sw_jobs\TENS-BAR-CAD\out\TB_skin2.SLDPRT", readonly=True)      # Skin_Arms.step read once by skin_in.py: reading the STEP again and again crashed SolidWorks
assert len(bodies(src)) == 1 and bodies(src)[0].GetType() == 0
skin = cast(cast(bodies(src)[0], "IBody2").Copy(), "IBody2")
d = open_doc(ROOT + r"\Components\Tensioner.SLDPRT")
activate(d)
fm, sm, ext = cast(d.FeatureManager, "IFeatureManager"), cast(d.SketchManager, "ISketchManager"), cast(d.Extension, "IModelDocExtension")
assert d.ConfigurationManager.ActiveConfiguration.Name == "Default"


def drop(n):
    f = feature(d, n)
    if f is None:
        return
    d.ClearSelection2(True)
    assert f.Select2(False, 0), n
    assert ext.DeleteSelection2(0), ("not deleted", n)


def line_ends(sk, name):
    for s in cast(feature(d, sk).GetSpecificFeature2(), "ISketch").GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetName() == name:
            x = cast(s, "ISketchLine" if s.GetType() == 0 else "ISketchArc")
            return [tuple(round(v * 1e3, 3) for v in (p.X, p.Y)) for p in (cast(x.GetStartPoint2(), "ISketchPoint"), cast(x.GetEndPoint2(), "ISketchPoint"))]
    raise LookupError(name)


def chamfer(name, test, w, dims, n):
    """equal bevel of w at 45 degrees on the edges whose middle passes the test"""
    d.ClearSelection2(True)
    got = []
    for b_ in bodies(d):
        for e in cast(b_, "IBody2").GetEdges():
            e = cast(e, "IEdge")
            c = cast(e.GetCurveParams3(), "ICurveParamData")
            m = [v * 1e3 for v in e.Evaluate2((c.UMinValue + c.UMaxValue) / 2, 0)[:3]]
            if test(m):
                got.append([round(v, 2) for v in m])
                assert cast(e, "IEntity").Select4(True, None)
    say(name, len(got), got)
    assert len(got) == n, (name, got)
    f = fm.InsertFeatureChamfer(0, 1, w / 1e3, math.pi / 4, 0, 0, 0, 0)
    assert f is not None, name
    f = cast(f, "IFeature")
    f.Name = name
    x = cast(f.GetDefinition(), "IChamferFeatureData2")
    if x.TangentPropagation:                                     # on by itself, whatever the options say: the low bevel would run on past its start
        assert x.AccessSelections(d, None)
        x.TangentPropagation = False
        if not f.ModifyDefinition(x, d, None):
            x.ReleaseSelectionAccess()
            raise RuntimeError(name)
    say(name, "faces", f.GetFaceCount(), whats_wrong(d))
    i, dd = 0, f.GetFirstDisplayDimension()
    while dd is not None:
        cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension").Name = dims[i]
        i, dd = i + 1, f.GetNextDisplayDimension(dd)


with quiet():
    # out: trial tips, old arms; the corner pass first lets go of the old arm's sketch
    for n in GONE[:GONE.index("Mirror1") + 1]:
        drop(n)
    drop("Cut_CornerPass"), drop("Sketch_CornerPass")
    for n in GONE[GONE.index("Mirror1") + 1:GONE.index("Boss-Extrude2")]:
        drop(n)
    for c in ("Tip B clean", "Tip B Fusion"):
        assert d.DeleteConfiguration2(c), c
    say("out", [f.Name for f in features(d)][18:], [*d.GetConfigurationNames()])
    # his block: one extrude over the whole width (was 13.2 and a second one), cut short at the joint
    set_dim(d, "D1@Boss-Extrude1", value_mm=21.1)
    say("block", mass(d)["volume_mm3"])
    # the cross screw's sketch sat on the second extrude: now on his Front Plane, cut both ways
    d.ClearSelection2(True)
    assert feature(d, "Sketch9").Select2(False, 0) and feature(d, "Front Plane").Select2(True, 0)
    say("Sketch9 on the Front Plane", ext.ChangeSketchPlane(1, None))
    f = feature(d, "Cut-Extrude3")
    x = cast(f.GetDefinition(), "IExtrudeFeatureData2")
    assert x.AccessSelections(d, None)
    x.BothDirections = True
    x.SetEndCondition(True, 1), x.SetEndCondition(False, 1)
    if not f.ModifyDefinition(x, d, None):
        x.ReleaseSelectionAccess()
        raise RuntimeError("Cut-Extrude3")
    drop("Boss-Extrude2"), drop("Sketch3")
    say(whats_wrong(d), [(i["radius_mm"], [round(v * 1e3, 2) for v in cast(q, "IFace2").GetBox()]) for q, i in find_faces(d, type="cylinder", radius_mm=2.05)])
    top, low = {n: line_ends("Sketch1", n) for n in ("Ligne7", "Ligne11")}, line_ends("Sketch1", "Ligne12")
    n, top = next((n, v) for n, v in top.items() if max(abs(p[0]) for p in v) > 40)
    a = n + "." + ("start" if abs(top[0][0]) > 40 else "end")
    u = "Ligne12." + ("start" if abs(low[0][0]) > 20 else "end")
    s = sketch_edit(d, "Sketch1", remove=("Ligne4", "Ligne5", "Arc5"), points={a: (J, 0, 0), u: (20.7, -9.5, 0), "K": (20.7, -6, 0), "L": (J, -9.3, 0)}, entities={"Joint": ("line", a, "L"), "Front": ("arc", "K", u, "L", "ccw")},
                    relations=[("along_y", "Joint"), ("tangent", "Front", "Ligne12")], dims={"Joint_X": ("x", "O", a, J), "Front_R": ("rad", "Front", 3.5), "Front_X": ("x", "O", "K", 20.7)})
    say("Sketch1", s.get("status"), s.get("moved_mm"), s.get("free"), whats_wrong(d))
    # his knob and bracket holes last in the tree, then back in front of them: corner, bevels and arms are made there
    for turn in range(4):
        for n in ("Cut_KnobSeat", "Plane_KnobAxis", "Cut-Extrude1", "Cut-Extrude3"):      # children first; the call's own answer is not reliable, the order is read instead
            now = [f.Name for f in features(d)]
            if now.index(n) < now.index("Cut-Extrude2"):
                ext.ReorderFeature(n, "Cut-Extrude2", 1)
    now = [f.Name for f in features(d)]
    assert all(now.index(n) > now.index("Cut-Extrude2") for n in ("Cut_KnobSeat", "Plane_KnobAxis", "Cut-Extrude1", "Cut-Extrude3", "Cut-Extrude6")), now[18:]
    assert fm.EditRollback(4, "Cut-Extrude2")
    say("before the corner", now[18:], "rolled back", [f.Name for f in features(d) if f.IsRolledBack()])
    # the corner pass, both sides in one sketch
    X, Z = 21.8, 17.55
    s = sketch_from_intent(d, "Sketch_CornerPass", "Top Plane", points={"C": (X, 0, Z), "Cm": (X, 0, -Z), "Q": (X, 0, 0)},
                           entities={"Mid": ("c-line", "O", "Q"), "Pass": ("circle", "C", 16), "Pass_m": ("circle", "Cm", 16)},
                           relations=[("along_x", "Mid"), ("same_x", "Q", "C"), ("symmetric", "C", "Cm", "Mid"), ("equal", "Pass", "Pass_m")],
                           dims={"Corner_D": ("dia", "Pass", 16), "Corner_X": ("x", "O", "C", X), "Corner_Z": ("z", "O", "C", Z)})
    say("Sketch_CornerPass", s["status"], s["moved_mm"], s["relations_not_added"], s["free"])
    d.ClearSelection2(True)
    assert feature(d, "Sketch_CornerPass").Select2(False, 0)
    f = fm.FeatureCut4(False, False, False, 1, 1, .01, .01, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    assert f is not None, ("corner pass", whats_wrong(d))
    f.Name = "Cut_CornerPass"
    say("mount", mass(d)["volume_mm3"], len(bodies(d)))
    side = lambda m: -3.1 < m[0] < J - .01 and abs(m[2]) > 9.4  # noqa: E731
    chamfer("Chamfer1", lambda m: side(m) and abs(m[1]) < .001, 1.0, ("Edge_W", "Edge_A"), 4)
    # the arms: one fixed body, joined
    f = cast(cast(d, "IPartDoc").CreateFeatureFromBody3(skin, False, C.swCreateFeatureBodyCheck | C.swCreateFeatureBodySimplify), "IFeature")
    f.Name = "Skin_Arms"
    b2 = bodies(d)
    say("bodies", [(round(cast(b, "IBody2").GetMassProperties(1)[3] * 1e9, 1), b.GetFaceCount()) for b in b2])
    assert len(b2) == 2
    f = fm.InsertCombineFeature(C.SWBODYADD, None, DISP(b2))
    assert f is not None, "join"
    f.Name = "Join_Arms"
    assert len(bodies(d)) == 1
    say("joined", mass(d)["volume_mm3"], bodies(d)[0].GetFaceCount())
    # forward again: his holes cut the joined bar
    assert fm.EditRollback(1, "")
    d.EditRebuild3()
    say("order", [f.Name for f in features(d)][18:], whats_wrong(d))
    # the knob hole's top: the solved flare instead of the 0.6 bevel
    wall, brk, top = (line_ends("Sketch_KnobSeat", "Ligne%d" % i) for i in (4, 3, 2))
    say(wall, brk, top)
    w = "Ligne4." + ("start" if wall[0][1] > wall[1][1] else "end")
    t = "Ligne2." + ("start" if top[0][0] > top[1][0] else "end")
    s = sketch_edit(d, "Sketch_KnobSeat", remove=("Ligne3",), points={w: (63.5, -6.5, 38.55), "F": (64.0, -4.1, 38.55), "G": (69.5, -6.5, 38.55)},
                    entities={"Flare": ("arc", "G", w, "F", "cw"), "Break": ("line", "F", t)}, relations=[("tangent", "Flare", "Ligne4")],
                    dims={"Flare_R": ("rad", "Flare", 6), "Flare_H": ("y", w, t, 2.5), "TopBreak_H": ("y", "F", t, 0.1)})
    # the seat's cone runs 0.2 past the arm's underside (a spline now, not a plane: a cut that ends on it exactly is refused); same cone
    with_dim = lambda n: cast(d.Parameter(n + "@Sketch_KnobSeat"), "IDimension")  # noqa: E731
    with_dim("ArmUnder_Y").SetSystemValue3(.0142, 1, None), with_dim("Seat_R").SetSystemValue3(.007, 1, None)
    with_dim("ArmUnder_Y").Name, with_dim("Seat_R").Name = "SeatEnd_Y", "SeatEnd_R"
    with_dim("TopBreak_W").Name = "Mouth_W"                       # wall to rim, as before: 0.6 in all
    d.EditRebuild3()
    say("his cut again", whats_wrong(d))
    if whats_wrong(d):
        drop("Cut_KnobSeat")
        d.ClearSelection2(True)
        assert feature(d, "Sketch_KnobSeat").Select2(False, 0)
        f = fm.FeatureRevolve2(True, True, False, True, False, False, 0, 0, 2 * math.pi, 0, False, False, 0, 0, 0, 0, 0, True, True, True)
        assert f is not None, "knob seat"
        f = cast(f, "IFeature")
        f.Name = "Cut_KnobSeat"
        say("cut made again")
    say("Sketch_KnobSeat", s.get("status"), s.get("moved_mm"), s.get("free"), whats_wrong(d))
    d.ClearSelection2(True)
    assert ext.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 2, None, 0)
    for n in ("Cut-Extrude1", "Cut_KnobSeat"):
        assert feature(d, n).Select2(True, 1)
    f = fm.InsertMirrorFeature2(False, False, True, False, 0)
    assert f is not None, "mirror"
    f.Name = "Mirror_Knob"
    # plain names for what this task edited
    for n, v in {"D1@Boss-Extrude1": "Mount_W", "D11@Sketch1": "Mount_H", "D2@Sketch1": "Rear_X", "D1@Sketch9": "Screw_D", "D2@Sketch9": "Screw_X", "D3@Sketch9": "Screw_Y"}.items():
        cast(d.Parameter(n), "IDimension").Name = v
    for n, v in {"Sketch1": "Sketch_Mount", "Sketch9": "Sketch_CrossScrew"}.items():
        feature(d, n).Name = v
    dim_rename(d, "Screw_Y@Sketch_CrossScrew", "Screw_Y", why="where the same hole is in the handle halves (HandleStock Front_Z)")
d.ForceRebuild3(False)
say("end", mass(d), [b.GetFaceCount() for b in bodies(d)], [cast(b, "IBody2").Check3.Count for b in bodies(d)], whats_wrong(d))
say([f.Name for f in features(d)][18:])
if state.get("tb_save"):
    say(save_verified(d))
