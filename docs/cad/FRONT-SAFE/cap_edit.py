"""FRONT-SAFE, axle cap (4 off with its mirror): plain M4 x 10 socket heads instead of countersunk M3 x 8. Three numbers and one feature of his:
D2@Sketch1 (thickness) 6.0 -> 6.5, D1@Sketch3 (both screw holes) 3.1 -> 4.3, Chamfer3 (the countersinks) goes. Why: docs/dryfire/cap_screws/joint.json.
Run with cap_clamp_edit.py: one without the other doesn't fit. MirrorExtLimbClamp is derived from this part: open it, rebuild and save it after.

WAITS FOR CAP-SCREWS (Gabriel's answer on the heads standing 4 mm out). On his yes it runs in BOW-EDITS-CAD, together with LIMBCLAMP-ONE's clamp. Not for SMALL-EDITS-CAD.

NOT RUN YET. Where it may stop: Sketch1 may grow on both sides or on one; the check only wants the axle's bore to stay 0.243 from the split face."""

EDITS = ["Components/ExtLimbClamp.SLDPRT"]
VOLUME = (701.455, 719.036)              # cap_shape.py
OLD = {"D2@Sketch1": 6.0, "D1@Sketch3": 3.1, "D1@Chamfer3": 1.65, "D1@Sketch2": 6.05, "D2@Sketch2": 0.25}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    for k, a in OLD.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-5, k
    before = [f.Name for f in features(d)]

    # 1. the countersinks
    d.ClearSelection2(True)
    assert feature(d, "Chamfer3").Select2(False, 0)
    cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    assert not rebuild(d), whats_wrong(d)
    assert set(before) - {f.Name for f in features(d)} == {"Chamfer3"}

    # 2. thickness and holes
    set_dim(d, "D2@Sketch1", value_mm=6.5)
    set_dim(d, "D1@Sketch3", value_mm=4.3)

    # 3. read back
    assert not whats_wrong(d), whats_wrong(d)
    assert len(body_list(d)) == 1
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.15, v
    assert len(find_faces(d, type="cylinder", radius_mm=2.15)) >= 2 and not find_faces(d, type="cylinder", radius_mm=1.55)
    assert abs(dim(d, "D2@Sketch2")["value_mm"] - 0.25) < 1e-5 and abs(dim(d, "D1@Sketch2")["value_mm"] - 6.05) < 1e-5
    return {"volume_mm3": v}
