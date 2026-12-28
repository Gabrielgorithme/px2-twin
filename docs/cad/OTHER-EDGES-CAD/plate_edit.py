"""OTHER-EDGES on the carriage plates: PlateSliderV3's Sketch1 gets a R3.0 sketch round on each end of the short front flat; his four sizes there stay on the sharp
corners. PlateSliderV3_M (derived, mirrored) must follow. Sizes: docs/handoffs/OTHER-EDGES.md. Part frame, mm. For run_edit.py."""
EDITS = ["Components/PlateSliderV3.SLDPRT", "Components/PlateSliderV3_M.SLDPRT"]
R, DV = 3.0, -0.40
WANT = {"Chin_Up_R": ((-20.4522, 0.2894), (-22.7962, 2.1618), (-23.4336, -0.0447)), "Chin_Low_R": ((-20.4117, -0.0725), (-23.393, -0.4066), (-23.1122, -1.3792))}


def segments(d, name="Sketch1"):
    import sketch_intent as SI
    sk = cast(feature(d, name).GetSpecificFeature2(), "ISketch")
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    pts, raw = SI._H()._sk_read(sk)
    xy = lambda i: tuple((pts[i]["x"] * t[k] + pts[i]["y"] * t[3 + k] + t[9 + k]) * 1e3 for k in (0, 1))  # noqa: E731
    return {s["name"]: {"r": (s.get("r") or 0) * 1e3, **{k: xy(s[k]) for k in ("pc", "p0", "p1") if s.get(k) is not None}} for s in raw}, sk.GetConstrainedStatus()


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    v0 = [mass(d)["volume_mm3"] for d in (left, right)]
    assert abs(v0[0] - 959.966) < 0.01 and abs(v0[1] - 915.382) < 0.01, v0
    activate(left)
    old, st = segments(left)
    assert st == 3
    sm = cast(left.SketchManager, "ISketchManager")
    left.ClearSelection2(True)
    assert feature(left, "Sketch1").Select2(False, 0)
    left.EditSketch()
    names = {}
    try:
        for key, a, b in (("Chin_Up_R", "Line24", "Line25"), ("Chin_Low_R", "Line23", "Line24")):
            left.ClearSelection2(True)
            segs = {cast(s, "ISketchSegment").GetName(): s for s in cast(sm.ActiveSketch, "ISketch").GetSketchSegments()}
            assert cast(segs[a], "ISketchSegment").Select4(False, None) and cast(segs[b], "ISketchSegment").Select4(True, None)
            arc = sm.CreateFillet(R * 1e-3, C.swConstrainedCornerKeepGeometry)
            assert arc is not None, (key, "round refused")
            names[key] = cast(arc, "ISketchSegment").GetName()
    finally:
        left.ClearSelection2(True)
        sm.InsertSketch(True)
    assert not rebuild(left), whats_wrong(left)
    new, st = segments(left)
    print("arcs", names, "status", st)
    far = {}
    for n, s in old.items():
        for k in s:
            if k != "r" and (n, k) not in {("Line23", "p1"), ("Line24", "p0"), ("Line24", "p1"), ("Line25", "p0")}:
                far[n + k] = math.dist(s[k], new[n][k])
    print("moved most", max(far.items(), key=lambda q: q[1]))
    assert max(far.values()) < 0.001
    for key, (c, p, q) in WANT.items():
        s = new[names[key]]
        off = [math.dist(s["pc"], c), min(math.dist(s["p0"], p), math.dist(s["p1"], p)), min(math.dist(s["p0"], q), math.dist(s["p1"], q))]
        print(key, s, "off the solved shape", [round(x, 4) for x in off])
        assert max(off) < 0.005, off
    print(sketch_describe(left, "Sketch1")["cotes"][24:], [r for r in sketch_describe(left, "Sketch1")["relations"] if any(n in r for n in names.values())])
    for dn in [x for x in dim_list(left) if x[1] in names.values()]:
        dim_rename(left, dn[0] + "@Sketch1", {v: k for k, v in names.items()}[dn[1]])
    assert st == 3, st
    activate(right)
    assert not rebuild(right), whats_wrong(right)
    v1 = [mass(d)["volume_mm3"] for d in (left, right)]
    assert all(abs(b - a - DV) < 0.03 for a, b in zip(v0, v1)), (v0, v1)
    activate(left)
    return {"volume_mm3": [v0, v1]}


def dim_list(d):
    """[(dimension, the segment it sizes)] for the radii of Sketch1"""
    out = []
    for t in sketch_describe(d, "Sketch1")["cotes"]:
        m = re.match(r"(\S+) = \S+ mm \(rayon\) : (\w+)$", t)
        if m:
            out.append(m.groups())
    return out
