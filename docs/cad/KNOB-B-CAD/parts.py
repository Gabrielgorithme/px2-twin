"""KNOB-B-CAD: the bar (Tensioner), the knob (CableKnob) and the new screw (M6x10 Countersunk, from a copy of his M6x20). Run in SolidWorks by apply.py.
Lengths in mm. Numbers: docs/dryfire/knob_b/README.md. Each function edits an open document and saves nothing."""

SIZES = [17.0, 17.4, 17.8, 18.2, 18.6, 19.0]                     # groove floors of the other knobs; Default is 16.6
AFTER = C.swMoveRollbackBarToAfterFeature
END = C.swMoveRollbackBarToEnd


def config(d, n):
    """ShowConfiguration2 says False for the one already shown."""
    if cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name != n:
        assert d.ShowConfiguration2(n), n


def drop(d, *names, absorbed=True):
    """Delete features, with their own sketches when absorbed."""
    for n in names:
        d.ClearSelection2(True)
        assert feature(d, n) is not None and feature(d, n).Select2(False, 0), n
        assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(C.swDelete_Absorbed if absorbed else 0), n


def rings(d, r, h, axis):
    """Round edges of radius r at height h along the part's axis (0 x, 1 y, 2 z)."""
    out = []
    for e in cast(bodies(d)[0], "IBody2").GetEdges():
        c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
        if c.IsCircle() and abs(c.CircleParams[6] * 1e3 - r) < 1e-3 and abs(c.CircleParams[axis] * 1e3 - h) < 1e-3 and abs(abs(c.CircleParams[3 + axis]) - 1) < 1e-6:
            out.append(e)
    return out


def chamfer(d, name, edges, width, w_name):
    d.ClearSelection2(True)
    for e in edges:
        assert cast(e, "IEntity").Select4(True, None)
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(0, 1, width * 1e-3, math.pi / 4, 0, 0, 0, 0)
    assert f is not None, name
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, w_name)
    dim_rename(d, "D2@" + name, w_name.replace("_W", "_A"))


