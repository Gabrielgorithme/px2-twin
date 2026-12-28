"""SMALL-PARTS, eccentric bush: one straight slot 1.2 wide, 0.8 deep, across the offset (part z), in place of the two bands and the fan for a wire that is gone.
It is the same sketch, drawn again: Sketch3 (X, Y) = part (y, z), on the face x 7. OD 6.0, bore 4.0 and its 0.20 offset (part -y) stay."""
EDITS = ["Components/EccentricBush.SLDPRT"]
VOLUME = (102.168, 107.996)             # shapes.py


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    for n, v in (("D1@Sketch1", 6.0), ("D1@Sketch2", 4.0), ("D2@Sketch2", 0.2), ("D10@Sketch3", 3.5), ("D1@Rim notches", 0.8)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-5, n
    names = [cast(s, "ISketchSegment").GetName() for s in cast(feature(d, "Sketch3").GetSpecificFeature2(), "ISketch").GetSketchSegments()]
    assert len(names) == 10, names
    sketch_edit(d, "Sketch3", remove=names,
                points={"A": (7.0, -0.6, -4.0), "B": (7.0, 0.6, -4.0), "C": (7.0, 0.6, 4.0), "D": (7.0, -0.6, 4.0)},
                entities={"End_1": ("line", "A", "B"), "Side_1": ("line", "B", "C"), "End_2": ("line", "C", "D"), "Side_2": ("line", "D", "A"),
                          "Mid": ("c-line", "A", "C")},
                relations=[("along_z", "Side_1"), ("along_z", "Side_2"), ("along_y", "End_1"), ("along_y", "End_2"), ("midpoint", "O", "Mid")],
                dims={"Slot_W": ("dist", "Side_1", "Side_2", 1.2), "Slot_L": ("dist", "End_1", "End_2", 8.0)})
    dim_rename(d, "D1@Rim notches", "Slot_Depth")
    assert not rebuild(d), whats_wrong(d)
    assert cast(feature(d, "Sketch3").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.05, v
    floor = [i for f, i in find_faces(d, type="plane", normal=(1, 0, 0)) if abs(cast(cast(f, "IFace2").GetSurface(), "ISurface").PlaneParams[3] * 1e3 - 6.2) < 0.001]
    assert len(floor) == 2, floor                       # the slot's floor, once on each side of the bore
    assert abs(sum(i["area_mm2"] for i in floor) - 2.450) < 0.01, floor
    return {"volume_mm3": v, "slot_floor_mm2": [round(i["area_mm2"], 3) for i in floor]}

