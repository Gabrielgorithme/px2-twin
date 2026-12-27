"""Seventh part of stock.py: the pocket for the walnut cheek (outline of docs/cad/HANDLE-CAD-PARTS/cheek.py), open to the rear and the joint; its upper part 2.9 shallower. Then the outline's own depth gets its name."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)
SIDE = plane_facing(d, "x")
Y = lambda x: 44.113 - x                                             # the cheek's own x and z in this part
Z = lambda z: z - 26
with quiet():
    for n, v in (("Plane_PocketHigh", 9.5), ("Plane_PocketLow", 6.6)):
        plane_named(d, n, SIDE, offset_mm=v, flip=False, offset_name="Floor_X")
        assert abs(cast(cast(feature(d, n).GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData[9] * 1e3 - v) < 1e-6, n
    X = 9.5
    P = lambda x, z: (X, Y(x), Z(z))
    s = sketch_from_intent(d, "Sketch_Pocket", "Plane_PocketHigh", points={"a": P(-20, 0), "b": P(19.75, 0), "F": P(-31.05, -6.05), "c": P(14.2, 17.95), "K": P(11.95, 17.4), "e": P(12.2, 19.65), "g": P(-20, 16.55), "f": P(-9.5, 17.55)},
        entities={"Joint": ("line", "a", "b"), "Front": ("arc", "F", "b", "c", "cw"), "Corner": ("arc", "K", "c", "e", "cw"), "Top": ("line", "e", "g"), "Rear": ("line", "g", "a"), "Top_At": ("point", "f")},
        relations=[("collinear", "Joint", "JointEdge"), ("tangent", "Front", "Corner"), ("tangent", "Corner", "Top"), ("along_z", "Rear"), ("coincident", "f", "Top")],
        dims={"Front_R": ("rad", "Front", 51.2), "Front_Y": ("y", "O", "F", 75.15), "Front_Z": ("dist", "Joint", "F", 6.05), "Corner_R": ("rad", "Corner", 2.3), "Top_A": ("angle", "Joint", "Top", 5.5), "Top_Y": ("y", "O", "f", 53.6), "Top_Z": ("dist", "Joint", "f", 17.55), "Rear_Y": ("y", "O", "a", 64)},
        refs={"JointEdge": (0, 30, -26)})
    print(s["status"], s["relations_not_added"])
    print(extrude_named(d, s, "Cut_Pocket", 6, "Pocket_T", cut=True, toward="+x"))
    X = 6.6
    xs = -31.05 + math.sqrt(51.2 ** 2 - (8.7 + 6.05) ** 2)
    s = sketch_from_intent(d, "Sketch_PocketLow", "Plane_PocketLow", points={"a": P(-20, 0), "b": P(20.15, 0), "F": P(-31.05, -6.05), "c": P(xs, 8.7), "g": P(-20, 8.7)},
        entities={"Joint": ("line", "a", "b"), "Front": ("arc", "F", "b", "c", "cw"), "Step": ("line", "c", "g"), "Rear": ("line", "g", "a")},
        relations=[("collinear", "Joint", "JointEdge"), ("coradial", "Front", "FrontEdge"), ("parallel", "Step", "Joint"), ("along_z", "Rear")],
        dims={"Step_Z": ("dist", "Joint", "Step", 8.7), "Rear_Y": ("y", "O", "a", 64)},
        refs={"JointEdge": (0, 30, -26), "FrontEdge": (9.5, Y(-31.05 + math.sqrt(51.2 ** 2 - 18.05 ** 2)), Z(12))})
    print(s["status"], s["relations_not_added"])
    print(extrude_named(d, s, "Cut_PocketLow", 9, "Pocket_T", cut=True, toward="+x"))
    print(fillet_named(d, "Fillet_PocketStep", 1.5, near=[(8, Y(xs), Z(8.7))], radius_name="Step_R", tangent=False))
    report_state(d, "pocket")
