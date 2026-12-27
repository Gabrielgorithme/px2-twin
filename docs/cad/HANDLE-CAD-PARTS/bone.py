"""HandleBoneRight and HandleBoneLeft: the metal sides of the grip, from the two pins into the toe. Frame of HandleWoodMiddle; inside face at |y| 4.2, plate face 9.2.
state["bone_side"]: -1 the right one (-y), 1 the left one (+y): the same tree mirrored by its signs, plus the thumb lever's pocket, the crank pin's window and the screws' head seats.
state["stop"] = name of a feature after which the script stops with the part left open (rehearsal)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/grip_loft.py").read())


class Stop(Exception):
    pass


def step(r):
    done(r)
    if r.get("feature") == state.get("stop"):
        raise Stop(r["feature"])


def AT(y, **k):
    """rough places in the side view on the plane |y|, on this bone's side"""
    y = abs(y) * SD
    return {n: (v[0], y, v[1]) for n, v in k.items()}


SD = state.get("bone_side", -1)
OUT_, IN_ = ("+y", "-y") if SD > 0 else ("-y", "+y")
state["loft"] = True                                              # no STL out of SolidWorks for this shape: step_out.py, step_stl.py
d = new_part()
SIDE = plane_facing(d, "y")
c6, s6 = math.cos(math.radians(6)), math.sin(math.radians(6))
PA, PB = (-53.01, -18.80), (-36.73, -15.83)                        # pins A and B
K = lambda u, v: (PB[0] + u * c6 - v * s6, PB[1] + u * s6 + v * c6)      # the key's own line, 6 degrees up in this view
piv = "pin A / pin B: the solved pivots (HandleLayout), kept to 0.01"
with quiet():
    half_grip(SD)
    # butt
    butt = SK("Sketch_Butt", SIDE, XZ(a=(-15, -109.05), b=(75, -132.8), c=(75, -145), e=(-15, -145)), {"Butt": ("line", "a", "b"), "End1": ("line", "b", "c"), "Low": ("line", "c", "e"), "End2": ("line", "e", "a")},
              [("along_x", "Low"), ("along_z", "End1"), ("along_z", "End2")], {"Butt_A": ("angle", "Low", "Butt", 14.75), "Butt_Z": ("dist", "Butt", "O", 109.3), "Back_X": ("x", "O", "a", 15), "Front_X": ("x", "O", "b", 75), "Low_Z": ("z", "O", "c", 145)}, why={"Butt_A": "the butt's line of the solved grip"})
    step(extrude_named(d, "Sketch_Butt", "Cut_Butt", cut=True, through=True))
    step(butt_round(heel=10.0 if SD > 0 else 11.0))
    # inside face
    SK("Sketch_Inside", SIDE, XZ(a=(-60, 30), b=(75, 30), c=(75, -140), e=(-60, -140)), {"T": ("line", "a", "b"), "F": ("line", "b", "c"), "L": ("line", "c", "e"), "B": ("line", "e", "a")}, [("along_x", "T"), ("along_x", "L"), ("along_z", "F"), ("along_z", "B")],
       {"Top_Z": ("z", "O", "a", 30), "Low_Z": ("z", "O", "c", 140), "Back_X": ("x", "O", "a", 60), "Front_X": ("x", "O", "c", 75)})
    step(extrude_named(d, "Sketch_Inside", "Cut_Inside", 4.2, "Inside_Y", cut=True, toward=OUT_))
    plane_named(d, "Plane_Inside", SIDE, offset_mm=4.2, flip=SD < 0, offset_name="Inside_Y")
    plane_named(d, "Plane_Outside", SIDE, offset_mm=9.2, flip=SD < 0, offset_name="Outside_Y")
    pl = SK("Sketch_Places", SIDE, XZ(PA=PA, PB=PB, L=(PB[0] + 30, PB[1]), E=K(60, 0), PV=(9.2, -3.05), b2=(-141.2, -33.85), b4=(-3.95, -95.15), f1=(61.25, -46.15), f3=(81.6, -72.35)),
            {"PinA": ("point", "PA"), "KeyLine": ("c-line", "PB", "E"), "Level": ("c-line", "PB", "L"), "LeverPin": ("point", "PV"), "Back2": ("point", "b2"), "Back4": ("point", "b4"), "Front1": ("point", "f1"), "Front3": ("point", "f3")}, [("along_x", "Level")],
            {"PinA_X": ("x", "O", "PA", 53.01), "PinA_Z": ("z", "O", "PA", 18.8), "PinB_X": ("x", "O", "PB", 36.73), "PinB_Z": ("z", "O", "PB", 15.83), "Key_A": ("angle", "Level", "KeyLine", 6), "Level_L": ("len", "Level", 30), "Key_L": ("len", "KeyLine", 60), "LeverPin_X": ("x", "O", "PV", 9.2), "LeverPin_Z": ("z", "O", "PV", 3.05),
             "Back2_X": ("x", "O", "b2", 141.2), "Back2_Z": ("z", "O", "b2", 33.85), "Back4_X": ("x", "O", "b4", 3.95), "Back4_Z": ("z", "O", "b4", 95.15), "Front1_X": ("x", "O", "f1", 61.25), "Front1_Z": ("z", "O", "f1", 46.15), "Front3_X": ("x", "O", "f3", 81.6), "Front3_Z": ("z", "O", "f3", 72.35)},
            why={k: piv for k in ("PinA_X", "PinB_X", "PinB_Z")})
    REF = lambda *n: {"P" + k: sketch_ref(d, pl, v) for k, v in zip(n[::2], n[1::2])}
    # neck: round the two pins, into the grip
    nk = SK("Sketch_Neck", "Plane_Inside", AT(-4.2, A=PA, B=PB, a=(-56.47, -27), b=(-43.7, -27), c=(-36, -26.4), e=(-33.45, -25.9), f=(-14.71, -19.94), W=(-11.35, -30.4), g=(-.37, -30), h=(14, -30), i=(14, 14), j=(-36.15, -2.29), C=(-35.08, -5.61), k=(-38.17, -3.97), N=(-41.35, -2.48), l=(-40.37, -5.84), m=(-55.54, -10.27)),
            {"Flat": ("line", "a", "b"), "HullLow": ("line", "b", "c"), "LobeB": ccw("B", "c", "e"), "WebLine": ("line", "e", "f"), "Web": cw("W", "f", "g"), "In1": ("line", "g", "h"), "In2": ("line", "h", "i"), "Top1": ("line", "i", "j"), "NeckCorner": ccw("C", "j", "k"), "NotchLow": cw("N", "k", "l"), "HullTop": ("line", "l", "m"), "LobeA": ccw("A", "m", "a")},
            [("coincident", "A", "PA"), ("coincident", "B", "PB"), ("along_x", "Flat"), ("along_x", "In1"), ("along_z", "In2")] + [("tangent", *x) for x in (("HullLow", "LobeB"), ("LobeB", "WebLine"), ("WebLine", "Web"), ("Top1", "NeckCorner"), ("NeckCorner", "NotchLow"), ("NotchLow", "HullTop"), ("HullTop", "LobeA"), ("HullTop", "LobeB"))],
            {"LobeA_R": ("rad", "LobeA", 8.9), "LobeB_R": ("rad", "LobeB", 10.6), "Flat_Z": ("z", "O", "a", 27), "Flat_X": ("x", "O", "b", 43.7), "Web_R": ("rad", "Web", 11), "Web_X": ("x", "O", "W", 11.35), "Web_Z": ("z", "O", "W", 30.4), "In_Z": ("z", "O", "g", 30), "In_X": ("x", "O", "h", 14), "Top_A": ("angle", "Flat", "Top1", 18), "Top_D": ("dist", "Top1", "O", 9),
             "NeckCorner_R": ("rad", "NeckCorner", 3.5), "NotchLow_R": ("rad", "NotchLow", 3.5), "NotchLow_X": ("x", "O", "N", 41.35)}, refs={"PA": sketch_ref(d, pl, "PA"), "PB": sketch_ref(d, pl, "PB")})
    step(extrude_named(d, "Sketch_Neck", "Boss_Neck", 5, "Plate_T", toward=OUT_))
    # hand edges round the web of the thumb
    for n, r, y in (("Fillet_WebOutside", 2.5, 9.2), ("Fillet_WebInside", 1.5, 4.2)):
        step(fillet_named(d, n, r, near=[(-24, y * SD, -25.9 + (33.45 - 24) * math.tan(math.radians(17.67)))], radius_name="Web_R"))
    # top, under the bow body
    SK("Sketch_Top", SIDE, XZ(a=(-60, -10.03), b=(-7.09, 7.16), S=(-5.22, 1.45), c=(-4.95, 7.45), e=(1.75, 7.15), R=(1.95, 11.15), f=(3.2, 7.35), g=(30, 16.05), Q=(31.55, 11.3), h=(35.1, 14.8), i=(46, 3.9), j=(46, 45), k=(-60, 45)),
       {"Top1": ("line", "a", "b"), "Step1": cw("S", "b", "c"), "Step": ("line", "c", "e"), "Step2": ccw("R", "e", "f"), "Top2": ("line", "f", "g"), "Corner": cw("Q", "g", "h"), "Exit": ("line", "h", "i"), "F": ("line", "i", "j"), "Over": ("line", "j", "k"), "Bk": ("line", "k", "a")},
       [("collinear", "Top1", "NTop"), ("parallel", "Top2", "Top1"), ("along_x", "Over"), ("along_z", "F"), ("along_z", "Bk")] + [("tangent", *x) for x in (("Top1", "Step1"), ("Step1", "Step"), ("Step", "Step2"), ("Step2", "Top2"), ("Top2", "Corner"), ("Corner", "Exit"))],
       {"Step1_R": ("rad", "Step1", 6), "Step_A": ("angle", "Over", "Step", 2.5), "Step_X": ("x", "O", "c", 4.95), "Step2_R": ("rad", "Step2", 4), "Top2_D": ("dist", "Top2", "O", 5.5), "Corner_R": ("rad", "Corner", 5), "Exit_A": ("angle", "F", "Exit", 45), "Exit_X": ("x", "O", "i", 46), "Exit_Z": ("z", "O", "i", 3.9), "Over_Z": ("z", "O", "j", 45), "Back_X": ("x", "O", "a", 60)},
       refs={"NTop": sketch_ref(d, nk, "Top1")})
    step(extrude_named(d, "Sketch_Top", "Cut_Top", cut=True, through=True))
    # the walnut's two fields: plate face at 9.2, with a deeper middle that holds the wood
    bf = SK("Sketch_BackField", "Plane_Outside", AT(-9.2, a=(-2.3, 22), b=(9.15, -1.8), c=(12.2, -43.95), e=(11.28, -94.7), f=(-5, -110.3), g=(-65, -110.3), h=(-65, 22), c1=(-43.85, -13.1), c2=(-141.2, -33.85), c3=(542.6, -78.9), c4=(-3.95, -95.15)),
            {"Border1": cw("c1", "a", "b"), "Border2": cw("c2", "b", "c"), "Border3": ccw("c3", "c", "e"), "Border4": cw("c4", "e", "f"), "Low": ("line", "f", "g"), "Bk": ("line", "g", "h"), "Over": ("line", "h", "a")},
            [("coincident", "c2", "P2"), ("coincident", "c4", "P4"), ("along_x", "Low"), ("along_x", "Over"), ("along_z", "Bk"), ("tangent", "Border1", "Border2"), ("tangent", "Border2", "Border3"), ("tangent", "Border3", "Border4"), ("tangent", "Border4", "Low")],
            {"Border1_R": ("rad", "Border1", 54), "Border1_Z": ("z", "O", "b", 1.8), "Border2_R": ("rad", "Border2", 153.7), "Border3_R": ("rad", "Border3", 530), "Border4_R": ("rad", "Border4", 15.2), "Over_Z": ("z", "O", "a", 22), "Back_X": ("x", "O", "h", 65)}, refs=REF("2", "b2", "4", "b4"))
    step(extrude_named(d, "Sketch_BackField", "Cut_BackField", 25, "Out_L", cut=True, toward=OUT_))
    ff = SK("Sketch_FrontField", "Plane_Outside", AT(-9.2, a=(42.15, -15.9), b=(26.3, -38.5), c=(25.2, -81.7), e=(49.1, -119.3), f=(75, -119.3), g=(75, -15.9), c1=(61.25, -46.15), c2=(138.3, -62.9), c3=(81.6, -72.35)),
            {"Border1": ccw("c1", "a", "b"), "Border2": ccw("c2", "b", "c"), "Border3": ccw("c3", "c", "e"), "Low": ("line", "e", "f"), "Fr": ("line", "f", "g"), "Over": ("line", "g", "a")},
            [("coincident", "c1", "P1"), ("coincident", "c3", "P3"), ("along_x", "Low"), ("along_x", "Over"), ("along_z", "Fr"), ("tangent", "Border1", "Border2"), ("tangent", "Border2", "Border3")],
            {"Border1_R": ("rad", "Border1", 35.8), "Border2_R": ("rad", "Border2", 114.6), "Border3_R": ("rad", "Border3", 57.1), "Over_Z": ("z", "O", "a", 15.9), "Low_Z": ("z", "O", "e", 119.3), "Front_X": ("x", "O", "f", 75)}, refs=REF("1", "f1", "3", "f3"))
    step(extrude_named(d, "Sketch_FrontField", "Cut_FrontField", 25, "Out_L", cut=True, toward=OUT_))
    # key: slots of its two bars, through the plate, 0.05 wider than the bars on each side so that the key slides
    k1, k2 = [K(*p) for p in ((8.7, -3.55), (21.3, -3.55), (21.3, 3.55), (8.7, 3.55))], [K(*p) for p in ((19.5, 7.55), (37.1, 7.55), (37.1, 13.25), (19.5, 13.25))]
    SK("Sketch_KeySlots", "Plane_Inside", AT(-4.2, **{"a%d" % i: p for i, p in enumerate(k1)}, **{"b%d" % i: p for i, p in enumerate(k2)}),
       {**{n + str(k): ("line", "%s%d" % (k, i), "%s%d" % (k, (i + 1) % 4)) for k in "ab" for i, n in enumerate(("Low", "Front", "Top", "Rear"))}},
       [("parallel", n + k, "PKey") for n in ("Low", "Top") for k in "ab"] + [("perpendicular", n + k, "PKey") for n in ("Front", "Rear") for k in "ab"],
       {"Slot1Rear_U": ("dist", "PB", "Reara", 8.7), "Slot1_L": ("dist", "Reara", "Fronta", 12.6), "Slot1Low_V": ("dist", "PB", "Lowa", 3.55), "Slot1_H": ("dist", "Lowa", "Topa", 7.1), "Slot2Rear_U": ("dist", "PB", "Rearb", 19.5), "Slot2_L": ("dist", "Rearb", "Frontb", 17.6), "Slot2Low_V": ("dist", "PB", "Lowb", 7.55), "Slot2_H": ("dist", "Lowb", "Topb", 5.7)},
       refs={"PB": sketch_ref(d, pl, "PB"), "PKey": sketch_ref(d, pl, "KeyLine")})
    step(extrude_named(d, "Sketch_KeySlots", "Cut_KeySlots", 8, "Clear_L", cut=True, toward=OUT_))
    mid = lambda p: (p[0], 6.7 * SD, p[1])
    step(fillet_named(d, "Fillet_KeySlots", 2, near=[mid(p) for p in (*k1, k2[1], k2[2])], radius_name="Slot_R", tangent=False))
    step(fillet_named(d, "Fillet_Slot2Rear", 1.5, near=[mid(p) for p in (k2[0], k2[3])], radius_name="SlotRear_R", tangent=False))
    low = [K(15, -3.55), K(28, 7.55)]
    step(fillet_named(d, "Fillet_SlotEdges", 1, near=[(p[0], 4.2 * SD, p[1]) for p in low] + [(low[0][0], 9.2 * SD, low[0][1])], radius_name="Edge_R"))
    # pins
    SK("Sketch_Pins", "Plane_Inside", AT(-4.2, PA=PA, PB=PB, PV=(9.2, -3.05)), {"PinA": ("circle", "PA", 8), "PinB": ("circle", "PB", 8), "LeverPin": ("circle", "PV", 6)}, [("equal", "PinA", "PinB"), ("coincident", "PA", "QA"), ("coincident", "PB", "QB"), ("coincident", "PV", "QV")],
       {"Pin_D": ("dia", "PinA", 8), "LeverPin_D": ("dia", "LeverPin", 6)}, refs={"QA": sketch_ref(d, pl, "PA"), "QB": sketch_ref(d, pl, "PB"), "QV": sketch_ref(d, pl, "PV")})
    step(extrude_named(d, "Sketch_Pins", "Cut_Pins", 5, "Plate_T", cut=True, toward=OUT_))
    sc = SK("Sketch_Screws", "Plane_Inside", AT(-4.2, P1=(19, -30), P2=(18, -56), P3=(18, -90)), {"Screw1": ("circle", "P1", 5), "Screw2": ("circle", "P2", 5), "Screw3": ("circle", "P3", 5)}, [("same_x", "P2", "P3"), ("equal", "Screw1", "Screw2"), ("equal", "Screw1", "Screw3")],
       {"Screw_D": ("dia", "Screw1", 5 if SD > 0 else 4.2), "Screw1_X": ("x", "O", "P1", 19), "Screw1_Z": ("z", "O", "P1", 30), "Screw2_X": ("x", "O", "P2", 18), "Screw2_Z": ("z", "O", "P2", 56), "Screw3_Z": ("z", "O", "P3", 90)})
    if SD < 0:
        step(extrude_named(d, "Sketch_Screws", "Cut_ScrewTaps", 7, "Tap_L", cut=True, toward=OUT_))
    else:
        step(extrude_named(d, "Sketch_Screws", "Cut_ScrewHoles", 5, "Plate_T", cut=True, toward=OUT_))
        SK("Sketch_HeadSeats", "Plane_Outside", AT(9.2, P1=(19, -30), P2=(18, -56), P3=(18, -90)), {"Seat1": ("circle", "P1", 9.1), "Seat2": ("circle", "P2", 9.1), "Seat3": ("circle", "P3", 9.1)}, [("equal", "Seat1", "Seat2"), ("equal", "Seat1", "Seat3")] + [("coincident", "P%d" % k, "Q%d" % k) for k in (1, 2, 3)],
           {"Seat_D": ("dia", "Seat1", 9.1)}, refs={"Q%d" % k: sketch_ref(d, sc, "P%d" % k) for k in (1, 2, 3)})
        step(extrude_named(d, "Sketch_HeadSeats", "Cut_HeadSeats", 25, "Out_L", cut=True, toward=OUT_))
    # deeper middle of the two fields, 3 below the plate face: the wood's hold
    SK("Sketch_BackDeep", "Plane_Outside", AT(-9.2, a=(1.35, -27.5), b=(.85, -41.5), c=(.8, -91.95), e=(2.8, -105.5), f=(7.2, -105.5), g=(11.28, -94.7), h=(12.2, -43.95), i=(12.37, -27.5), c1=(-59.65, -32.25), c2=(167, -66.8), c3=(542.6, -78.9), c4=(-3.95, -95.15), b2=(-141.2, -33.85)),
       {"Rim1": cw("c1", "a", "b"), "Rim2": ccw("c2", "b", "c"), "Rim3": ("line", "c", "e"), "Low": ("line", "e", "f"), "In4": ccw("c4", "f", "g"), "In3": cw("c3", "g", "h"), "In2": ccw("b2", "h", "i"), "Top": ("line", "i", "a")},
       [("along_x", "Low"), ("along_x", "Top"), ("tangent", "Rim1", "Rim2"), ("tangent", "Rim2", "Rim3"), ("coincident", "c4", "Pc4"), ("coincident", "b2", "Pb2"), ("coincident", "g", "Pg"), ("coincident", "h", "Ph"), ("equal", "In3", "B3")],
       {"Rim1_R": ("rad", "Rim1", 61.2), "Rim1_Z": ("z", "O", "b", 41.5), "Rim2_R": ("rad", "Rim2", 168.1), "Rim2_X": ("x", "O", "c2", 167), "Rim2_Z": ("z", "O", "c2", 66.8), "Rim3_Z": ("z", "O", "c", 91.95), "Top_Z": ("z", "O", "a", 27.5), "Low_Z": ("z", "O", "e", 105.5)},
       refs={"Pc4": sketch_ref(d, bf, "c4"), "Pb2": sketch_ref(d, bf, "c2"), "Pg": sketch_ref(d, bf, "e"), "Ph": sketch_ref(d, bf, "c"), "B3": sketch_ref(d, bf, "Border3")})
    step(extrude_named(d, "Sketch_BackDeep", "Cut_BackDeep", 3, "Deep_T", cut=True, toward=IN_))
    SK("Sketch_FrontDeep", "Plane_Outside", AT(-9.2, a=(34.54, -27.6), b=(32.4, -38.8), c=(32.5, -82.85), e=(37.14, -103), f=(33.42, -103), g=(25.2, -81.7), h=(26.3, -38.5), i=(30.63, -27.6), c1=(98.8, -45.55), c2=(243.6, -60.3), c3=(117.8, -73.75), f1=(61.25, -46.15), f2=(138.3, -62.9), f3=(81.6, -72.35)),
       {"Rim1": ccw("c1", "a", "b"), "Rim2": ccw("c2", "b", "c"), "Rim3": ccw("c3", "c", "e"), "Low": ("line", "e", "f"), "In3": cw("f3", "f", "g"), "In2": cw("f2", "g", "h"), "In1": cw("f1", "h", "i"), "Top": ("line", "i", "a")},
       [("along_x", "Low"), ("along_x", "Top"), ("tangent", "Rim1", "Rim2"), ("tangent", "Rim2", "Rim3"), ("coincident", "f1", "P1"), ("coincident", "f3", "P3"), ("coincident", "g", "Pg"), ("coincident", "h", "Ph"), ("equal", "In2", "B2")],
       {"Rim1_R": ("rad", "Rim1", 66.7), "Rim1_Z": ("z", "O", "b", 38.8), "Rim2_R": ("rad", "Rim2", 212.3), "Rim2_X": ("x", "O", "c2", 243.6), "Rim2_Z": ("z", "O", "c2", 60.3), "Rim3_Z": ("z", "O", "c", 82.85), "Rim3_R": ("rad", "Rim3", 85.8), "Top_Z": ("z", "O", "a", 27.6), "Low_Z": ("z", "O", "e", 103)},
       refs={"P1": sketch_ref(d, ff, "c1"), "P3": sketch_ref(d, ff, "c3"), "Pg": sketch_ref(d, ff, "c"), "Ph": sketch_ref(d, ff, "b"), "B2": sketch_ref(d, ff, "Border2")})
    step(extrude_named(d, "Sketch_FrontDeep", "Cut_FrontDeep", 3, "Deep_T", cut=True, toward=IN_))
    ed = [x for _, x in find_edges(d) if x["curve"] == "line" and abs(abs(x.get("dir", (0, 0, 0))[1]) - 1) < 1e-6 and abs(abs(x["mid"][1]) * 1e3 - 7.7) < .01 and (x["mid"][2] > -.0277 or x["mid"][2] < -.1029)]
    print(len(ed), "corners of the deeper fields")
    step(fillet_named(d, "Fillet_DeepCorners", 1.6, near=[[v * 1e3 for v in x["mid"]] for x in ed], radius_name="Corner_R", tangent=False))
    # room of the frame's side plates while the handle turns: their lower edge, and the hole-like ends where the cutter passes their sharp corners
    plane_named(d, "Plane_PlatePocket", SIDE, offset_mm=7, flip=SD < 0, offset_name="Pocket_Y")
    pp = SK("Sketch_PlatePocket", "Plane_PlatePocket", AT(-7, a=(-31.9, 35), b=(-31.9, -4.25), c1=(-30.4, -4.25), c=(-31.05, -5.6), H=(-31.6, -7), e=(-30.1, -7.05), f=(-30.6, -9.8), c2=(-29.1, -9.9), g=(-27.85, -10.7), M=(-26.7, -11.3), h=(-27.22, -10.13), i=(62, 31.05), j=(62, 35)),
            {"Rear": ("line", "a", "b"), "Turn1": ccw("c1", "b", "c"), "Hump": cw("H", "c", "e"), "Wall": ("line", "e", "f"), "Corner": ccw("c2", "f", "g"), "Lip": cw("M", "g", "h"), "PlateEdge": ("line", "h", "i"), "Fr": ("line", "i", "j"), "Over": ("line", "j", "a")},
            [("along_z", "Rear"), ("along_z", "Fr"), ("along_x", "Over")] + [("tangent", *x) for x in (("Rear", "Turn1"), ("Turn1", "Hump"), ("Hump", "Wall"), ("Wall", "Corner"), ("Corner", "Lip"), ("Lip", "PlateEdge"))],
            {"Rear_X": ("x", "O", "b", 31.9), "Turn1_R": ("rad", "Turn1", 1.5), "Turn1_Z": ("z", "O", "c1", 4.25), "Hump_R": ("rad", "Hump", 1.5), "Hump_Z": ("z", "O", "H", 7), "Corner_R": ("rad", "Corner", 1.5), "Corner_X": ("x", "O", "c2", 29.1), "Corner_Z": ("z", "O", "c2", 9.9), "Lip_R": ("rad", "Lip", 1.3), "PlateEdge_A": ("angle", "Fr", "PlateEdge", 114.8), "PlateEdge_D": ("dist", "PlateEdge", "O", 2.2), "Front_X": ("x", "O", "i", 62), "Over_Z": ("z", "O", "j", 35)},
            why={"PlateEdge_A": "lower edge of the frame's side plates at the down stop"})
    step(extrude_named(d, "Sketch_PlatePocket", "Cut_PlatePocket", 4, "Pocket_T", cut=True, toward=OUT_))
    step(fillet_named(d, "Fillet_PocketFloor", .75, near=[(4, 7 * SD, 2.2 / math.cos(math.radians(24.8)) + 4 * math.tan(math.radians(24.8)))], radius_name="Floor_R"))
    SK("Sketch_PlateCorner", SIDE, XZ(b=(19, 13.05), c1=(20.5, 13.05), c=(21.7, 12.15), M=(22.85, 11.55), e=(22.3, 12.7), f=(45, 23.2), g=(45, 30), h=(19, 30)),
       {"Rear": ("line", "h", "b"), "Corner": ccw("c1", "b", "c"), "Lip": cw("M", "c", "e"), "PlateEdge": ("line", "e", "f"), "Fr": ("line", "f", "g"), "Over": ("line", "g", "h")},
       [("along_z", "Rear"), ("along_z", "Fr"), ("along_x", "Over"), ("collinear", "PlateEdge", "PEdge")] + [("tangent", *x) for x in (("Rear", "Corner"), ("Corner", "Lip"), ("Lip", "PlateEdge"))],
       {"Rear_X": ("x", "O", "b", 19), "Corner_R": ("rad", "Corner", 1.5), "Corner_Z": ("z", "O", "c1", 13.05), "Lip_R": ("rad", "Lip", 1.3), "Front_X": ("x", "O", "g", 45), "Over_Z": ("z", "O", "g", 30)}, refs={"PEdge": sketch_ref(d, pp, "PlateEdge")})
    step(extrude_named(d, "Sketch_PlateCorner", "Cut_PlateCorner", 13, "Corner_Y", cut=True, toward=OUT_))
    if SD > 0:
        # the thumb lever turns in here, down to the plate face; its front and its low rear corner run round the lever's pin
        PV = (9.2, -3.05)
        SK("Sketch_LeverPocket", "Plane_Outside", AT(9.2, PV=PV, a=(2, -16.25), b=(9.2, -16.25), c=(14, -15.35), w=(25.3, -26.05), e=(24.95, -15.05), f=(29.9, -16.08), C=(32, -11.55), g=(36.98, -11.95), F=(7.1, -9.45), h=(36.24, -2.3), N=(38.5, 7.3), i=(34.7, 6.1), j=(38.5, 11.3), k=(48, 11.3), l=(48, 30), m=(12.45, 30), n=(12.45, 8.1), B=(8.45, 8.1), o=(8.45, 4.1), p=(2, 4.1)),
           {"RearLow": ("line", "a", "b"), "PinRound": ccw("PV", "b", "c"), "Low": ("line", "c", "e"), "LowRound": cw("w", "e", "f"), "Corner": ccw("C", "f", "g"), "FrontLow": ccw("F", "g", "h"), "Front": ccw("PV", "h", "i"), "FrontNose": cw("N", "i", "j"), "OutLow": ("line", "j", "k"), "Fr": ("line", "k", "l"), "Over": ("line", "l", "m"), "Rear": ("line", "m", "n"), "RearNose": cw("B", "n", "o"), "Shelf": ("line", "o", "p"), "Bk": ("line", "p", "a")},
           [("coincident", "PV", "QV"), ("along_x", "RearLow"), ("along_x", "OutLow"), ("along_x", "Over"), ("along_x", "Shelf"), ("along_z", "Fr"), ("along_z", "Rear"), ("along_z", "Bk"), ("equal", "FrontNose", "RearNose")]
           + [("tangent", *x) for x in (("RearLow", "PinRound"), ("Low", "LowRound"), ("LowRound", "Corner"), ("Corner", "FrontLow"), ("Front", "FrontNose"), ("FrontNose", "OutLow"), ("Rear", "RearNose"), ("RearNose", "Shelf"))],
           {"PinRound_R": ("rad", "PinRound", 13.2), "Low_A": ("angle", "Over", "Low", 2), "LowEnd_X": ("x", "O", "c", 14), "LowRound_R": ("rad", "LowRound", 11), "Corner_R": ("rad", "Corner", 5), "Corner_X": ("x", "O", "C", 32), "Corner_Z": ("z", "O", "C", 11.55), "FrontLow_R": ("rad", "FrontLow", 30), "FrontLow_Z": ("z", "O", "F", 9.45),
            "Front_R": ("rad", "Front", 27.05), "Nose_R": ("rad", "FrontNose", 4), "Nose_Z": ("z", "O", "N", 7.3), "Fr_X": ("x", "O", "k", 48), "Over_Z": ("z", "O", "m", 30), "Rear_X": ("x", "O", "n", 12.45), "Shelf_Z": ("z", "O", "o", 4.1), "Back_X": ("x", "O", "a", 2)}, refs={"QV": sketch_ref(d, pl, "PV")})
        step(extrude_named(d, "Sketch_LeverPocket", "Cut_LeverPocket", 25, "Out_L", cut=True, toward=OUT_))
        # the crank pin's way through the plate: 0.4 round the 4 mm pin, on its 8.45 arm
        on = lambda deg, q: (PV[0] + q * math.sin(math.radians(deg)), PV[1] - q * math.cos(math.radians(deg)))
        SK("Sketch_CrankWindow", "Plane_Inside", AT(4.2, PV=PV, V=(9.2, -11.5), E1=on(-16.5, 8.45), E2=on(26.5, 8.45), a=on(-16.5, 10.85), b=on(26.5, 10.85), c=on(26.5, 6.05), e=on(-16.5, 6.05)),
           {"Outer": ccw("PV", "a", "b"), "End2": ccw("E2", "b", "c"), "Inner": cw("PV", "c", "e"), "End1": ccw("E1", "e", "a"), "Down": ("c-line", "PV", "V"), "Arm1": ("c-line", "PV", "E1"), "Arm2": ("c-line", "PV", "E2")},
           [("coincident", "PV", "QV"), ("along_z", "Down"), ("equal", "End1", "End2"), ("equal", "Arm1", "Arm2"), ("equal", "Down", "Arm1"), ("tangent", "Outer", "End2"), ("tangent", "End2", "Inner"), ("tangent", "Inner", "End1"), ("tangent", "End1", "Outer")],
           {"Crank_L": ("len", "Arm1", 8.45), "End_R": ("rad", "End1", 2.4), "Home_A": ("angle", "Down", "Arm1", 16.5), "Pulled_A": ("angle", "Down", "Arm2", 26.5)}, refs={"QV": sketch_ref(d, pl, "PV")})
        step(extrude_named(d, "Sketch_CrankWindow", "Cut_CrankWindow", 5, "Plate_T", cut=True, toward=OUT_))
    # hollows from the inside, hidden: weight only
    w = {"a1": (14.1, -36.2), "a2": (24.1, -36.2), "a3": (22.4, -49.75), "a4": (14.1, -49.75), "b1": (13, -62.2), "b2": (21.6, -62.2), "b3": (23, -83.75), "b4": (13, -83.75), "t1": (13, -95.3), "t2": (27.2, -95.3), "t3": (40.4, -120.05), "t4": (7, -111.25)}
    hs = SK("Sketch_Hollows", "Plane_Inside", AT(-4.2, **w), {n + k: ("line", k + str(i + 1), k + str((i + 1) % 4 + 1)) for k in "abt" for i, n in enumerate(("Top", "Front", "Low", "Rear"))},
            [("along_x", n + k) for n, k in (("Top", "a"), ("Low", "a"), ("Top", "b"), ("Low", "b"), ("Top", "t"))] + [("along_z", "Reara"), ("along_z", "Rearb"), ("parallel", "Lowt", "PButt")],
            {"Upper_X": ("dist", "Reara", "O", 14.1), "UpperTop_Z": ("dist", "Topa", "O", 36.2), "UpperLow_Z": ("dist", "Lowa", "O", 49.75), "UpperTop_W": ("len", "Topa", 10), "UpperLow_W": ("len", "Lowa", 8.3),
             "Middle_X": ("dist", "Rearb", "O", 13), "MiddleTop_Z": ("dist", "Topb", "O", 62.2), "MiddleLow_Z": ("dist", "Lowb", "O", 83.75), "MiddleTop_W": ("len", "Topb", 8.6), "MiddleLow_W": ("len", "Lowb", 10),
             "Toe_X": ("x", "O", "t1", 13), "ToeTop_Z": ("dist", "Topt", "O", 95.3), "ToeTop_W": ("len", "Topt", 14.2), "ToeFront_A": ("angle", "Topt", "Frontt", 118), "ToeRear_A": ("angle", "Topt", "Reart", 110.5), "Toe_Wall": ("dist", "Lowt", "PButt", 3.4)}, refs={"PButt": sketch_ref(d, butt, "Butt")})
    step(extrude_named(d, "Sketch_Hollows", "Cut_Hollows", 5.8, "Hollow_T", cut=True, toward=OUT_))
    ed = [x for _, x in find_edges(d) if x["curve"] == "line" and abs(abs(x.get("dir", (0, 0, 0))[1]) - 1) < 1e-6 and abs(abs(x["mid"][1]) * 1e3 - 7.1) < .01 and x["mid"][2] < -.034]
    print(len(ed), "corners of the hollows")
    step(fillet_named(d, "Fillet_Hollows", 3, near=[[v * 1e3 for v in x["mid"]] for x in ed], radius_name="Hollow_R", tangent=False))
if SD < 0:
    finish("HandleBoneRight", (SMDB, "7075-T6 (SN)"), "7075-T6. The three screw holes and the pin holes on the inside face locate the outside set-up. Tap M5 through the three 4.2 holes. The butt, front and back are taken flush with the walnut glued in. Break sharp edges 0.3.",
           "Folding handle: right metal side of the grip, with its two pins")
else:
    finish("HandleBoneLeft", (SMDB, "7075-T6 (SN)"), "7075-T6. The three screw holes and the pin holes on the inside face locate the outside set-up. Screw holes 5.0 clear, heads on the plate face in 9.1 seats. The butt, front and back are taken flush with the walnut glued in. Break sharp edges 0.3.",
           "Folding handle: left metal side of the grip, with the thumb lever's pocket")
