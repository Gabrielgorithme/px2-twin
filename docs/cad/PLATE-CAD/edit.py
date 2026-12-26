"""PLATE-CAD: the inner plates' rounded notch (MID-WEB, docs/dryfire/mid_web/README.md 3) and the bolt guide's closed pockets (GUIDE-GLUE,
docs/dryfire/guide_glue/README.md 3), in the sketches that make them.

SlotMaster MidPocket: rear wall 55 deg, lower front corner 1 mm lower. MidPlateV2: StowGroove, StowStep1, StowStep2 redrawn in place with one
straight front wall (35 deg, square to the notch's wall), 0.05 mm shallower, then two rounds at the floor (R2.0 front, R0.4 rear).
Part frame of the plate: x = -z of frame B, y = x of frame B + 235.88673, inner face at z 4. The mirror plate and the liner follow.
Pockets (Sketch18, now Sketch_LugPockets): the open slots become closed ones; the rear floor and rear wall lines stay, his mates Coincident_BG_Floor and Distance_BG_X sit on them.
Guide frame: x along the bow (B x = x - 173.10), z up. Bar 0.5 deeper, lugs 8 long and 8.8 wide: the front one drawn from above with R2.0 ends,
the rear one square at the rear (it places the guide) and R1.0 at its front root."""
EDITS = ["Components/SliderBody_SlotMaster.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT",
         "Components/MirrorSliderBody_MidPlateV2.SLDPRT", "Components/IgliCoating.SLDPRT", "Components/BoltGuide.SLDPRT"]

POCKET_NAMES = {"D1": "Front_R", "D2": "RearWall_R", "D4": "Nose_R", "D7": "Front_Y", "D8": "Front_X", "D10": "Top_X", "D11": "RearWall_Y",
                "D12": "RearWall_X", "D6": "NotchWall_A", "D9": "Relief_A", "D13": "Relief_Y", "D15": "Nose_X"}
POCKET_VALUES = {"Front_R": 30.7, "Front_X": 0.7, "RearWall_Y": 4.1, "RearWall_X": 4.35, "RearWall_R": 30.05, "Nose_X": 14.2}


def pocket(d):
    n = "MidPocket"
    out = (sketch_edit(d, n, remove=["Line2", "Arc7"],
                      points={"K": (-11.3, 241.2, 0), "Line5.start": (-9.42, 239.84, 0), "CC": (-10.05, 240.74, 0), "CE": (-10.68, 241.64, 0)},
                      entities={"NoseLine": ("line", "Arc2.end", "K"), "NotchFront": ("line", "K", "CE"), "Corner": ("arc", "CC", "Line5.start", "CE", "ccw")},
                      relations=[("tangent", "NoseLine", "Arc2"), ("tangent", "NotchFront", "Corner"), ("tangent", "Corner", "Line5"), ("parallel", "NotchFront", "Line5")],
                      dims={"Nose_A": ("angle", "NoseLine", "Line1", 50.5), "Corner_R": ("rad", "Corner", 1.1), "Corner_X": ("x", "O", "CC", 10.05),
                            "NotchWall_X": ("x", "O", "Arc5.start", 14.8)}))
    for a, b in POCKET_NAMES.items():
        dim_rename(d, a + "@" + n, b)
    for k, v in POCKET_VALUES.items():
        set_dim(d, k + "@" + n, value_mm=v)
    set_dim(d, "NotchWall_A@" + n, value_deg=125)


def names(d, s):
    sk = cast(feature(d, s).GetSpecificFeature2(), "ISketch")
    return [cast(q, "ISketchSegment").GetName() for q in sk.GetSketchSegments()]


