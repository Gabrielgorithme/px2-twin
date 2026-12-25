"""SEAR-ROUNDS-CAD: the sear's two larger rounds, inside CheekSketch and Sketch1 (no new feature).

Nose-arm corner R0.75 -> R1.5 (D13@CheekSketch). Its tangent point on the flank is held by D15 (horizontal) and D19
(vertical); both move with the radius, so that the flank stays where it is (D13 alone tilts it and takes metal away).

Axle lugs R2.0 -> R2.2 (D22@CheekSketch), with the flank on the trigger-dowel side tangent to them as before (up to 0.2 mm
out at the lug). The other flank carries the sear spring's leg, so it does not move: its tangency to the lug's arc becomes
a 2.0 mm distance from the axle ("SpringFlank"), and it meets the larger arc at an outside corner of 155 deg.
The centre layer has the same two flanks, flush with the cheeks': D7@Sketch1 and a second "SpringFlank" do the same there,
so that each flank stays one face. The hook's outline in Sketch1 is dimensioned from the two R0.1 arcs that move with the
dowel-side flank; D24, D25, D26, D29 and D32 take up that movement, so that the hook does not move.
CheekSketch makes both cheeks, so both get both rounds.
"""
import math

EDITS = ["Components/Sear.SLDPRT"]
DIMS_MM = {"D13@CheekSketch": (0.75, 1.5), "D15@CheekSketch": (1.135549, 1.355154), "D19@CheekSketch": (1.275445, 1.537165),
           "D22@CheekSketch": (2.0, 2.2),
           "D7@Sketch1": (2.0, 2.2), "D24@Sketch1": (0.506228, 0.379847), "D25@Sketch1": (0.063048, 0.088085),
           "D26@Sketch1": (0.267075, 0.292112), "D29@Sketch1": (0.755957, 0.882339), "D32@Sketch1": (0.079816, 0.104853)}
VOLUME_MM3 = (952.420, 959.171)         # before, after
# Spring-side flank in CheekSketch (mm): its two ends today. The second is the tangent point on the R2.0 lug.
FLANK = ((2.0176, -4.7001), (7.9393, -8.1414))
# The only surfaces that may disappear, per half (model mm): the corner, the lug, its dowel-side flank and that one's two
# run-outs. Everything else (bores, hook, stop lug, spring-side flank) must still be there.
GONE = [["cylinder", -2.506, -9.572, 0.75], ["cylinder", 6.412, 8.944, 2.0], ["plane", 0.753, -0.658, 0.0, -3.05],
        ["cylinder", -1.865, 2.349, 0.1], ["cylinder", 2.467, 7.313, 0.1]]
# Bores (model x, y, radius in mm)
BORES = {"pivot": (0.0, 0.0, 1.5), "nose dowel": (-3.299, -5.6006, 1.5), "roller axle": (6.4122, 8.9442, 1.0),
         "lock pin": (2.51, 2.98, 0.75)}


def dimension(d, name):
    p = d.Parameter(name)
    assert p is not None, name + " not found"
    return cast(p, "IDimension")


def faces(d):
    """Every face as (half, kind, defining numbers, area)."""
    out = []
    for b in bodies(d):
        half = "-Y" if "-Y" in b.Name else "+Y"
        for f in b.GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsCylinder():
                p = s.CylinderParams
                q = ("cylinder", round(p[0] * 1e3, 3) + 0.0, round(p[1] * 1e3, 3) + 0.0, round(p[6] * 1e3, 3))
            elif s.IsPlane():
                p = s.PlaneParams
                q = ("plane", round(p[0], 3) + 0.0, round(p[1], 3) + 0.0, round(p[2], 3) + 0.0,
                     round(sum(p[i] * p[i + 3] for i in range(3)) * 1e3, 3) + 0.0)
            else:
                q = ("other",)
            out.append([half, *q, round(f.GetArea() * 1e6, 3)])
    return sorted(out, key=str)


def bores(fs):
    """Total wall area of each hole, per half."""
    out = {}
    for name, (x, y, r) in BORES.items():
        for half in ("+Y", "-Y"):
            out[name + " " + half] = round(sum(f[-1] for f in fs if f[0] == half and f[1] == "cylinder"
                                               and math.dist(f[2:4], (x, y)) < 0.01 and abs(f[4] - r) < 0.002), 2)
    return out


