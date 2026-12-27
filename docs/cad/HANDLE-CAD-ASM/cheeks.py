"""The two walnut cheeks: the corner of their thick part at the pocket's step gets R2 (the cutter leaves R1.5 in the pocket), in Sketch_Step, the sketch that makes it."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
for part, sd in (("HandleCheekRight", -1), ("HandleCheekLeft", 1)):
    d = activate(open_doc(PARTS + "\\" + part + ".SLDPRT"))
    out = cast(cast(feature(d, "Sketch_Outline"), "IFeature").GetSpecificFeature2(), "ISketch")
    arcs = [cast(g, "ISketchSegment") for g in out.GetSketchSegments() if cast(g, "ISketchSegment").GetType() == 1]
    front = max(arcs, key=lambda g: cast(g, "ISketchArc").GetRadius())
    ref = sketch_ref(d, {"sketch": "Sketch_Outline", "ids": {"Front": (1,) + tuple(front.GetID())}}, "Front")
    before, v0 = inventory(d), mass(d)["volume_mm3"]
    sk = cast(cast(feature(d, "Sketch_Step"), "IFeature").GetSpecificFeature2(), "ISketch")
    y = 17.2 * sd
    inv = cast(sk.ModelToSketchTransform, "IMathTransform").Inverse()
    T = cast(inv, "IMathTransform").ArrayData
    seg = {}
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        ln = cast(g, "ISketchLine")
        e = [cast(p, "ISketchPoint") for p in (ln.GetStartPoint2(), ln.GetEndPoint2())]
        w = [[round(sum((p.X, p.Y, p.Z)[i] * T[3 * i + j] for i in range(3)) * 1e3 + T[9 + j] * 1e3, 3) for j in range(3)] for p in e]
        seg[g.GetName()] = w
    print(part, seg)
    step = next(n for n, w in seg.items() if abs(w[0][2] - 8.7) < .01 and abs(w[1][2] - 8.7) < .01)
    fr = next(n for n, w in seg.items() if abs(w[0][0] - 25) < .01 and abs(w[1][0] - 25) < .01)
    rear = next(n for n, w in seg.items() if abs(w[0][0] + 20) < .01 and abs(w[1][0] + 20) < .01)
    end = lambda n, z: n + (".start" if abs(seg[n][0][2] - z) < .01 else ".end")
    a, b = end(rear, 8.7), end(fr, 8.7)
    with quiet():
        for way in ("ccw",):
            if 1:
                r = sketch_edit(d, "Sketch_Step", remove=[step], points={"s": (16.47, y, 8.7), "k": (16.47, y, 6.7), "t": (18.4, y, 7.22), b: (25, y, 7.22)},
                    entities={"Step": ("line", a, "s"), "Corner": ("arc", "k", "s", "t", way), "Out": ("line", "t", b)},
                    relations=[("along_x", "Step"), ("along_x", "Out"), ("tangent", "Step", "Corner"), ("tangent", "Corner", "FrontEdge"), ("coincident", "t", "FrontEdge")],
                    dims={"StepCorner_R": ("rad", "Corner", 2)}, refs={"FrontEdge": ref})
                print(way, r["status"], r["moved_mm"], r["relations_not_added"])
                dv = mass(d)["volume_mm3"] - v0
                print("volume", v0, "->", v0 + dv)
                if -3 < dv < 0:
                    break
    print(part_check(d), inventory_diff(before, inventory(d)))
    q = sketch_quality(d)
    print("editable", q["editable"], q["why"], "agent", q["agent_ok"], q["agent_why"])
    if SAVE:
        print(save_verified(d))
