"""Sear: the stop lug, its R1.5 foot and its R1 corners go back into Sketch1, the outline they correct.

Before: Boss-Extrude1 without the lug, then 14 later features (2 lug bosses, 2 foot bosses, 4 Combines, 6 fillets).
After: Sketch1 draws the lug; the split and the cheek outline that already use Sketch1 carry it into both halves.
Same solid within 0.001 mm. Nothing is saved here (tools/cad_rehearse.py does that)."""
EDITS = ["Components/Sear.SLDPRT"]
PATCHES = ["Combine foot R1.5 +Y", "Combine foot R1.5 -Y", "Foot R1.5 +Y", "Foot R1.5 -Y",
           "Fillet lug outer cheek R1 -Y", "Fillet lug outer centre R1 -Y", "Fillet lug root cheek R1 -Y",
           "Fillet lug root centre R1 -Y", "Fillet lug outer R1 +Y", "Fillet lug root R1 +Y",
           "Combine lug +Y", "Combine lug -Y", "Lug +Y", "Lug -Y", "Sketch_FootR15", "Sketch_StopLug"]
KEPT = "shape kept: the outline of the solved and approved sear"


def drop_dim(d, sketch, name):
    """Takes one dimension out of a sketch (sketch_edit only removes those of the segments it removes)."""
    n0 = len(sketch_describe(d, sketch)["cotes"])
    feature(d, sketch).Select2(False, 0)
    d.EditSketch()
    ok = cast(d.Extension, "IModelDocExtension").SelectByID2(name + "@" + sketch, "DIMENSION", 0, 0, 0, False, 0, None, 0)
    if ok:
        d.EditDelete()
    cast(d.SketchManager, "ISketchManager").InsertSketch(True)
    n1 = len(sketch_describe(d, sketch)["cotes"])
    assert ok and n1 == n0 - 1, (name, ok, n0, n1)


def edit(root):
    d = open_doc(root + "/Components/Sear.SLDPRT")
    activate(d)
    rebuild(d)
    assert not whats_wrong(d)
    faces = [f for b in body_list(d) for f in b.GetFaces()
             if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name not in PATCHES]        # every other face stays itself (mates)
    snap = shape_snapshot(d, keep=faces)
    drop_dim(d, "Sketch1", "D34")        # held the end of Arc28, which goes; Nose_X and Nose_Y hold the nose instead
    r = sketch_edit(
        d, "Sketch1", remove=["Arc28"],
        points={"Line30.end": (1.214903, -4.776559, 0), "FootC": (2.450662, -5.626794, 0), "LugFoot": (0.970753, -5.871473, 0),
                "LugCorner": (1.590413, -9.619412, 0), "TipEnd": (0.759726, -9.720356, 0), "TipC": (0.837646, -10.717315, 0),
                "Arc29.start": (0.067106, -10.080069, 0), "Down": (0, -4, 0)},
        entities={"FootArc": ("arc", "FootC", "Line30.end", "LugFoot", "ccw"), "LugSide": ("line", "LugFoot", "LugCorner"),
                  "LugTip": ("arc", "O", "TipEnd", "LugCorner", "ccw"), "TipRound": ("arc", "TipC", "TipEnd", "Arc29.start", "ccw"),
                  "LugAxis": ("c-line", "O", "Down")},
        relations=[("tangent", "Line30", "FootArc"), ("tangent", "FootArc", "LugSide"), ("coincident", "O", "LugSide"),
                   ("tangent", "LugTip", "TipRound"), ("tangent", "TipRound", "Arc29"), ("along_y", "LugAxis")],
        dims={"Lug_Tip_R": ("rad", "LugTip", 9.75), "Lug_Foot_R": ("rad", "FootArc", 1.5), "Lug_TipRound_R": ("rad", "TipRound", 1),
              "Lug_Axis_L": ("len", "LugAxis", 4), "Lug_Front_A": ("angle", "LugSide", "LugAxis", 9.388),
              "Nose_X": ("x", "O", "Arc29.center", 0.3182), "Nose_Y": ("y", "O", "Arc29.center", 9.7614)},
        why={"Lug_Front_A": "lug front face where the stop sleeve was solved (SEAR-CAD)", "Nose_X": KEPT, "Nose_Y": KEPT})
    assert r["status"] == 3, r
    rebuild(d)                        # the old corner fillets fail here: their corners are drawn now, they go next
    for name in PATCHES:
        fold_delete(d, name)
    bad = rebuild(d) or whats_wrong(d)
    q = shape_compare(snap, d)
    assert q["ok"] and not bad, (q, bad)
    return {"features": q["features"], "max_gap_mm": q["max_gap_mm"], "volume_change_mm3": q["volume_change_mm3"], "faces_kept": len(faces)}
