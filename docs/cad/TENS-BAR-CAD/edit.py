"""TENS-BAR-CAD: the new cable bar in Tensioner.SLDPRT. Runs inside SolidWorks (sw_run_script) with nothing open; state["tb_root"] = a PX2 folder (a copy, or his own for the replay), state["tb_save"] = True to save.
His mount is corrected in its own sketches, everything that only made the old arms goes out, the sculpted arms come in as one fixed body (Skin_Arms.step), his own knob and screw sketches cut them."""
ROOT = state["tb_root"]
T0, J = time.time(), 24.9
GONE = """Join_Tip_B_Fusion Import_Tip_B_Fusion Join_Tip_B_clean Import_Tip_B_clean Cut_KeepOld Sketch_KeepOld Chamfer_LowRear Fillet_RibValley Mirror_WideEdge Cut_WideEdgeUnder Cut_WideEdgeTop Sketch_WideEdge
Chamfer1 Fillet23 Fillet22 Fillet24 Mirror1 Boss_CornerRib Sketch_RibDirection Sketch_CornerRib Plane_CornerRib Fillet_RootOut Fillet_RootIn Boss-Extrude5 Boss-Extrude4 Sketch_Arm Sketch_Plate Boss-Extrude3 Sketch4 Boss-Extrude2 Sketch3""".split()
say = lambda *a: print("%5.1f" % (time.time() - T0), *a)  # noqa: E731
DISP = lambda v: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, v)  # noqa: E731

assert not docs(), [x.GetTitle() for x in docs()]
src = open_doc(r"C:\PX2work\sw_jobs\TENS-BAR-CAD\out\TB_skin.SLDPRT", readonly=True)      # Skin_Arms.step read once by skin_in.py: reading the STEP again and again crashed SolidWorks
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
    top, arc = {n: line_ends("Sketch1", n) for n in ("Ligne7", "Ligne11")}, line_ends("Sketch1", "Arc5")
    say(top, arc)
    n, top = next((n, v) for n, v in top.items() if max(abs(p[0]) for p in v) > 40)
    a = n + "." + ("start" if abs(top[0][0]) > 40 else "end")
    u = "Arc5." + ("start" if abs(arc[0][0]) > 30 else "end")
    s = sketch_edit(d, "Sketch1", remove=("Ligne4", "Ligne5"), points={a: (J, 0, 0), u: (J, -7.1, 0)}, entities={"Joint": ("line", a, u)}, relations=[("along_y", "Joint")],
                    dims={"Joint_X": ("x", "O", a, J), "Under_R": ("rad", "Arc5", 12), "Under_X": ("x", "O", "Arc5.center", 31.5), "Under_Y": ("y", "O", "Arc5.center", 17.1)})
    say("Sketch1", s.get("status"), s.get("moved_mm"), s.get("free"), whats_wrong(d))
    # the corner pass, both sides in one sketch; each round is two arcs that meet at its deepest point, where the low bevel starts
    X, Z, R = 21.8, 17.55, 8.0
    pts = {"C": (X, 0, Z), "W": (X - R, 0, Z), "N": (X, 0, Z - R), "E": (X + R, 0, Z)}
    pts |= {n + "m": (x, y, -z) for n, (x, y, z) in pts.items()}
    s = sketch_from_intent(d, "Sketch_CornerPass", "Top Plane", points=pts | {"Q": (X, 0, 0)},
                           entities={"Mid": ("c-line", "O", "Q"), "Rear": ("arc", "C", "W", "N", "cw"), "Front": ("arc", "C", "N", "E", "cw"), "Lid": ("line", "E", "W"),
                                     "Rear_m": ("arc", "Cm", "Wm", "Nm", "ccw"), "Front_m": ("arc", "Cm", "Nm", "Em", "ccw"), "Lid_m": ("line", "Em", "Wm")},
                           relations=[("along_x", "Mid"), ("along_x", "Lid"), ("coincident", "C", "Lid"), ("same_x", "N", "C"), ("same_x", "Q", "C"), *[("symmetric", n, n + "m", "Mid") for n in "CWNE"]],
                           dims={"Corner_R": ("rad", "Rear", R), "Corner_X": ("x", "O", "C", X), "Corner_Z": ("z", "O", "C", Z)})
    say("Sketch_CornerPass", s["status"], s["moved_mm"], s["relations_not_added"], s["free"])
    d.ClearSelection2(True)
    assert feature(d, "Sketch_CornerPass").Select2(False, 0)
    f = fm.FeatureCut4(False, False, False, 1, 1, .01, .01, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    assert f is not None, ("corner pass", whats_wrong(d))
    f.Name = "Cut_CornerPass"
    say("mount", mass(d)["volume_mm3"], len(bodies(d)))
    side = lambda m: -3.1 < m[0] < J - .01 and abs(m[2]) > 9.4  # noqa: E731
    chamfer("Chamfer1", lambda m: side(m) and abs(m[1]) < .001, 1.0, ("Edge_W", "Edge_A"), 6)
    chamfer("Chamfer_LowRear", lambda m: side(m) and m[1] < -5 and X < m[0], 1.3, ("LowEdge_W", "LowEdge_A"), 4)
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
    # his holes cut the joined bar
    last = "Join_Arms"
    for n in ("Cut-Extrude6", "Cut-Extrude1", "Plane_KnobAxis", "Cut_KnobSeat"):
        assert ext.ReorderFeature(n, last, C.swMoveAfter), ("reorder", n, last)
        last = n
    d.EditRebuild3()
    say("order", [f.Name for f in features(d)][18:], whats_wrong(d))
    # the knob hole's top: the solved flare instead of the 0.6 bevel
    wall, brk, top = (line_ends("Sketch_KnobSeat", "Ligne%d" % i) for i in (4, 3, 2))
    say(wall, brk, top)
    w = "Ligne4." + ("start" if wall[0][1] > wall[1][1] else "end")
    t = "Ligne2." + ("start" if top[0][0] > top[1][0] else "end")
    s = sketch_edit(d, "Sketch_KnobSeat", remove=("Ligne3",), points={w: (63.5, -6.5, 38.55), "F": (64.0, -4.1, 38.55), "G": (69.5, -6.5, 38.55)},
                    entities={"Flare": ("arc", "G", w, "F", "cw"), "Break": ("line", "F", t)}, relations=[("tangent", "Flare", "Ligne4")],
                    dims={"Flare_R": ("rad", "Flare", 6), "Flare_H": ("y", w, t, 2.5), "TopBreak_W": ("x", "F", t, 0.1), "TopBreak_H": ("y", "F", t, 0.1)})
    say("Sketch_KnobSeat", s.get("status"), s.get("moved_mm"), s.get("free"), whats_wrong(d))
    d.ClearSelection2(True)
    assert ext.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 2, None, 0)
    for n in ("Cut-Extrude1", "Cut_KnobSeat"):
        assert feature(d, n).Select2(True, 1)
    f = fm.InsertMirrorFeature2(False, False, True, False, 0)
    assert f is not None, "mirror"
    f.Name = "Mirror_Knob"
d.ForceRebuild3(False)
say("end", mass(d), [b.GetFaceCount() for b in bodies(d)], [cast(b, "IBody2").Check3.Count for b in bodies(d)], whats_wrong(d))
say([f.Name for f in features(d)][18:])
if state.get("tb_save"):
    say(save_verified(d))