def groove(d):
    slot = (-13.5525, 234.2295, 0)      # the curved slot's front flank, on the outer face
    r = sketch_edit(d, "StowGroove", remove=names(d, "StowGroove"),
                      refs={"Slot": slot},
                      points={"S": (0, 220.677, 4), "F": (-7.2, 236.09, 4), "J": (-16.97, 221.6, 4), "R1": (-18.327, 223.98, 4), "T": (-19.15, 223.517, 4),
                              "Q": (-20.03, 223.88, 4), "A": (16.45, 208.727, 4), "P": (-23.0, 210.6, 4), "V1": (-23.6, 210.6, 4), "V2": (-23.6, 229.277, 4),
                              "V3": (-14.9, 236.6, 4), "G": (-9.95, 240.0, 4)},
                      entities={"Path": ("arc", "S", "F", "J", "ccw"), "TailSide": ("line", "J", "R1"), "TailEnd": ("arc", "T", "R1", "Q", "ccw"),
                                "RearWall": ("arc", "A", "Q", "P", "ccw"), "TopStep": ("line", "P", "V1"), "Top": ("line", "V1", "V2"),
                                "Air1": ("line", "V2", "V3"), "Air2": ("line", "V3", "G"), "FrontWall": ("line", "G", "F")},
                      relations=[("concentric", "Path", "Slot"), ("tangent", "TailSide", "TailEnd"), ("tangent", "TailEnd", "RearWall"),
                                 ("along_x", "TopStep"), ("along_y", "Top"), ("perpendicular", "Air2", "FrontWall")],
                      dims={"Path_R": ("rad", "Path", 17), "RearWall_R": ("rad", "RearWall", 39.5), "RearWall_X": ("x", "S", "A", 16.45),
                            "RearWall_Y": ("y", "S", "A", 11.95), "Tail_R": ("rad", "TailEnd", 0.95), "Tail_X": ("x", "S", "T", 19.15),
                            "TailSide_A": ("angle", "TailSide", "Top", 30), "PlateTop_X": ("x", "O", "P", 23), "Top_X": ("x", "O", "V1", 23.6),
                            "Air1_Y": ("y", "S", "V2", 8.6), "Air2_L": ("len", "Air2", 6),
                            "FrontWall_A": ("angle", "FrontWall", "Top", 35), "FrontWall_D": ("dist", "FrontWall", "S", 2.95), "FrontWall_L": ("len", "FrontWall", 4.8)})
    print(r)
    return r


def step(d, g, name, r, w2, w3, length):
    pocket_wall = (-17.5985, 233.5985, 0)      # the notch's rear wall, on the outer face
    out = (sketch_edit(d, name, remove=names(d, name),
                      refs={"Notch": pocket_wall, "Front": sketch_ref(d, g, "FrontWall")},
                      points={"C": (3.65, 212.35, 4), "W1": (-23.6, 212.35 + (r * r - 27.25**2)**0.5, 4), "W2": w2, "W3": w3, "G": (-9.99, 240.06, 4),
                              "V3": (-14.5, 239.1, 4), "V2": (-23.6, 229.85, 4)},
                      entities={"SideArc": ("arc", "C", "W1", "W2", "cw"), "Side": ("line", "W2", "W3"), "FrontWall": ("line", "W3", "G"),
                                "Air2": ("line", "G", "V3"), "Air1": ("line", "V3", "V2"), "Top": ("line", "V2", "W1")},
                      relations=[("concentric", "SideArc", "Notch"), ("tangent", "Side", "SideArc"), ("collinear", "FrontWall", "Front"),
                                 ("perpendicular", "Side", "FrontWall"), ("along_y", "Top")],
                      dims={"Side_R": ("rad", "SideArc", r), "Top_X": ("x", "O", "V2", 23.6), "Air1_Y": ("y", "C", "V2", 17.5), "Air2_X": ("x", "O", "V3", 14.5),
                            "Air2_Y": ("y", "C", "V3", 26.75), "FrontWall_L": ("len", "FrontWall", length)}))


