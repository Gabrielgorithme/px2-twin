"""SMALL-PARTS, bolt hold arm: the tap hole for its set screw goes and the tail ends 3.0 behind the pivot instead of 5.0.
The arm rests on the head of the new screw in the bracket (bracket_edit.py). Pivot hole, underside and foot stay."""
import math

EDITS = ["Components/BoltHoldArm.SLDPRT"]
VOLUME = (636.601, 624.681)             # shapes.py


def drop_sketch(d, name):
    """fold_delete leaves the feature's own sketch behind when SolidWorks does not count it as absorbed (seen on the copy, 2026-12-28)."""
    f = feature(d, name) if name in [x.Name for x in features(d, sub=True)] else None
    if f is not None:
        assert not f.GetChildren(), name + " still carries something"
        d.ClearSelection2(True)
        assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), name


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    for n, v in (("D7@Sketch_Profile", 5.0), ("D3@Sketch_Profile", 2.0), ("D4@Sketch_Profile", 2.2), ("D8@Sketch_Profile", 51.2), ("D2@Sketch_M2Hole", 1.6)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-5, n
    foot0 = [round(i["area_mm2"], 3) for _, i in find_faces(d, type="cylinder", radius_mm=3.0)]
    assert len(foot0) == 1, foot0
    fold_delete(d, "Cut-M2TapHole")
    drop_sketch(d, "Sketch_M2Hole")
    for n in ("Cut-M2TapHole", "Sketch_M2Hole"):
        assert n not in [f.Name for f in features(d, sub=True)], n + " is still there"
    set_dim(d, "D7@Sketch_Profile", value_mm=3.0)       # under 2.7 the R1.1 round behind the pivot has no room
    dim_rename(d, "D7@Sketch_Profile", "Tail_L")
    assert not rebuild(d), whats_wrong(d)
    assert cast(feature(d, "Sketch_Profile").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.05, v
    pivot = find_faces(d, type="cylinder", radius_mm=1.0)
    assert abs(sum(i["area_mm2"] for _, i in pivot) - math.pi * 2 * 3) < 0.02, "the pivot hole changed"
    assert len(find_faces(d, type="cylinder", radius_mm=0.8)) == 0, "a tap hole is left"
    foot = [i for _, i in find_faces(d, type="cylinder", radius_mm=3.0)]
    assert [round(i["area_mm2"], 3) for i in foot] == foot0, "the foot's round changed"
    return {"volume_mm3": v}
