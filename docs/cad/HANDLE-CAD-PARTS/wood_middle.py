"""HandleWoodMiddle: the walnut between the two bones. Part origin = top of the grip line (HandleLayout: Grip_X, HandHeight_Z), z up along the grip line, x square to it to the front, y = 0 the bow's mid-plane."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE = plane_facing(d, "y")
c6, s6 = math.cos(math.radians(6)), math.sin(math.radians(6))
PB = (-36.75, -15.85)                                              # pin B
K = lambda u, v: (PB[0] + u * c6 - v * s6, PB[1] + u * s6 + v * c6)      # the key's own line, 6 degrees up in this view
pinb = "pin B from the four pivots (HandleLayout)"
with quiet():
    pl = SK("Sketch_Places", SIDE, XZ(N=(2.5, .5), P=(20.5, 13.1), F=(-22.8, -7.2), T=(-.55, -15), G=(114.75, -73.6), B=(183.75, -68.7)), {"NoseEnd": ("point", "N"), "PlateCorner": ("point", "P"), "FrontCentre": ("point", "F"), "BackTop": ("point", "T"), "ToeCentre": ("point", "G"), "BackCentre": ("point", "B")}, [],
            {"NoseEnd_X": ("x", "O", "N", 2.5), "NoseEnd_Z": ("z", "O", "N", .5), "PlateCorner_X": ("x", "O", "P", 20.5), "PlateCorner_Z": ("z", "O", "P", 13.1), "Front1_X": ("x", "O", "F", 22.8), "Front1_Z": ("z", "O", "F", 7.2), "Front3_X": ("x", "O", "G", 114.75), "Front3_Z": ("z", "O", "G", 73.6), "Back2_X": ("x", "O", "B", 183.75), "Back2_Z": ("z", "O", "B", 68.7), "BackTop_X": ("x", "O", "T", .55), "BackTop_Z": ("z", "O", "T", 15)})
    out = SK("Sketch_Outline", SIDE, XZ(s=(2.5, .47), n1=(.17, .25), nc=(-.1, 2.84), n2=(-.9, 5.31), t1=(19.1, 11.9), rc=(20.5, 13.1), t2=(21.8, 12.35), t3=(25.5, 14), t4=(33.43, 14), kc=(33.43, 11), f0=(36.28, 11.92), c1=(-22.8, -7.2), j1=(37.77, -20.6),
                                      c2=(211.2, -59.1), j2=(35.5, -85.5), c3=(114.8, -73.6), f3=(50.35, -121.3), tc=(48.2, -122.9), b1=(47.5, -125.5), b2=(5.2, -114.4), bc=(7, -107.6), k1=(.05, -106.7), k2=(-1.75, -93.8),
                                      c4=(183.8, -68.7), k3=(-1.13, -39.5), c5=(-48.1, -32), k4=(-.79, -27.3), c6=(19.8, -25.2), k5=(-.87, -24.3), k6=(-.55, -15), W=(0, -113), H=(20, 14), H2=(20, -113), H3=(20, .47)),
       {"NoseLow": ("line", "s", "n1"), "Nose": cw("nc", "n1", "n2"), "Top1": ("line", "n2", "t1"), "PlateCorner": ccw("rc", "t1", "t2"), "Slope": ("line", "t2", "t3"), "Top2": ("line", "t3", "t4"), "TopCorner": cw("kc", "t4", "f0"),
        "Front1": cw("c1", "f0", "j1"), "Front2": ccw("c2", "j1", "j2"), "Front3": ccw("c3", "j2", "f3"), "Toe": cw("tc", "f3", "b1"), "Butt": ("line", "b1", "b2"), "Heel": cw("bc", "b2", "k1"), "Back3": ("line", "k1", "k2"), "Back2": cw("c4", "k2", "k3"),
        "Back1": ccw("c5", "k3", "k4"), "WebRound": cw("c6", "k4", "k5"), "Back0": ("line", "k5", "k6"), "InRoom": ("line", "k6", "s")},
       [("along_x", "Top2"), ("coincident", "s", "PN"), ("coincident", "rc", "PP"), ("coincident", "c1", "PF"), ("coincident", "k6", "PT"), ("coincident", "c3", "PG"), ("coincident", "c4", "PB")] + [("tangent", a, b) for a, b in (("NoseLow", "Nose"), ("Nose", "Top1"), ("Top2", "TopCorner"), ("TopCorner", "Front1"), ("Front1", "Front2"), ("Front2", "Front3"), ("Front3", "Toe"), ("Toe", "Butt"), ("Butt", "Heel"), ("Heel", "Back3"), ("Back3", "Back2"), ("Back2", "Back1"), ("Back1", "WebRound"), ("WebRound", "Back0"))],
       {"NoseLow_A": ("angle", "Top2", "NoseLow", 6), "Nose_R": ("rad", "Nose", 2.6), "Nose_X": ("x", "O", "nc", .1), "Top1_A": ("angle", "Top2", "Top1", 162), "PlateCorner_R": ("rad", "PlateCorner", 1.6), "Slope_A": ("angle", "Top2", "Slope", 156), "Slope_X": ("x", "O", "t3", 25.5), "Top2_Z": ("z", "O", "t4", 14), "Corner_R": ("rad", "TopCorner", 3), "Front1_R": ("rad", "Front1", 62.1), 
        "Front2_R": ("rad", "Front2", 177.7), "Front3_R": ("rad", "Front3", 80.1), "Toe_R": ("rad", "Toe", 2.7), "Butt_A": ("angle", "Top2", "Butt", 14.75), "Butt_Z": ("dist", "Butt", "O", 109.3), "Heel_R": ("rad", "Heel", 9),
        "WebRound_R": ("rad", "WebRound", 20), "Back1_R": ("rad", "Back1", 47.5), "Back1_Z": ("z", "O", "k4", 27.3), "Back2_R": ("rad", "Back2", 187.2), "Back2End_Z": ("z", "O", "k3", 39.5), "Back3_Z": ("z", "O", "k2", 93.8)},
       refs={"PN": sketch_ref(d, pl, "N"), "PP": sketch_ref(d, pl, "P"), "PF": sketch_ref(d, pl, "F"), "PT": sketch_ref(d, pl, "T"), "PG": sketch_ref(d, pl, "G"), "PB": sketch_ref(d, pl, "B")}, why={"Butt_A": "the butt's line of the solved grip"})
    done(extrude_named(d, "Sketch_Outline", "Boss_Wood", 4.15, "Half_T", toward="+y", back_mm=4.15, back_name="Half_T_Back"))
    # room of the key: its rod, the eye with the crank pin from home to 5.4 pulled, the front spring under the nose
    R = 4.25
    SK("Sketch_KeyRoom", SIDE, XZ(PB=PB, L=(PB[0] + 30, PB[1]), a=(-4.5, K(33, -2.45)[1]), b=K(44.3 - math.sqrt(R * R - 2.45 ** 2), -2.45), H=K(44.3, 0), e1=K(44.3, -R), e2=K(49.7, -R), P=K(49.7, 0), e3=K(49.7, R), e4=K(44.05, R), cc=K(44.05, R + 3), e5=K(41.05, R + 3), e6=K(41.05, 12.1), e7=(-4.5, K(33, 12.1)[1])),
       {"KeyLine": ("c-line", "PB", "P"), "Level": ("c-line", "PB", "L"), "RodLow": ("line", "a", "b"), "EyeHome": ccw("H", "b", "e1"), "EyeLow": ("line", "e1", "e2"), "EyeOut": ccw("P", "e2", "e3"), "EyeTop": ("line", "e3", "e4"), "Corner": cw("cc", "e4", "e5"),
        "SpringStop": ("line", "e5", "e6"), "UnderNose": ("line", "e6", "e7"), "Open": ("line", "e7", "a")},
       [("along_x", "Level"), ("coincident", "H", "KeyLine"), ("parallel", "RodLow", "KeyLine"), ("parallel", "EyeLow", "KeyLine"), ("perpendicular", "SpringStop", "KeyLine"), ("collinear", "UnderNose", "NoseLow"), ("along_z", "Open"), ("equal", "EyeHome", "EyeOut"),
        ("tangent", "EyeHome", "EyeLow"), ("tangent", "EyeLow", "EyeOut"), ("tangent", "EyeOut", "EyeTop"), ("parallel", "EyeTop", "KeyLine"), ("tangent", "EyeTop", "Corner"), ("tangent", "Corner", "SpringStop")],
       {"PinB_X": ("x", "O", "PB", 36.75), "PinB_Z": ("z", "O", "PB", 15.85), "Key_A": ("angle", "Level", "KeyLine", 6), "CrankPin_U": ("len", "KeyLine", 49.7), "Travel": ("dist", "H", "P", 5.4), "EyeRoom_R": ("rad", "EyeHome", R), "RodRoom": ("dist", "RodLow", "KeyLine", 2.45), "SpringStop_U": ("dist", "SpringStop", "H", 3.25),
        "Corner_R": ("rad", "Corner", 3), "Level_L": ("len", "Level", 30), "Open_X": ("x", "O", "a", 4.5)}, refs={"NoseLow": sketch_ref(d, out, "NoseLow")}, why={"PinB_X": pinb, "PinB_Z": pinb})
    done(extrude_named(d, "Sketch_KeyRoom", "Cut_KeyRoom", cut=True, through=True))
    SK("Sketch_SpringRoom", SIDE, XZ(PB=PB, L=(PB[0] + 30, PB[1]), E=K(64.1, 0), a=K(49.7, -2.3), b=K(64.1, -2.3), c=K(64.1, 3.1), e=K(49.7, 3.1)),
       {"KeyLine": ("c-line", "PB", "E"), "Level": ("c-line", "PB", "L"), "Low": ("line", "a", "b"), "End": ("line", "b", "c"), "Top": ("line", "c", "e"), "InRoom": ("line", "e", "a")},
       [("along_x", "Level"), ("parallel", "Low", "KeyLine"), ("parallel", "Top", "KeyLine"), ("perpendicular", "End", "KeyLine"), ("perpendicular", "InRoom", "KeyLine"), ("coincident", "E", "End")],
       {"PinB_X": ("x", "O", "PB", 36.75), "PinB_Z": ("z", "O", "PB", 15.85), "Key_A": ("angle", "Level", "KeyLine", 6), "SpringEnd_U": ("len", "KeyLine", 64.1), "Low_V": ("dist", "Low", "KeyLine", 2.3), "SpringRoom_H": ("dist", "Low", "Top", 5.4), "SpringRoom_L": ("dist", "InRoom", "End", 14.4), "Level_L": ("len", "Level", 30)},
       why={"PinB_X": pinb, "PinB_Z": pinb})
    done(extrude_named(d, "Sketch_SpringRoom", "Cut_SpringRoom", cut=True, through=True))
    done(fillet_named(d, "Fillet_SpringRoomEnd", 1.1, near=[(*[K(64.1, v)[0]], 0, K(64.1, v)[1]) for v in (-2.3, 3.1)], radius_name="Corner_R"))
    SK("Sketch_Holes", SIDE, XZ(P1=(19, -30), P2=(18, -56), P3=(18, -90), PV=(9.2, -3.05)), {"Spacer1": ("circle", "P1", 10.3), "Spacer2": ("circle", "P2", 10.3), "Spacer3": ("circle", "P3", 10.3), "LeverPin": ("circle", "PV", 6.4)},
       [("same_x", "P2", "P3"), ("equal", "Spacer1", "Spacer2"), ("equal", "Spacer1", "Spacer3")],
       {"SpacerHole_D": ("dia", "Spacer1", 10.3), "LeverPinHole_D": ("dia", "LeverPin", 6.4), "Screw1_X": ("x", "O", "P1", 19), "Screw1_Z": ("z", "O", "P1", 30), "Screw2_X": ("x", "O", "P2", 18), "Screw2_Z": ("z", "O", "P2", 56), "Screw3_Z": ("z", "O", "P3", 90),
        "LeverPin_X": ("x", "O", "PV", 9.2), "LeverPin_Z": ("z", "O", "PV", 3.05)})
    done(extrude_named(d, "Sketch_Holes", "Cut_Holes", cut=True, through=True))
    r = dict(a=(14.8, -37), b=(22, -37), c=(22, -49), e=(14.8, -49), f=(13.6, -63), g=(21.2, -63), h=(21.2, -83), i=(13.6, -83))
    SK("Sketch_Windows", SIDE, XZ(**r), {"Top1": ("line", "a", "b"), "Front1": ("line", "b", "c"), "Low1": ("line", "c", "e"), "Back1": ("line", "e", "a"), "Top2": ("line", "f", "g"), "Front2": ("line", "g", "h"), "Low2": ("line", "h", "i"), "Back2": ("line", "i", "f")},
       [("along_x", x) for x in ("Top1", "Low1", "Top2", "Low2")] + [("along_z", x) for x in ("Front1", "Back1", "Front2", "Back2")],
       {"Win1_X": ("x", "O", "a", 14.8), "Win1_Z": ("z", "O", "a", 37), "Win1_W": ("len", "Top1", 7.2), "Win1_H": ("len", "Back1", 12), "Win2_X": ("x", "O", "f", 13.6), "Win2_Z": ("z", "O", "f", 63), "Win2_W": ("len", "Top2", 7.6), "Win2_H": ("len", "Back2", 20)})
    done(extrude_named(d, "Sketch_Windows", "Cut_Windows", cut=True, through=True))
    done(fillet_named(d, "Fillet_Windows", 3, near=[(p[0], 0, p[1]) for p in r.values()], radius_name="Window_R"))
    tb = dict(a=(14.1, -97), b=(27.3, -97), c=(40.45, -119.7), e=(7.6, -111))
    toe = SK("Sketch_ToeWindow", SIDE, XZ(**tb), {"Top": ("line", "a", "b"), "Front": ("line", "b", "c"), "Low": ("line", "c", "e"), "Back": ("line", "e", "a")},
       [("along_x", "Top"), ("parallel", "Low", "Butt")],
       {"Toe_X": ("x", "O", "a", 14.1), "Toe_Z": ("z", "O", "a", 97), "Toe_W": ("len", "Top", 13.2), "Front_A": ("angle", "Top", "Front", 120), "Back_A": ("angle", "Top", "Back", 115), "Wall": ("dist", "Low", "Butt", 3.25)}, refs={"Butt": sketch_ref(d, out, "Butt")})
    done(extrude_named(d, "Sketch_ToeWindow", "Cut_ToeWindow", cut=True, through=True))
    done(fillet_named(d, "Fillet_ToeWindow", 3, near=[(x, 0, z) for x, z in ((14.1, -97), (27.3, -97), (40.82, -120.41), (7.3, -111.59))], radius_name="Window_R"))
finish("HandleWoodMiddle", (SMDB, "Teak"), "Walnut (drawn with Teak, 630 kg/m3: no walnut in the material lists), grain along the grip, 8.3 thick. Leave 0.5 on front, back and butt, glue between the bones and take it down flush with them.",
       "Folding handle: walnut between the two bones, with the rooms of key and springs")
