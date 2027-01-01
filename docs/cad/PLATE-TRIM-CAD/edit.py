# PLATE-TRIM-CAD: the plate's own rear sketch (Sketch5) corrected; the empty hole point leaves the hole sketch (Sketch8).
def trim(d):
    with quiet():
        d.ClearSelection2(True)
        r = sketch_edit(d, "Sketch5", remove=["Ligne5"],
            points={"Ligne3.end": (3.5646, -30, 0), "S": (2.9, -30.66, 0), "T": (2.5, -31.7, 0), "F": (4.0, -31.7, 0),
                    "K": (2.5, -60, 0), "RC": (-4.95, -77.85, 0), "CC": (32.45, -83.35, 0), "V": (10, -84.16, 0)},
            entities={"Step": ("line", "Ligne3.end", "S"), "StepRound": ("arc", "F", "S", "T", "ccw"), "LowEdge": ("line", "T", "K"),
                      "LowCurve": ("arc", "CC", "K", "RC", "ccw"), "RearFace": ("line", "RC", "Ligne6.start"), "OldCorner": ("point", "V")},
            relations=[("along_y", "LowEdge"), ("tangent", "Step", "StepRound"), ("tangent", "StepRound", "LowEdge"),
                       ("coincident", "V", "Ligne3"), ("coincident", "V", "RearFace")],
            dims={"Rear_A": ("angle", "Ligne3", "RearFace", 60), "OldCorner_X": ("x", "Ligne6.start", "V", 33),
                  "StepStart_Y": ("y", "O", "Ligne3.end", 30), "Step_A": ("angle", "Step", "LowEdge", 135), "StepRound_R": ("rad", "StepRound", 1.5),
                  "LowEdge_X": ("x", "O", "T", 2.5), "LowCurve_R": ("rad", "LowCurve", 37.85), "LowCurve_X": ("x", "O", "CC", 32.45),
                  "LowCurve_Y": ("y", "O", "CC", 83.35)})
    return r


def drop_old_corner_dim(d):
    """D1 sits on the corner point that goes: it is drawn again as OldCorner_X."""
    with quiet():
        feature(d, "Sketch5").Select2(False, 0)
        d.EditSketch()
        t = d.GetTitle()
        t = t if t.upper().endswith(".SLDPRT") else t + ".SLDPRT"
        ok = d.Extension.SelectByID2("D1@Sketch5@" + t, "DIMENSION", 0, 0, 0, False, 0, None, 0) and d.Extension.DeleteSelection2(0)
        d.SketchManager.InsertSketch(False)
    assert ok, "D1@Sketch5 not deleted"


def holes(d):
    """The empty hole's point goes; the three others get named dimensions instead of a fixed place."""
    f = feature(d, "Sketch8")
    with quiet():
        f.Select2(False, 0)
        d.EditSketch()
        sk = cast(d.SketchManager.ActiveSketch, "ISketch")
        rm = cast(sk.RelationManager, "ISketchRelationManager")
        for r in (rm.GetRelations(0) or []):
            rm.DeleteRelation(cast(r, "ISketchRelation"))
        pts = [cast(p, "ISketchPoint") for p in sk.GetSketchPoints2()]
        for p in pts:
            if p.Y * 1e3 > 65:
                p.Select4(False, None)
                assert d.Extension.DeleteSelection2(0)
        pts = {round(p.Y * 1e3): p for p in (cast(q, "ISketchPoint") for q in sk.GetSketchPoints2())}
        rear, mid, low = pts[63], pts[43], pts[37]
        origin = "Point1@" + next(x.Name for x in features(d) if x.GetTypeName2() == "OriginProfileFeature")

        def sel(p, add):
            if p is None:
                assert d.Extension.SelectByID2(origin, "EXTSKETCHPOINT", 0, 0, 0, add, 0, None, 0), "origin"
            else:
                assert p.Select4(add, None)

        def dimen(name, a, b, horizontal, value):
            d.ClearSelection2(True)
            sel(a, False)
            sel(b, True)
            m = d.AddHorizontalDimension2(-0.03, -0.05, 0) if horizontal else d.AddVerticalDimension2(0.03, -0.05, 0)
            assert m is not None, name
            dd = cast(cast(m, "IDisplayDimension").GetDimension2(0), "IDimension")
            dd.Name = name
            dd.SetSystemValue3(value / 1e3, 1, None)

        d.ClearSelection2(True)
        mid.Select4(False, None)
        rear.Select4(True, None)
        d.SketchAddConstraints("sgVERTICALPOINTS2D")
        dimen("HolePair_X", None, mid, True, 12.9999)
        dimen("HoleMid_Y", None, mid, False, 43.4092)
        dimen("HolePitch_Y", mid, rear, False, 20)
        dimen("HoleLow_X", None, low, True, 4.4014)
        dimen("HoleLow_Y", None, low, False, 36.7407)
        d.ClearSelection2(True)
        d.SketchManager.InsertSketch(False)


def names(d):
    """His three feature names stay; the rear sketch's D3 gets a name."""
    with quiet():
        cast(d.Parameter("D3@Sketch5"), "IDimension").Name = "RearTop_L"
        print("renamed", rename(d, feature(d, "Sketch5"), "Sketch_RearOutline"))
        print("renamed", rename(d, feature(d, "Sketch8"), "Sketch_M4Holes"))
        w = "place of the M4 hole already in the handle parts (HandleLeft, HandleMiddle, HandleRight)"
        for n in ("HolePair_X", "HoleMid_Y", "HoleLow_X", "HoleLow_Y"):
            dim_rename(d, n + "@Sketch_M4Holes", why=w)


def do_all(d):
    drop_old_corner_dim(d)
    r = trim(d)
    assert r["status"] == 3 and not rebuild(d)
    holes(d)
    assert not rebuild(d)
    names(d)
    assert not rebuild(d)
