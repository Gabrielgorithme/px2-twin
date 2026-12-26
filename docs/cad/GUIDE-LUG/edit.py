"""GUIDE-LUG: the bolt guide's front lug with R4.0 rounds instead of R2.0, in the sketch that draws it (Sketch_LugFront, PLATE-CAD).
Its flat is 6.7 long instead of 8.0 about the same middle (part x 139.9), so that the lug still clears the round corners of today's front pocket
(half its length where it enters the plate: 5.11 mm, as before; pocket flat to 5.15)."""
EDITS = ["Components/BoltGuide.SLDPRT"]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    n = "Sketch_LugFront"
    set_dim(d, "LugFront_L@" + n, value_mm=6.7)
    set_dim(d, "LugFront_X@" + n, value_mm=136.55)
    set_dim(d, "LugRound_R@" + n, value_mm=4)
    assert not rebuild(d), whats_wrong(d)
    return mass(d)["volume_mm3"]
