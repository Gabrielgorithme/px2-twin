"""HandleStock (master of both handle sides): the metal strip under the upper woods is cut by the one clean skin instead of the loft Cut_RearFlow through ten levels (docs/handles/skin/CAD.md, way A); the hidden step edge gets an R2.7.
HandleLeft and HandleRight follow in sides.py. state["skin_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w4/docs/cad/HANDLE-SKIN-CAD/lib.py", encoding="utf-8").read())
d = S_ = begin("HandleStock")
names = [n for n, _ in tree_names(d)]
assert names.index("Cut_RearFlow") < names.index("Sketch_Roll0") < names.index("Cut_Roll") < names.index("Cut_Pocket")
with quiet():
    drop(d, ["Cut_RearFlow"])                                       # its ten level sketches go with it
    drop(d, [f.Name for f in reversed(features(d)) if f.Name.startswith("Sketch_Rear")])
    drop(d, ["Plane_Joint_7_8", "Plane_Joint_7_2", "Plane_Joint_6_6", "Plane_Joint_6"])
    print("plain block", mass(d)["volume_mm3"], rebuild(d))
    bar("Sketch_Roll0")
    bring_tool("HandleStock")
    b = sorted(body_list(), key=lambda q: -q.GetFaceCount())
    combine("Cut_Skin", b[0], [b[1]], "cut")
    bar()
    plane_new("Plane_StepRound", plane_facing(d, "y"), 42.1, "StepRound_Y", flip=False)
    SK("Sketch_StepRound", "Plane_StepRound", {"k": (9.5, 42.1, -17.3), "a": (6.8, 42.1, -17.3), "b": (9.5, 42.1, -14.6), "c": (6.8, 42.1, -14.6)},
       {"Floor": ("line", "a", "k"), "Wall": ("line", "k", "b"), "Round": ccw("c", "a", "b")},
       [("along_x", "Floor"), ("along_z", "Wall"), ("tangent", "Floor", "Round"), ("tangent", "Wall", "Round")],
       {"StepEdge_R": ("rad", "Round", 2.7), "Step_X": ("x", "O", "k", 9.5), "Step_Z": ("z", "O", "k", 17.3)})
    done(extrude_named(d, "Sketch_StepRound", "Round_StepEdge", 18.0, "StepRound_L", cut=True, toward="+y"))
print("HandleStock", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d), whats_wrong(d))
if state.get("skin_save"):
    save(d, add_note("Strip under the upper wood: one clean skin shared with the wood and the bow piece (1 January 2027), body Skin_Tool from docs/handles/skin/cad; leave 0.5 there and take it down with the wood glued in. Hidden step edge R2.7: 5 mm ball (R2.5) end mill, or the 3 mm ball in more passes."), strict=False)       # not strict: default names in his Fillet_TopRound; Cut_Roll is thin now because the skin meets it, and stays (CAD.md)
