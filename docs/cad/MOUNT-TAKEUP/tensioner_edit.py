"""MOUNT-TAKEUP: the knob's slot becomes one straight slot along the cable's pull (42 deg), 3.5 mm long between centres, in place of the 12 mm dog-leg.
His Sketch_KnobSlot is corrected: its front end, front leg, knob point and their dimensions stay, the second leg goes. Part frame, mm; sketch u, v = -X, -Y_B."""
EDITS = ["Components/Tensioner.SLDPRT"]
VOLUME = 26594.052                                               # of the file this was written on
VALUES = {"SlotFront_X": 57.35, "SlotFront_Z": 38.9, "Slot_L": 3.5, "Knob_Place": 0.5}
ARM = {"Nose_X": ("x", "Line119.start", 57.5), "Nose_Z": ("z", "Line119.start", 38.45), "Bend_X": ("x", "Line119.end", 50.55), "Bend_Z": ("z", "Line119.end", 40.05),
       "RearEnd_X": ("x", "Line118.end", 46.1), "RearEnd_Z": ("z", "Line118.end", 37.75)}      # rounded, at most 0.02 mm from where the old slot held them
SLOT_A = 42                                                      # from the bow's length, along the cable's pull in a shot or dry fire


def close_front_leg(d, name):
    """His arc at the slot's bend becomes the rear end: the second leg goes, the front leg's two side lines end on that arc.
    By hand, not sketch_edit: that one loses its pointer when two points of the sketch become one."""
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    seg = lambda n: next(g for g in (cast(q, "ISketchSegment") for q in cast(sm.ActiveSketch, "ISketch").GetSketchSegments()) if g.GetName() == n)  # noqa: E731
    d.ClearSelection2(True)
    for n in ("Arc9", "Line17", "Line19", "Line20"):
        assert seg(n).Select4(True, None), n
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    end = lambda: cast(cast(seg("Arc8"), "ISketchArc").GetEndPoint2(), "ISketchPoint")  # noqa: E731
    top = lambda: cast(cast(seg("Line21"), "ISketchLine").GetStartPoint2(), "ISketchPoint")  # noqa: E731
    for p in (top, end):
        p().SetCoords(-49.396e-3, -35.12e-3, 0)
    d.ClearSelection2(True)
    assert end().Select4(False, None) and top().Select4(True, None)
    d.SketchAddConstraints("sgMERGEPOINTS")
    d.ClearSelection2(True)
    assert seg("Line21").Select4(False, None) and seg("Arc8").Select4(True, None)
    d.SketchAddConstraints("sgTANGENT")
    d.ClearSelection2(True)
    ext = cast(d.Extension, "IModelDocExtension")                # its angle cannot be turned past 180 deg: drawn again on the other side
    assert ext.SelectByID2("LegFront_A@" + name + "@" + d.GetTitle().split(".")[0] + ".SLDPRT", "DIMENSION", 0, 0, 0, False, 0, None, 0) and ext.DeleteSelection2(0)
    sm.InsertSketch(True)
    sketch_edit(d, name, points={"Line16.end": (-52.19, -33.64), "Line18.end": (-48.81, -37.39), "Line21.start": (-55.57, -29.89), "Line18.start": (-54.13, -42.18), "Line21.end": (-60.89, -34.68)},
                dims={"Slot_A": ("angle", "Line16", "Line22", SLOT_A)})


def free_arm(d):
    """The arm's three round corners were centred on the old slot's three points (two lines converted from its sketch). They keep their places by
    their own dimensions now, so the arm's outline does not follow the slot."""
    d.ClearSelection2(True)
    assert feature(d, "Sketch_Arm").Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
    used = [q for q in (cast(r, "ISketchRelation") for r in rm.GetRelations(0)) if q.GetRelationType() == C.swConstraintType_USEEDGE]
    assert len(used) == 2, len(used)
    for r in used:
        assert rm.DeleteRelation(r)
    sm.InsertSketch(True)
    sketch_edit(d, "Sketch_Arm", dims={n: (a, "O", p, v) for n, (a, p, v) in ARM.items()})


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - VOLUME) < 0.01, v0
    s = "Sketch_KnobSlot"
    rec = [r for r in fillet_record(d) if r["feature"] == "Chamfer_Slot"]
    free_arm(d)
    print("arm freed", whats_wrong(d), mass(d)["volume_mm3"])
    close_front_leg(d, s)
    print("chamfer", fillet_reapply(d, rec))                     # before the values: a lost edge counts as a new error
    dim_rename(d, "LegFront_L@" + s, "Slot_L")
    for k, v in VALUES.items():
        set_dim(d, k + "@" + s, value_mm=v)
    d.EditRebuild3()
    print("wrong", whats_wrong(d))
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]]}
