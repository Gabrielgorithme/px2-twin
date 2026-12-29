"""LEVER-RING, outer body plates: the old sear stop's 3 mm hole goes. Its pin and sleeve left the bow on 12-19/20; nothing passes through it.
One circle of SliderBody_OutPlateV2's Sketch7 is deleted; the mirrored plate follows. The same leftover in SliderBody_MidPlate2 is not in this task.
Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md): on a copy first."""
import math

EDITS = ["Components/SliderBody_OutPlateV2.SLDPRT", "Components/MirrorSliderBody_OutPlateV2.SLDPRT"]
NEEDS = ["Components/SliderBody_SlotMaster.SLDPRT"]
HOLE = (-14.18, 33.3867)                                              # part mm
GAIN = 14.1372                                                       # mm3, a 3 mm hole through 2 mm


def holes(d):
    """How many 3 mm holes along the thickness, and is ours one of them (the mirror has its own frame: count only)."""
    p = {tuple(round(v * 1e3, 2) for v in i["origin"][:2]) for _, i in find_faces(d, type="cylinder", radius_mm=1.5) if i["concave"]}
    return p


def edit(root):
    d, mir = [open_doc(root + "/" + e) for e in EDITS]
    activate(d)
    v0 = {}
    for x in (d, mir):
        assert not whats_wrong(x), whats_wrong(x)
        v0[x.GetTitle()] = mass(x)["volume_mm3"]
    before, before_m = holes(d), holes(mir)
    assert sum(math.dist(p, HOLE) < 0.01 for p in before) == 1, before

    f = feature(d, "Sketch7")
    d.ClearSelection2(True)
    assert f.Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    hit = []
    for s in sk.GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1:
            a = cast(s, "ISketchArc")
            c = cast(a.GetCenterPoint2(), "ISketchPoint")
            p = [1e3 * (c.X * t[i] + c.Y * t[3 + i] + t[9 + i]) for i in range(2)]
            if math.dist(p, HOLE) < 0.01:
                assert abs(a.GetRadius() * 1e3 - 1.5) < 0.005, a.GetRadius()
                hit.append(s)
    assert len(hit) == 1, len(hit)
    d.ClearSelection2(True)
    assert hit[0].Select4(False, None)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), "the circle did not go"
    st = sk.GetConstrainedStatus()
    d.ClearSelection2(True)
    sm.InsertSketch(True)
    assert st == 3, ("something else was dimensioned from that circle; Sketch7's status", st)
    for x in (d, mir):
        activate(x)
        assert not rebuild(x), whats_wrong(x)
        assert abs(mass(x)["volume_mm3"] - v0[x.GetTitle()] - GAIN) < 0.02, (x.GetTitle(), v0, mass(x), "only that hole may go")
    after = holes(d)
    assert len(before - after) == 1 and not after - before and len(holes(mir)) == len(before_m) - 1, (before, after)
    return {x.GetTitle(): mass(x)["volume_mm3"] for x in (d, mir)}
