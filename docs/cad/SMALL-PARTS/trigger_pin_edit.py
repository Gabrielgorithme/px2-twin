"""SMALL-PARTS, the release block's pin holes in the two trigger halves: 1.0 -> 1.1, so that the 1.0 pin turns freely in them.
One dimension in TriggerLeft; TriggerRight is derived from it and follows. The trigger's outline and feel are untouched."""
import math

EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]
VOLUME = {"TriggerLeft": (3395.035, 3394.837), "TriggerRight": (3284.298, 3284.100)}


def pin_hole(d, r):
    got = [i for _, i in find_faces(d, type="cylinder", radius_mm=r) if i["concave"]
           and abs(i["origin"][0] * 1e3 - 17.621) < 0.01 and abs(i["origin"][1] * 1e3 - 7.33) < 0.01]
    return round(sum(i["area_mm2"] for i in got), 3)


def edit(root):
    out = {}
    docs_ = [open_doc(root + "/" + e) for e in EDITS]
    names = ["TriggerLeft", "TriggerRight"]
    for n, d in zip(names, docs_):
        assert not whats_wrong(d), (n, whats_wrong(d))
        assert abs(mass(d)["volume_mm3"] - VOLUME[n][0]) < 0.03, (n, mass(d))
        assert abs(pin_hole(d, 0.5) - math.pi * 1.0 * 1.2) < 0.01, (n, pin_hole(d, 0.5))
    left = docs_[0]
    activate(left)
    assert abs(dim(left, "D1@DowelHoleSketch")["value_mm"] - 1.0) < 1e-5
    for c in ("RightBlank", "Default"):                 # each configuration keeps its own value; TriggerRight is made from RightBlank
        assert left.ShowConfiguration2(c), c
        if abs(dim(left, "D1@DowelHoleSketch")["value_mm"] - 1.1) > 1e-6:
            set_dim(left, "D1@DowelHoleSketch", value_mm=1.1)
        assert not rebuild(left), (c, whats_wrong(left))
        assert abs(pin_hole(left, 0.55) - math.pi * 1.1 * 1.2) < 0.01, c
    for n, d in zip(names, docs_):
        activate(d)
        assert not rebuild(d), (n, whats_wrong(d))
        v = mass(d)["volume_mm3"]
        assert abs(v - VOLUME[n][1]) < 0.03, (n, v, "TriggerRight must follow TriggerLeft")
        assert abs(pin_hole(d, 0.55) - math.pi * 1.1 * 1.2) < 0.01 and pin_hole(d, 0.5) == 0, n
        out[n] = v
    return out
