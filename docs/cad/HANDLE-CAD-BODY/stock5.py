"""Fifth part of stock.py: the nose of the lower front corner, one section swept along the corner of the side view (R2 inside, R45 outside). It sits right after the outline in the tree, where that corner is one clean edge."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)
fm = cast(d.FeatureManager, "IFeatureManager")
with quiet():
    if any(n == "Cut_Nose" for n, t, e in names(d)):
        drop(d, ["Fillet_NoseIn", "Cut_Nose", "Sketch_Nose", "Plane_Joint"])
    print("rolled back", fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Boss-Extrude1"))
    try:
        rebuild(d)
        plane_named(d, "Plane_Joint", plane_facing(d, "z"), through=sk_point(d, "Sketch1", (0, 61.156, -26)))
        R, r, tip = 45.0, 2.0, 10.2
        h = math.sqrt((R - r) ** 2 - (R - 13 + tip) ** 2)
        C1, C2 = (tip, 3.1, -26), (13 - R, 3.1 + h, -26)
        J = tuple(a + (a - b) * r / (R - r) for a, b in zip(C1, C2))
        s = sketch_from_intent(d, "Sketch_Nose", "Plane_Joint", points={"c": C1, "C": C2, "t": (tip, 1.1, -26), "J": J, "E": (13, C2[1], -26), "u": (15, C2[1], -26), "v": (15, -1, -26), "w": (tip, -1, -26)},
            entities={"Tip": ("arc", "c", "t", "J", "ccw"), "Side": ("arc", "C", "J", "E", "ccw"), "Back": ("line", "E", "u"), "Out": ("line", "u", "v"), "Fr": ("line", "v", "w"), "In": ("line", "w", "t")},
            relations=[("along_x", "Back"), ("along_y", "Out"), ("along_x", "Fr"), ("along_y", "In"), ("tangent", "Tip", "Side"), ("same_y", "C", "E"), ("same_x", "c", "t"), ("coincident", "t", "Edge0")],
            dims={"Tip_R": ("rad", "Tip", r), "Side_R": ("rad", "Side", R), "Tip_X": ("x", "O", "t", tip), "Side_X": ("x", "O", "E", 13), "Out_X": ("x", "O", "u", 15), "Front_Y": ("y", "O", "w", 1)},
            refs={"Edge0": (6, 1.1, -26)})
        print(s["status"], s["relations_not_added"])
        print(sweep_named(d, s["sketch"], (0, 1.1, -25), "Cut_Nose"))
    finally:
        print("bar at end", fm.EditRollback(C.swMoveRollbackBarToEnd, ""))
    print([(w["fonction"], w["nom"]) for w in rebuild(d)], mass(d)["volume_mm3"], len(bodies(d)))
    print(fillet_named(d, "Fillet_NoseIn", 2, near=[(8.2, 1.1, -25), (8.2, 0.927, -21.6)], radius_name="Nose_In_R", tangent=False))
print(names(d))