def drop_points(d, n, at):
    f = feature(d, n)
    d.ClearSelection2(True)
    assert f.Select2(False, 0)
    d.EditSketch()
    sk = cast(cast(d.SketchManager, "ISketchManager").ActiveSketch, "ISketch")
    old = [q for q in (cast(q, "ISketchPoint") for q in sk.GetSketchPoints2()) if min(math.hypot(q.X * 1e3 - x, q.Y * 1e3 - y) for x, y in at) < 0.002]
    assert len(old) == len(at), len(old)
    d.ClearSelection2(True)
    for q in old:
        q.Select4(True, None)
    d.EditDelete()
    d.SketchManager.InsertSketch(True)


def pockets(d):
    n = "Sketch_LugPockets"
    rename(d, feature(d, "Sketch18"), n)      # first: a reason given to a dimension is kept under its sketch's name
    rename(d, feature(d, "Cut-Extrude12"), "Cut-LugPockets")
    assert feature(d, "Fillet8").Select2(False, 0)       # broke the edges of the pockets' open tops: no such edges any more
    d.EditDelete()
    assert feature(d, "Fillet8") is None
    drop_points(d, n, [(-20.4, 68.792), (-20.82, 200.22)])      # two loose points carried the old dimensions
    keep = ("Line27", "Line30")     # the rear pocket's floor and rear wall: his two mates
    out = sketch_edit(d, n, remove=[q for q in names(d, n) if q not in keep],
                      points={"Line30.start": (-21.2015, 67.2, 4), "Line30.end": (-20.7485, 67.2, 4), "Line27.start": (-19.9, 68.0485, 4), "Line27.end": (-19.9, 74.5515, 4),
                              "D1a": (-20.7485, 75.4, 4), "C1a": (-21.2015, 75.4, 4), "C1b": (-22.05, 74.5515, 4), "B1b": (-22.05, 68.0485, 4),
                              "AC": (-20.324, 67.624, 4), "BC": (-21.626, 67.624, 4), "CC": (-21.626, 74.976, 4), "DC": (-20.324, 74.976, 4),
                              "A2": (-20.7485, 67.2, 4), "A3": (-19.9, 68.0485, 4), "B2": (-21.2015, 67.2, 4), "B3": (-22.05, 68.0485, 4),
                              "C2": (-21.2015, 75.4, 4), "C3": (-22.05, 74.5515, 4), "D2": (-20.7485, 75.4, 4), "D3": (-19.9, 74.5515, 4), "RM": (-19.9, 71.3, 4),
                              "F1": (-20.32, 197.55, 4), "F2": (-20.32, 207.85, 4), "FM": (-20.32, 202.7, 4), "F3": (-20.92, 208.45, 4), "F4": (-21.47, 208.45, 4),
                              "F5": (-22.07, 207.85, 4), "F6": (-22.07, 197.55, 4), "F7": (-21.47, 196.95, 4), "F8": (-20.92, 196.95, 4),
                              "K1": (-20.92, 197.55, 4), "K2": (-20.92, 207.85, 4), "K3": (-21.47, 207.85, 4), "K4": (-21.47, 197.55, 4)},
                      entities={"ReliefA": ("arc", "AC", "Line30.end", "Line27.start", "ccw"), "ReliefD": ("arc", "DC", "Line27.end", "D1a", "ccw"),
                                "RearFront": ("line", "D1a", "C1a"), "ReliefC": ("arc", "CC", "C1a", "C1b", "ccw"), "RearRoof": ("line", "C1b", "B1b"),
                                "ReliefB": ("arc", "BC", "B1b", "Line30.start", "ccw"),
                                "DiagA": ("c-line", "A2", "A3"), "DiagB": ("c-line", "B2", "B3"), "DiagC": ("c-line", "C2", "C3"), "DiagD": ("c-line", "D2", "D3"),
                                "RearMid": ("point", "RM"), "Mid": ("point", "FM"),
                                "FrontFloor": ("line", "F1", "F2"), "FrontEnd": ("line", "F3", "F4"), "FrontRoof": ("line", "F5", "F6"), "FrontStart": ("line", "F7", "F8"),
                                "Round1": ("arc", "K1", "F8", "F1", "ccw"), "Round2": ("arc", "K2", "F2", "F3", "ccw"), "Round3": ("arc", "K3", "F4", "F5", "ccw"),
                                "Round4": ("arc", "K4", "F6", "F7", "ccw")},
                      relations=[("perpendicular", "Line30", "Line27"), ("parallel", "RearFront", "Line30"), ("parallel", "RearRoof", "Line27")]
                      + [(k, a, b) for q, wall, floor in (("A", "Line30", "Line27"), ("B", "Line30", "RearRoof"), ("C", "RearFront", "RearRoof"), ("D", "RearFront", "Line27"))
                         for k, a, b in (("coincident", q + "2", wall), ("coincident", q + "2", "Relief" + q), ("coincident", q + "3", floor), ("coincident", q + "3", "Relief" + q),
                                         ("midpoint", q + "C", "Diag" + q))]
                      + [("parallel", "DiagC", "DiagA"), ("perpendicular", "DiagB", "DiagA"), ("perpendicular", "DiagD", "DiagA"),
                         ("equal", "ReliefB", "ReliefA"), ("equal", "ReliefC", "ReliefA"), ("equal", "ReliefD", "ReliefA"), ("midpoint", "RM", "Line27"),
                         ("collinear", "FrontFloor", "Line27"), ("midpoint", "FM", "FrontFloor"),
                         ("tangent", "Round1", "FrontFloor"), ("tangent", "Round1", "FrontStart"), ("tangent", "Round2", "FrontFloor"), ("tangent", "Round2", "FrontEnd"),
                         ("tangent", "Round3", "FrontEnd"), ("tangent", "Round3", "FrontRoof"), ("tangent", "Round4", "FrontRoof"), ("tangent", "Round4", "FrontStart"),
                         ("parallel", "FrontRoof", "FrontFloor"), ("perpendicular", "FrontStart", "FrontFloor"), ("parallel", "FrontEnd", "FrontStart"),
                         ("equal", "Round2", "Round1"), ("equal", "Round3", "Round1"), ("equal", "Round4", "Round1")],
                      # places first, and the relief by a length: an angle here turns the sketch or the relief over
                      dims={"RearFloor_X": ("x", "O", "RM", 19.9), "RearPocket_Y": ("y", "O", "RM", 71.3), "FrontFloor_X": ("x", "O", "FM", 20.32),
                            "Relief_R": ("rad", "ReliefA", 0.6), "Relief_L": ("dist", "Line30", "A3", 0.85), "RearPocket_L": ("dist", "RearFront", "Line30", 8.2),
                            "RearPocket_H": ("dist", "RearRoof", "Line27", 2.15),
                            "FrontPocket_H": ("dist", "FrontRoof", "FrontFloor", 1.75), "FrontPocket_L": ("dist", "FrontEnd", "FrontStart", 11.5),
                            "FrontPocket_R": ("rad", "Round1", 0.6), "FrontPocket_Y": ("dist", "FrontStart", "Line30", 129.75)},
                      why={"FrontFloor_X": "keeps the bolt guide's slope: 0.42 up over 131.4"})
    set_dim(d, "D1@Cut-LugPockets", value_mm=1.1)
    dim_rename(d, "D1@Cut-LugPockets", "Pocket_Depth")
    # the rear pocket's mouth, 0.55 deep: the round at the lug's root never touches the plate, its outer end stops the guide forward
    fm = cast(d.FeatureManager, "IFeatureManager")
    assert fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Cut-LugPockets")
    inner = [f for f, i in find_faces(d, type="plane", normal=(0, 0, 1)) if abs(cast(f, "IFace2").GetBox()[2] * 1e3 - 4) < 1e-4]
    face = max(inner, key=lambda f: cast(f, "IFace2").GetArea())
    sk = sketch_from_intent(d, "Sketch_PocketMouth", face,
                            refs={"Floor": sketch_ref(d, out, "Line27"), "Roof": sketch_ref(d, out, "RearRoof"), "End": sketch_ref(d, out, "RearFront")},
                            points={"M1": (-19.9, 74.4, 4), "M2": (-19.9, 76.0, 4), "M3": (-20.5, 76.6, 4), "M4": (-21.45, 76.6, 4), "M5": (-22.05, 76.0, 4), "M6": (-22.05, 74.4, 4),
                                    "Q1": (-20.5, 76.0, 4), "Q2": (-21.45, 76.0, 4)},
                            entities={"MFloor": ("line", "M1", "M2"), "MEnd": ("line", "M3", "M4"), "MRoof": ("line", "M5", "M6"), "MStart": ("line", "M6", "M1"),
                                      "MRound1": ("arc", "Q1", "M2", "M3", "ccw"), "MRound2": ("arc", "Q2", "M4", "M5", "ccw")},
                            relations=[("collinear", "MFloor", "Floor"), ("collinear", "MRoof", "Roof"), ("parallel", "MEnd", "End"), ("parallel", "MStart", "End"),
                                       ("tangent", "MRound1", "MFloor"), ("tangent", "MRound1", "MEnd"), ("tangent", "MRound2", "MEnd"), ("tangent", "MRound2", "MRoof"), ("equal", "MRound2", "MRound1")],
                            dims={"Mouth_R": ("rad", "MRound1", 0.6), "Mouth_L": ("dist", "MEnd", "End", 1.2), "MouthStart_L": ("dist", "MStart", "End", 1)})
    print(extrude_named(d, sk, "Cut_PocketMouth", 0.55, "Mouth_Depth", cut=True, toward="-z"))
    fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    assert not rebuild(d), whats_wrong(d)


