"""HandleBowPiece: the underside of its two ends is cut by the one clean skin (docs/handles/skin/CAD.md, way A). Each end is first a body of its own, so that the skin cannot touch the ears; then mirrored and joined.
state["skin_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w4/docs/cad/HANDLE-SKIN-CAD/lib.py", encoding="utf-8").read())
d = begin("HandleBowPiece")
SIDE, FACE = plane_facing(d, "y"), plane_facing(d, "x")
T, TOP, E, W, LOW_END = 10.0, 7.1, 9.2, 23.55, 18.0
state["bow_inv"] = inventory(d)
eq = cast(d.GetEquationMgr(), "IEquationMgr")


def end(name, plane, x):
    """one end's outline: out along the top, round the top corner, straight down past the skin, back to the ear"""
    SK(name, plane, {"i": (x, E, TOP), "a": (x, 19.4, TOP), "ta": (x, W, 5.1), "b": (x, W, 0), "e": (x, W, -LOW_END), "f": (x, E, -LOW_END)},
       {"Top": ("line", "i", "a"), "TopRound": ("conic", "a", "ta", "b", .3), "Side": ("line", "b", "e"), "Low": ("line", "e", "f"), "AtEar": ("line", "f", "i")},
       [("along_y", "Top"), ("along_z", "Side"), ("along_y", "Low"), ("along_z", "AtEar"), ("same_y", "ta", "b"), ("same_z", "O", "b")],
       {"Ear_Y": ("y", "O", "f", E), "Half_W": ("y", "O", "b", W), "Top_Z": ("z", "O", "i", TOP), "TopStart_Y": ("y", "O", "a", 19.4), "TopAim_Z": ("z", "O", "ta", 5.1), "TopBulge": ("rho", "TopRound", .3), "Low_Z": ("z", "O", "f", LOW_END)})


with quiet():
    drop(d, ["Fillet_LowFoot", "Edge_C_Plate", "Mirror_Ends", "Boss_Ends"])
    for i in range(eq.GetCount() - 1, -1, -1):                       # the ties of what is drawn again; added back below
        if re.search(r"Edge_C_Plate|Sketch_End", eq.Equation(i)):
            print("equation out", eq.Equation(i), eq.Delete(i))
    drop(d, [n for n in ("Sketch_EndBack", "Sketch_EndFace") if feature(d, n) is not None])
    assert feature(d, "Plane_EndBack") is not None
    bar("Sketch_Pivots")
    v0 = mass(d)["volume_mm3"]
    end("Sketch_EndFace", FACE, 0)
    end("Sketch_EndBack", "Plane_EndBack", T)
    d.ClearSelection2(True)
    for i, (s, x) in enumerate((("Sketch_EndFace", 0), ("Sketch_EndBack", T))):
        assert d.Extension.SelectByID2(s, "SKETCH", x / 1e3, .012, TOP / 1e3, i > 0, 1, None, 0), s
    f = cast(d.FeatureManager, "IFeatureManager").InsertProtrusionBlend2(False, False, False, 1, 0, 0, 1, 1, True, True, False, 0, 0, 0, False, True, True, 0)       # second word False: top round and flat side stay two faces (as one spline face the skin meets it in a sliver and no bevel passes)
    assert f is not None, whats_wrong(d)
    cast(f, "IFeature").Name = "Boss_Ends"
    print("end by itself", len(body_list()), rebuild(d))
    bring_tool("HandleBowPiece")
    b = {k: q for q in body_list() for k in [("tool" if q.GetBodyBox()[2] < -.05 else "end" if q.GetBodyBox()[1] > .005 else "plate")]}
    assert len(b) == 3, b
    combine("Cut_Skin", b["end"], [b["tool"]], "cut")
    b = next(q for q in body_list() if q.GetBodyBox()[1] > .005)
    print("end cut", round(b.GetMassProperties(1)[3] * 1e9, 2), [round(v * 1e3, 2) for v in b.GetBodyBox()])
    sd = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2(SIDE, "PLANE", 0, 0, 0, False, 2, None, 0)
    sd.Mark = 256
    assert b.Select2(True, sd)
    f = cast(d.FeatureManager, "IFeatureManager").InsertMirrorFeature2(True, False, False, False, 0)
    assert f is not None, "mirror refused"
    cast(f, "IFeature").Name = "Mirror_Ends"
    q = body_list()
    assert len(q) == 3, len(q)
    main = next(x for x in q if x.GetBodyBox()[1] < -.005 and x.GetBodyBox()[4] > .005)
    combine("Join_Ends", main, [x for x in q if x is not main], "add")
    print("plate with ends", mass(d)["volume_mm3"] - v0, len(body_list()))
    # bevel: started on the narrow turn and the top round of each side, it runs on along the tangent edges (named edge by edge SolidWorks refuses the joints at the turn; from the turn alone it came out 0.93)
    chamfer("Edge_C_Plate", [(T, 0, -16.7)] + [(T, s * y, z) for s in (1, -1) for y, z in ((23.492, -11.874), (22.1, 4.01))], 1.0, "Edge_C", tangent=True, kind=2)
    bar()
    print("after the rest", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    for n, right in (("Edge_C@Edge_C_Plate", '"Edge_C"'), ("Edge_C_OtherFace@Edge_C_Plate", '"Edge_C"'), ("Top_Z@Sketch_EndFace", '"PlateTop_Z@Sketch_Plate"'), ("Top_Z@Sketch_EndBack", '"PlateTop_Z@Sketch_Plate"'),
                     ("Ear_Y@Sketch_EndFace", '"Half_W@Boss_Plate"'), ("Ear_Y@Sketch_EndBack", '"Half_W@Boss_Plate"')):
        assert eq.Add2(-1, '"%s" = %s' % (n, right), True) >= 0, ("equation refused", n)
    d.EditRebuild3()
    foot = [(4.57, k * E, -12.73) for k in (1, -1)] + [(11.08, k * E, -10.71) for k in (1, -1)]      # under the end, then on along its bevel to the ear's round
    v = mass(d)["volume_mm3"]
    done(fillet_named(d, "Fillet_LowFoot", 2.0, near=foot, radius_name="LowFoot_R", tangent=False))
    print("low foot R2 adds", mass(d)["volume_mm3"] - v)
print("HandleBowPiece", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d), whats_wrong(d))
print([eq.Equation(i) for i in range(eq.GetCount())])
print([n for n, _ in tree_names(d)])
step_out("HandleBowPiece", "_a")
if state.get("skin_save"):
    note = d.Extension.CustomPropertyManager("").Get("Note")
    was, now = "Both ends follow the handle side's own outline; their underside runs on at the handle's slope (2 mm in 10).", "The underside of both ends is the handle's clean skin (1 January 2027), body Skin_Tool from docs/handles/skin/cad: 3 mm ball end mill from the side, in the same clampings."
    assert was in note or now in note, note
    save(d, note.replace(was, now))
