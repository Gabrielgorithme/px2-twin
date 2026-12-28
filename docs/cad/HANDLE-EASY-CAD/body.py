"""HANDLE-EASY-CAD: the bow body (CHANGES.md 5), each size corrected where it is drawn. HandleStock is the blank of the other three: open first, so they look at this folder's one.
state["body_do"]: ("middle", "sides") by default."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-EASY-CAD/lib.py").read())
DO = state.get("body_do", ("middle", "sides"))


def blind(name, depth, dim_name):
    """an existing cut with its depth held (it went through, or deeper)"""
    f = feature(d, name)
    v = cast(f.GetDefinition(), "IExtrudeFeatureData2")
    was = (v.GetEndCondition(True), round(v.GetDepth(True) * 1e3, 3), v.BothDirections, v.ReverseDirection, v.FromType)
    if was[0] != 0 or abs(was[1] - depth) > 1e-6:
        assert v.AccessSelections(d, None), name
        v.SetEndCondition(True, 0)
        v.SetDepth(True, depth / 1e3)
        assert cast(f, "IFeature").ModifyDefinition(v, d, None), name
    f = feature(d, name)
    dd = f.GetFirstDisplayDimension()
    while dd is not None:
        q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if q.FullName.split("@")[1] == name and re.fullmatch(r"D\d+", q.Name) and abs(q.SystemValue * 1e3 - depth) < 1e-6:
            q.Name = dim_name
        dd = f.GetNextDisplayDimension(dd)
    print(name, "was", was, "now", depth, round(mass(d)["volume_mm3"], 1), rebuild(d))


def sizes(**k):
    for n, v in k.items():
        n = n.replace("__", "@")
        r = set_dim(d, n, value_mm=v)
        print("  ", n, v, r if not isinstance(r, dict) else {q: r[q] for q in r if q in ("old_mm", "new_mm", "ok", "errors", "avant", "apres")}, round(mass(d)["volume_mm3"], 1))


stock = begin("HandleStock")
if "middle" in DO:
    d = begin("HandleMiddle")
    with quiet():
        # neck 0.5 towards pin B with the lip's tip and top where they are; its back meets the sloping rear face lower down by itself
        sizes(Root_Y__Sketch_Outline=67.45, Hook_T__Sketch_Outline=5.5, Back_Y__Sketch_Outline=77.95, In_Z__Sketch_Outline=7.35, In_R__Sketch_Outline=2.1)
        blind("Cut_RiserHoles", 12, "Riser_L")
        blind("Cut_BowBore", 13, "Bow_L")
        for f in features(d):
            if f.Name == "Plane2":
                dd = f.GetFirstDisplayDimension()
                while dd is not None:
                    q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
                    if q.Name == "D1":
                        q.Name = "Riser_Plane_Z"
                    dd = f.GetNextDisplayDimension(dd)
        sk = cast(cast(feature(d, "Sketch_Outline"), "IFeature").GetSpecificFeature2(), "ISketch")
        X = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
        print("outline status", sk.GetConstrainedStatus())
        for q in sk.GetSketchPoints2():
            q = cast(q, "ISketchPoint")
            p = [(q.X * X[j] + q.Y * X[3 + j] + q.Z * X[6 + j] + X[9 + j]) * 1e3 for j in range(3)]
            print((round(-p[1] - 236.804, 3), round(p[2] + 14.006, 3)), end=" ")
        print([[round(c * 1e3, 2) for c in b.GetBodyBox()] for b in bodies(d)])
        save(d, "7075-T6. Riser: four M4, 3.3 drilled 12 deep, 10 of thread. Bow piece: M6 from the rear face, drilled 13 deep, 11 of thread.")
if "sides" in DO:
    d = activate(stock)
    with quiet():
        sizes(Step_R__Fillet_PocketStep=2.1, Bow_L__Cut_BowBore=13)
        save(d, strict=False)                                         # ten radii of the variable fillet have default names since HANDLE-CAD-BODY
    for n in ("HandleLeft", "HandleRight"):
        d = begin(n)
        with quiet():
            print(n, rebuild(d), mass(d)["volume_mm3"])
            if n == "HandleRight":
                sizes(Nut_W__Sketch_NutPocket=7.2, Nut_R__Fillet_NutPocket=1.1)
            q = sketch_quality(d)
            print(sketch_quality_table(q))
            assert not rebuild(d) and len(bodies(d)) == 1
            prop("Note", "7075-T6. Riser holes 3.3 drilled 12 deep, 10 of M4 thread. Bow piece: M6 from the rear face, drilled 13 deep, 11 of thread." + (" Front M4 nut's pocket 7.2 wide, cutter 2." if n == "HandleRight" else ""))
            print(part_check(d), mass(d)["volume_mm3"], sorted({r["modele"] for r in external_refs(d)}))
            print(save_verified(d))
close_own()
