"""FRONT-SAFE, cams: a round dot 4.0 wide, 0.6 deep, floor edge R0.5, on the string side (part z +4.2) of LeftCam at x -16.5, y 17.5 from the axle.
MirrorLeftCam is derived from it and follows: its dot is on its own string side. Place, stress and view: cam_dot.py. His 4 mm end mill with the R0.5 corner plunges it.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Run it after any other change to LeftCam: VOLUME is the cam of 24 December."""
import math

EDITS = ["Components/LeftCam.SLDPRT", "Components/MirrorLeftCam.SLDPRT"]
AT = (-16.5, 17.5)
DOT_D = 4.0
DEEP = 0.6
FLOOR_R = 0.5
VOLUME = (6899.473, 6892.570)            # the dot takes 6.90 mm3: disc 7.54 less the floor round 0.64


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.05, mass(d)
    before = [f.Name for f in features(d)]

    top = [f for f, i in find_faces(d, type="plane", normal=(0, 0, 1), near=(AT[0] / 1e3, AT[1] / 1e3, 0.0042))]
    assert top, "no string face"
    sketch_from_intent(d, "Sketch_StringDot", top[0], points={"P": (*AT, 4.2)}, entities={"Dot": ("circle", "P", DOT_D)},
                       dims={"Dot_D": ("dia", "Dot", DOT_D), "Dot_X": ("x", "O", "P", abs(AT[0])), "Dot_Y": ("y", "O", "P", AT[1])})
    r = extrude_named(d, "Sketch_StringDot", "Cut_StringDot", DEEP, "Dot_Deep", cut=True, toward="-z")
    assert not r["errors"], r
    print(fillet_named(d, "Fillet_StringDot", FLOOR_R, [(AT[0] + DOT_D / 2, AT[1], 4.2 - DEEP)], "DotFloor_R"))

    assert not whats_wrong(d), whats_wrong(d)
    assert len(body_list(d)) == 1
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.05, (v, VOLUME)
    assert [f.Name for f in features(d)][:len(before)] == before, "the tree changed before the dot"

    m = open_doc(root + "/" + EDITS[1])
    activate(m)
    assert not rebuild(m), whats_wrong(m)
    w = mass(m)["volume_mm3"]
    assert abs(w - v) < 0.15, (w, v)
    floor = [i for _, i in find_faces(m, type="plane") if abs(i["area_mm2"] - math.pi * (DOT_D / 2 - FLOOR_R) ** 2) < 0.01]
    assert floor, "no dot on the mirrored cam"
    return {"left_mm3": v, "right_mm3": w}
