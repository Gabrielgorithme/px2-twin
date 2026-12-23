"""SliderBody_OutPlateV2: the nut-stop bump on the rear edge and its two R1.1 corners go back into Sketch1, the plate outline.

Before: a straight edge in Sketch1, then Boss-NutStopBoss (a disc) and Fillet-NutStopBoss. After: Sketch1 draws the bump.
Same solid within 0.001 mm; the mirrored plate follows. Nothing is saved here (tools/cad_rehearse.py does that)."""
EDITS = ["Components/SliderBody_OutPlateV2.SLDPRT"]
NEEDS = ["Components/SliderBody_SlotMaster.SLDPRT"]
PATCHES = ["Fillet-NutStopBoss", "Boss-NutStopBoss"]
X, Y = -22.4, 43.8867                     # the bump's centre: the nut stop pin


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
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    rebuild(d)
    assert not whats_wrong(d)
    faces = [f for b in body_list(d) for f in b.GetFaces()
             if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name not in PATCHES]        # every other face stays itself (mates)
    snap = shape_snapshot(d, keep=faces)
    drop_dim(d, "Sketch1", "D10")     # 236 along the rear edge, which now stops at the bump: Plate_L holds it instead
    r = sketch_edit(                  # Line3 stays and is shortened, so Fillet5 and the sketches on it keep their edge
        d, "Sketch1", remove=["Line4"],
        points={"C": (X, Y, 0), "Line3.end": (-23, 40.155748, 0), "RC": (-24.1, 40.155748, 0), "R2": (-23.643902, 41.156735, 0),
                "F2": (-23.643902, 46.616665, 0), "FC": (-24.1, 47.617652, 0), "F1": (-23, 47.617652, 0), "Front": (-23, 236, 0)},
        entities={"RoundRear": ("arc", "RC", "Line3.end", "R2", "ccw"),
                  "Bump": ("arc", "C", "F2", "R2", "ccw"), "RoundFront": ("arc", "FC", "F2", "F1", "ccw"),
                  "EdgeFront": ("line", "F1", "Front"), "PlateEnd": ("line", "Line1.end", "Front")},
        relations=[("collinear", "Line3", "EdgeFront"), ("along_x", "PlateEnd"), ("tangent", "Line3", "RoundRear"),
                   ("tangent", "RoundRear", "Bump"), ("tangent", "Bump", "RoundFront"), ("tangent", "RoundFront", "EdgeFront"),
                   ("equal", "RoundRear", "RoundFront")],
        dims={"Plate_L": ("y", "O", "Front", 236),
              "NutStop_R": ("rad", "Bump", 3), "NutStop_Round_R": ("rad", "RoundRear", 1.1),
              "NutStop_X": ("x", "O", "C", -X), "NutStop_Y": ("y", "O", "C", Y)},
        why={"NutStop_Y": "the nut stop pin's place, from the solved stop angle"})
    assert r["status"] == 3, r
    rebuild(d)
    for name in PATCHES:
        fold_delete(d, name)
    bad = rebuild(d) or whats_wrong(d)
    q = shape_compare(snap, d)
    assert q["ok"] and not bad, (q, bad)
    return {"features": q["features"], "max_gap_mm": q["max_gap_mm"], "volume_change_mm3": q["volume_change_mm3"], "faces_kept": len(faces)}
