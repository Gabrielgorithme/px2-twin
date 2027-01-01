"""KNOB-B-CAD: A. Handles. The M6 screw takes the shoulder screw's place, washer and nut go, the knob is held by its spigot; the other side is MirrorComponent1's. Saves nothing."""
OLD_MATES = ("Coincident_Nut_Washer", "Concentric_Nut_Screw", "Coincident_Washer_Arm", "Concentric_Washer_Screw", "Coincident_Head_Knob", "Concentric_Screw_Knob", "Coincident_Knob_Arm", "Concentric_Knob_Slot")


def face(c, kind, r=None, at=None, x=0.0):
    """Largest face of a component's part: cylinder of radius r, 45 degree cone on the axis at part x, or plane square to the part's y or z at height `at`."""
    out = []
    for f in cast(bodies(c)[0], "IBody2").GetFaces():
        f = cast(f, "IFace2")
        s = cast(f.GetSurface(), "ISurface")
        if kind == "cylinder" and s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - r) < 1e-3 and (at is None or s.CylinderParams[2] * 1e3 * at > 0):
            out.append(f)
        if kind == "cone" and s.IsCone() and (at is None or s.ConeParams2[2] * 1e3 * at > 0) and abs(s.ConeParams2[7] - math.pi / 4) < 1e-6 and abs(s.ConeParams2[0] * 1e3 - x) < 1e-3:
            out.append(f)
        if kind in "yz" and s.IsPlane():
            k, p = "xyz".index(kind), s.PlaneParams
            if abs(abs(p[k]) - 1) < 1e-9 and abs(p[3 + k] * 1e3 - at) < 1e-3:
                out.append(f)
    assert out, (c.Name2, kind, r, at)
    return cast(max(out, key=lambda q: q.GetArea()), "IEntity")


def mate(h, name, kind, a, b, align, lock=False):
    h.ClearSelection2(True)
    assert a.Select4(False, None) and b.Select4(True, None), name
    m, err = cast(h, "IAssemblyDoc").AddMate5(kind, align, False, 0, 0, 0, 0, 0, 0, 0, 0, False, lock, 0)
    assert m is not None and err == 1, (name, err)
    assert rename(h, mates(h)[-1]["nom"], name)["ok"], name


def handles(h, root):
    ext = cast(h.Extension, "IModelDocExtension")
    for n in OLD_MATES:
        h.ClearSelection2(True)
        assert feature(h, n).Select2(False, 0) and ext.DeleteSelection2(0), n
    h.ClearSelection2(True)
    assert comp(h, "M8x12 Shoulder-1").Select4(False, None, False)
    assert cast(h, "IAssemblyDoc").ReplaceComponents2(root + "/Fasteners/M6/M6x10 Countersunk.SLDPRT", "", True, 0, False)
    for n in ("M8 Nut-1", "M8 Washer-1"):
        h.ClearSelection2(True)
        assert comp(h, n).Select4(False, None, False) and ext.DeleteSelection2(0), n
    h.EditRebuild3()
    CON, COI, FACING = C.swMateCONCENTRIC, C.swMateCOINCIDENT, C.swMateAlignANTI_ALIGNED
    arm, knob, screw = (comp(h, n + "-1") for n in ("Tensioner", "CableKnob", "M6x10 Countersunk"))
    hole = max if knob.Transform2.ArrayData[10] > 0 else min      # the bar holds both hands: the hole on this knob's side
    side = {max: 1, min: -1}[hole]
    mate(h, "Concentric_Knob_Hole", CON, face(arm, "cylinder", r=6.5, at=side), face(knob, "cylinder", r=6.5), C.swMateAlignCLOSEST, True)
    mate(h, "Coincident_Knob_Arm", COI, face(arm, "y", at=-4), face(knob, "z", at=0), FACING)
    mate(h, "Concentric_Screw_Knob", CON, face(knob, "cylinder", r=2.5), face(screw, "cylinder", r=3), C.swMateAlignALIGNED, True)
    mate(h, "Coincident_Screw_Seat", COI, face(arm, "cone", at=side, x=57.0), face(screw, "cone"), C.swMateAlignALIGNED)
    h.EditRebuild3()
    for n in ("M6x10 Countersunk-1", "M6x10 Countersunk-2"):     # head down, its face 0.25 inside the arm
        t = cast(comp(h, n).Transform2, "IMathTransform").ArrayData
        assert abs(t[8] + 1) < 1e-9 and abs(t[11] * 1e3 + 13.75) < 1e-4, (n, t[:12])