def guide(d):
    rounds = fillet_record(d)
    set_dim(d, "D3@Sketch1", value_mm=3.18)
    dim_rename(d, "D3@Sketch1", "Underside_Z", why="0.5 mm under today's 2.68; the pockets' floors go down with it")
    n = "Sketch_Lugs"
    drop_points(d, n, [(-137.428, -2.68)])     # the front lug's middle
    set_dim(d, "D5@" + n, value_mm=3.18)
    out = sketch_edit(d, n, remove=["Line5", "Line6", "Line7", "Line8"], points={}, entities={}, relations=[], dims={})
    for k, v, name in (("D1", 8, "RearLug_L"), ("D2", 2.1, "RearLug_H"), ("D6", 8.45, "RearLug_X"), ("D5", 3.18, "Underside_Z")):
        set_dim(d, k + "@" + n, value_mm=v)
        dim_rename(d, k + "@" + n, name, why="the bar's underside" if v == 3.18 else None)
    set_dim(d, "D1@Boss-Lugs", value_mm=8.8)
    dim_rename(d, "D1@Boss-Lugs", "Lug_W")
    # reliefs only at the rear lug's rear end, which places the guide and hardly bends
    n = "Sketch_LugReliefs"
    out = sketch_edit(d, n, remove=names(d, n), points={"A": (3.85, 3.4, 0), "B": (3.85, -3.4, 0)}, entities={"ReliefA": ("circle", "A", 1.2), "ReliefB": ("circle", "B", 1.2)},
                      relations=[("same_x", "A", "B"), ("equal", "ReliefB", "ReliefA")],
                      dims={"Relief_D": ("dia", "ReliefA", 1.2), "Relief_X": ("x", "O", "A", 3.85), "Left_Y": ("y", "O", "A", 3.4), "Right_Y": ("y", "O", "B", 3.4)})
    fm = cast(d.FeatureManager, "IFeatureManager")
    assert fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Boss-Lugs")
    under = [f for f, i in find_faces(d, type="plane", normal=(0, 0, -1)) if abs(cast(f, "IFace2").GetBox()[2] * 1e3 + 3.18) < 1e-4]
    assert len(under) == 1, len(under)
    k = 3**0.5
    P = {"L1": (135.9 - k, 3.4), "L2": (135.9, 4.4), "L3": (143.9, 4.4), "L4": (143.9 + k, 3.4)}
    pts = {q: (x, y, -3.18) for q, (x, y) in P.items()} | {"R" + q[1]: (x, -y, -3.18) for q, (x, y) in P.items()}
    pts |= {"CL1": (135.9 - k, 5.4, -3.18), "CL2": (143.9 + k, 5.4, -3.18), "CR1": (135.9 - k, -5.4, -3.18), "CR2": (143.9 + k, -5.4, -3.18), "AX": (139.9, 0, -3.18)}
    sk = sketch_from_intent(d, "Sketch_LugFront", under[0], points=pts,
                            entities={"LeftSide": ("line", "L2", "L3"), "RightSide": ("line", "R2", "R3"), "Rear": ("line", "L1", "R1"), "Front": ("line", "L4", "R4"),
                                      "RoundL1": ("arc", "CL1", "L1", "L2", "ccw"), "RoundL2": ("arc", "CL2", "L3", "L4", "ccw"),
                                      "RoundR1": ("arc", "CR1", "R2", "R1", "ccw"), "RoundR2": ("arc", "CR2", "R4", "R3", "ccw"), "Axis": ("c-line", "O", "AX")},
                            relations=[("along_x", "Axis"), ("along_x", "LeftSide"), ("symmetric", "L1", "R1", "Axis"), ("symmetric", "L2", "R2", "Axis"), ("symmetric", "L3", "R3", "Axis"),
                             ("symmetric", "L4", "R4", "Axis"), ("same_x", "CL1", "L1"), ("same_x", "CL2", "L4"), ("same_x", "CR1", "R1"), ("same_x", "CR2", "R4"),
                             ("equal", "RoundL2", "RoundL1"), ("equal", "RoundR1", "RoundL1"), ("equal", "RoundR2", "RoundL1"), ("same_y", "L1", "L4"), ("same_x", "AX", "L4")],
                            dims={"LugFront_L": ("len", "LeftSide", 8), "LugFront_X": ("x", "O", "L2", 135.9), "Lug_W": ("dist", "LeftSide", "RightSide", 8.8),
                                  "Bar_W": ("len", "Rear", 6.8), "LugRound_R": ("rad", "RoundL1", 2)})
    print(extrude_named(d, sk, "Boss-LugFront", 1.7, "LugFront_H", toward="+z"))
    print(fillet_named(d, "Fillet_RearLug", 1.0, near=[(12.45, 3.4, -2.1), (12.45, -3.4, -2.1)], radius_name="LugRoot_R", tangent=False))
    fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    print(fillet_reapply(d, rounds))
    print("guide", rebuild(d), mass(d)["volume_mm3"], mass(d)["mass_g"])


