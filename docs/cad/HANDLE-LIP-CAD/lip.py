"""HandleMiddle (middle part of the bow body): the lip the key hangs on becomes slightly round. state["save"]: save at the end; state["lip_root"]: the folder (a copy by default).
Along: the lip's straight line in Sketch_Outline becomes an arc, tangent to the inner corner and to the tip's round. Across: one revolved cut turns the hook's own outline about an axis Crown_R below the lip."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-LIP-CAD/lib.py").read())
d = begin("HandleMiddle")
v0 = mass(d)["volume_mm3"]
SKO = "Sketch_Outline"
Pt = lambda u, v: (-28.6, -u, v)                                     # sketch place (u = -y, v = z) -> part mm


def seg(name):
    for g in cast(cast(feature(d, SKO), "IFeature").GetSpecificFeature2(), "ISketch").GetSketchSegments():
        if cast(g, "ISketchSegment").GetName() == name:
            return cast(g, "ISketchSegment")
    raise LookupError(name)


def ends(g):
    g = cast(g, "ISketchSegment")
    k = cast(g, "ISketchLine" if g.GetType() == 0 else "ISketchArc")
    return ("start", cast(k.GetStartPoint2(), "ISketchPoint")), ("end", cast(k.GetEndPoint2(), "ISketchPoint"))


with quiet():
    activate(d)
    # In_Z gives way to Lip_Z: the lip's height is what the key needs, whatever the radius
    feature(d, SKO).Select2(False, 0)
    d.EditSketch()
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2("In_Z@" + SKO, "DIMENSION", 0, 0, 0, False, 0, None, 0)
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    cast(d.SketchManager, "ISketchManager").InsertSketch(True)
    r = sketch_edit(d, SKO, remove=["Line397"],
                    points={"CL": Pt(-73.08, -43.15), "H": Pt(-67.56, -23.92), "T": Pt(-65.9, -24.4)},
                    entities={"Lip": ("arc", "CL", "Arc82.start", "Arc81.end", "cw"), "LipTop": ("c-line", "H", "T")},
                    relations=[("tangent", "Lip", "Arc81"), ("tangent", "Lip", "Arc82"), ("coincident", "H", "Lip"), ("tangent", "LipTop", "Lip"), ("coincident", "T", "Line398")],
                    dims={"Lip_R": ("rad", "Lip", 20), "Lip_A": ("angle", "Line398", "LipTop", 94), "Lip_B": ("dist", "Line398", "H", 1.55), "Lip_Z": ("dist", "Line395", "H", 9.925)},
                    why={"Lip_Z": "the lip's highest line stays where it was: the key's hook lies on it"})
    print({k: v for k, v in r.items() if k != "ids"}, r["ids"]["Lip"])
    print(mass(d)["volume_mm3"] - v0, rebuild(d))
    v1 = mass(d)["volume_mm3"]
    sm = cast(d.SketchManager, "ISketchManager")
    # across: the hook's own outline (taken from Sketch_Outline, it follows it), closed in the open slot above the lip
    d.ClearSelection2(True)
    assert feature(d, "Plane1").Select2(False, 0)                      # middle of the handle
    sm.InsertSketch(True)
    d.ClearSelection2(True)
    for k, n in enumerate(("Line396", "Arc81", "Arc85", "Arc82")):
        assert seg(n).Select4(k > 0, None), n
    assert sm.SketchUseEdge3(False, False)
    d.ClearSelection2(True)
    sm.InsertSketch(True)
    new = [f for f in features(d) if f.GetTypeName2() == "ProfileFeature"][-1]
    new.Name = "Sketch_LipCrown"
    q = cast(cast(feature(d, "Sketch_LipCrown"), "IFeature").GetSpecificFeature2(), "ISketch").GetSketchSegments()
    q = {tuple(round(v * 1e3) for v in (a.X, a.Y)): (cast(g, "ISketchSegment").GetName(), w) for g in q for w, a in ends(g)}
    stem, tip = q[(16, 70)], q[(25, 66)]                                # the stem's upper end, the tip round's end on the hook's front
    r = sketch_edit(d, "Sketch_LipCrown", points={"E": Pt(-65.7, -16.9), "F": Pt(-65.64, -24.82), "A0": Pt(-112.99, -218.7), "A1": Pt(-108.1, -219.76)},
                    entities={"Out": ("line", ".".join(tip), "F"), "Front": ("line", "F", "E"), "Lid": ("line", "E", ".".join(stem)), "Turn": ("c-line", "A0", "A1")},
                    relations=[("perpendicular", "Out", stem[0]), ("parallel", "Front", stem[0]), ("perpendicular", "Lid", stem[0]), ("perpendicular", "Turn", stem[0]), ("coincident", "A0", stem[0])],
                    refs={"High": sketch_ref(d, SKO, near=(-67.56, -23.92))},
                    dims={"Out_L": ("len", "Out", 0.5), "Turn_L": ("len", "Turn", 5), "Crown_R": ("dist", "Turn", "High", 200)})
    print({k: v for k, v in r.items() if k != "ids"})
    print(revolve_named(d, "Sketch_LipCrown", "Cut_LipCrown", cut=True, angle_deg=3, angle_name="Crown_Left", back_deg=3, back_name="Crown_Right"))
    print(mass(d)["volume_mm3"] - v1, rebuild(d), len(bodies(d)))
    # the hook's outside edges, both sides: from the tip's round down the front, along the bottom, up the back; not the lip's top, which carries
    v2 = mass(d)["volume_mm3"]
    chamfer("Hook_C", [(x, -u, v) for x in (-24.55, -32.55) for u, v in ((-66.43, -26.15), (-67.51, -28.77), (-73.79, -28.12), (-79.76, -26.40), (-80.59, -21.48))], 0.3, "Hook_C", tangent=False)
    print("Hook_C", mass(d)["volume_mm3"] - v2, len(feature(d, "Hook_C").GetFaces() or ()), len(bodies(d)))
    if state.get("save"):
        prop("Note", d.Extension.CustomPropertyManager("").Get4("Note", False, "", "")[1].split(" Lip the key")[0] + " Lip the key hangs on: R20 along (hook's outline, same pass), R200 across (ball, small steps from each side), highest 1.55 behind the hook's front face.")
        print(sketch_quality_table(sketch_quality(d)))
        save(d, strict=False)
    else:
        print(d.Extension.SaveAs3((STEP + "/HandleMiddle_mem.step").replace("/", "\\"), 0, 3, None, None, 0, 0))
