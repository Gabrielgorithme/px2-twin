"""SliderBody_OutPlateV2: the nut-stop bump and the rounded corner below it go back into the two sketches that make that wall.

Before: a straight edge in Sketch1, a square cut in Sketch4, then Fillet4 (R3.5), Fillet5 (R5.5), Boss-NutStopBoss (a disc) and
Fillet-NutStopBoss (R1.1 on both sides). After: Sketch1 draws the bump on the edge, Sketch4 (Cut-Extrude3) draws the rounded corner.
The bump cannot go into Sketch1 alone: Fillet5 starts 1.5 mm above the foot of the bump, so the corner has to be drawn with it.
Same solid within 0.001 mm. The draft's script (docs/cad/SKETCH-SWEEP-DRAFT) plus one thing: SliderBody_SlotMaster is opened first,
read-only, and the edit stops if the plate's copies of its sketches are not the master's. Nothing is saved here (tools/cad_rehearse.py does that)."""
EDITS = ["Components/SliderBody_OutPlateV2.SLDPRT"]
NEEDS = ["Components/SliderBody_SlotMaster.SLDPRT"]
# all the plate inherits; FrontBlock and MidPocket were out of date in his file before this edit (no edge of the plate hangs on them)
MASTER_SKETCHES = ["FrontBlock", "MidPocket", "Slots", "SlotsMidOnly", "FrontOutline", "PinPaths", "FrontBolts", "MidRearRelief"]
PATCHES = ["Fillet-NutStopBoss", "Boss-NutStopBoss", "Fillet5", "Fillet4"]
X = -22.4
Y = 43.8867                     # the bump's centre: the nut stop pin
# the other dimensions of Sketch1, Sketch4 and Sketch6 get a name, and the odd ones a reason: no value changes
NAMES = {"D4@Sketch1": "RearHole_Y", "D9@Sketch1": "RearHole_D", "D13@Sketch1": "NutPivot_D", "D14@Sketch1": "TriggerPivot_D",
         "D15@Sketch1": "TriggerPivot_Y", "D16@Sketch1": "TriggerPivot_X", "D19@Sketch1": "RearHole_ToNutPivot_Y", "D10@Sketch1": "Plate_L",
         "D24@Sketch1": "NutPivot_X", "D3@Sketch1": "NutPivot_ToEdge", "D5@Sketch1": "RearHole_ToNutPivot_X",
         "D6@Sketch1": "LoosePointA_X", "D7@Sketch1": "LoosePointA_Y", "D8@Sketch1": "LoosePointB_X", "D11@Sketch1": "LoosePointB_Y",
         "D12@Sketch1": "LoosePointC_X", "D17@Sketch1": "LoosePointC_Y", "D1@Sketch4": "Cut_Rear_W",
         "D1@Sketch6": "Layout_W", "D2@Sketch6": "Layout_L"}
LOOSE = "a loose point of the first layout: no edge hangs on it"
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


def drop_dangling(d, sketch):
    sm = open_sketch(d, sketch)
    rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
    n = sum(bool(rm.DeleteRelation(cast(r, "ISketchRelation"))) for r in list(rm.GetRelations(1) or ()))      # 1 = dangling
    sm.InsertSketch(True)
    return n


def sketch_dims(d, sketch):
    """{D1: value} of one sketch (m, rad)."""
    out, f = {}, feature(d, sketch)
    dd = f.GetFirstDisplayDimension()
    while dd is not None:
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if m is not None:
            out[m.Name] = m.SystemValue
        dd = f.GetNextDisplayDimension(dd)
    return out


def same_as_master(d, master):
    """Stops the edit when the plate still carries old copies of the master's sketches (the master was not loaded)."""
    for name in MASTER_SKETCHES:
        want, got = sketch_dims(master, name), sketch_dims(d, name + "-SliderBody_SlotMaster")
        old = {k: (v, want.get(k)) for k, v in got.items() if k not in want or abs(v - want[k]) > 1e-8}
        assert not old and (got or not want), (name, "is an old copy: is SliderBody_SlotMaster loaded?", old)


def edit(root):
    master = open_doc(root + "/" + NEEDS[0], readonly=True)      # first: else the plate keeps old copies of its sketches
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    rebuild(d)
    same_as_master(d, master)
    assert not whats_wrong(d)
    faces = [f for b in body_list(d) for f in b.GetFaces()
             if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name not in PATCHES
             and abs(cast(f, "IFace2").GetBox()[0] + 0.023) + abs(cast(f, "IFace2").GetBox()[3] + 0.023) > 1e-6]
    # every other face stays itself (mates), but for the rear edge x = -23, now two lines; no mate uses it
    snap = shape_snapshot(d, keep=faces)
    rear, gap, front = cut_gap(d, "Sketch1", "Line3", 40.9, 47.6)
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
    assert unfix(d, "Sketch4", ["Line8", "Line9", "Line17"]) == 4
    r = sketch_edit(
        d, "Sketch4", remove=["Line9"],
        points={"Line17.start": (-17.6, 35.2, 2), "InC": (-21.1, 35.2, 2), "J1": (-19.7, 38.407803, 2), "CoC": (-17.5, 43.448636, 2),
                "J2": (-22.101922, 40.436608, 2), "RdC": (-23.022307, 39.834203, 2), "J3": (-22.855346, 40.921458, 2),
                "BuC": (X, Y, 2), "Line8.end": (-23.2, 40.995334, 2)},
        entities={"InnerRound": ("arc", "InC", "Line17.start", "J1", "ccw"), "Corner": ("arc", "CoC", "J1", "J2", "cw"),
                  "FootRound": ("arc", "RdC", "J2", "J3", "ccw"), "BumpEdge": ("arc", "BuC", "J3", "Line8.end", "cw")},
        refs={"Edge": sketch_ref(d, r, rear), "Bump": sketch_ref(d, r, "Bump")},
        relations=[("coradial", "BumpEdge", "Bump"), ("tangent", "Line17", "InnerRound"), ("tangent", "InnerRound", "Corner"),
                   ("tangent", "Corner", "Edge"), ("tangent", "Corner", "FootRound"), ("tangent", "FootRound", "BumpEdge")],
        dims={"Wall_X": ("x", "O", "Line17.start", 17.6), "Cut_Side_X": ("x", "O", "Line8.end", 23.2),
              "InnerRound_Y": ("y", "O", "InC", 35.2), "InnerRound_R": ("rad", "InnerRound", 3.5), "Corner_R": ("rad", "Corner", 5.5),
              "FootRound_R": ("rad", "FootRound", 1.1)})
    assert r["status"] == 3 and not r["relations_not_added"], r
    rebuild(d)                        # the four patches fail here: their edges are drawn now, they go next
    for name in PATCHES:
        fold_delete(d, name)
    assert drop_dangling(d, "Sketch6") == 1        # his layout sketch hung on the old edge: same edge, drawn in two pieces now
    r = sketch_edit(d, "Sketch6", refs={"Edge": (-23, 100, 0)}, relations=[("coincident", "Line3.end", "Edge")])
    assert r["status"] == 3 and not r["relations_not_added"], r
    for old, new in NAMES.items():
        dim_rename(d, old, new, why=LOOSE if new.startswith("LoosePoint") else None)
    bad = rebuild(d) or whats_wrong(d)
    q = shape_compare(snap, d)
    assert q["ok"] and not bad, (q, bad)
    return {"features": q["features"], "max_gap_mm": q["max_gap_mm"], "volume_change_mm3": q["volume_change_mm3"], "faces_kept": len(faces)}
