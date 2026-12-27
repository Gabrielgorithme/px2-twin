"""HandleKey: two cross bars and the rod in one piece. Part origin = pin B, x = the way the key slides, y = 0 the bow's mid-plane, z = square to the slide."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE, CROSS = plane_facing(d, "y"), plane_facing(d, "x")


SY = 4.05                                                          # the rod's side: bars and wedge stand on it, so nothing of them fills the rod's own shape between the bones


def OUT(y=SY, **k):
    return {n: (v[0], y, v[1]) for n, v in k.items()}


def bar(name, x0, x1, z0, z1, r, out):
    """a rounded block that stands out of the rod's left side; the right one is its mirror"""
    k = dict(a=(x0, z0 + r), b=(x0, z1 - r), bc=(x0 + r, z1 - r), c=(x0 + r, z1), e=(x1 - r, z1), ec=(x1 - r, z1 - r), g=(x1, z1 - r), h=(x1, z0 + r), hc=(x1 - r, z0 + r), i=(x1 - r, z0), j=(x0 + r, z0), jc=(x0 + r, z0 + r))
    ent = {"Front": ("line", "a", "b"), "R1": cw("bc", "b", "c"), "Top": ("line", "c", "e"), "R2": cw("ec", "e", "g"), "Rear": ("line", "g", "h"), "R3": cw("hc", "h", "i"), "Bottom": ("line", "i", "j"), "R4": cw("jc", "j", "a")}
    n = list(ent)
    rel = [("tangent", n[i], n[(i + 1) % 8]) for i in range(8)] + [("equal", "R1", x) for x in ("R2", "R3", "R4")] + [("along_z", "Front"), ("along_z", "Rear"), ("along_x", "Top"), ("along_x", "Bottom")]
    dims = {"Front_X": ("x", "O", "a", x0), "Bar_L": ("dist", "Front", "Rear", x1 - x0), "Bar_H": ("dist", "Bottom", "Top", round(z1 - z0, 4)), "Corner_R": ("rad", "R1", r)}
    if abs(z0 + z1) < 1e-9:
        dims["Bottom_Z"] = ("z", "O", "i", abs(z0))
    else:
        dims["Bottom_Z"] = ("z", "O", "i", z0)
    s = SK("Sketch_" + name, "Plane_RodSide", OUT(**k), ent, rel, dims)
    done(extrude_named(d, "Sketch_" + name, "Boss_" + name, out, "Out_W", toward="+y"))
    return s