def relief(d):
    """The liner's relief slot (PLATE-ROUNDS-CAD): its upper end stays; its lower end, now inside the lower notch, stops short of the new rear wall."""
    n = "MidPocket-SliderBody_SlotMaster"
    sk = cast(feature(d, n).GetSpecificFeature2(), "ISketch")
    nose = []
    for q in sk.GetSketchSegments():
        q = cast(q, "ISketchSegment")
        if q.GetType() == 0:
            a = cast(q, "ISketchLine")
            a, b = cast(a.GetStartPoint2(), "ISketchPoint"), cast(a.GetEndPoint2(), "ISketchPoint")
            if abs(abs(math.degrees(math.atan2(b.Y - a.Y, b.X - a.X))) % 180 - 50.5) < 0.01 or abs(abs(math.degrees(math.atan2(b.Y - a.Y, b.X - a.X))) % 180 - 129.5) < 0.01:
                nose.append((0, *q.GetID()))
    assert len(nose) == 1, nose
    ax, ay, ux, uy = -10.85, 240.19, -0.7716, 0.6361
    bx, by = ax + 1.15 * ux, ay + 1.15 * uy
    px, py = 1.1 * uy, -1.1 * ux
    out = (sketch_edit(d, "LinerRelief", remove=names(d, "LinerRelief"),
                      refs={"Bowl": sketch_ref(d, n, near=(240.739, 10.05)), "Nose": sketch_ref(d, {"sketch": n, "ids": {"Nose": nose[0]}}, "Nose")},
                      points={"A": (ax, ay, 0), "B": (bx, by, 0), "A1": (ax + px, ay + py, 0), "A2": (ax - px, ay - py, 0), "B1": (bx + px, by + py, 0), "B2": (bx - px, by - py, 0)},
                      entities={"EndA": ("arc", "A", "A1", "A2", "cw"), "EndB": ("arc", "B", "B2", "B1", "cw"), "Side1": ("line", "B1", "A1"), "Side2": ("line", "A2", "B2"),
                                "Axis": ("c-line", "A", "B")},
                      relations=[("tangent", "Side1", "EndA"), ("tangent", "Side1", "EndB"), ("tangent", "Side2", "EndA"), ("tangent", "Side2", "EndB"), ("parallel", "Side1", "Axis"), ("parallel", "Axis", "Nose")],
                      dims={"R_mill": ("rad", "EndA", 1.1), "SlotLength": ("len", "Axis", 1.15), "FromBowl_z": ("x", "Bowl", "A", 0.8), "FromBowl_x": ("y", "Bowl", "A", 0.55)}))


