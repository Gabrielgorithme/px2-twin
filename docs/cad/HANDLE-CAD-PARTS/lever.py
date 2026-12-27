"""HandleLever: the thumb lever. Part origin = the lever's pin, on the face against the bone (y = 0); y grows towards the thumb, x runs along the pad."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE, ACROSS = plane_facing(d, "y"), plane_facing(d, "x")
T, LIP, FLOOR = 3.0, 5.8, 1.4                                      # arm, top of the lip, floor of the gutter
GX, GZ, BALL = 14.4, 7.7, 5.0                                      # the ball mill's corner: x, and z below the pin
at = lambda y, **k: {n: (v[0], y, v[1]) for n, v in k.items()}
yb = FLOOR + BALL
with quiet():
    globals_set(d, {"Arm_T": T, "GutterFloor_Y": FLOOR, "Ball_R": BALL})
    arm = SK("Sketch_Arm", SIDE, XZ(
        a=(2, 5.13), b=(16.54, -0.72), bc=(17.28, 1.13), c=(17.24, -0.85), e=(22.5, -0.85), ec=(22.4, -4.05), f=(25.58, -4.07), g=(24.37, -9.52), gc=(21.47, -8.15), h=(21.48, -11.35), i=(13.28, -11.35), ic=(13.3, -8.15), j=(10.1, -8.5),
        jc=(8.13, -8.88), k=(8.44, -6.91), l=(4.35, -6.26), lc=(4.08, -8.24), m=(2.35, -7.25), n=(0.93, -9.89), P=(-2.4, -8.1), o=(-6.2, -7.91), p=(-5.47, 0.53), D=(0, -8), X=(8, 0), R=(1.26, -0.37)),
        {"PinEnd": cw("O", "p", "a"), "ArmTop": ("line", "a", "b"), "Neck1": ccw("bc", "b", "c"), "PadTop": ("line", "c", "e"), "Corner1": cw("ec", "e", "f"), "PadRear": cw("R", "f", "g"), "Corner2": cw("gc", "g", "h"), "PadLow": ("line", "h", "i"),
         "Corner3": cw("ic", "i", "j"), "Neck2": ccw("jc", "j", "k"), "ArmLow": ("line", "k", "l"), "Neck3": ccw("lc", "l", "m"), "CrankFront": ("line", "m", "n"), "CrankEnd": cw("P", "n", "o"), "CrankRear": ("line", "o", "p"),
         "LeverPin": ("circle", "O", 6), "CrankPin": ("circle", "P", 4), "Down": ("c-line", "O", "D"), "CrankLine": ("c-line", "O", "P"), "Level": ("c-line", "O", "X")},
        [("along_z", "Down"), ("along_x", "Level"), ("along_x", "PadTop"), ("along_x", "PadLow"), ("equal", "Corner1", "Corner2"), ("equal", "Corner1", "Corner3"), ("equal", "Neck1", "Neck2"), ("equal", "Neck1", "Neck3"),
         ("tangent", "CrankFront", "PinEnd"), ("tangent", "ArmLow", "PinEnd")]
        + [("tangent", a, b) for a, b in (("PinEnd", "ArmTop"), ("ArmTop", "Neck1"), ("Neck1", "PadTop"), ("PadTop", "Corner1"), ("Corner1", "PadRear"), ("PadRear", "Corner2"), ("Corner2", "PadLow"), ("PadLow", "Corner3"), ("Corner3", "Neck2"),
           ("Neck2", "ArmLow"), ("ArmLow", "Neck3"), ("Neck3", "CrankFront"), ("CrankFront", "CrankEnd"), ("CrankEnd", "CrankRear"), ("CrankRear", "PinEnd"))],
        {"LeverPin_D": ("dia", "LeverPin", 6), "CrankPin_D": ("dia", "CrankPin", 4), "Crank_L": ("len", "CrankLine", 8.45), "Crank_A": ("angle", "Down", "CrankLine", 16.5), "Down_L": ("len", "Down", 8), "Level_L": ("len", "Level", 8),
         "PinEnd_R": ("rad", "PinEnd", 5.5), "CrankEnd_R": ("rad", "CrankEnd", 3.8), "ArmTop_A": ("angle", "Level", "ArmTop", 22), "ArmLow_A": ("angle", "Level", "ArmLow", 9), "Neck_R": ("rad", "Neck1", 2),
         "PadTop_Z": ("z", "O", "c", 0.85), "Pad_H": ("dist", "PadTop", "PadLow", 10.5), "PadCorner_R": ("rad", "Corner1", 3.2), "PadFront_X": ("x", "O", "ic", 13.3), "PadRearTop_X": ("x", "O", "ec", 22.4), "PadRearLow_X": ("x", "O", "gc", 21.5),
         "PadRear_R": ("rad", "PadRear", 25)})
    done(extrude_named(d, "Sketch_Arm", "Boss_Arm", "=Arm_T", "Arm_T", toward="+y"))
    # the lip the thumb pushes up: a strip along the pad's upper edge; the gutter below trims its lower side
    SK("Sketch_Lip", SIDE, XZ(a=(13.3, -0.85), b=(22.4, -0.85), bc=(22.4, -4.05), c=(25.6, -4.05), c2=(25.6, -4.1), e=(11.0, -4.1), ec=(11.0, -3.3), f=(10.28, -2.95), ac=(13.3, -4.05)),
       {"Top": ("line", "a", "b"), "Rear": cw("bc", "b", "c"), "RearEnd": ("line", "c", "c2"), "Low": ("line", "c2", "e"), "Tip": cw("ec", "e", "f"), "Front": cw("ac", "f", "a")},
       [("collinear", "Top", "PadTop"), ("coradial", "Rear", "PadRear"), ("same_z", "bc", "c"), ("along_z", "RearEnd"), ("equal", "Front", "Rear"), ("tangent", "Top", "Front"), ("along_x", "Low"), ("tangent", "Low", "Tip"), ("tangent", "Tip", "Front")],
       {"Lip_H": ("dist", "Top", "Low", 3.25), "Tip_R": ("rad", "Tip", 0.8), "LipFront_X": ("x", "O", "ac", 13.3)},
       refs={"PadTop": sketch_ref(d, arm, "PadTop"), "PadRear": sketch_ref(d, arm, "Corner1")})
    done(extrude_named(d, "Sketch_Lip", "Boss_Lip", LIP, "Lip_Y", toward="+y"))
    done(fillet_named(d, "Fillet_LipTop", 0.75, near=[(18, LIP, -0.85)], radius_name="LipTop_R"))
    # gutter: a ball mill R5 runs along the lip, turns the corner and runs down the front; the pocket between is flat. One section, three moves
    print(plane_named(d, "Plane_GutterCorner", ACROSS, offset_mm=GX, offset_name="GutterCorner_X"))
    SK("Sketch_GutterSide", "Plane_GutterCorner", {"C": (GX, yb, -GZ), "S": (GX, FLOOR, -GZ), "E": (GX, yb, -GZ + BALL), "E1": (GX, 9, -GZ + BALL), "L": (GX, FLOOR, -16), "L1": (GX, 9, -16)},
       {"Ball": ("arc", "C", "S", "E", "cw"), "Wall": ("line", "E", "E1"), "Open": ("line", "E1", "L1"), "Low": ("line", "L1", "L"), "Floor": ("line", "L", "S")},
       [("same_y", "C", "E"), ("along_y", "Wall"), ("along_z", "Open"), ("along_y", "Low"), ("tangent", "Floor", "Ball"), ("along_z", "Floor")],
       {"Ball_R": ("rad", "Ball", "=Ball_R"), "GutterFloor_Y": ("y", "O", "L", "=GutterFloor_Y"), "GutterCorner_Z": ("z", "O", "C", GZ), "Open_Y": ("y", "O", "E1", 9), "Low_Z": ("z", "O", "L", 16)})
    done(extrude_named(d, "Sketch_GutterSide", "Cut_GutterAlong", 14, "Along_L", cut=True, toward="+x"))
    SK("Sketch_GutterCorner", "Plane_GutterCorner", {"C": (GX, yb, -GZ), "S": (GX, FLOOR, -GZ), "E": (GX, yb, -GZ + BALL), "E1": (GX, 9, -GZ + BALL), "F": (GX, 9, -GZ)},
       {"Ball": ("arc", "C", "S", "E", "cw"), "Wall": ("line", "E", "E1"), "Lid": ("line", "E1", "F"), "Core": ("line", "F", "S"), "Turn": ("c-line", "S", "F")},
       [("same_y", "C", "E"), ("same_z", "C", "S"), ("along_y", "Wall"), ("along_z", "Lid"), ("along_y", "Core")],
       {"Ball_R": ("rad", "Ball", "=Ball_R"), "GutterFloor_Y": ("y", "O", "S", "=GutterFloor_Y"), "GutterCorner_Z": ("z", "O", "C", GZ), "Open_Y": ("y", "O", "E1", 9)})
    done(revolve_named(d, "Sketch_GutterCorner", "Cut_GutterCorner", cut=True))
    print(plane_named(d, "Plane_GutterDown", plane_facing(d, "z"), offset_mm=GZ, offset_name="GutterCorner_Z", flip=True))
    SK("Sketch_GutterDown", "Plane_GutterDown", {"C": (GX, yb, -GZ), "S": (GX, FLOOR, -GZ), "E": (GX - BALL, yb, -GZ), "E1": (GX - BALL, 9, -GZ), "F": (GX, 9, -GZ)},
       {"Ball": ("arc", "C", "S", "E", "cw"), "Wall": ("line", "E", "E1"), "Lid": ("line", "E1", "F"), "Core": ("line", "F", "S")},
       [("same_y", "C", "E"), ("same_x", "C", "S"), ("along_y", "Wall"), ("along_x", "Lid"), ("along_y", "Core")],
       {"Ball_R": ("rad", "Ball", "=Ball_R"), "GutterFloor_Y": ("y", "O", "S", "=GutterFloor_Y"), "GutterCorner_X": ("x", "O", "C", GX), "Open_Y": ("y", "O", "E1", 9)})
    done(extrude_named(d, "Sketch_GutterDown", "Cut_GutterDown", 14, "Down_L", cut=True, toward="-z"))
    # four grooves for the skin: 2 mm ball mill, 0.5 deep, 2.2 apart along the gutter's section
    for i, (x1, y, z) in enumerate(((22.0, 1.9, 10.2), (22.9, 1.9, 8.0), (23.1, 2.2, 6.05), (23.1, 3.35, 4.4)), 1):
        x0, n = 14.8, "Groove%d" % i
        print(plane_named(d, "Plane_" + n, SIDE, offset_mm=y, offset_name="Ball_Y"))
        SK("Sketch_" + n, "Plane_" + n, at(y, p=(x0 - 1, -z), c0=(x0, -z), a=(x0, 1 - z), b=(x1, 1 - z), c1=(x1, -z), q=(x1 + 1, -z)),
           {"Start": cw("c0", "p", "a"), "Side": ("line", "a", "b"), "End": cw("c1", "b", "q"), "Axis": ("line", "q", "p"), "Turn": ("c-line", "p", "q")},
           [("along_x", "Side"), ("along_x", "Axis"), ("same_x", "c0", "a"), ("coincident", "c0", "Axis"), ("coincident", "c1", "Axis"), ("same_x", "c1", "b")],
           {"Ball_R": ("rad", "Start", 1), "Groove_L": ("len", "Side", round(x1 - x0, 2)), "Start_X": ("x", "O", "c0", x0), "Groove_Z": ("z", "O", "c0", z)})
        done(revolve_named(d, "Sketch_" + n, "Cut_" + n, cut=True))
finish("HandleLever", (SMDB, "7075-T6 (SN)"),
       "Break all outside edges 0.45 by hand (the thumb lies on them). Gutter: ball mill 10 mm; four grooves: ball mill 2 mm, 0.5 deep. Lift the pad to unlock. Springs 20 % stiffer than first drawn: about 20 N at the pad with the key home, 30 N pulled out (assumed).",
       "Folding handle: thumb lever that pulls the key; pivots on a 6 mm pin, 4 mm crank pin in the key's slot")
