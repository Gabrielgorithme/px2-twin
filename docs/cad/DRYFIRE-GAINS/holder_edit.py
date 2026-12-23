"""DRYFIRE-GAINS: rear limb holder. Outer round behind the butt lip R6 -> R5 (Fillet3): the metal between the inside corner that
governs and the outside goes from 4.1 to 4.5 mm. Overall size, slots, holes and the faces the limb touches stay."""
EDITS = ["Components/RearLimbHolder.SLDPRT"]
KEEP = {"D1@Fillet6": 1.7, "D1@Fillet8": 1.5, "D1@Fillet7": 1.0, "D1@Fillet4": 2.0}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 10087.771) < 0.01, v0
    assert abs(dim(d, "D1@Fillet3")["value_mm"] - 6.0) < 1e-6
    inner = len(find_faces(d, type="cylinder", radius_mm=1.7))
    set_dim(d, "D1@Fillet3", value_mm=5.0)
    assert not whats_wrong(d), whats_wrong(d)
    for k, a in KEEP.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    assert inner and len(find_faces(d, type="cylinder", radius_mm=1.7)) == inner      # inside corner beside the limb untouched
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]], "inner_corner_faces": inner}
