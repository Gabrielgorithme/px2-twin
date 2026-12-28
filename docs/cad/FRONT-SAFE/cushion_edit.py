"""FRONT-SAFE, limb cushion (printed, 4 off): the screw hole goes, a printed stud on the back takes its place in the holder's own 3.1 hole. The holder doesn't change.
Stud on the old hole's axis (part x -0.5, y 0): neck 3.0 x 3.1 long, head 4.4 narrowing to 2.6 over 3.5. Shape and volumes: stud.py, LimbCushion_new.step.

NOT RUN YET. Where it may stop: the hole's circle carries D3 and D4 of Sketch1; if D3 (8.0) hangs on something else too, the sketch is refused and nothing is saved."""
import math

EDITS = ["Components/LimbCushion.SLDPRT"]
VOLUME = (1486.932, 1580.00)             # stud.py: 1486.86 today by its STEP, 1580.005 new


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)

    # 1. the cushion this was worked out on
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    assert abs(dim(d, "D4@Sketch1")["value_mm"] - 2.5) < 1e-5 and abs(dim(d, "D3@Sketch1")["value_mm"] - 8.0) < 1e-5
    before = [f.Name for f in features(d)]

    # 2. the hole leaves the sketch that made it
    hole = []
    for s in cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch").GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1 and abs(cast(s, "ISketchArc").GetRadius() * 1e3 - 1.25) < 1e-4:
            hole.append(s.GetName())
    assert len(hole) == 1, hole
    sketch_edit(d, "Sketch1", remove=hole)
    assert not rebuild(d), whats_wrong(d)
    assert not [i for _, i in find_faces(d, type="cylinder", radius_mm=1.25)], "the hole is still there"

    # 3. the stud, one turned outline about its own line
    r = sketch_from_intent(
        d, "Sketch_Stud", plane_facing(d, "y"),
        points={"A": (-0.5, 0, 0), "B": (1.0, 0, 0), "C": (1.0, 0, -3.1), "D": (1.7, 0, -3.1), "E": (0.8, 0, -6.6), "F": (-0.5, 0, -6.6)},
        entities={"Axis": ("c-line", "A", "F"), "Base": ("line", "A", "B"), "Neck": ("line", "B", "C"), "Step": ("line", "C", "D"),
                  "Head": ("line", "D", "E"), "Tip": ("line", "E", "F"), "Core": ("line", "F", "A")},
        relations=[("same_z", "O", "A"), ("along_x", "Base"), ("along_z", "Neck"), ("along_x", "Step"), ("along_x", "Tip"), ("along_z", "Core")],
        dims={"Stud_X": ("x", "O", "A", 0.5), "Neck_R": ("x", "A", "B", 1.5), "Neck_L": ("z", "B", "C", 3.1), "Head_R": ("x", "A", "D", 2.2),
              "Head_L": ("z", "D", "E", 3.5), "Tip_R": ("x", "F", "E", 1.3)})
    print(r)
    r = revolve_named(d, "Sketch_Stud", "Boss_Stud")
    assert not r["errors"], r

    # 4. read back
    assert not whats_wrong(d), whats_wrong(d)
    assert len(body_list(d)) == 1
    for n in ("Sketch1", "Sketch_Stud"):
        assert cast(feature(d, n).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, n
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.15, v
    neck = [i for _, i in find_faces(d, type="cylinder", radius_mm=1.5)]
    assert len(neck) == 1 and abs(neck[0]["area_mm2"] - math.pi * 3.0 * 3.1) < 0.02, neck
    assert set(before) <= {f.Name for f in features(d)}, "a feature of his went"
    return {"volume_mm3": v}
