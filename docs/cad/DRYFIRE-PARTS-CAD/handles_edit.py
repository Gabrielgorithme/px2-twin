"""DRYFIRE-PARTS-CAD: A. Handles gets the M8 shoulder screw, large washer and nut in place of the knob's M6 set (both sides: the second is
MirrorComponent1's). Needs the edited Tensioner and CableKnob beside it."""
SWAP = {"M6x20 Countersunk-1": "M8x12 Shoulder", "M6 Washer-1": "M8 Washer", "M6 Nut-1": "M8 Nut"}
OLD_MATES = ("Coincident151", "Concentric14", "Coincident16", "Concentric15", "Coincident17", "Concentric13", "Coincident14")


def face(c, kind, r=None, y=None):
    """The largest face of a component's part that is a cylinder of radius r, or a plane square to part y or z at height y."""
    out = []
    for f in cast(bodies(c)[0], "IBody2").GetFaces():
        f = cast(f, "IFace2")
        s = cast(f.GetSurface(), "ISurface")
        if kind == "cylinder" and s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - r) < 1e-3:
            out.append(f)
        if kind in "yz" and s.IsPlane():
            k, p = "xyz".index(kind), s.PlaneParams                   # normal, then a point
            if abs(abs(p[k]) - 1) < 1e-9 and abs(p[3 + k] * 1e3 - y) < 1e-3:
                out.append(f)
    assert out, (c.Name2, kind, r, y)
    return cast(max(out, key=lambda q: q.GetArea()), "IEntity")


def mate(h, name, kind, a, b, align, lock=False):
    h.ClearSelection2(True)
    assert a.Select4(False, None) and b.Select4(True, None), name
    m, err = cast(h, "IAssemblyDoc").AddMate5(kind, align, False, 0, 0, 0, 0, 0, 0, 0, 0, False, lock, 0)
    assert m is not None and err == 1, (name, err)                # 1 = no error
    assert rename(h, mates(h)[-1]["nom"], name)["ok"], name


def edit_handles(root):
    h = open_doc(root + "/Assemblies/A. Handles.SLDASM")
    activate(h)
    ext = cast(h.Extension, "IModelDocExtension")
    for old, new in SWAP.items():
        h.ClearSelection2(True)
        assert comp(h, old).Select4(False, None, False), old
        assert cast(h, "IAssemblyDoc").ReplaceComponents2(root + "/Fasteners/M8/" + new + ".SLDPRT", "", True, 0, False), new
    CON, COI, SAME, FACING = C.swMateCONCENTRIC, C.swMateCOINCIDENT, C.swMateAlignALIGNED, C.swMateAlignANTI_ALIGNED
    h.ClearSelection2(True)
    for n in OLD_MATES:
        h.ClearSelection2(True)
        assert feature(h, n).Select2(False, 0) and ext.DeleteSelection2(0), n
    arm, knob, screw, washer, nut = (comp(h, n + "-1") for n in ("Tensioner", "CableKnob", "M8x12 Shoulder", "M8 Washer", "M8 Nut"))
    # the knob's place along the slot is a point Gabriel drew in the slot's sketch
    q = [cast(p, "ISketchPoint") for p in cast(feature(comp_doc(arm), "Sketch_KnobSlot").GetSpecificFeature2(), "ISketch").GetSketchPoints2()]
    q = [p for p in q if p.Type == 1]
    assert len(q) == 1 and abs(q[0].X * 1e3 + 56.991) < 0.01, len(q)
    mate(h, "Concentric_Knob_Slot", CON, cast(arm.GetCorresponding(q[0]), "ISketchPoint"), face(knob, "cylinder", r=5.025), C.swMateAlignCLOSEST)
    mate(h, "Coincident_Knob_Arm", COI, face(arm, "y", y=-4), face(knob, "z", y=0), FACING)
    mate(h, "Concentric_Screw_Knob", CON, face(knob, "cylinder", r=5.025), face(screw, "cylinder", r=5), C.swMateAlignCLOSEST, True)
    mate(h, "Coincident_Head_Knob", COI, face(knob, "z", y=5), face(screw, "z", y=-7), FACING)
    mate(h, "Concentric_Washer_Screw", CON, face(screw, "cylinder", r=4), face(washer, "cylinder", r=4.2), C.swMateAlignCLOSEST, True)
    mate(h, "Coincident_Washer_Arm", COI, face(arm, "y", y=-14), face(washer, "z", y=2), FACING)
    mate(h, "Concentric_Nut_Screw", CON, face(screw, "cylinder", r=4), face(nut, "cylinder", r=3.325), C.swMateAlignCLOSEST, True)
    mate(h, "Coincident_Nut_Washer", COI, face(washer, "z", y=0), face(nut, "z", y=3.4), FACING)
    h.EditRebuild3()
    return h
