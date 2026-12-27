"""HandleBowPiece: carries pins A0 and B0 behind the bow. x = 0 is the face on the bow, x grows to the rear; z = 0 the row of the three M6, z up along the face; y = 0 the bow's mid-plane."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE, FACE = plane_facing(d, "y"), plane_facing(d, "x")
Ax, Az, Bx, Bz = 19.6, -18.06, 33.69, -15.57
TOP = 7.1
pin_why = "place of the pin on the bow, from the four pivots (HandleLayout)"
with quiet():
    plate = SK("Sketch_Plate", SIDE, XZ(a=(0, TOP), b=(0, -16.7), c=(5.5, -16.7), cc=(5.5, -13.7), e=(8.5, -13.7), f=(8.5, -12.9), fc=(12.5, -12.9), g=(9.25, -10.55), h=(12, -6.7), i=(12, TOP), V=(12, -10)),
       {"BowFace": ("line", "a", "b"), "Low": ("line", "b", "c"), "FootEdge": ccw("cc", "c", "e"), "Foot": ("line", "e", "f"), "RampRound": cw("fc", "f", "g"), "Ramp": ("line", "g", "h"), "Rear": ("line", "h", "i"), "Top": ("line", "i", "a")},
       [("same_x", "O", "a"), ("along_z", "BowFace"), ("along_x", "Low"), ("along_z", "Foot"), ("along_z", "Rear"), ("along_x", "Top"), ("tangent", "Low", "FootEdge"), ("tangent", "FootEdge", "Foot"), ("tangent", "Foot", "RampRound"), ("tangent", "RampRound", "Ramp")],
       {"PlateTop_Z": ("z", "O", "a", TOP), "PlateLow_Z": ("z", "O", "b", 16.7), "Foot_T": ("x", "O", "f", 8.5), "Plate_T": ("x", "O", "h", 12), "FootEdge_R": ("rad", "FootEdge", 3), "Ramp_R": ("rad", "RampRound", 4), "Ramp_A": ("angle", "Rear", "Ramp", 144.5), "RampEnd_Z": ("z", "O", "h", 6.7)})
    done(extrude_named(d, "Sketch_Plate", "Boss_Plate", 23.3, "Half_W", toward="+y", back_mm=23.3, back_name="Half_W_Back"))
    # one side, then mirrored: the lower corner taken off, and room for the wider part of the bow under the upper corner
    SK("Sketch_PlateCorner", FACE, {"a": (0, 23.3, -9.0), "b": (0, 23.3, -17.5), "c": (0, 16.95, -17.5), "e": (0, 16.95, -16.7), "ec": (0, 16.95, -11.7), "f": (0, 21.4, -13.95), "g": (0, 22.76, -11.25), "gc": (0, 18.3, -9.0)},
       {"Side": ("line", "a", "b"), "Out": ("line", "b", "c"), "In": ("line", "c", "e"), "LowRound": ("arc", "ec", "e", "f", "ccw"), "Taper": ("line", "f", "g"), "SideRound": ("arc", "gc", "g", "a", "ccw")},
       [("along_z", "Side"), ("along_y", "Out"), ("same_y", "e", "ec"), ("same_z", "a", "gc"), ("tangent", "LowRound", "Taper"), ("tangent", "Taper", "SideRound"), ("equal", "LowRound", "SideRound"), ("along_z", "In")],
       {"Half_W": ("y", "O", "a", 23.3), "PlateLow_Z": ("z", "O", "e", 16.7), "Corner_R": ("rad", "LowRound", 5), "Out_Z": ("z", "O", "b", 17.5), "LowRound_Y": ("y", "O", "ec", 16.95), "SideRound_Z": ("z", "O", "gc", 9)})
    done(extrude_named(d, "Sketch_PlateCorner", "Cut_PlateCorner", cut=True, through=True))
    print(plane_named(d, "Plane_BowStep", SIDE, offset_mm=20.5, offset_name="BowStep_Y"))
    Y = lambda **k: {n: (v[0], 20.5, v[1]) for n, v in k.items()}
    SK("Sketch_BowStep", "Plane_BowStep", Y(a=(-1, 2.3), b=(2.2, 1.43), bc=(2.36, 2.6), c=(3.05, 1.65), rc=(-1.69, 8.95), e=(6.8, 7.05), f=(6.8, 8), g=(-1, 8)),
       {"Low": ("line", "a", "b"), "Inside": ccw("bc", "b", "c"), "Free": ccw("rc", "c", "e"), "Up": ("line", "e", "f"), "Lid": ("line", "f", "g"), "Front": ("line", "g", "a")},
       [("tangent", "Low", "Inside"), ("tangent", "Inside", "Free"), ("along_z", "Up"), ("along_x", "Lid"), ("along_z", "Front")],
       {"Inside_R": ("rad", "Inside", 1.2), "Free_R": ("rad", "Free", 8.7), "Free_Z": ("z", "O", "rc", 8.95), "Low_A": ("angle", "Front", "Low", 105), "Low_Z": ("z", "O", "a", 2.3), "Front_X": ("x", "O", "a", 1), "Open_X": ("x", "O", "e", 6.8), "Lid_Z": ("z", "O", "f", 8), "FreeEnd_Z": ("z", "O", "e", 7.05)})
    done(extrude_named(d, "Sketch_BowStep", "Cut_BowStep", 4, "Out_L", cut=True, toward="+y"))
    mirror_features("Mirror_OtherSide", SIDE, ["Cut_PlateCorner", "Cut_BowStep"])
    piv = SK("Sketch_Pivots", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz)), {"PinA0": ("point", "A"), "PinB0": ("point", "B")}, [],
             {"PinA0_X": ("x", "O", "A", Ax), "PinA0_Z": ("z", "O", "A", -Az), "PinB0_X": ("x", "O", "B", Bx), "PinB0_Z": ("z", "O", "B", -Bz)}, why={"PinA0_Z": pin_why, "PinB0_X": pin_why, "PinB0_Z": pin_why})
    PIV = {"PA": sketch_ref(d, piv, "A"), "PB": sketch_ref(d, piv, "B")}
    SK("Sketch_Ears", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz), s=(8.6, TOP), b1=(37.29, -8.99), b2=(37.34, -22.12), rc=(36.44, -20.8), r2=(36.3, -22.39), hc=(34.69, -31.5), h2=(30.2, -23.41), kc=(29.2, -22.0), k2=(29.45, -23.71),
                                 a1=(20.52, -24.9), a2=(16.57, -24.26), n=(0.73, -16.7), t=(0.73, TOP)),
       {"Top": ("line", "t", "s"), "Slope": ("line", "s", "b1"), "EarB": cw("B", "b1", "b2"), "Tip1": cw("rc", "b2", "r2"), "BoneRoom": ccw("hc", "r2", "h2"), "Tip2": cw("kc", "h2", "k2"), "Low1": ("line", "k2", "a1"), "EarA": cw("A", "a1", "a2"),
        "Low2": ("line", "a2", "n"), "InPlate": ("line", "n", "t")},
       [("coincident", "A", "PA"), ("coincident", "B", "PB"), ("collinear", "Top", "PlateTop"), ("along_z", "InPlate")] + [("tangent", a, b) for a, b in (("Slope", "EarB"), ("EarB", "Tip1"), ("Tip1", "BoneRoom"), ("BoneRoom", "Tip2"), ("Tip2", "Low1"), ("Low1", "EarA"), ("EarA", "Low2"))],
       {"Top_X": ("x", "O", "s", 8.6), "EarA_R": ("rad", "EarA", 6.9), "EarB_R": ("rad", "EarB", 7.5),
        "BoneRoom_R": ("rad", "BoneRoom", 9.25), "BoneRoom_X": ("x", "B", "hc", 1), "BoneRoom_Z": ("z", "B", "hc", 15.95), "Tip1_R": ("rad", "Tip1", 1.6), "Tip2_R": ("rad", "Tip2", 1.75), "Low1_A": ("angle", "Top", "Low1", 7.5), "Low2_A": ("angle", "Top", "Low2", 25.5),
        "InPlate_Z": ("z", "O", "n", 16.7)},
       refs={**PIV, "PlateTop": sketch_ref(d, plate, "Top")})
    done(extrude_named(d, "Sketch_Ears", "Boss_Ears", 9.2, "Out_Y", toward="+y", back_mm=9.2, back_name="Out_Y_Back"))
    SK("Sketch_SeatBlock", SIDE, XZ(a=(2.15, -16.7), b=(0, -21.2), c=(14, -26.1), e=(14, -16.7)),
       {"Notch": ("line", "a", "b"), "Low": ("line", "b", "c"), "Rear": ("line", "c", "e"), "InEars": ("line", "e", "a")},
       [("same_x", "O", "b"), ("along_z", "Rear"), ("along_x", "InEars")],
       {"Low_Z": ("z", "O", "b", 21.15), "Notch_X": ("x", "O", "a", 2.15), "Notch_Z": ("z", "O", "a", 16.7), "Rear_X": ("x", "O", "c", 14), "Low_A": ("angle", "Rear", "Low", 70.5)})
    done(extrude_named(d, "Sketch_SeatBlock", "Boss_SeatBlock", 4, "Half_W", toward="+y", back_mm=4, back_name="Half_W_Back"))
    # room of the short link: 0.3 and 0.5 mm round its end; the front wall is the seat its side lands on
    f = math.radians(15.25)
    w = (-math.sin(f), -math.cos(f))                               # down along the seat
    nrm = (-math.cos(f), math.sin(f))                              # from the pin to the seat
    C2 = (Ax - nrm[0] * .5, Az - nrm[1] * .5)
    foot = (Ax + nrm[0] * 6.7, Az + nrm[1] * 6.7)
    pt = lambda b, k: (b[0] + w[0] * k, b[1] + w[1] * k)
    SK("Sketch_Pocket", SIDE, XZ(A=(Ax, Az), C=C2, F=foot, s1=pt(foot, 2.03), s2=pt(foot, 22), x1=(45, pt(foot, 22)[1]), x2=(45, -20.95), t1=(22.9, -11.57), j=(18.7, -11.12)),
       {"SeatNormal": ("c-line", "C", "F"), "Seat": ("line", "s1", "s2"), "Low": ("line", "s2", "x1"), "Out": ("line", "x1", "x2"), "Roof": ("line", "x2", "t1"), "End": ccw("C", "t1", "j"), "EndFront": ccw("A", "j", "s1")},
       [("coincident", "A", "PA"), ("coincident", "A", "SeatNormal"), ("perpendicular", "SeatNormal", "Seat"), ("coincident", "F", "Seat"), ("along_x", "Low"), ("along_z", "Out"), ("tangent", "Roof", "End")],
       {"SeatToPin": ("dist", "Seat", "A", 6.7), "End_R": ("rad", "End", 7.2), "EndFront_R": ("rad", "EndFront", 7), "EndShift": ("dist", "A", "C", 0.5), "Seat_A": ("angle", "Out", "Seat", 15.25), "Roof_A": ("angle", "Out", "Roof", 113), "Out_X": ("x", "O", "x1", 45), "Low_Z": ("z", "O", "x1", 40)},
       refs={"PA": PIV["PA"]}, why={"Seat_A": "side of the folded short link, from the four pivots"})
    done(extrude_named(d, "Sketch_Pocket", "Cut_Pocket", 4.2, "Half_W", cut=True, toward="+y", back_mm=4.2, back_name="Half_W_Back"))
    # the pocket's end wall runs into the ears with a round; the ears' foot on the plate
    top = (C2[0] - 7.2 * math.sin(math.radians(-10)), C2[1] + 7.2 * math.cos(math.radians(-10)))
    a = math.radians(150)
    arc7, seat = (Ax + 7 * math.cos(a), Az + 7 * math.sin(a)), pt(foot, 3)
    done(fillet_named(d, "Fillet_PocketEnd", 1.5, near=[(q[0], y, q[1]) for q in (top, arc7, seat) for y in (4.2, -4.2)], radius_name="End_R"))
    rr = (12.5 - 4 * math.cos(math.radians(17)), -12.9 + 4 * math.sin(math.radians(17)))
    done(fillet_named(d, "Fillet_EarFoot", 3, near=[(q[0], y, q[1]) for q in ((12, -3), (10.664, -8.572), rr, (8.5, -13.3), (5.5 + 3 * math.sin(math.pi / 4), -13.7 - 3 * math.sin(math.pi / 4))) for y in (9.2, -9.2)], radius_name="Foot_R", tangent=False))
    # the ears' sides are milled flat below the plate's foot: the round stops there, the long links swing past
    print(plane_named(d, "Plane_EarSide", SIDE, offset_mm=9.2, offset_name="EarSide_Y"))
    E = lambda **k: {n: (v[0], 9.2, v[1]) for n, v in k.items()}
    SK("Sketch_EarSide", "Plane_EarSide", E(a=(1, -16.7), b=(5.5, -16.7), cc=(5.5, -13.7), c=(8, -15.36), e=(12, -16.5), f=(12, -20), g=(1, -20)),
       {"Low": ("line", "a", "b"), "FootEdge": ccw("cc", "b", "c"), "Stop": ("line", "c", "e"), "Rear": ("line", "e", "f"), "Under": ("line", "f", "g"), "Front": ("line", "g", "a")},
       [("collinear", "Low", "PLow"), ("tangent", "Low", "FootEdge"), ("concentric", "FootEdge", "PEdge"), ("along_z", "Rear"), ("along_x", "Under"), ("along_z", "Front")],
       {"Stop_X": ("x", "O", "c", 8), "Stop_A": ("angle", "Rear", "Stop", 106), "Rear_X": ("x", "O", "e", 12), "Under_Z": ("z", "O", "g", 20), "Front_X": ("x", "O", "a", 1)},
       refs={"PLow": sketch_ref(d, plate, "Low"), "PEdge": sketch_ref(d, plate, "FootEdge")})
    done(extrude_named(d, "Sketch_EarSide", "Cut_EarSide", 5, "Out_L", cut=True, toward="+y"))
    mirror_features("Mirror_EarSide", SIDE, ["Cut_EarSide"])
    done(fillet_named(d, "Fillet_Notch", 0.6, near=[(1.882, 0, -17.254)], radius_name="Notch_R"))
    SK("Sketch_M6", FACE, {"L": (0, 15, 0), "R": (0, -15, 0)}, {"Mid": ("circle", "O", 6.6), "Left": ("circle", "L", 6.6), "Right": ("circle", "R", 6.6)},
       [("same_z", "O", "L"), ("same_z", "O", "R"), ("equal", "Mid", "Left"), ("equal", "Mid", "Right")],
       {"M6_D": ("dia", "Mid", 6.6), "M6_Y": ("y", "O", "L", 15), "M6_Y2": ("y", "O", "R", 15)})
    done(extrude_named(d, "Sketch_M6", "Cut_M6_Through", 40, "Through_L", cut=True, toward="+x"))
    print(plane_named(d, "Plane_M6Head", FACE, offset_mm=8, offset_name="HeadSeat_X"))
    SK("Sketch_M6Head", "Plane_M6Head", {"M": (8, 0, 0), "L": (8, 15, 0), "R": (8, -15, 0)}, {"Mid": ("circle", "M", 11), "Left": ("circle", "L", 11), "Right": ("circle", "R", 11)},
       [("same_y", "O", "M"), ("same_z", "O", "M"), ("same_z", "O", "L"), ("same_z", "O", "R"), ("equal", "Mid", "Left"), ("equal", "Mid", "Right")],
       {"Head_D": ("dia", "Mid", 11), "M6_Y": ("y", "O", "L", 15), "M6_Y2": ("y", "O", "R", 15)})
    done(extrude_named(d, "Sketch_M6Head", "Cut_M6_Heads", 40, "Out_L", cut=True, toward="+x"))
    done(fillet_named(d, "Fillet_HeadSeat", 0.5, near=[(8, 5.5, 0), (8, 20.5, 0), (8, -9.5, 0)], radius_name="Seat_R"))
    SK("Sketch_Pins", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz)), {"PinA": ("circle", "A", 8), "PinB": ("circle", "B", 8)}, [("coincident", "A", "PA"), ("coincident", "B", "PB"), ("equal", "PinA", "PinB")], {"Pin_D": ("dia", "PinA", 8)},
       refs=PIV)
    done(extrude_named(d, "Sketch_Pins", "Cut_Pins", cut=True, through=True))
finish("HandleBowPiece", (SMDB, "7075-T6 (SN)"),
       "Block 50 x 45 x 35. M6 head seats: end mill with R0.5 corner, take the sharp lower edge off the screw heads (0.3 mm). Seat in the pocket: filed to fit so that the folded short link lands flat.",
       "Folding handle: piece behind the bow with the ears for pins A0 and B0 and the seat of the folded short link")
