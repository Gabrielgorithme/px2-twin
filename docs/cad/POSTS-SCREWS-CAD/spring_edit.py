"""Run 28-29 December, on a copy, then on his files. BOLT-HINGE step 2: BoltHoldSpring's ear leg starts 1.46 mm from the hinge axis (its wire's surface), so it overlaps the new M3 by 0.04. The leg's start goes 0.3 mm out in Sketch3D_EarLeg.
On the real, hand-wound spring the leg is simply bent clear.
FN="look", SAVE=False first: prints the points and relations of the sketch. From docs/cad/CAD-E.md: leg from (2.25, -1.89, 0) to (0, -3.7, -4.0), two segments, no dimensions, not fully defined (status 2, his).
Straight line, computed: axis distance 1.961 -> 2.150, wire surface 1.461 -> 1.650, 0.15 clear of the M3's 1.5.
GUESSED: that the start is a free point (not tied to the coil's end). If it is tied, SetCoords won't move it: the script refuses, nothing is saved; then leave the spring as drawn and note the 0.04 (it is a drawing of a hand-wound part)."""
import math

EDITS = ["Components/BoltHoldSpring.SLDPRT"]
NEEDS = []
SK = "Sketch3D_EarLeg"
START = (2.25, -1.89, 0.0)
NEW = (2.55, -1.89, 0.0)
END = (0.0, -3.7, -4.0)
V0 = 32.514


def points(d):
    sk = cast(feature(d, SK).GetSpecificFeature2(), "ISketch")
    return [cast(p, "ISketchPoint") for p in sk.GetSketchPoints2()]


def look(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    print("points mm", [[round(v * 1e3, 4) for v in (p.X, p.Y, p.Z)] for p in points(d)], "volume", mass(d)["volume_mm3"], "errors", whats_wrong(d))
    print("features", [(f.Name, f.GetTypeName2()) for f in features(d)][-10:])
    return {}


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert not whats_wrong(d) and abs(v0 - V0) < 0.05 and len(body_list(d)) == 1, (v0, whats_wrong(d))
    d.ClearSelection2(True)
    assert feature(d, SK).Select2(False, 0)
    sm = cast(d.SketchManager, "ISketchManager")
    d.EditSketch()
    try:
        at = lambda p: (p.X * 1e3, p.Y * 1e3, p.Z * 1e3)  # noqa: E731
        mine = [p for p in points(d) if math.dist(at(p), START) < 0.05]
        assert mine, ("the leg does not start where CAD-E.md says", [at(p) for p in points(d)])
        for p in mine:
            p.SetCoords(*[v / 1e3 for v in NEW])
        moved = [at(p) for p in points(d)]
        assert any(math.dist(q, NEW) < 0.002 for q in moved) and any(math.dist(q, END) < 0.05 for q in moved), ("tied to the coil, or the hook moved too", moved)
    finally:
        if sm.ActiveSketch is not None:
            sm.Insert3DSketch(True)
    assert not rebuild(d), whats_wrong(d)
    v = mass(d)["volume_mm3"]
    assert not whats_wrong(d) and len(body_list(d)) == 1 and abs(v - v0) < 0.6, (v0, v, "one body, about the same wire")
    return {"volume_mm3": [v0, v], "points": [[round(q, 3) for q in at(p)] for p in points(d)]}
