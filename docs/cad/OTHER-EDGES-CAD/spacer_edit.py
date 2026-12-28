"""OTHER-EDGES on FrontSpacer: the bottom arc of his StowNotch sketch R1.1 -> R2.5. For run_edit.py. Sizes: docs/handoffs/OTHER-EDGES.md."""
EDITS = ["Components/FrontSpacer.SLDPRT"]
_SWING = "CAD-STOW value: the arc clears the carriage plate's head as it swings to stow (docs/cad/CAD-STOW.md)"
NAMES = [("D2", "UpperArc_R", _SWING), ("D3", "UpperArc_X", _SWING), ("D4", "UpperArc_Y", _SWING), ("D5", "CutBottom_Y", "cut's lower edge, in the air below the part"),
         ("D6", "CutEnd_X", "cut's end, in the air beside the part"), ("D7", "LowerEdge_A", "CAD-STOW value: slope of the notch's lower edge (docs/cad/CAD-STOW.md)"),
         ("D8", "LowerEdge_X", "CAD-STOW value: where that lower edge starts")]
CENTRE = (-9.8138, 244.1478)


def edit(root):
    import sketch_intent as SI
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 455.03) < 0.01, v0
    assert abs(dim(d, "D1@StowNotch")["value_mm"] - 1.1) < 1e-6
    set_dim(d, "D1@StowNotch", value_mm=2.5)
    dim_rename(d, "D1@StowNotch", "Notch_R")
    for old, new, why in NAMES:                                          # names and reasons only, no value changes
        dim_rename(d, old + "@StowNotch", new, **({"why": why} if why else {}))
    assert not rebuild(d), whats_wrong(d)
    sk = cast(feature(d, "StowNotch").GetSpecificFeature2(), "ISketch")
    assert sk.GetConstrainedStatus() == 3
    got = [[round(c * 1e3, 4) for c in i["origin"][:2]] for _, i in find_faces(d, type="cylinder", radius_mm=2.5)]
    print("R2.5 faces", got)
    assert any(math.dist(g, CENTRE) < 0.005 for g in got), got
    v1 = mass(d)["volume_mm3"]
    assert abs(v1 - v0 - 0.37) < 0.03, (v0, v1)
    return {"volume_mm3": [v0, v1]}
