"""DRYFIRE-GAINS session 2: limb clamp. The limb slot sits 0.10 mm further from the cam axle: the wall on the axle's side 3.0 -> 3.1 mm
(D3@Sketch1). Slot width, far wall, axle bore, screw holes and all other dimensions stay. MirrorLimbClamp is derived: open it,
rebuild and save it after the replay."""
EDITS = ["Components/LimbClamp.SLDPRT"]
KEEP = {"D2@Sketch1": 5.1, "D7@Sketch1": 2.0, "D6@Sketch1": 1.95, "D2@Sketch2": 0.25, "D1@Sketch2": 6.05, "D1@Cut-Extrude1": 8.5, "D1@Fillet1": 8.0}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    m = cast(d, "IModelDoc2")
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 4502.861) < 0.01, v0
    assert abs(dim(d, "D3@Sketch1")["value_mm"] - 3.0) < 1e-6
    cast(m.Parameter("D3@Sketch1"), "IDimension").SetSystemValue3(3.1 / 1e3, 1, None)
    m.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    for k, a in KEEP.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]]}
