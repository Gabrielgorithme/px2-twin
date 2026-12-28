"""Run on a copy, then on his files, 28 December. MAGNET-DISC in the two middle plates: the steel strip's outline out of Sketch_LugPockets, the block magnet's slot in. The mirror plate is derived.
Part frame: x down, y to the front, inner face z 4. Sizes and volume: docs/handoffs/MAGNET-DISC.md.
The strip's arcs and lines have SolidWorks names, no record of which: found by place."""
import math

EDITS = ["Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT"]
VOLUME = (12631.14, 12641.65, 12625.46)                                 # today, without the strip's pocket (both measured in SolidWorks), with the slot (computed)
N = "Sketch_LugPockets"
STRIP = {"StripPocket_X": 3.45, "StripPocket_Y": 223.85, "StripPocket_H": 2.1, "StripPocket_Centres_L": 2.9}
SLOT = {"A": (-3.5, 224.0), "B": (-3.5, 226.6)}
R, DEPTH, FACE = 1.1, 1.7, 4.0


def part_xy(d, name):
    import sketch_intent as SI
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)
    xy = lambda i: tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in (0, 1))  # noqa: E731
    return [(s["name"], s["kind"], [xy(s[k]) for k in ("p0", "p1") if s.get(k) is not None]) for s in raw if not s["constr"]]


def check(q, v, what):
    got = mass(q)["volume_mm3"]
    assert not whats_wrong(q) and abs(got - v) < 0.05 and len(body_list(q)) == 1, (what, q.GetTitle(), got, v, whats_wrong(q))
    return got


def edit(root):
    d, m = [open_doc(root + "/" + r) for r in EDITS]
    activate(d)
    for q in (d, m):
        check(q, VOLUME[0], "start")
    for k, v in {**STRIP}.items():
        assert abs(dim(d, k + "@" + N)["value_mm"] - v) < 1e-5, k
    assert abs(dim(d, "Pocket_Depth@Cut-LugPockets")["value_mm"] - 1.1) < 1e-5
    tree = [f.Name for f in features(d)]
    rounds = {r["feature"]: len(r["edges"]) for r in fillet_record(d)}
    out = [n for n, _, p in part_xy(d, N) if p and all(-4.52 < x < -2.38 and 222.7 < y < 227.9 for x, y in p)]
    assert len(out) == 4, ("the strip's two lines and two arcs", out, part_xy(d, N))
    print(sketch_edit(d, N, remove=out))
    assert not rebuild(d), whats_wrong(d)
    check(d, VOLUME[1], "strip's pocket out")

    face = [f for f, i in find_faces(d, type="plane", normal=(0, 0, 1)) if abs(cast(f, "IFace2").GetClosestPointOn(-3.5e-3, .2253, 4e-3)[2] - 4e-3) < 1e-7]
    assert face, "inner face z 4"
    big = max(face, key=lambda f: cast(f, "IFace2").GetArea())
    (ax, ay), (bx, by) = SLOT["A"], SLOT["B"]
    s = sketch_from_intent(d, "Sketch_MagnetSlot", big,
                           {"A": (ax, ay, FACE), "B": (bx, by, FACE), "p": (ax + R, ay, FACE), "q": (bx + R, by, FACE), "r": (bx - R, by, FACE), "s": (ax - R, ay, FACE)},
                           {"Floor": ("line", "p", "q"), "Front": ("arc", "B", "q", "r", "ccw"), "Roof": ("line", "r", "s"), "Rear": ("arc", "A", "s", "p", "ccw")},
                           [("along_y", "Floor"), ("along_y", "Roof"), ("tangent", "Floor", "Front"), ("tangent", "Roof", "Front"), ("tangent", "Floor", "Rear"), ("tangent", "Roof", "Rear")],
                           {"Slot_X": ("x", "O", "A", 3.5), "Slot_Y": ("y", "O", "A", 224.0), "Slot_H": ("dist", "Roof", "Floor", 2.2), "Slot_Centres_L": ("y", "A", "B", 2.6)})
    r = extrude_named(d, s, "Cut-MagnetSlot", DEPTH, "Slot_Depth", cut=True, toward="-z")
    assert not r["errors"], r
    activate(m)
    assert not rebuild(m), whats_wrong(m)
    res = {q.GetTitle(): check(q, VOLUME[2], "slot") for q in (d, m)}
    now = [f.Name for f in features(d)]
    assert [n for n in now if n not in ("Sketch_MagnetSlot", "Cut-MagnetSlot")] == tree, now
    assert {r_["feature"]: len(r_["edges"]) for r_ in fillet_record(d)} == rounds, "a round lost an edge"
    for q in (d, m):
        e = [i for _, i in find_faces(q, type="cylinder", radius_mm=R, tol_mm=0.001) if i["concave"] and abs(i["area_mm2"] - math.pi * R * DEPTH) < 0.01]
        assert len(e) == 2, (q.GetTitle(), e)
        res[q.GetTitle() + " slot ends"] = sorted([round(v * 1e3, 3) for v in i["origin"][:2]] for i in e)
    return res
