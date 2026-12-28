"""HandleKey, a fresh tree in the same file: HANDLE-EASY-MILL's key (easy.py KEY) with the crank slot 0.4 longer (HANDLE-MILL-PLAN, reserve.eye). Part origin = pin B, x = the way the key slides, y = 0 the bow's mid-plane, z square to the slide."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())
d = begin("HandleKey")
SIDE, CROSS = plane_facing(d, "y"), plane_facing(d, "x")
H = 4.05
t4 = math.tan(math.radians(4))
with quiet():
    empty(d)
    globals_set(d, {"Half_W": H})
    # the rod with its web and the crank's eye: the middle layer; both bars stand across it
    dx = math.sqrt(6.1 ** 2 - 4.1 ** 2)
    ex, k = 44.3 - dx, 3.9 / 6.1
    SK("Sketch_Rod", SIDE, XZ(a=(12.2, -3.5), b=(12.2, 1.8), c=(25.1, 1.8), cc=(25.1, 4.3), e=(27.6, 4.3), f=(27.6, 5.1), fc=(25.1, 5.1), g=(25.1, 7.6), h=(25.1, 10), i=(31, 10), j=(31, 4), jc=(33.2, 4), m=(33.2, 1.8),
                              n=(ex, 1.8), nc=(ex, 4), o=(44.3 - dx * k, -.1 + 4.1 * k), P=(44.3, -.1), p=(44.3 - dx * k, -.1 - 4.1 * k), qc=(ex, -4.2), q=(ex, -2), r=(17.4, -2), rc=(17.4, -4.2), s=(15.314, -3.5)),
       {"InBar1": ("line", "a", "b"), "Top1": ("line", "b", "c"), "RodRound": ccw("cc", "c", "e"), "WebFront": ("line", "e", "f"), "HookRound": ccw("fc", "f", "g"), "InBar2": ("line", "g", "h"), "InBar2Top": ("line", "h", "i"), "WebRear": ("line", "i", "j"),
        "RearRound": ccw("jc", "j", "m"), "Top2": ("line", "m", "n"), "EyeTop": ccw("nc", "n", "o"), "Eye": cw("P", "o", "p"), "EyeLow": ccw("qc", "p", "q"), "Bottom": ("line", "q", "r"), "FootRound": ccw("rc", "r", "s"), "Sole": ("line", "s", "a")},
       [("along_z", x) for x in ("InBar1", "WebFront", "InBar2", "WebRear")] + [("along_x", x) for x in ("Top1", "InBar2Top", "Bottom", "Sole")] + [("collinear", "Top1", "Top2"), ("equal", "RodRound", "HookRound"), ("equal", "RearRound", "EyeTop"), ("equal", "RearRound", "EyeLow"), ("equal", "RearRound", "FootRound"), ("same_x", "fc", "g")]
       + chain("Top1", "RodRound", "WebFront", "HookRound") + chain("WebRear", "RearRound", "Top2", "EyeTop", "Eye", "EyeLow", "Bottom", "FootRound"),
       {"InBar1_X": ("x", "O", "a", 12.2), "Sole_Z": ("z", "O", "a", 3.5), "Bottom_Z": ("z", "O", "q", 2), "Top_Z": ("z", "O", "c", 1.8), "WebFront_X": ("x", "O", "e", 27.6), "WebRear_X": ("x", "O", "j", 31), "Hook_Z": ("z", "O", "g", 7.6), "InBar2_Z": ("z", "O", "h", 10),
        "FootRound_X": ("x", "O", "rc", 17.4), "Pocket_R": ("rad", "RodRound", 2.5), "Inside_R": ("rad", "RearRound", 2.2), "Eye_X": ("x", "O", "P", 44.3), "Eye_Z": ("z", "O", "P", 0.1), "Eye_R": ("rad", "Eye", 3.9)})
    done(extrude_named(d, "Sketch_Rod", "Boss_Rod", "=Half_W", "Half_W", toward="+y", back_mm="=Half_W", back_name="Half_W_Back"))
    # first bar, from side to side
    SK("Sketch_FirstBar", SIDE, XZ(a=(9.2, -2), b=(9.2, 2), bc=(10.7, 2), c=(10.7, 3.5), e=(13, 3.5), ec=(13, 1.3), f=(15.2, 1.3), g=(15.2, -1.3), gc=(13, -1.3), h=(13, -3.5), i=(10.7, -3.5), ic=(10.7, -2)),
       {"Front": ("line", "a", "b"), "FrontTop": cw("bc", "b", "c"), "Top": ("line", "c", "e"), "RearTop": cw("ec", "e", "f"), "Rear": ("line", "f", "g"), "RearLow": cw("gc", "g", "h"), "Bottom": ("line", "h", "i"), "FrontLow": cw("ic", "i", "a")},
       [("along_z", "Front"), ("along_z", "Rear"), ("along_x", "Top"), ("along_x", "Bottom"), ("equal", "FrontTop", "FrontLow"), ("equal", "RearTop", "RearLow")] + chain("Front", "FrontTop", "Top", "RearTop", "Rear", "RearLow", "Bottom", "FrontLow", closed=True),
       {"Front_X": ("x", "O", "a", 9.2), "Bar_L": ("dist", "Front", "Rear", 6), "Bar_H": ("dist", "Bottom", "Top", 7), "Bottom_Z": ("z", "O", "i", 3.5), "Front_R": ("rad", "FrontTop", 1.5), "Rear_R": ("rad", "RearTop", 2.2)})
    done(extrude_named(d, "Sketch_FirstBar", "Boss_FirstBar", 9.4, "Out_W", toward="+y", back_mm=9.4, back_name="Out_W_Back"))
    # second bar, the hook: wedge for the tongue's lip below, crown cut after
    lo, r = 7.6, 2.4
    hz = lambda u: lo + (25 - u) * t4
    c0 = (20 + r, hz(20 + r) + r / math.cos(math.radians(4)))
    foot = (c0[0] - r * math.sin(math.radians(4)), c0[1] - r * math.cos(math.radians(4)))
    SK("Sketch_SecondBar", SIDE, XZ(a=foot, ac=c0, b=(20, c0[1]), c=(20, 11.7), cc=(21.5, 11.7), e=(21.5, 13.2), f=(29.5, 13.2), fc=(29.5, 11.7), g=(31, 11.7), h=(31, 9.1), hc=(29.5, 9.1), i=(29.5, 7.6), j=(25, 7.6), L=(20, 7.6)),
       {"Lip": ("line", "j", "a"), "FrontLow": cw("ac", "a", "b"), "Front": ("line", "b", "c"), "FrontTop": cw("cc", "c", "e"), "Top": ("line", "e", "f"), "RearTop": cw("fc", "f", "g"), "Rear": ("line", "g", "h"), "RearLow": cw("hc", "h", "i"), "Bottom": ("line", "i", "j"), "Level": ("c-line", "j", "L")},
       [("along_z", "Front"), ("along_z", "Rear"), ("along_x", "Top"), ("along_x", "Bottom"), ("along_x", "Level"), ("same_x", "L", "b"), ("equal", "FrontTop", "RearTop"), ("equal", "FrontTop", "RearLow")] + chain("Lip", "FrontLow", "Front", "FrontTop", "Top", "RearTop", "Rear", "RearLow", "Bottom"),
       {"Front_X": ("x", "O", "b", 20), "Bar_L": ("dist", "Front", "Rear", 11), "Hook_Z": ("z", "O", "j", 7.6), "Top_Z": ("z", "O", "e", 13.2), "WedgeStart_X": ("x", "O", "j", 25), "Wedge_A": ("angle", "Level", "Lip", 4), "LipFront_R": ("rad", "FrontLow", 2.4), "Corner_R": ("rad", "FrontTop", 1.5)})
    done(extrude_named(d, "Sketch_SecondBar", "Boss_SecondBar", 7, "Out_W", toward="+y", back_mm=7, back_name="Out_W_Back"))
    # the cutter's corner round both bars' feet on the rod's sides
    near1 = [(15.2, s * H, 0) for s in (1, -1)]
    near2 = [(27.5, s * H, 7.6) for s in (1, -1)]
    done(fillet_named(d, "Fillet_BarFeet", 1.0, near=near1 + near2, radius_name="Foot_R", tangent=True))
    # groove for the tongue across the first bar: one straight pass from above
    SK("Sketch_Groove", CROSS, {"a": (0, -4.2, 6), "b": (0, -4.2, 2.3), "bc": (0, -3.7, 2.3), "c": (0, -3.7, 1.8), "e": (0, 3.7, 1.8), "ec": (0, 3.7, 2.3), "f": (0, 4.2, 2.3), "g": (0, 4.2, 6), "M": (0, 0, 6)},
       {"Right": ("line", "a", "b"), "FloorR": ("arc", "bc", "b", "c", "ccw"), "Floor": ("line", "c", "e"), "FloorL": ("arc", "ec", "e", "f", "ccw"), "Left": ("line", "f", "g"), "Open": ("line", "g", "a"), "OpenMid": ("point", "M")},
       [("along_z", "Right"), ("along_z", "Left"), ("along_y", "Floor"), ("along_y", "Open"), ("equal", "FloorR", "FloorL"), ("midpoint", "M", "Open"), ("same_y", "O", "M")] + chain("Right", "FloorR", "Floor", "FloorL", "Left"),
       {"Groove_W": ("dist", "Right", "Left", 8.4), "Floor_Z": ("z", "O", "c", 1.8), "Floor_R": ("rad", "FloorR", 0.5), "Open_Z": ("z", "O", "g", 6)})
    done(extrude_named(d, "Sketch_Groove", "Cut_Groove", 17, "Groove_L", cut=True, toward="+x"))
    # the wedge ends that drop into the long links' notches
    print(plane_named(d, "Plane_BarEnd", SIDE, offset_mm=9.4, offset_name="BarEnd_Y"))
    q = math.radians(4)
    hh = lambda u: 3.35 - t4 * (13.8 - u)
    ty = hh(10.2) - 1 / math.cos(q)
    ry = 3.35 - 2.05
    SK("Sketch_Wedge", "Plane_BarEnd", XZ(9.4, a=(9.2, -ty), b=(9.2, ty), bc=(10.2, ty), c=(10.2 - math.sin(q), ty + math.cos(q)), e=(12.86, 3.28), ec=(13, 1.24), g=(15.05, 1.24), h=(15.05, -1.24), hc=(13, -1.24), i=(12.86, -3.28), j=(10.2 - math.sin(q), -ty - math.cos(q)), jc=(10.2, -ty), E=(13.8, 0), W=(13.8, 3.35)),
       {"Front": ("line", "a", "b"), "TipTop": cw("bc", "b", "c"), "FlankTop": ("line", "c", "e"), "RearTop": cw("ec", "e", "g"), "Rear": ("line", "g", "h"), "RearLow": cw("hc", "h", "i"), "FlankLow": ("line", "i", "j"), "TipLow": cw("jc", "j", "a"),
        "KeyLine": ("c-line", "O", "E"), "WedgeEnd": ("c-line", "E", "W")},
       [("along_x", "KeyLine"), ("along_z", "WedgeEnd"), ("coincident", "W", "FlankTop"), ("along_z", "Front"), ("along_z", "Rear"), ("symmetric", "a", "b", "KeyLine"), ("symmetric", "c", "j", "KeyLine"), ("symmetric", "e", "i", "KeyLine"),
        ("symmetric", "g", "h", "KeyLine"), ("equal", "TipTop", "TipLow"), ("equal", "RearTop", "RearLow")] + chain("Front", "TipTop", "FlankTop", "RearTop", "Rear") + [("tangent", "TipLow", "FlankLow"), ("tangent", "RearLow", "Rear")],
       {"Front_X": ("x", "O", "a", 9.2), "Rear_X": ("x", "O", "g", 15.05), "WedgeEnd_L": ("len", "KeyLine", 13.8), "Wedge_H": ("len", "WedgeEnd", 3.35), "Wedge_A": ("angle", "KeyLine", "FlankTop", 4), "Tip_R": ("rad", "TipTop", 1), "RearCorner_R": ("rad", "RearTop", 2.05)})
    done(extrude_named(d, "Sketch_Wedge", "Boss_Wedge", 5, "Out_W", toward="+y"))
    mirror_features("Mirror_Wedge", SIDE, ["Boss_Wedge"])
    # the crank pin's slot
    SK("Sketch_CrankSlot", SIDE, XZ(a=(44.3, .4), b=(44.3, -.65), p=(42.25, .4), q=(46.35, .4), r=(46.35, -.65), s=(42.25, -.65)),
       {"Upper": cw("a", "p", "q"), "S1": ("line", "q", "r"), "Lower": cw("b", "r", "s"), "S2": ("line", "s", "p")},
       [("same_x", "a", "b"), ("along_z", "S1"), ("along_z", "S2"), ("same_z", "a", "p"), ("same_z", "a", "q"), ("same_z", "b", "r")] + chain("S2", "Upper", "S1", "Lower"),
       {"Slot_X": ("x", "O", "a", 44.3), "SlotTop_Z": ("z", "O", "a", .4), "Slot_L": ("z", "a", "b", 1.05), "Slot_R": ("rad", "Upper", 2.05)})
    done(extrude_named(d, "Sketch_CrankSlot", "Cut_CrankSlot", cut=True, through=True))
    # crown of the second bar: R60 along, R30 across, highest 24.0 from pin B
    print(plane_named(d, "Plane_Crown", CROSS, offset_mm=24, offset_name="Crown_X"))
    cz, az = 13.2 - 30, 13.2 - 60
    kz = lambda y: cz + math.sqrt(900 - (abs(y) - 5.9) ** 2)
    pt = dict(A0=(0, az), A1=(5, az), C1=(5.9, cz), C2=(-5.9, cz), a=(-4.2, kz(4.2)), b=(4.2, kz(4.2)), c=(7.5, kz(7.5)), e=(7.5, 14.5), f=(-7.5, 14.5), g=(-7.5, kz(7.5)), ML=(0, kz(4.2)), MT=(0, 14.5))
    SK("Sketch_Crown", "Plane_Crown", {n: (24.0, v[0], v[1]) for n, v in pt.items()},
       {"Turn": ("c-line", "A0", "A1"), "Level": ("line", "a", "b"), "CrownL": ("arc", "C1", "b", "c", "cw"), "Side1": ("line", "c", "e"), "Lid": ("line", "e", "f"), "Side2": ("line", "f", "g"), "CrownR": ("arc", "C2", "g", "a", "cw"),
        "LevelMid": ("point", "ML"), "LidMid": ("point", "MT")},
       [("along_y", "Turn"), ("same_y", "O", "A0"), ("midpoint", "ML", "Level"), ("midpoint", "MT", "Lid"), ("same_y", "O", "ML"), ("same_y", "O", "MT"), ("along_y", "Level"), ("along_y", "Lid"), ("along_z", "Side1"), ("along_z", "Side2"),
        ("same_z", "C1", "C2"), ("equal", "CrownL", "CrownR")],
       {"CrownSide_R": ("rad", "CrownL", 30), "CrownHigh_Y": ("y", "O", "C1", 5.9), "CrownCentre_Z": ("z", "O", "C1", 16.8), "BoneFace_Y": ("y", "O", "b", 4.2), "CrownAxis_Z": ("z", "O", "A0", 46.8), "Out_Y": ("y", "O", "c", 7.5), "Lid_Z": ("z", "O", "e", 14.5), "Turn_L": ("len", "Turn", 5)})
    done(revolve_named(d, "Sketch_Crown", "Cut_Crown_R60_R30", cut=True, angle_deg=9, angle_name="Crown_Front", back_deg=9, back_name="Crown_Back"))
    save(d, "Three clampings: from above (groove, one straight pass), one side, other side. Second bar's top is crowned: R60 along, R30 across, highest 24.0 from pin B and 5.9 each side of the middle. After milling: marking blue on the bar, slide it in the bones' slot, push; "
         "the blue must rub off in the middle of each bar, not at an edge. If an edge shows, 3 or 4 light strokes of 600 paper on that edge only. Of the wedge ends blue the upper flank: that one carries folded. Lock faces dry, no grease.")