def segment(sk, name):
    found = [s for s in (cast(x, "ISketchSegment") for x in sk.GetSketchSegments()) if s.GetName() == name]
    assert len(found) == 1, name + " not found"
    return found[0]


def hold_flank(d, sketch, line, arc):
    """Replace the tangency of the spring-side flank to the lug's arc by its distance to the axle, which is 2.0 mm already."""
    d.ClearSelection2(True)
    assert feature(d, sketch).Select2(False, 0), sketch + " not selected"
    d.EditSketch()
    sk = cast(d.SketchManager.ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    tangent = [r for r in (cast(x, "ISketchRelation") for x in rm.GetRelations(0)) if r.GetRelationType() == 6
               and {cast(e, "ISketchSegment").GetName() for e in r.GetEntities()} == {line, arc}]
    assert len(tangent) == 1, "the flank's tangency was not found in " + sketch
    rm.DeleteRelation(tangent[0])
    ln, ar = cast(segment(sk, line), "ISketchLine"), cast(segment(sk, arc), "ISketchArc")
    if sketch == "CheekSketch":     # the line crosses the larger arc twice: start its end near the outer crossing
        dimension(d, "D22@CheekSketch").SystemValue = DIMS_MM["D22@CheekSketch"][1] / 1e3
        (x0, y0), (x1, y1) = FLANK
        k = math.sqrt(2.2 ** 2 - 2.0 ** 2) / math.dist(*FLANK)
        cast(ln.GetEndPoint2(), "ISketchPoint").SetCoords((x1 + k * (x1 - x0)) / 1e3, (y1 + k * (y1 - y0)) / 1e3, 0.0)
    d.ClearSelection2(True)
    assert cast(ar.GetCenterPoint2(), "ISketchPoint").Select4(False, None)
    assert cast(ln, "ISketchSegment").Select4(True, None)
    with dim_input_off():
        new = d.AddDimension2(0.002, 0.012, 0.0)
    assert new is not None, "no dimension made in " + sketch
    m = cast(cast(new, "IDisplayDimension").GetDimension2(0), "IDimension")
    assert abs(m.SystemValue * 1e3 - 2.0) < 1e-4, "the flank is not 2.0 mm from the axle in " + sketch
    m.SystemValue = 0.002
    m.Name = "SpringFlank"
    d.ClearSelection2(True)
    d.SketchManager.InsertSketch(True)


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), "rebuild errors before the edit"
    assert abs(mass(d)["volume_mm3"] - VOLUME_MM3[0]) < 0.02, "not the volume this edit was worked out on"
    for k, (old, _) in DIMS_MM.items():
        assert abs(dimension(d, k).SystemValue * 1e3 - old) < 1e-5, k + " is not at its starting value"
    before = faces(d)
    hold_flank(d, "CheekSketch", "Line10", "Arc23")
    hold_flank(d, "Sketch1", "Line25", "Arc34")
    for k, (_, new) in DIMS_MM.items():         # all of them, then one rebuild: a half-way state does not solve
        dimension(d, k).SystemValue = new / 1e3
    assert d.ForceRebuild3(False), "the rebuild failed"
    assert not whats_wrong(d), "rebuild errors after the edit"
    for n in ("Sketch1", "CheekSketch"):
        assert cast(feature(d, n).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, n + " is not fully defined"
    for k, (_, new) in DIMS_MM.items():
        assert abs(dimension(d, k).SystemValue * 1e3 - new) < 1e-5, k + " did not take its new value"
    after = faces(d)
    assert bores(before) == bores(after), "a hole changed"
    assert min(bores(after).values()) > 0, "a hole was not found"
    assert len(bodies(d)) == 2, "not two halves any more"
    left = [f[:-1] for f in after]
    for half in ("+Y", "-Y"):
        gone = {str(f[1:-1]) for f in before if f[0] == half and f[1] != "other" and f[:-1] not in left}
        assert gone == {str(g) for g in GONE}, "other surfaces moved on " + half + ": " + str(sorted(gone))
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME_MM3[1]) < 0.02, "volume after is " + str(v)
    was = [f[:-1] for f in before]
    return {"volume_mm3": v, "faces": [len(before), len(after)], "bores_mm2": bores(after),
            "surfaces_new": [f for f in after if f[1] != "other" and f[:-1] not in was]}
