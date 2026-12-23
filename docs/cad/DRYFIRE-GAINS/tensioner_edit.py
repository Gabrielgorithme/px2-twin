"""DRYFIRE-GAINS: Tensioner. Rear corner of the plate R3 -> R3.25 (R3.3 and up breaks Fillet25), one dimension of his sketch.
Outer size unchanged. The 1 mm wider nose round the knob slot is `tensioner_nose_edit.py`, used instead of this one, not after it."""
EDITS = ["Components/Tensioner.SLDPRT"]
KEEP = {"D2@Sketch10": 10.0, "D3@Sketch10": 10.45, "D1@Sketch7": 3.05, "D4@Sketch7": 7.158, "D1@Fillet25": 3.5, "D1@Fillet_RearCornerEdge": 1.5}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    v0, walls = mass(d)["volume_mm3"], len(find_faces(d, type="cylinder", radius_mm=3.05))
    assert abs(v0 - 21310.371) < 0.01, v0
    assert abs(dim(d, "D12@Sketch6")["value_mm"] - 3.0) < 1e-6
    set_dim(d, "D12@Sketch6", value_mm=3.25)
    assert not whats_wrong(d), whats_wrong(d)
    for k, a in KEEP.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    assert walls and len(find_faces(d, type="cylinder", radius_mm=3.05)) == walls      # knob slot untouched
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]], "slot_wall_faces": walls}
