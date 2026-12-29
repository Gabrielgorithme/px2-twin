"""LEVER-MAGNET, middle plate: a third pocket in the bolt guide's own sketch and cut, for the end of the magnet's steel strip.
Slot with round ends, 5.0 x 2.1, 1.1 deep like the guide's pockets (Pocket_Depth): part x -4.5 to -2.4, y 222.8 to 227.8, inner face z 4.
No new feature. The mirror plate is derived and follows.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: the cut has to take the sketch's new outline by itself; if it was made on chosen outlines, the volume check stops the script."""
import math

EDITS = ["Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT"]
NEEDS = ["Components/SliderBody_SlotMaster.SLDPRT"]
VOLUME = (12641.65, 12631.14)            # shape.json; the two files read 12641.654 and 12641.649
N = "Sketch_LugPockets"


def ends(d):
    """The pocket's round ends: concave, R1.05, square to the plate."""
    return [i for _, i in find_faces(d, type="cylinder", radius_mm=1.05, tol_mm=0.001) if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6]


def edit(root):
    d, m = [open_doc(root + "/" + r) for r in EDITS]
    activate(d)

    # 1. the plate this was worked out on
    for q in (d, m):
        assert not whats_wrong(q), whats_wrong(q)
        assert abs(mass(q)["volume_mm3"] - VOLUME[0]) < 0.02, (q.GetTitle(), mass(q))
        assert not ends(q), "the pocket is there already"
    for n, v in (("Pocket_Depth@Cut-LugPockets", 1.1), ("FrontFloor_X@" + N, 20.32), ("RearFloor_X@" + N, 19.9), ("FrontPocket_L@" + N, 11.5)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-5, n
    tree = [f.Name for f in features(d)]
    rounds = {r["feature"]: len(r["edges"]) for r in fillet_record(d)}

    # 2. one outline more in the sketch that makes the pockets
    print(sketch_edit(d, N,
                      points={"SA": (-3.45, 223.85, 4), "SB": (-3.45, 226.75, 4), "S1": (-2.4, 223.85, 4), "S2": (-2.4, 226.75, 4), "S3": (-4.5, 226.75, 4), "S4": (-4.5, 223.85, 4)},
                      entities={"StripFloor": ("line", "S1", "S2"), "StripFront": ("arc", "SB", "S2", "S3", "ccw"), "StripRoof": ("line", "S3", "S4"),
                                "StripRear": ("arc", "SA", "S4", "S1", "ccw")},
                      relations=[("along_y", "StripFloor"), ("along_y", "StripRoof"), ("tangent", "StripFloor", "StripFront"), ("tangent", "StripRoof", "StripFront"),
                                 ("tangent", "StripFloor", "StripRear"), ("tangent", "StripRoof", "StripRear")],
                      dims={"StripPocket_X": ("x", "O", "SA", 3.45), "StripPocket_Y": ("y", "O", "SA", 223.85), "StripPocket_H": ("dist", "StripRoof", "StripFloor", 2.1),
                            "StripPocket_Centres_L": ("y", "SA", "SB", 2.9)}))
    assert not rebuild(d), whats_wrong(d)
    activate(m)
    assert not rebuild(m), whats_wrong(m)

    # 3. read back
    assert cast(feature(d, N).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    assert [f.Name for f in features(d)] == tree, "the tree changed"
    assert {r["feature"]: len(r["edges"]) for r in fillet_record(d)} == rounds, "a round lost an edge"
    out = {}
    for q in (d, m):
        v = mass(q)["volume_mm3"]
        assert abs(v - VOLUME[1]) < 0.05, (q.GetTitle(), v)
        e = ends(q)
        assert len(e) == 2 and all(abs(i["area_mm2"] - math.pi * 1.05 * 1.1) < 0.01 for i in e), e
        at = sorted((round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for i in e)
        assert len(body_list(q)) == 1
        out[q.GetTitle()] = {"volume_mm3": v, "round_ends_at": at}
    assert max(math.dist(a, b) for a, b in zip(out[d.GetTitle()]["round_ends_at"], [(-3.45, 223.85), (-3.45, 226.75)])) < 0.002, out
    return out
