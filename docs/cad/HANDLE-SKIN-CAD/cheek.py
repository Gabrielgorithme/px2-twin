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
    # wood that sits on the metal's hidden round: one triangle with a hollow side, run back to the wood's own rear face
    plane_new("Plane_CoveFront", FRONT, 1.0, "CoveFront_X")
    Y = lambda y: y * SD
    SK("Sketch_Cove", "Plane_CoveFront", {"k": (1, Y(20.1), 8.7), "a": (1, Y(17.4), 8.7), "b": (1, Y(20.1), 11.4), "c": (1, Y(17.4), 11.4)},
       {"Floor": ("line", "a", "k"), "Wall": ("line", "k", "b"), "Cove": ("arc", "c", "a", "b", "ccw" if SD > 0 else "cw")},
       [("along_y", "Floor"), ("along_z", "Wall"), ("tangent", "Floor", "Cove"), ("tangent", "Wall", "Cove")],
       {"Cove_R": ("rad", "Cove", 2.7), "Step_Y": ("y", "O", "k", 20.1), "Step_Z": ("z", "O", "k", 8.7)})
    upto("Cove_Step", "Sketch_Cove", lambda i: abs(abs(i["normal"][0]) - math.sin(math.radians(66.8))) < .01 and i["normal"][2] > 0)
    bring_tool(NAME)
    b = body_list()
    t = max(b, key=lambda q: cast(q, "IBody2").GetMassProperties(1)[3])
    combine("Cut_Skin", [q for q in b if q is not t][0], [t], "cut")
print(NAME, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d), whats_wrong(d))
step_out(NAME, "_a")
if state.get("skin_save"):
    save(d, add_note("Outside: one clean skin shared with the metal strip and the bow piece (1 January 2027), body Skin_Tool from docs/handles/skin/cad; leave 0.5, glue in, take wood and metal down together."))
