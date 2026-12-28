"""HandleBowPiece, a fresh tree in the same file: HANDLE-EASY-MILL's piece (easy.py BOW). x = 0 is the face on the bow, 23.227 degrees off upright as his bow body's rear face, x grows to the rear; z = 0 the row of the three M6, z up along the face; y = 0 the bow's mid-plane.
The two pin places are the solved ones seen from the real face (the old tree had them seen from a face at 23.00)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())
d = begin("HandleBowPiece")
SIDE, FACE = plane_facing(d, "y"), plane_facing(d, "x")
Ax, Az, Bx, Bz = 19.59, -18.14, 33.70, -15.71
TOP, LOW, T, W = 7.1, -16.7, 10.0, 20.3
pin_why = "solved place of the pin, seen from the bow's real face at 23.227 degrees"
turns = "the 8 mm pin turns here: 8.02 to 8.03, milled round with the real dowel as gauge"
with quiet():
    empty(d)
    plate = SK("Sketch_Plate", SIDE, XZ(a=(0, TOP), b=(0, LOW), c=(T, LOW), e=(T, TOP)),
       {"BowFace": ("line", "a", "b"), "Low": ("line", "b", "c"), "Rear": ("line", "c", "e"), "Top": ("line", "e", "a")},
       [("same_x", "O", "a"), ("along_z", "BowFace"), ("along_z", "Rear"), ("along_x", "Low"), ("along_x", "Top")],
       {"Plate_T": ("x", "O", "c", T), "PlateTop_Z": ("z", "O", "a", TOP), "PlateLow_Z": ("z", "O", "b", -LOW)})
    done(extrude_named(d, "Sketch_Plate", "Boss_Plate", W, "Half_W", toward="+y", back_mm=W, back_name="Half_W_Back"))
    piv = SK("Sketch_Pivots", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz)), {"PinA0": ("point", "A"), "PinB0": ("point", "B")}, [],
             {"PinA0_X": ("x", "O", "A", Ax), "PinA0_Z": ("z", "O", "A", -Az), "PinB0_X": ("x", "O", "B", Bx), "PinB0_Z": ("z", "O", "B", -Bz)}, why={k: pin_why for k in ("PinA0_X", "PinA0_Z", "PinB0_X", "PinB0_Z")})
    PIV = {"PA": sketch_ref(d, piv, "A"), "PB": sketch_ref(d, piv, "B")}
    SK("Sketch_Ears", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz), s=(T, TOP), b1=(37.53, -9.26), b2=(37.316, -22.271), rc=(36.421, -20.947), r2=(36.275, -22.537), hc=(34.629, -31.64), h2=(30.171, -23.532), kc=(29.177, -22.118), k2=(29.42, -23.829),
                                 a1=(20.485, -24.984), a2=(16.544, -24.331), n=(0.75, -16.55), t=(0.75, TOP)),
       {"Top": ("line", "t", "s"), "Slope": ("line", "s", "b1"), "EarB": cw("B", "b1", "b2"), "Tip1": cw("rc", "b2", "r2"), "BoneRoom": ccw("hc", "r2", "h2"), "Tip2": cw("kc", "h2", "k2"), "Low1": ("line", "k2", "a1"), "EarA": cw("A", "a1", "a2"),
        "Low2": ("line", "a2", "n"), "InPlate": ("line", "n", "t")},
       [("coincident", "A", "PA"), ("coincident", "B", "PB"), ("collinear", "Top", "PlateTop"), ("along_z", "InPlate")] + chain("Slope", "EarB", "Tip1", "BoneRoom", "Tip2", "Low1", "EarA", "Low2"),
       {"Top_X": ("x", "O", "s", T), "InPlate_Z": ("z", "O", "n", 16.55), "EarA_R": ("rad", "EarA", 6.9), "EarB_R": ("rad", "EarB", 7.5), "BoneRoom_R": ("rad", "BoneRoom", 9.25), "BoneRoom_X": ("x", "B", "hc", .95), "BoneRoom_Z": ("z", "B", "hc", 15.95),
        "Tip1_R": ("rad", "Tip1", 1.6), "Tip2_R": ("rad", "Tip2", 1.75), "Low1_A": ("angle", "Top", "Low1", 7.3), "Low2_A": ("angle", "Top", "Low2", 26.2)},
       refs={**PIV, "PlateTop": sketch_ref(d, plate, "Top")}, why={k: "low side of the ears past the grip's halves, turned with the bow's face" for k in ("Low1_A", "Low2_A")})
    done(extrude_named(d, "Sketch_Ears", "Boss_Ears", 9.2, "Out_Y", toward="+y", back_mm=9.2, back_name="Out_Y_Back"))
    # the nose: its rear side is the seat of the folded short link, cut in one clamping with the two pin holes
    f = math.radians(15.49)
    ax, up = (math.cos(f), -math.sin(f)), (math.sin(f), math.cos(f))
    sl = lambda s, o=0.0: (Ax + up[0] * s - ax[0] * (6.7 + o), Az + up[1] * s - ax[1] * (6.7 + o))
    tip, u1 = sl(-13.3), sl(-3)
    foot = sl(0)
    lo = math.atan2(tip[1] + 21.3, tip[0] - .3)
    turn = math.pi / 2 - f - lo                                    # between the low side and the seat, as directions
    back = .5 / math.tan((math.pi - turn) / 2)
    n1 = (tip[0] - back * math.cos(lo), tip[1] - back * math.sin(lo))
    nc = (n1[0] - .5 * math.sin(lo), n1[1] + .5 * math.cos(lo))
    n2 = sl(-13.3 + back)
    SK("Sketch_Nose", SIDE, XZ(A=(Ax, Az), F=foot, a=(.3, -14), b=(.3, -21.3), n1=n1, nc=nc, n2=n2, T=tip, c=u1, e=(u1[0], -14)),
       {"SeatNormal": ("c-line", "A", "F"), "ToSeat": ("c-line", "F", "c"), "Front": ("line", "a", "b"), "Low": ("line", "b", "n1"), "TipRound": ccw("nc", "n1", "n2"), "Seat": ("line", "n2", "c"), "InEars": ("line", "c", "e"), "InPlate": ("line", "e", "a"), "TipA": ("c-line", "n1", "T"), "TipB": ("c-line", "T", "n2")},
       [("coincident", "A", "PA"), ("perpendicular", "SeatNormal", "Seat"), ("collinear", "ToSeat", "Seat"), ("along_z", "Front"), ("along_z", "InEars"), ("along_x", "InPlate"), ("tangent", "Low", "TipRound"), ("tangent", "TipRound", "Seat"), ("collinear", "TipA", "Low"), ("collinear", "TipB", "Seat")],
       {"SeatToPin": ("len", "SeatNormal", 6.7), "Seat_A": ("angle", "Front", "Seat", 15.5), "SeatLow_L": ("dist", "T", "SeatNormal", 13.3), "SeatIn_L": ("len", "ToSeat", 3), "Front_X": ("x", "O", "a", .3), "InPlate_Z": ("z", "O", "a", 14), "NoseLow_Z": ("z", "O", "b", 21.3), "Tip_R": ("rad", "TipRound", .5)},
       refs={"PA": PIV["PA"]})
    done(extrude_named(d, "Sketch_Nose", "Boss_Nose", 2.9, "Half_W", toward="+y", back_mm=2.9, back_name="Half_W_Back"))
    # the cutter's corner where the low edge of ears and plate stands on the nose's sides; then R3 upright at the ears' feet
    zl = lambda x: -16.55 - (x - .75) * (24.331 - 16.55) / (16.544 - .75)
    done(fillet_named(d, "Fillet_NoseFoot", 1.0, near=[(6, s * 2.9, zl(6)) for s in (1, -1)] + [(.7, s * 2.9, LOW) for s in (1, -1)], radius_name="NoseFoot_R", tangent=False))
    done(fillet_named(d, "Fillet_EarFoot", 3, near=[(T, s * 9.2, -5) for s in (1, -1)], radius_name="Foot_R", tangent=False))
    # room for the short link: square to the plate, flat floor, open below and behind
    print(plane_named(d, "Plane_SlotFloor", FACE, offset_mm=11, offset_name="SlotFloor_X"))
    zt = -10.3
    SK("Sketch_Slot", "Plane_SlotFloor", {n: (11, *v) for n, v in dict(a=(-4.2, -45), b=(-4.2, zt - 2.1), bc=(-2.1, zt - 2.1), c=(-2.1, zt), e=(2.1, zt), ec=(2.1, zt - 2.1), f=(4.2, zt - 2.1), g=(4.2, -45), M=(0, -45)).items()},
       {"Right": ("line", "a", "b"), "CornerR": ("arc", "bc", "b", "c", "cw"), "Top": ("line", "c", "e"), "CornerL": ("arc", "ec", "e", "f", "cw"), "Left": ("line", "f", "g"), "Open": ("line", "g", "a"), "OpenMid": ("point", "M")},
       [("along_z", "Right"), ("along_z", "Left"), ("along_y", "Top"), ("along_y", "Open"), ("equal", "CornerR", "CornerL"), ("midpoint", "M", "Open"), ("same_y", "O", "M")] + chain("Right", "CornerR", "Top", "CornerL", "Left"),
       {"Slot_W": ("dist", "Right", "Left", 8.4), "SlotTop_Z": ("z", "O", "c", -zt), "SlotTop_R": ("rad", "CornerR", 2.1), "Open_Z": ("z", "O", "a", 45)})
    done(extrude_named(d, "Sketch_Slot", "Cut_Slot", 45, "Out_L", cut=True, toward="+x"))
    done(fillet_named(d, "Fillet_SlotFloor", 1.0, near=[(11, 0, zt), (11, 4.2, -16), (11, -4.2, -16)], radius_name="Floor_R"))
    SK("Sketch_M6", FACE, {"L": (0, 15, 0), "R": (0, -15, 0)}, {"Mid": ("circle", "O", 6.6), "Left": ("circle", "L", 6.6), "Right": ("circle", "R", 6.6)},
       [("same_z", "O", "L"), ("same_z", "O", "R"), ("equal", "Mid", "Left"), ("equal", "Mid", "Right")],
       {"M6_D": ("dia", "Mid", 6.6), "M6_Y": ("y", "O", "L", 15), "M6_Y2": ("y", "O", "R", 15)})
    done(extrude_named(d, "Sketch_M6", "Cut_M6_Through", 40, "Through_L", cut=True, toward="+x"))
    print(plane_named(d, "Plane_M6Head", FACE, offset_mm=T, offset_name="HeadSeat_X"))
    SK("Sketch_M6Head", "Plane_M6Head", {"M": (T, 0, 0), "L": (T, 15, 0), "R": (T, -15, 0)}, {"Mid": ("circle", "M", 11), "Left": ("circle", "L", 11), "Right": ("circle", "R", 11)},
       [("same_y", "O", "M"), ("same_z", "O", "M"), ("same_z", "O", "L"), ("same_z", "O", "R"), ("equal", "Mid", "Left"), ("equal", "Mid", "Right")],
       {"Head_D": ("dia", "Mid", 11), "M6_Y": ("y", "O", "L", 15), "M6_Y2": ("y", "O", "R", 15)})
    done(extrude_named(d, "Sketch_M6Head", "Cut_M6_Heads", 40, "Out_L", cut=True, toward="+x"))
    done(fillet_named(d, "Fillet_HeadSeat", 0.5, near=[(T, 5.5, 0)], radius_name="Seat_R"))
    SK("Sketch_Pins", SIDE, XZ(A=(Ax, Az), B=(Bx, Bz)), {"PinA": ("circle", "A", 8.02), "PinB": ("circle", "B", 8.02)}, [("coincident", "A", "PA"), ("coincident", "B", "PB"), ("equal", "PinA", "PinB")], {"Pin_D": ("dia", "PinA", 8.02)},
       refs=PIV, why={"Pin_D": turns})
    done(extrude_named(d, "Sketch_Pins", "Cut_Pins", cut=True, through=True))
    save(d, "Three clampings: rear, one side, other side. Seat (rear side of the nose) and both pin holes in the same clamping. Pin holes 8.02 to 8.03: the pins turn here. Slot 8.4 wide, 30 deep: a long 4 mm cutter; clearance only, up to 0.15 wider a side at the mouth is fine. "
            "Take the sharp lower edge off the middle M6 head (0.3 mm). Folded, only the nose stops the short link: fit the link's flat, not the seat.")