with quiet():
    globals_set(d, {"Half_W": 4.05})
    s4 = math.tan(math.radians(4))
    SK("Sketch_Rod", SIDE, XZ(a=(9.2, -3.5), b=(9.2, 1.8), c=(26.7, 1.8), cc=(26.7, 3.0), e=(27.9, 3.0), f=(27.9, 6.4), fc=(26.7, 6.4), g=(26.7, 7.6), h=(25, 7.6), i=(21.21, 7.865), ic=(21.3, 9.16), j=(20, 9.16),
                              k=(20, 11.95), kc=(21.3, 11.95), l=(21.3, 13.25), m=(29.7, 13.25), mc=(29.7, 11.95), n=(31, 11.95), o=(31, 3.0), oc=(32.2, 3.0), p=(32.2, 1.8), q=(40.24, 1.8), qc=(40.24, 3.0), r=(41.26, 2.34),
                              P=(44.3, -0.1), s=(41.18, -2.45), tc=(40.25, -3.2), t=(40.24, -2), u=(16.4, -2), uc=(16.4, -3.2), v=(15.2, -3.2), w=(15.2, -3.5), L=(20, 7.6)),
       {"Level": ("c-line", "h", "L"), "Front": ("line", "a", "b"), "Top1": ("line", "b", "c"), "RodRound": ccw("cc", "c", "e"), "NeckFront": ("line", "e", "f"), "NeckRound": ccw("fc", "f", "g"), "NoseFlat": ("line", "g", "h"), "Wedge": ("line", "h", "i"),
        "NoseLow": cw("ic", "i", "j"), "NoseFront": ("line", "j", "k"), "NoseHigh": cw("kc", "k", "l"), "NoseTop": ("line", "l", "m"), "NoseRear": cw("mc", "m", "n"), "NeckRear": ("line", "n", "o"), "RearRound": ccw("oc", "o", "p"),
        "Top2": ("line", "p", "q"), "EyeTop": ccw("qc", "q", "r"), "Eye": cw("P", "r", "s"), "EyeLow": ccw("tc", "s", "t"), "Bottom": ("line", "t", "u"), "FootRound": ccw("uc", "u", "v"), "Foot": ("line", "v", "w"), "Sole": ("line", "w", "a")},
       [("along_z", x) for x in ("Front", "NeckFront", "NoseFront", "NeckRear", "Foot")] + [("along_x", x) for x in ("Top1", "NoseFlat", "NoseTop", "Bottom", "Sole")] + [("collinear", "Top1", "Top2"), ("along_x", "Level"), ("same_x", "L", "j")]
       + [("equal", "RodRound", x) for x in ("NeckRound", "RearRound", "EyeTop", "EyeLow", "FootRound")] + [("equal", "NoseLow", "NoseHigh"), ("equal", "NoseLow", "NoseRear")]
       + [("tangent", a, b) for a, b in (("Top1", "RodRound"), ("RodRound", "NeckFront"), ("NeckFront", "NeckRound"), ("NeckRound", "NoseFlat"), ("Wedge", "NoseLow"), ("NoseLow", "NoseFront"), ("NoseFront", "NoseHigh"), ("NoseHigh", "NoseTop"),
          ("NoseTop", "NoseRear"), ("NoseRear", "NeckRear"), ("NeckRear", "RearRound"), ("RearRound", "Top2"), ("Top2", "EyeTop"), ("EyeTop", "Eye"), ("Eye", "EyeLow"), ("EyeLow", "Bottom"), ("Bottom", "FootRound"), ("FootRound", "Foot"))],
       {"Front_X": ("x", "O", "a", 9.2), "FirstBar_L": ("dist", "Front", "Foot", 6), "Sole_Z": ("z", "O", "w", 3.5), "Bottom_Z": ("z", "O", "t", 2), "Top_Z": ("z", "O", "c", 1.8), "NeckFront_X": ("x", "O", "e", 27.9), "NeckRear_X": ("x", "O", "o", 31),
        "NoseFront_X": ("x", "O", "j", 20), "Nose_Z": ("z", "O", "g", 7.6), "WedgeStart_X": ("x", "O", "h", 25), "Wedge_A": ("angle", "Level", "Wedge", 4), "NoseStock_Z": ("z", "O", "l", 13.25), "Nose_R": ("rad", "NoseLow", 1.3),
        "Inside_R": ("rad", "RodRound", 1.2), "Eye_X": ("x", "O", "P", 44.3), "Eye_Z": ("z", "O", "P", 0.1), "Eye_R": ("rad", "Eye", 3.9)})
    done(extrude_named(d, "Sketch_Rod", "Boss_Rod", "=Half_W", "Half_W", toward="+y", back_mm="=Half_W", back_name="Half_W_Back"))
    print(plane_named(d, "Plane_RodSide", SIDE, offset_mm="=Half_W", offset_name="RodSide_Y"))
    bar("FirstBar", 9.2, 15.2, -3.5, 3.5, 2.2, 5.35)
    bar("SecondBar", 20, 31, 7.6, 13.25, 1.5, 2.95)
    # the wedge that drops into the long links' notches: 0.15 inside the first bar all round, both flanks 4 degrees
    print(plane_named(d, "Plane_BarEnd", SIDE, offset_mm=9.4, offset_name="BarEnd_Y"))
    SK("Sketch_Wedge", "Plane_BarEnd", OUT(9.4, a=(9.2, -2.56), b=(9.2, 2.56), bc=(9.7, 2.56), c=(9.665, 3.06), e=(13.35, 3.32), ec=(13, 1.3), g=(15.05, 1.3), h=(15.05, -1.3), hc=(13, -1.3), i=(13.35, -3.32), j=(9.665, -3.06), jc=(9.7, -2.56), E=(13.8, 0), W=(13.8, 3.35)),
       {"Front": ("line", "a", "b"), "TipTop": cw("bc", "b", "c"), "FlankTop": ("line", "c", "e"), "RearTop": cw("ec", "e", "g"), "Rear": ("line", "g", "h"), "RearLow": cw("hc", "h", "i"), "FlankLow": ("line", "i", "j"), "TipLow": cw("jc", "j", "a"),
        "KeyLine": ("c-line", "O", "E"), "WedgeEnd": ("c-line", "E", "W")},
       [("along_x", "KeyLine"), ("along_z", "WedgeEnd"), ("coincident", "W", "FlankTop"), ("along_z", "Front"), ("along_z", "Rear"), ("symmetric", "a", "b", "KeyLine"), ("symmetric", "c", "j", "KeyLine"), ("symmetric", "e", "i", "KeyLine"),
        ("symmetric", "g", "h", "KeyLine"), ("equal", "TipTop", "TipLow"), ("equal", "RearTop", "RearLow"), ("tangent", "Front", "TipTop"), ("tangent", "TipTop", "FlankTop"), ("tangent", "Rear", "RearTop"), ("tangent", "TipLow", "FlankLow"), ("tangent", "RearLow", "Rear")],
       {"Front_X": ("x", "O", "a", 9.2), "Rear_X": ("x", "O", "g", 15.05), "WedgeEnd_L": ("len", "KeyLine", 13.8), "Wedge_H": ("len", "WedgeEnd", 3.35), "Wedge_A": ("angle", "KeyLine", "FlankTop", 4), "Tip_R": ("rad", "TipTop", 0.5), "RearCorner_R": ("rad", "RearTop", 2.05), "RearCorner_Z": ("z", "O", "ec", 1.3)})
    done(extrude_named(d, "Sketch_Wedge", "Boss_Wedge", 5, "Out_W", toward="+y"))
    mirror_features("Mirror_OtherSide", SIDE, ["Boss_FirstBar", "Boss_SecondBar", "Boss_Wedge"])
    slot = SK("Sketch_CrankSlot", SIDE, XZ(a=(44.3, 0), b=(44.3, -0.65), p=(42.25, 0), q=(46.35, 0), r=(46.35, -0.65), s=(42.25, -0.65)),
              {"Upper": cw("a", "p", "q"), "S1": ("line", "q", "r"), "Lower": cw("b", "r", "s"), "S2": ("line", "s", "p")},
              [("same_z", "O", "a"), ("same_x", "a", "b"), ("along_z", "S1"), ("along_z", "S2"), ("tangent", "Upper", "S1"), ("tangent", "Upper", "S2"), ("tangent", "S1", "Lower"), ("same_z", "a", "p"), ("same_z", "a", "q"), ("same_z", "b", "r")],
              {"Slot_X": ("x", "O", "a", 44.3), "Slot_L": ("z", "a", "b", 0.65), "Slot_R": ("rad", "Upper", 2.05)})
    done(extrude_named(d, "Sketch_CrankSlot", "Cut_CrankSlot", cut=True, through=True))
    print(plane_named(d, "Plane_Crown", CROSS, offset_mm=24, offset_name="Crown_X"))
    cz = 13.2 - 30
    k = lambda y: cz + math.sqrt(900 - (abs(y) - 5.9) ** 2)
    pt = dict(A0=(0, -106.8), A1=(5, -106.8), C1=(5.9, cz), C2=(-5.9, cz), a=(-4.2, k(4.2)), b=(4.2, k(4.2)), c=(7.5, k(7.5)), e=(7.5, 14.5), f=(-7.5, 14.5), g=(-7.5, k(7.5)), ML=(0, k(4.2)), MT=(0, 14.5))
    # the only construction line is the axis of the 120 round; the two halves are held alike by the middles of Level and Lid
    SK("Sketch_Crown", "Plane_Crown", {n: (24.0, v[0], v[1]) for n, v in pt.items()},
       {"Turn": ("c-line", "A0", "A1"), "Level": ("line", "a", "b"), "CrownL": ("arc", "C1", "b", "c", "cw"), "Side1": ("line", "c", "e"), "Lid": ("line", "e", "f"), "Side2": ("line", "f", "g"), "CrownR": ("arc", "C2", "g", "a", "cw"),
        "LevelMid": ("point", "ML"), "LidMid": ("point", "MT")},
       [("along_y", "Turn"), ("same_y", "O", "A0"), ("midpoint", "ML", "Level"), ("midpoint", "MT", "Lid"), ("same_y", "O", "ML"), ("same_y", "O", "MT"), ("along_y", "Level"), ("along_y", "Lid"), ("along_z", "Side1"), ("along_z", "Side2"),
        ("same_z", "C1", "C2"), ("equal", "CrownL", "CrownR")],
       {"CrownSide_R": ("rad", "CrownL", 30), "CrownHigh_Y": ("y", "O", "C1", 5.9), "CrownCentre_Z": ("z", "O", "C1", 16.8), "BoneFace_Y": ("y", "O", "b", 4.2), "CrownAxis_Z": ("z", "O", "A0", 106.8), "Out_Y": ("y", "O", "c", 7.5), "Lid_Z": ("z", "O", "e", 14.5), "Turn_L": ("len", "Turn", 5)})
    done(revolve_named(d, "Sketch_Crown", "Cut_Crown_R120_R30", cut=True, angle_deg=5, angle_name="Crown_Front", back_deg=5, back_name="Crown_Back"))
    done(fillet_named(d, "Fillet_FirstBarFoot", 0.75, near=[(15.2, 4.05, 0), (15.2, -4.05, 0)], radius_name="Foot_R"))
finish("HandleKey", (SMDB, "7075-T6 (SN)"),
       "Second bar's top is crowned: R120 along, R30 sideways, highest 24.0 from pin B and 5.9 each side of the middle, 0.05 lower beside the bones' inner face. After milling: marking blue on the bar, slide it in the bones' slot, push; "
       "the blue must rub off in the middle of each bar, not at an edge. If an edge shows, 3 or 4 light strokes of 600 paper on that edge only, then check again. A flat top still does not yield (u 0.95) but bears on its edge. Lock faces dry, no grease.",
       "Folding handle: sliding key, wedge for the folded lock in front, hook bar for the down lock behind")
