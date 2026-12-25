"""DRYFIRE-GAINS: limb clamp. The axle's blind bore 8.0 -> 8.5 mm deep, so its R0.5 end round starts 0.5 mm past the pin's end
instead of right at it, and the outer fillet beside the limb slot R3 -> R8 (Fillet1). Overall size, limb slot, bore diameter and
screw holes stay. MirrorLimbClamp is derived from this part: open it, rebuild and save it after the replay."""
EDITS = ["Components/LimbClamp.SLDPRT"]
WANT = {"D1@Fillet1": (3.0, 8.0), "D1@Cut-Extrude1": (8.0, 8.5)}
KEEP = {"D1@BlindBoreCornerR0.5": 0.5, "D1@Sketch2": 6.05}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    m = cast(d, "IModelDoc2")
    v0, bores = mass(d)["volume_mm3"], len(find_faces(d, type="cylinder", radius_mm=3.025))
    assert abs(v0 - 4474.239) < 0.01, v0
    for k, (a, b) in WANT.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    for k, (a, b) in WANT.items():
        cast(m.Parameter(k), "IDimension").SetSystemValue3(b / 1e3, 1, None)
    m.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    for k, a in KEEP.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    assert bores and len(find_faces(d, type="cylinder", radius_mm=3.025)) == bores      # axle bore diameter untouched
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]], "bore_faces": bores}
