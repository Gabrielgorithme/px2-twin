"""SMALL-PARTS, bolt hold bracket: a tongue 6 x 6 at the front edge carries the stop screw (M3, tapped through), and the stop pin's hole goes.
Tongue: part x 18.15 to 24.15, y -2 to 4, free corners R1, full 2.5 thickness, in the base's own sketch. It starts 0.5 clear of the ear's bend zone (y -2.5).
Hole: part (21.65, 1.0), drawn 2.5 (M3 tap drill), in the sketch of the other holes of the base. All in the flat sheet, before bending."""
import math

EDITS = ["Components/BoltHoldBracket.SLDPRT"]
VOLUME = (1222.882, 1307.391)           # shapes.py


def segs(d, sketch):
    out = []
    for s in cast(feature(d, sketch).GetSpecificFeature2(), "ISketch").GetSketchSegments():
        s = cast(s, "ISketchSegment")
        if not s.ConstructionGeometry:
            out.append(s)
    return out


def to_part(d, sketch, p):
    """A sketch point in part mm."""
    t = cast(cast(cast(feature(d, sketch).GetSpecificFeature2(), "ISketch").ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    p = cast(p, "ISketchPoint")
    q = (p.X, p.Y, p.Z)
    return [round(1e3 * (sum(q[i] * t[3 * i + j] for i in range(3)) + t[9 + j]), 4) for j in range(3)]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    for n, v in (("D2@Sketch_Base", 18.15), ("D3@Sketch_Base", 12.5), ("D6@Sketch_Base", 2.5), ("D4@Sketch_EarHoles", 12.147), ("D5@Sketch_EarHoles", 15.0),
                 ("D6@Sketch_EarHoles", 2.0), ("D3@Sketch_EarHoles", 1.6), ("D2@Sketch_EarBend", 2.5)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-5, n

    # 1. the stop pin's hole, with its three dimensions
    stop = []
    for s in segs(d, "Sketch_EarHoles"):
        a = cast(s, "ISketchArc")
        if abs(a.GetRadius() * 1e3 - 1.0) < 1e-4:
            stop.append((s.GetName(), to_part(d, "Sketch_EarHoles", a.GetCenterPoint2())))
    assert len(stop) == 1 and abs(stop[0][1][0] - 12.147) < 0.001 and abs(stop[0][1][2] - 15.0) < 0.001, stop
    sketch_edit(d, "Sketch_EarHoles", remove=[stop[0][0]])
    assert not rebuild(d), whats_wrong(d)

    # 2. the tongue, in the base's outline: the front line is replaced by a line on each side and the tongue between them
    front, low, high = None, None, None
    for s in segs(d, "Sketch_Base"):
        ln = cast(s, "ISketchLine")
        a, b = (to_part(d, "Sketch_Base", p) for p in (ln.GetStartPoint2(), ln.GetEndPoint2()))
        if abs(a[0] - 18.15) < 0.001 and abs(b[0] - 18.15) < 0.001:
            front = (s.GetName(), a, b)
        else:
            for word, q in (("start", a), ("end", b)):
                if abs(q[0] - 18.15) < 0.001:
                    if q[1] < 0:
                        low = s.GetName() + "." + word
                        assert abs(q[1] + 2.5) < 0.001, q
                    else:
                        high = s.GetName() + "." + word
                        assert abs(q[1] - 10.0) < 0.001, q
    assert front and low and high, (front, low, high)
    # does "18.15" hang on the front line itself (then it goes with it, and comes back as Front_X) or on another line's end (then it stays)?
    text = [t for t in sketch_describe(d, "Sketch_Base")["cotes"] if t.startswith("D2 =")]
    assert len(text) == 1, text
    goes = front[0] in text[0].split(" : ")[1].replace(".", " ").replace(",", " ").split()
    print("front line", front, "| neighbours", low, high, "|", text[0], "| goes with the line:", goes)
    ew = max(front[1][2], 0.0)          # the sketch plane's part z (0)
    P = {"A": (18.15, -2, ew), "B": (23.15, -2, ew), "C": (24.15, -1, ew), "D": (24.15, 3, ew), "E": (23.15, 4, ew), "F": (18.15, 4, ew),
         "M": (23.15, -1, ew), "N": (23.15, 3, ew)}
    dims = {"Tongue_L": ("x", "A", "C", 6.0), "Tongue_W": ("dist", "T_Low", "T_High", 6.0), "Tongue_Y": ("y", "O", "F", 4.0), "Tongue_R": ("rad", "R_Low", 1.0)}
    if goes:
        dims["Front_X"] = ("x", "O", "A", 18.15)
    sketch_edit(d, "Sketch_Base", remove=[front[0]], points=P,
                entities={"F_Low": ("line", low, "A"), "T_Low": ("line", "A", "B"), "R_Low": ("arc", "M", "B", "C", "ccw"), "T_End": ("line", "C", "D"),
                          "R_High": ("arc", "N", "D", "E", "ccw"), "T_High": ("line", "E", "F"), "F_High": ("line", "F", high)},
                relations=[("along_y", "F_Low"), ("collinear", "F_Low", "F_High"), ("along_x", "T_Low"), ("along_x", "T_High"),
                           ("along_y", "T_End"), ("tangent", "T_Low", "R_Low"), ("tangent", "R_Low", "T_End"), ("tangent", "T_End", "R_High"),
                           ("tangent", "R_High", "T_High"), ("equal", "R_Low", "R_High")],
                dims=dims, why={"Front_X": "front edge of the bracket on the Tensioner, as before"})
    if not goes:
        dim_rename(d, "D2@Sketch_Base", "Front_X")
    assert not rebuild(d), whats_wrong(d)

    # 3. the tapped hole: its own drilling (another size and tool than the screw holes of the base, which are countersunk)
    base = [f for f, i in find_faces(d, type="plane", normal=(0, 0, -1), near=(0.0216, 0.001, 0.0))]
    sketch_from_intent(d, "Sketch_StopTap", base[0], points={"S": (21.65, 1.0, 0.0)}, entities={"Tap": ("circle", "S", 2.5)},
                       dims={"StopTap_D": ("dia", "Tap", 2.5), "StopTap_X": ("x", "O", "S", 21.65), "StopTap_Y": ("y", "O", "S", 1.0)})
    r = extrude_named(d, "Sketch_StopTap", "Cut-StopTap_M3", cut=True, through=True)
    assert not r["errors"], r

    # read back
    assert not whats_wrong(d), whats_wrong(d)
    for n in ("Sketch_Base", "Sketch_EarHoles", "Sketch_StopTap"):
        assert cast(feature(d, n).GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, n
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.05, v
    assert len(body_list(d)) == 1
    holes = {}
    for r_mm in (1.55, 1.25, 1.0, 0.8, 0.6):
        holes[r_mm] = round(sum(i["area_mm2"] for _, i in find_faces(d, type="cylinder", radius_mm=r_mm) if i["concave"]), 2)
    want = {1.55: 3 * math.pi * 3.1 * 0.85, 1.25: math.pi * 2.5 * 2.5, 1.0: 0.0, 0.8: math.pi * 1.6 * 2.5, 0.6: math.pi * 1.2 * 2.5}
    assert all(abs(holes[k] - want[k]) < 0.05 for k in want), holes
    return {"volume_mm3": v, "holes_mm2": holes}
