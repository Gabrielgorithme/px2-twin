"""GUIDE-LUG: the foot of the guide's rear slope with a round of R20 instead of R2.0, in the fillet that makes it (Fillet2, on Sketch_ZoneA's 20 degree line).
It runs from part x 144.1 to 150.9, clear of the top round (Fillet1, from 151.8)."""
EDITS = ["Components/BoltGuide.SLDPRT"]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    set_dim(d, "D1@Fillet2", value_mm=20)
    dim_rename(d, "D1@Fillet2", "SlopeFoot_R")
    assert not rebuild(d), whats_wrong(d)
    return mass(d)["volume_mm3"]
