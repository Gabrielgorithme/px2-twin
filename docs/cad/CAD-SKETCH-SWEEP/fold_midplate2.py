"""SliderBody_MidPlate2: the nut-stop bump and the corner rounds below it go back into the two sketches that make that wall.

Same bump, same coordinates and same recipe as fold_outplate.py. Before: a straight edge in Sketch1, a square cut in Sketch7, then
Fillet3 (R3.5 on two corners), Fillet5 (R5.5), Boss-NutStopBoss (a disc) and Fillet-NutStopBoss (R1.1 on both sides).
After: Sketch1 draws the bump on the edge, Sketch7 (Cut-Extrude4) draws the rounds beside it; Fillet3 keeps his other corner, and
his Fillet1 (R0.5) gets back the same edge, which now ends the upper piece of the split line.
Same solid within 0.001 mm. Nothing is saved here (tools/cad_rehearse.py does that)."""
EDITS = ["Components/SliderBody_MidPlate2.SLDPRT"]
PATCHES = ["Fillet-NutStopBoss", "Boss-NutStopBoss", "Fillet5"]
X = -22.4
Y = 43.8867                     # the bump's centre: the nut stop pin
# the other dimensions of the two sketches get a name, and the odd ones a reason: no value changes
NAMES = {"D1@Sketch1": "PinLine_X", "D2@Sketch1": "TriggerPivot_Y", "D3@Sketch1": "UpperSlot_ToEdge", "D4@Sketch1": "TriggerPivot_D",
         "D5@Sketch1": "UpperSlot_W", "D6@Sketch1": "SlotTop_ToEnd", "D7@Sketch1": "NutPivot_D", "D8@Sketch1": "RearHole_D",
         "D9@Sketch1": "RearHole_X", "D10@Sketch1": "RearHole_Y", "D11@Sketch1": "SlotEnd_ToPinLine", "D12@Sketch1": "SlotEnd_In_R",
         "D13@Sketch1": "SlotTop_A", "D14@Sketch1": "PinLines_Gap", "D15@Sketch1": "PinTravel_Top", "D16@Sketch1": "PinTravel_Rear",
         "D17@Sketch1": "UpperSlotEnd_ToRearHole_Y", "D18@Sketch1": "RearHole_ToNutPivot_Y", "D19@Sketch1": "SlotEnds_dY",
         "D20@Sketch1": "UpperSlot_ToRearHole_Y", "D21@Sketch1": "NutPivot_X", "D22@Sketch1": "LoosePointA_dY", "D23@Sketch1": "LoosePointA_dX",
         "D24@Sketch1": "LoosePointB_dY", "D25@Sketch1": "LoosePointB_dX", "D26@Sketch1": "LayoutLine_L", "D27@Sketch1": "SlotTopLine_ToOrigin",
         "D1@Sketch7": "Cut_Front_Y", "D2@Sketch7": "Cut_FrontStep_L"}
WHY = {"LoosePointA_dY": "loose layout point, no edge hangs on it", "LoosePointA_dX": "loose layout point, no edge hangs on it",
       "LoosePointB_dY": "loose layout point, no edge hangs on it", "LoosePointB_dX": "loose layout point, no edge hangs on it",
       "LayoutLine_L": "length of a construction line", "SlotTopLine_ToOrigin": "his slot layout, value kept",
       "PinTravel_Top": "pin travel of his slot layout, value kept", "PinTravel_Rear": "pin travel of his slot layout, value kept"}
PIN = "the nut stop pin's place, from the solved stop angle"


def open_sketch(d, sketch):
    d.ClearSelection2(True)
    feature(d, sketch).Select2(False, 0)
    d.EditSketch()
    return cast(d.SketchManager, "ISketchManager")


