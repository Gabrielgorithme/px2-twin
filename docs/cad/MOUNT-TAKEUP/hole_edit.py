"""MOUNT-TAKEUP: a plain round hole for the knob's screw in place of the slot (proposal: the knob's size takes up the cable's length).
His Sketch_KnobSlot is corrected: his knob point stays and is the hole's centre, so the mate in A. Handles keeps its reference. Uses tensioner_edit.py's free_arm."""
HOLE = {"Hole_D": 10.1, "Hole_X": 57.0, "Hole_Z": 38.55}       # his knob place, 56.991 and 38.549


def slot_to_hole(d, name="Sketch_KnobSlot"):
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    d.ClearSelection2(True)
    for g in sk.GetSketchSegments():
        assert cast(g, "ISketchSegment").Select4(True, None)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    pts = lambda: [cast(p, "ISketchPoint") for p in (sk.GetSketchPoints2() or ())]  # noqa: E731
    knob = min(pts(), key=lambda p: math.hypot(p.X * 1e3 + 56.991, p.Y * 1e3 + 38.549))
    assert math.hypot(knob.X * 1e3 + 56.991, knob.Y * 1e3 + 38.549) < 0.01
    left = [p for p in pts() if p.GetID() != knob.GetID()]
    d.ClearSelection2(True)
    for p in left:
        p.Select4(True, None)
    if left:
        cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    c = cast(sm.CreateCircleByRadius(-58e-3, -39.5e-3, 0, 5.05e-3), "ISketchArc")
    d.ClearSelection2(True)
    assert cast(c.GetCenterPoint2(), "ISketchPoint").Select4(False, None) and knob.Select4(True, None)
    d.SketchAddConstraints("sgCOINCIDENT")
    n = cast(c, "ISketchSegment").GetName()
    sm.InsertSketch(True)
    q = n + ".center"
    sketch_edit(d, name, dims={"Hole_D": ("dia", n, HOLE["Hole_D"]), "Hole_X": ("x", "O", q, HOLE["Hole_X"]), "Hole_Z": ("z", "O", q, HOLE["Hole_Z"])})


def edit_hole(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - VOLUME) < 0.01, v0
    rec = [r for r in fillet_record(d) if r["feature"] == "Chamfer_Slot"]
    free_arm(d)
    slot_to_hole(d)
    print("before chamfer", whats_wrong(d))
    print("chamfer", fillet_reapply(d, rec))
    d.EditRebuild3()
    print("wrong", whats_wrong(d), sketch_describe(d, "Sketch_KnobSlot"))
    return d, {"volume_mm3": [v0, mass(d)["volume_mm3"]]}
