"""HandleBowPiece (block that bolts the folding handle to the bow): soft edges of docs/handles/look/CAD.md with the five changes of the second look (coordinator, 12-29).
state["bow_save"]: save at the end. x out of the bow's face, y sideways, z up along the face, from the middle M6; mm."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-LOOK-CAD/lib.py").read())
d = begin("HandleBowPiece")
S = (1, -1)
SLOT = state.get("slot_c", 0.5)
SIDE = plane_facing(d, "y")
T, W, TOP, LOW, EAR = 10.0, 20.3, 7.1, -16.7, 9.2
both = lambda *p: [(x, s * y, z) for x, y, z in p for s in S]
with quiet():
    before = tree_names(d)
    globals_set(d, {"Edge_C": 1.0})
    # the arm leaves the plate in a round
    done(sketch_edit(d, "Sketch_Ears", remove=["Line2"], points={"r0": (T, 0, TOP - 6), "s2": (12.9, 0, 6.35), "b1": (37.2, 0, -9.1)},
                     entities={"Root": cw("r0", "Line1.end", "s2"), "Slope": ("line", "s2", "Arc1.start")}, relations=[("tangent", "Line1", "Root"), ("tangent", "Root", "Slope"), ("tangent", "Slope", "Arc1")], dims={"Root_R": ("rad", "Root", 6)}))
    print("root", mass(d)["volume_mm3"], rebuild(d))
    # plate alone, before the ears: its corners, its rear edge but the top one, its two end edges on the bow
    bar("Sketch_Pivots")
    chamfer("Corner_C", both((5, W, TOP), (5, W, LOW)), 2.5, "Corner_C", tangent=False)
    h = 1.25
    chamfer("Edge_C_Plate", [(T, 0, LOW)] + both((T, W, -5), (T, W - h, TOP - h), (T, W - h, LOW + h)), 1.0, "Edge_C", tangent=False)
    chamfer("Front_C_Ends", both((0, W, -5)), 0.5, "Front_C", tangent=False)
    bar()
    print("plate", mass(d)["volume_mm3"], rebuild(d))
    # nose, after its foot round, where the bevel ends
    bar("Fillet_EarFoot")
    chamfer("Nose_C", both((4.64, 2.9, -24.98), (9.454, 2.9, -28.757), (10.55, 2.9, -25.666)), 0.3, "Nose_C", tangent=False)
    bar("Plane_SlotFloor")
    chamfer("Edge_C_Ears", both((30, EAR, -4.5)), 1.0, "Edge_C")
    done(fillet_named(d, "Fillet_LowFoot", 1.0, near=both((4, EAR, LOW), (11, EAR, LOW + 2)), radius_name="LowFoot_R", tangent=False))
    bar("Sketch_M6")
    chamfer("Slot_C", both((41.2, 4.2, -15.71), (36.656, 4.2, -22.533)) + [(38.895, 0, -10.3)] + both((39.467, 3.585, -10.915)), SLOT, "Slot_C", tangent=False, kind=2)
    bar("Sketch_Pins")
    chamfer("MidRim_C", [(22.935, 5.5, 0)], 0.6, "MidRim_C", kind=2)     # 0.6 at the top, where the rim is sharpest; SolidWorks keeps the bevel's depth, so it narrows downwards
    bar()
    chamfer("Pin_C", both((19.59, EAR, -14.13), (33.70, EAR, -11.70)), 0.3, "Pin_C")
    # bevel on the plate's low edge against the bow, beside the nose
    bar("Plane_SlotFloor")
    plane_new("Plane_NoseSide", SIDE, 3.9, "NoseClear_Y")
    SK("Sketch_FrontLow", "Plane_NoseSide", {"a": (0, 3.9, LOW), "b": (0, 3.9, LOW + .5), "c": (.5, 3.9, LOW)}, {"Face": ("line", "a", "b"), "Bevel": ("line", "b", "c"), "Low": ("line", "c", "a")},
       [("coincident", "a", "PlateLow"), ("same_x", "O", "a"), ("along_z", "Face"), ("along_x", "Low"), ("equal", "Face", "Low")], {"Front_C": ("len", "Face", .5)}, refs={"PlateLow": sk_line(d, "Sketch_Plate", (0, 0, LOW), (T, 0, LOW))})
    done(extrude_named(d, "Sketch_FrontLow", "Cut_FrontLow", 17, "Out_L", cut=True, toward="+y"))
    mirror_features("Mirror_FrontLow", SIDE, ["Cut_FrontLow"])
    bar()
    # outer two screw heads, sunk
    bar("Sketch_Pins")
    m6 = lambda y: sk_point(d, "Sketch_M6", (0, y, 0))
    SK("Sketch_M6HeadOut", "Plane_M6Head", {"L": (T, 15, 0), "R": (T, -15, 0)}, {"Left": ("circle", "L", 11), "Right": ("circle", "R", 11)}, [("coincident", "L", "HoleL"), ("coincident", "R", "HoleR"), ("equal", "Left", "Right")], {"Head_D": ("dia", "Left", 11)}, refs={"HoleL": m6(15), "HoleR": m6(-15)})
    done(extrude_named(d, "Sketch_M6HeadOut", "Cut_M6_HeadsOut", 0.85, "HeadSink", cut=True, toward="-x"))
    done(fillet_named(d, "HeadFloor_R", 0.5, near=both((T - .85, 15, 5.5)), radius_name="HeadFloor_R"))
    bar()
    print(rebuild(d), mass(d)["volume_mm3"])
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    for n in ("Edge_C_Plate", "Edge_C_Ears"):                       # one size, two passes
        assert eq.Add2(-1, '"Edge_C@%s" = "Edge_C"' % n, True) >= 0, n
    print(rebuild(d), mass(d)["volume_mm3"], len(bodies(d)))
    print([n for n, _ in tree_names(d)][5:])
    if state.get("bow_save"):
        save(d, "Three clampings: rear, one side, other side; his 4 mm 45 degree mill added to each (Corner_C 2.5 in two passes). Seat (rear side of the nose) and both pin holes in the same clamping. Pin holes 8.02 to 8.03: the pins turn here. Slot 8.4 wide, 30 deep: a long 4 mm cutter; clearance only, up to 0.15 wider a side at the mouth is fine. "
             "Outer two screws M6x18, middle M6x20. File: the slot's low inside edges (Slot_C, 8 mm a side, no mill reaches them), the nose's two upright front edges (0.3). The plate's top edge against the bow stays square: it carries when the handle is knocked backwards. Folded, only the nose stops the short link: fit the link's flat, not the seat.")
    else:
        print(d.Extension.SaveAs3((STEP + "/HandleBowPiece_mem%s.step" % state.get("tag", "")).replace("/", "\\"), 0, 3, None, None, 0, 0))