def cut_gap(d, sketch, line, lo, hi):
    """Splits a line parallel to the part's Y at y = lo and y = hi; returns the names (below, between, above). The line's own ends,
    and what is dimensioned to them, stay. Works for a sketch on a plane parallel to the part's XY."""
    sm = open_sketch(d, sketch)
    sk = cast(sm.ActiveSketch, "ISketch")
    t = cast(sk.ModelToSketchTransform, "IMathTransform").ArrayData
    old = {cast(s, "ISketchSegment").GetName() for s in sk.GetSketchSegments()}

    def ends(s):
        ln = cast(s, "ISketchLine")
        return [cast(q, "ISketchPoint") for q in (ln.GetStartPoint2(), ln.GetEndPoint2())]

    def ys(s):                        # part y of both ends, mm (the sketch transform's rows are the part's axes)
        return sorted((p.X * t[3] + p.Y * t[4] - (t[9] * t[3] + t[10] * t[4])) * 1e3 for p in ends(s))
    for y in (hi, lo):
        segs = [cast(s, "ISketchSegment") for s in sk.GetSketchSegments()]
        s = next(s for s in segs if (s.GetName() == line or s.GetName() not in old) and ys(s)[0] < y < ys(s)[1])
        a, b = ends(s)
        k = (y - ys(s)[0]) / (ys(s)[1] - ys(s)[0])
        if (a.X * t[3] + a.Y * t[4]) > (b.X * t[3] + b.Y * t[4]):
            a, b = b, a
        d.ClearSelection2(True)
        s.Select4(False, None)
        sm.SplitOpenSegment(a.X + k * (b.X - a.X), a.Y + k * (b.Y - a.Y), 0)
    segs = [cast(s, "ISketchSegment") for s in sk.GetSketchSegments()]
    out = sorted((ys(s)[0], s.GetName()) for s in segs if s.GetName() == line or s.GetName() not in old)
    sm.InsertSketch(True)
    assert len(out) == 3, out
    return [n for _y, n in out]


