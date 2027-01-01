"""HandleCheekLeft / HandleCheekRight (the upper wood): its outside is cut by the one clean skin (docs/handles/skin/CAD.md, way A). state["skin_side"]: 1 left, -1 right. state["skin_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w4/docs/cad/HANDLE-SKIN-CAD/lib.py", encoding="utf-8").read())
SD = state.get("skin_side", 1)
NAME = "HandleCheekLeft" if SD > 0 else "HandleCheekRight"
d = begin(NAME)
FRONT = plane_facing(d, "x")
with quiet():
    drop(d, ["Cut_Flow"])
    drop(d, [f.Name for f in reversed(features(d)) if re.match(r"(Sketch|Plane)_Level", f.Name)])
    set_dim(d, "Cheek_T@Boss_Cheek", value_mm=6.4)
    print("block", mass(d)["volume_mm3"], rebuild(d))
    # the step keeps its front part; behind x 1.0 a cut of its own leaves an R2.7 in the corner (a ball cutter's pass), to sit on the metal's hidden round. Not a fill on top of the old cut.
    p = cast(d.Parameter("Rear_X@Sketch_Step"), "IDimension")
    assert p.SetSystemValue3(-.001, 1, None) == 0                     # from 20 behind the origin to 1.0 in front of it
    d.EditRebuild3()
    assert abs(p.SystemValue - .001) < 1e-9 and not whats_wrong(d)
    plane_new("Plane_StepRear", FRONT, 1.0, "StepRear_X")
    Y = lambda y: y * SD
    SK("Sketch_StepRear", "Plane_StepRear", {"g": (1, Y(16), 8.7), "a": (1, Y(17.4), 8.7), "c": (1, Y(17.4), 11.4), "b": (1, Y(20.1), 11.4), "h": (1, Y(20.1), 25), "k": (1, Y(16), 25)},
       {"Floor": ("line", "g", "a"), "Cove": ("arc", "c", "a", "b", "ccw" if SD > 0 else "cw"), "Wall": ("line", "b", "h"), "Over": ("line", "h", "k"), "In": ("line", "k", "g")},
       [("along_y", "Floor"), ("along_z", "Wall"), ("along_y", "Over"), ("along_z", "In"), ("tangent", "Floor", "Cove"), ("tangent", "Wall", "Cove")],
       {"Cove_R": ("rad", "Cove", 2.7), "Step_Y": ("y", "O", "h", 20.1), "Step_Z": ("z", "O", "g", 8.7), "Over_Z": ("z", "O", "k", 25), "In_Y": ("y", "O", "g", 16)})
    done(extrude_named(d, "Sketch_StepRear", "Cut_StepRear", 20.0, "StepRear_L", cut=True, toward="-x"))
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    for n, right in (("StepRear_X@Plane_StepRear", '"Rear_X@Sketch_Step"'), ("Step_Z@Sketch_StepRear", '"Step_Z@Sketch_Step"'), ("Step_Y@Sketch_StepRear", '"Floor_Y@Plane_Floor" + "Step_T@Cut_Step"')):
        assert eq.Add2(-1, '"%s" = %s' % (n, right), True) >= 0, ("equation refused", n)
    d.EditRebuild3()
    bring_tool(NAME)
    b = body_list()
    t = max(b, key=lambda q: cast(q, "IBody2").GetMassProperties(1)[3])
    combine("Cut_Skin", [q for q in b if q is not t][0], [t], "cut")
print(NAME, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d), whats_wrong(d))
step_out(NAME, "_a")
if state.get("skin_save"):
    save(d, add_note("Outside: one clean skin shared with the metal strip and the bow piece (1 January 2027), body Skin_Tool from docs/handles/skin/cad; leave 0.5, glue in, take wood and metal down together."))