def bar(d):
    """Sketch_KnobSlot: the hole becomes the screw's D6.4, same centre. One revolved cut on its axis, before Mirror1 so both hands follow: spigot hole from above, screw seat from below."""
    drop(d, "Chamfer_Slot", absorbed=False)
    set_dim(d, "Hole_D@Sketch_KnobSlot", value_mm=6.4)
    fm = cast(d.FeatureManager, "IFeatureManager")
    assert fm.EditRollback(AFTER, "Cut-Extrude1")
    ax = [f for f in cast(bodies(d)[0], "IBody2").GetFaces() if cast(cast(f, "IFace2").GetSurface(), "ISurface").IsCylinder()
          and abs(cast(cast(f, "IFace2").GetSurface(), "ISurface").CylinderParams[6] * 1e3 - 3.2) < 1e-4]
    assert len(ax) == 1, len(ax)
    p = cast(cast(ax[0], "IFace2").GetSurface(), "ISurface").CylinderParams
    X, Z = p[0] * 1e3, p[2] * 1e3
    assert abs(X - 57) < 1e-6 and abs(abs(Z) - 38.55) < 1e-6, (X, Z)
    sk = cast(feature(d, "Sketch_KnobSlot").GetSpecificFeature2(), "ISketch")
    c = [q for q in (cast(q, "ISketchPoint") for q in sk.GetSketchPoints2()) if math.hypot(abs(q.X) - 0.057, abs(q.Y) - 0.03855) < 1e-7]
    assert c, "the hole's centre"
    d.ClearSelection2(True)
    data = cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
    data.Mark = 1                                                # second reference of the plane
    assert feature(d, "Front Plane").Select2(False, 0) and c[0].Select4(True, data)
    had = {f.Name for f in features(d)}
    assert fm.InsertRefPlane(C.swRefPlaneReferenceConstraint_Parallel, 0, C.swRefPlaneReferenceConstraint_Coincident, 0, 0, 0) is not None, "plane through the hole's axis"
    f = [f for f in features(d) if f.Name not in had]
    assert len(f) == 1, [q.Name for q in f]
    f[0].Name = "Plane_KnobAxis"
    at = cast(cast(f[0].GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData
    assert abs(at[11] * 1e3 - Z) < 1e-6, (at[9:12], Z)
    P = lambda r, y: (X + r, y, Z)  # noqa: E731
    s = sketch_from_intent(
        d, "Sketch_KnobSeat", "Plane_KnobAxis",
        refs={"Hole": sketch_ref(d, "Sketch_KnobSlot", near=(c[0].X * 1e3, c[0].Y * 1e3))},
        points={"A": P(0, -3), "Z": P(0, -15), "T0": P(0, -4), "T1": P(7.1, -4), "T2": P(6.5, -4.6), "T3": P(6.5, -9.1), "TC": P(6.0, -9.1), "T4": P(6.0, -9.6), "T5": P(0, -9.6),
                "U0": P(0, -14), "U1": P(6.8, -14), "U2": P(3.6, -10.8), "U3": P(3.2, -9.8), "U4": P(0, -9.8)},
        entities={"Axis": ("c-line", "A", "Z"), "ArmTop": ("line", "T0", "T1"), "TopBreak": ("line", "T1", "T2"), "Wall": ("line", "T2", "T3"), "Corner": ("arc", "TC", "T3", "T4", "cw"), "Floor": ("line", "T4", "T5"), "Close1": ("line", "T5", "T0"),
                  "Under": ("line", "U0", "U1"), "Seat": ("line", "U1", "U2"), "Ease": ("line", "U2", "U3"), "SeatTop": ("line", "U3", "U4"), "Close2": ("line", "U4", "U0")},
        relations=[("along_y", "Axis"), ("coincident", "Hole", "Axis"), ("coincident", "T0", "Axis"), ("along_x", "ArmTop"), ("along_y", "Wall"), ("tangent", "Wall", "Corner"), ("tangent", "Corner", "Floor"), ("along_x", "Floor"), ("coincident", "T5", "Axis"),
                   ("coincident", "U0", "Axis"), ("along_x", "Under"), ("along_x", "SeatTop"), ("coincident", "U4", "Axis")],
        dims={"ArmTop_Y": ("y", "O", "T0", 4), "SpigotHole_R": ("dist", "Axis", "Wall", 6.5), "SpigotHole_L": ("dist", "ArmTop", "Floor", 5.6), "HoleCorner_R": ("rad", "Corner", 0.5), "TopBreak_W": ("x", "T2", "T1", 0.6), "TopBreak_A": ("angle", "Wall", "TopBreak", 135),
              "ArmUnder_Y": ("y", "O", "U0", 14), "Seat_R": ("len", "Under", 6.8), "Seat_A": ("angle", "Axis", "Seat", 45), "EaseLow_R": ("dist", "Axis", "U2", 3.6), "EaseTop_R": ("dist", "Axis", "U3", 3.2), "Ease_H": ("y", "U2", "U3", 1)})
    print("seat sketch", {k: s[k] for k in s if k in ("status", "moved_mm", "relations_not_added", "free")})
    print(revolve_named(d, s, "Cut_KnobSeat", cut=True))
    assert fm.EditRollback(END, "")
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)


def knob(d):
    """Sketch_Knob and Sketch_Bore corrected: a spigot under the foot, the screw's blind hole from its end. One dimension, Floor_D, makes every size: foot 0.5 and rim 1.5 outside the floor."""
    cm = cast(d.ConfigurationManager, "IConfigurationManager")
    config(d, "Default")
    for n in d.GetConfigurationNames():
        if n != "Default":
            assert d.DeleteConfiguration2(n), n
    drop(d, "Chamfer1", absorbed=False)
    drop(d, "Cut_Bore")                                          # its sketch goes with it: every line of it was for the shoulder screw
    if feature(d, "Sketch_Bore") is not None:
        drop(d, "Sketch_Bore")
    have = [cast(g, "ISketchSegment").GetName() for g in cast(feature(d, "Sketch_Knob").GetSpecificFeature2(), "ISketch").GetSketchSegments()]
    axis = [n for n in have if n in ("Line5", "Ligne5")][0]      # the revolve's axis stays; SolidWorks names it in its own language
    sketch_edit(d, "Sketch_Knob", remove=[n for n in have if n != axis],
                points={"E": (0, 0, -5.4), "E1": (0, 6.5, -5.4), "F0": (0, 6.5, 0), "F": (0, 8.8, 0), "G": (0, 8.8, 0.586), "GC": (0, 9.8, 2), "H": (0, 9.8, 3.5), "T": (0, 9.8, 4.5), "B": (0, 8.3, 2), "B2": (0, -8.3, 2), "M": (0, 0, 2), axis + ".end": (0, 0, 4.5)},
                entities={"AxisLow": ("line", axis + ".start", "E"), "End": ("line", "E", "E1"), "Spigot": ("line", "E1", "F0"), "Foot": ("line", "F0", "F"), "FootSide": ("line", "F", "G"), "Groove": ("arc", "GC", "G", "H", "cw"), "Rim": ("line", "H", "T"), "Top": ("line", "T", axis + ".end"), "Floor": ("c-line", "B2", "B"), "Mid": ("point", "M")},
                relations=[("along_z", "AxisLow"), ("along_y", "End"), ("along_z", "Spigot"), ("along_y", "Foot"), ("same_z", "O", "F"), ("along_z", "FootSide"), ("along_z", "Rim"), ("along_y", "Top"), ("same_y", "GC", "H"), ("coincident", "B", "Groove"), ("same_z", "B", "GC"), ("coincident", "M", axis), ("midpoint", "M", "Floor"), ("along_y", "Floor")],
                dims={"Floor_D": ("y", "B2", "B", 16.6), "Foot_Step": ("y", "B", "F", 0.5), "Groove_R": ("rad", "Groove", 1.5), "Groove_Z": ("z", "O", "GC", 2), "Knob_H": ("z", "O", "T", 4.5), "Spigot_R": ("y", "O", "E1", 6.5), "Spigot_L": ("z", "O", "E1", 5.4)})
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)
    chamfer(d, "Chamfer_KnobTop", rings(d, 9.8, 4.5, 2), 0.3, "Edge_W")
    chamfer(d, "Chamfer_SpigotEnd", rings(d, 6.5, -5.4, 2), 0.7, "EndBreak_W")
    print(fillet_named(d, "Fillet_SpigotRoot", 0.4, near=[(6.5, 0, 0)], radius_name="Root_R"))
    s = sketch_from_intent(d, "Sketch_Bore", "Front Plane" if abs(cast(cast(feature(d, "Front Plane").GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[8]) < 0.5 else "Right Plane",
                           refs={"SpigotEnd": end_point(d)},
                           points={"A": (0, 0, -6), "Z": (0, 0, 4), "P": (0, 0, -5.4), "Q": (0, 3.2, -5.4), "R": (0, 3.2, -4), "S": (0, 2.5, -4), "U": (0, 2.5, 3.2), "V": (0, 0, 3.2)},
                           entities={"Axis": ("c-line", "A", "Z"), "Mouth": ("line", "P", "Q"), "Bore": ("line", "Q", "R"), "Step": ("line", "R", "S"), "Tap": ("line", "S", "U"), "Bottom": ("line", "U", "V"), "Centre": ("line", "V", "P")},
                           relations=[("along_z", "Axis"), ("coincident", "O", "Axis"), ("coincident", "P", "Axis"), ("same_z", "P", "SpigotEnd"), ("along_y", "Mouth"), ("along_z", "Bore"), ("along_y", "Step"), ("along_z", "Tap"), ("along_y", "Bottom"), ("coincident", "V", "Axis")],
                           dims={"Bore_R": ("y", "O", "Q", 3.2), "Bore_L": ("z", "P", "R", 1.4), "Tap_R": ("y", "O", "U", 2.5), "Tap_L": ("z", "P", "V", 8.6)})
    print(revolve_named(d, s, "Cut_Bore", cut=True))
    assert not whats_wrong(d), whats_wrong(d)
    vol = {"Default": mass(d)["volume_mm3"]}
    for f in SIZES:
        n = f"Floor_{f:.1f}"
        assert cm.AddConfiguration2(n, "groove floor diameter, mm", "", 0, "", "", True), n
        config(d, n)
        assert cast(d.Parameter("Floor_D@Sketch_Knob"), "IDimension").SetSystemValue3(f * 1e-3, C.swSetValue_InThisConfiguration, None) == 0
    for n in [*(f"Floor_{f:.1f}" for f in SIZES), "Default"]:    # read once all are set
        config(d, n)
        d.EditRebuild3()
        assert not whats_wrong(d), (n, whats_wrong(d))
        vol[n] = [round(mass(d)["volume_mm3"], 1), dim(d, "Floor_D@Sketch_Knob")["value_mm"]]
    return vol


def end_point(d):
    """Sketch_Knob's point on the axis at the spigot's end, whatever that sketch's own frame is."""
    s = cast(feature(d, "Sketch_Knob").GetSpecificFeature2(), "ISketch")
    inv = cast(cast(s.ModelToSketchTransform, "IMathTransform"), "IMathTransform")
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    q = cast(cast(mu.CreatePoint(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0, 0, -5.4e-3])), "IMathPoint").MultiplyTransform(inv), "IMathPoint").ArrayData
    return sketch_ref(d, "Sketch_Knob", near=(q[0] * 1e3, q[1] * 1e3))


def screw(d):
    """ISO 10642 M6 x 10: hex 4, 2.5 deep. Head 0.25 smaller in radius than his M6x20's, so its 90 degree cone rests in the D13.6 seat with its face 0.25 inside, as solved."""
    for k, v, n in (("D5@Sketch1", 10, "Screw_L"), ("D2@Sketch1", 3.55, "Head_H"), ("D1@Sketch2", 4, "Hex_W"), ("D1@Cut-Extrude1", 2.5, "Hex_L"), ("D1@Sketch1", None, "Shank_R"), ("D4@Sketch1", None, "HeadEdge_R"), ("D3@Sketch1", None, "Head_A")):
        if v is not None:
            set_dim(d, k, value_mm=v)
        dim_rename(d, k, n)
    d.EditRebuild3()
    assert not whats_wrong(d), whats_wrong(d)