def unfix(d, sketch, names):
    """Deletes the Fixed relation of these lines and of their end points: relations and dimensions hold them instead."""
    sm = open_sketch(d, sketch)
    sk = cast(sm.ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    ids = set()
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetName() in names:
            ln = cast(s, "ISketchLine")
            ids.add((0, *s.GetID()))
            ids |= {(1, *cast(q, "ISketchPoint").GetID()) for q in (ln.GetStartPoint2(), ln.GetEndPoint2())}
    n = 0
    for r in list(rm.GetRelations(0) or ()):
        r = cast(r, "ISketchRelation")
        if r.GetRelationType() != 17:             # swConstraintType_FIXED
            continue
        for e, k in zip(r.GetEntities() or (), r.GetEntitiesType() or ()):
            pt = k == 2                           # swSketchRelationEntityType_Point
            i = cast(e, "ISketchPoint").GetID() if pt else cast(e, "ISketchSegment").GetID()
            if (int(pt), *i) in ids:
                n += bool(rm.DeleteRelation(r))
                break
    sm.InsertSketch(True)
    return n


def remade(f):
    """Fillet1's small round (its edge is given back) and Fillet3's corner at y = 38.7 (drawn in Sketch7 now): no mate of A. Slider uses them."""
    name = cast(cast(f, "IFace2").GetFeature(), "IFeature").Name
    return name == "Fillet1" or name == "Fillet3" and cast(f, "IFace2").GetBox()[1] > 0


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    rebuild(d)
    assert not whats_wrong(d)
    faces = [f for b in body_list(d) for f in b.GetFaces()
             if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name not in PATCHES and not remade(f)
             and abs(cast(f, "IFace2").GetBox()[0] + 0.023) + abs(cast(f, "IFace2").GetBox()[3] + 0.023) > 1e-6]
    # every other face stays itself (mates), but for the edge x = -23, now two lines, and the two rounds named in remade()
    snap = shape_snapshot(d, keep=faces)
    his = {r["feature"]: r for r in fillet_record(d)}
    his["Fillet3"]["edges"] = [e for e in his["Fillet3"]["edges"] if e["mid"][1] < 0]      # the corner at y = -15 stays a fillet
    his["Fillet3"]["complete_keys"] = []
    assert len(his["Fillet3"]["edges"]) == 1, his["Fillet3"]
    rear, gap, front = cut_gap(d, "Sketch1", "Line18", 40.9, 47.6)
    r = sketch_edit(
        d, "Sketch1", remove=[gap],
        points={"C": (X, Y, 0), rear + ".end": (-23, 40.947312, 0), "F2": (-23.643902, 46.616665, 0), "FC": (-24.1, 47.617652, 0),
                front + ".start": (-23, 47.617652, 0)},
        entities={"Bump": ("arc", "C", "F2", rear + ".end", "ccw"), "RoundFront": ("arc", "FC", "F2", front + ".start", "ccw")},
        relations=[("tangent", "Bump", "RoundFront"), ("tangent", "RoundFront", front), ("collinear", rear, front)],
        dims={"NutStop_R": ("rad", "Bump", 3), "NutStop_Round_R": ("rad", "RoundFront", 1.1),
              "NutStop_X": ("x", "O", "C", -X), "NutStop_Y": ("y", "O", "C", Y)},
        why={"NutStop_Y": PIN})
    assert r["status"] == 3 and not r["relations_not_added"], r
    rebuild(d)
    fixed = fillet_reapply(d, [his["Fillet1"]])
    unfix(d, "Sketch7", ["Line63", "Line64", "Line65"])
    s = sketch_edit(
        d, "Sketch7", remove=["Line64"],
        points={"Line65.end": (-17.6, 35.2, 3), "InC": (-21.1, 35.2, 3), "J1": (-19.7, 38.407803, 3), "CoC": (-17.5, 43.448636, 3),
                "J2": (-22.101922, 40.436608, 3), "RdC": (-23.022307, 39.834203, 3), "J3": (-22.855346, 40.921458, 3),
                "BuC": (X, Y, 3), "Line63.start": (-23.2, 40.995334, 3)},
        entities={"InnerRound": ("arc", "InC", "Line65.end", "J1", "ccw"), "Corner": ("arc", "CoC", "J1", "J2", "cw"),
                  "FootRound": ("arc", "RdC", "J2", "J3", "ccw"), "BumpEdge": ("arc", "BuC", "J3", "Line63.start", "cw")},
        refs={"Edge": sketch_ref(d, r, rear), "Bump": sketch_ref(d, r, "Bump")},
        relations=[("tangent", "Line65", "Arc18"), ("coradial", "BumpEdge", "Bump"), ("tangent", "Line65", "InnerRound"), ("tangent", "InnerRound", "Corner"),
                   ("tangent", "Corner", "Edge"), ("tangent", "Corner", "FootRound"), ("tangent", "FootRound", "BumpEdge")],
        dims={"Wall_X": ("x", "O", "Line65.end", 17.6), "Cut_Side_X": ("x", "O", "Line63.start", 23.2),
              "InnerRound_Y": ("y", "O", "InC", 35.2), "InnerRound_R": ("rad", "InnerRound", 3.5), "Corner_R": ("rad", "Corner", 5.5),
              "FootRound_R": ("rad", "FootRound", 1.1)})
    assert s["status"] == 3 and not s["relations_not_added"], s
    rebuild(d)                        # the patches fail here: their edges are drawn now, they go next
    for name in PATCHES:
        fold_delete(d, name)
    fixed += fillet_reapply(d, [his["Fillet3"]])
    for old, new in NAMES.items():
        dim_rename(d, old, new, why=WHY.get(new))
    bad = rebuild(d) or whats_wrong(d)
    q = shape_compare(snap, d)
    assert q["ok"] and not bad, (q, bad, fixed)
    return {"features": q["features"], "max_gap_mm": q["max_gap_mm"], "volume_change_mm3": q["volume_change_mm3"], "faces_kept": len(faces)}