def edit(root):
    m, d, mirror, liner, bar = [open_doc(root + "/" + r) for r in EDITS]
    activate(liner)
    rounds = fillet_record(liner)
    activate(m)
    pocket(m)
    assert not rebuild(m), whats_wrong(m)
    activate(d)
    rec = fillet_record(d)
    old = [e for e in whats_wrong(d)]
    rebuild(d)
    pockets(d)
    g = groove(d)
    step(d, g, "StowStep1", 29.5, (-13.271, 236.516, 4), (-9.41, 239.22, 4), 1)
    step(d, g, "StowStep2", 29.8, (-13.47, 236.80, 4), (-9.6, 239.5, 4), 0.8)
    for f, was, v in (("Cut-StowGroove", 2.7, 2.65), ("Cut-StowStep1", 2.9, 2.85), ("Cut-StowStep2", 3.25, 3.2)):
        assert abs(dim(d, "D1@" + f)["value_mm"] - was) < 1e-6
        set_dim(d, "D1@" + f, value_mm=v)
        dim_rename(d, "D1@" + f, "Depth")
    print(fillet_reapply(d, rec))
    # each floor's round right after its own cut: at the end of the tree SolidWorks refuses the three together
    globals_set(d, {"StowFront_R": 2})
    fm = cast(d.FeatureManager, "IFeatureManager")
    for cut, name, near in (("Cut-StowGroove", "Fillet_StowFront", (-8.98, 238.64, 1.35)), ("Cut-StowStep1", "Fillet_Step1Front", (-9.505, 239.367, 1.15)),
                            ("Cut-StowStep2", "Fillet_Step2Front", (-9.645, 239.57, 0.8))):
        assert fm.EditRollback(C.swMoveRollbackBarToAfterFeature, cut), cut
        print(fillet_named(d, name, "=StowFront_R", near=[near], radius_name="Front_R", tangent=False))
        if cut == "Cut-StowGroove":
            print(fillet_named(d, "Fillet_StowRear", 0.4, near=[(-22.187, 216.94, 1.35), (-19.15, 224.467, 1.35)], radius_name="Rear_R", tangent=False))
    fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    print("before", old, "after", rebuild(d))
    activate(bar)
    guide(bar)
    activate(liner)
    rebuild(liner)
    relief(liner)
    print(fillet_reapply(liner, rounds))
    for q in (mirror, liner):
        activate(q)
        print(q.GetTitle(), rebuild(q), mass(q)["volume_mm3"])
        assert not whats_wrong(q), whats_wrong(q)
    assert not whats_wrong(d) and not whats_wrong(bar), (whats_wrong(d), whats_wrong(bar))
    return {q.GetTitle(): mass(q)["volume_mm3"] for q in (d, mirror, liner, bar)}
