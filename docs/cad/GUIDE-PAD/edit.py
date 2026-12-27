"""GUIDE-PAD: the flange of the carriage's two front inner pads becomes an even 0.35 mm rim round the slot body, 4.8 mm high (was a round of 6.0).

Part axes: sketch x = along the slot, y = across it (up on the bow), z = the pin; flange z -1..0, slot body z 0..4. Both outlines and the bore stay in
the original Sketch1: the 6.0 circle and the four slanted sides that joined it to the body (CUSHION-ONE-OP) go, an outline with the body's own centres
comes. Same top and bottom, so the pad cannot go in the wrong way up. The body stays inside the flange: still milled from one side.
The bore keeps its arc: mates Concentric49 and 50 (A. Slider) sit on that face.
"""
EDITS = ["Bearings/2x1 Oblong Slider.SLDPRT"]
FLANGE_R = 2.4


def pick_contours(d, name, sketch, reaches):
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
    assert all(r in got for r in reaches), sorted(got)
    g.Contours = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [got[r] for r in reaches])
    assert f.ModifyDefinition(g, d, None), name


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    for n, v in (("D1@Sketch1", 2.05), ("D2@Sketch1", 3.0), ("D3@Sketch1", 3.0), ("D4@Sketch1", 6.0), ("D1@Boss-Extrude1", 1.0), ("D1@Boss-Extrude2", 4.0)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-6, n
    r = FLANGE_R
    sketch_edit(d, "Sketch1", remove=["Arc1", "Line4", "Line5", "Line6", "Line7"],
                points={"A": (-1.5, r), "B": (1.5, r), "C": (1.5, -r), "D": (-1.5, -r)},
                entities={"Top": ("line", "A", "B"), "Bottom": ("line", "D", "C"),
                          "Front": ("arc", "Arc4.center", "C", "B", "ccw"), "Back": ("arc", "Arc3.center", "A", "D", "ccw")},
                relations=[("tangent", "Top", "Front"), ("tangent", "Top", "Back"), ("tangent", "Bottom", "Front"), ("tangent", "Bottom", "Back"),
                           ("concentric", "Front", "Arc4"), ("concentric", "Back", "Arc3"), ("equal", "Front", "Back")],
                dims={"Flange_R": ("rad", "Front", r)})
    pick_contours(d, "Boss-Extrude1", "Sketch1", [1.5 + r, 1.5])
    pick_contours(d, "Boss-Extrude2", "Sketch1", [3.55, 1.5])
    for old, new in (("D1@Sketch1", "Body_R"), ("D2@Sketch1", "Centres_L"), ("D3@Sketch1", "Bore_D"), ("D1@Boss-Extrude1", "Flange_T"), ("D1@Boss-Extrude2", "Body_L")):
        dim_rename(d, old, new)
    for old, new in (("Sketch1", "Sketch_Outline"), ("Boss-Extrude1", "Boss_Flange"), ("Boss-Extrude2", "Boss_SlotBody")):
        feature(d, old).Name = new
    assert not rebuild(d), whats_wrong(d)
    v = mass(d)["volume_mm3"]
    want = (math.pi * r * r + 6 * r) + 4 * (math.pi * 2.05 ** 2 + 6 * 2.05) - 5 * math.pi * 1.5 ** 2
    assert abs(v - want) < 0.01, (v, want)
    return v
