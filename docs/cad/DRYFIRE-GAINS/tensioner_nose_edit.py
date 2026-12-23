"""DRYFIRE-GAINS, option (it makes the wing ends 1 mm longer, which shows): Tensioner. Round nose outside the knob slot's end R10 -> R11 (wall round the slot 6.95 -> 7.95 mm), and the
plate's rear corner R3 -> R3.25 (R3.3 and up breaks Fillet25). Both are dimensions of his own sketches."""
EDITS = ["Components/Tensioner.SLDPRT"]
# Nose first. The rebuild right after it reports Chamfer1 and Fillet_RearCornerEdge in error; the next one clears both and they
# stay clear through save, reopen and rebuild (tried on copies 12-23). Corner first leaves them in error in the rehearsal.
WANT = {"D2@Sketch10": (10.0, 11.0), "D12@Sketch6": (3.0, 3.25)}
KEEP = {"D1@Sketch7": 3.05, "D4@Sketch7": 7.158, "D3@Sketch10": 10.45, "D1@Fillet25": 3.5, "D1@Fillet_RearCornerEdge": 1.5}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    m = cast(d, "IModelDoc2")
    v0, walls = mass(d)["volume_mm3"], len(find_faces(d, type="cylinder", radius_mm=3.05))
    assert abs(v0 - 21310.371) < 0.01, v0
    for k, (a, b) in WANT.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    for k, (a, b) in WANT.items():
        cast(m.Parameter(k), "IDimension").SetSystemValue3(b / 1e3, 1, None)
        m.ForceRebuild3(False)
    m.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    for k, a in KEEP.items():
        assert abs(dim(d, k)["value_mm"] - a) < 1e-6, k
    assert walls and len(find_faces(d, type="cylinder", radius_mm=3.05)) == walls      # knob slot untouched
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]], "slot_wall_faces": walls}
