"""CLOSER-CLEAR-CAD: the closer bushing's collar becomes a plain round, 5.1 mm, and its slot body 5.0 mm long (was 5.9).

Part axes: y = along the slot, x = across it, z = the pin; collar z -1..0, slot body z 0..4. Both outlines stay in the
original Sketch1 with the bore. The collar had a round side of R3.0, a square corner and one side cut flat: the corner's
lines go, and so do the cut and its two rounds. The body stays inside the collar, so the part is milled from one side.
The bore keeps its arc: mate Concentric48 (A. Slider) sits on that face.
"""
EDITS = ["Bearings/2x1 Oblong Slider Trimmed.SLDPRT", "Bearings/Mirror2x1 Oblong Slider Trimmed.SLDPRT"]
PART = "Bearings/2x1 Oblong Slider Trimmed.SLDPRT"
COLLAR_D = 5.1
CENTRES = 0.9


def drop(d, name):
    f = feature(d, name)
    d.ClearSelection2(True)
    assert f.Select2(False, 0), name
    assert d.Extension.DeleteSelection2(1), name         # 1 = with its own sketch


def name_dim(d, owner, old, new, value):
    assert abs(dim(d, f"{old}@{owner}")["value_mm"] - value) < 1e-6, (old, value)
    f = feature(d, owner)
    dd = f.GetFirstDisplayDimension()
    while dd is not None:
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if m.Name == old:
            m.Name = new
            return
        dd = f.GetNextDisplayDimension(dd)
    raise AssertionError(old)


def pick_contours(d, name, sketch, radii):
    """Which closed outlines of the shared sketch the feature takes, by their largest reach from the pin (mm)."""
    f = feature(d, name)
    g = cast(f.GetDefinition(), "IExtrudeFeatureData2")
    assert g.AccessSelections(d, None), name
    got = {}
    for c in cast(feature(d, sketch).GetSpecificFeature2(), "ISketch").GetSketchContours():
        c = cast(c, "ISketchContour")
        reach = 0.0
        for s in c.GetSketchSegments():
            s = cast(s, "ISketchSegment")
            if s.GetType() == 1:
                a = cast(s, "ISketchArc")
                p = cast(a.GetCenterPoint2(), "ISketchPoint")
                reach = max(reach, 1e3 * (abs(p.X) + abs(p.Y) + a.GetRadius()))
        got[round(reach, 3)] = c
    assert all(r in got for r in radii), sorted(got)
    g.Contours = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [got[r] for r in radii])
    assert f.ModifyDefinition(g, d, None), name


def edit(root):
    d = open_doc(root + "/" + PART)
    activate(d)
    for n, v in (("D1@Sketch1", 2.05), ("D2@Sketch1", 1.8), ("D3@Sketch1", 3.0), ("D4@Sketch1", 6.0),
                 ("D1@Boss-Extrude1", 1.0), ("D1@Boss-Extrude2", 4.0)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-6, n
    drop(d, "Fillet2")
    drop(d, "Cut-Extrude1")
    if "Sketch2" in [f.Name for f in features(d)]:
        drop(d, "Sketch2")
    sketch_edit(d, "Sketch1", remove=["Arc1", "Line4", "Line5"], entities={"Collar": ("circle", "O", 5)},
                dims={"Collar_D": ("dia", "Collar", COLLAR_D)})
    set_dim(d, "D2@Sketch1", value_mm=CENTRES)
    pick_contours(d, "Boss-Extrude1", "Sketch1", [round(COLLAR_D / 2, 3), 1.5])
    pick_contours(d, "Boss-Extrude2", "Sketch1", [round(2.05 + CENTRES / 2, 3), 1.5])
    for owner, old, new, v in (("Sketch1", "D1", "Nose_R", 2.05), ("Sketch1", "D2", "Nose_Centres", CENTRES),
                               ("Sketch1", "D3", "Bore_D", 3.0), ("Boss-Extrude1", "D1", "Collar_T", 1.0),
                               ("Boss-Extrude2", "D1", "Body_L", 4.0)):
        name_dim(d, owner, old, new, v)
    for old, new in (("Sketch1", "Sketch_Outline"), ("Boss-Extrude1", "Boss_Collar"), ("Boss-Extrude2", "Boss_SlotBody")):
        feature(d, old).Name = new
    assert not rebuild(d)
