"""PLATE-CAD: the inner plates' rounded notch (MID-WEB, docs/dryfire/mid_web/README.md 3), in the sketches that make it.

SlotMaster MidPocket: rear wall 55 deg, lower front corner 1 mm lower. MidPlateV2: StowGroove, StowStep1, StowStep2 redrawn in place with one
straight front wall (35 deg, square to the notch's wall), 0.05 mm shallower, then two rounds at the floor (R2.0 front, R0.4 rear).
Part frame of the plate: x = -z of frame B, y = x of frame B + 235.88673, inner face at z 4. The mirror plate and the liner follow."""
EDITS = ["Components/SliderBody_SlotMaster.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT",
         "Components/MirrorSliderBody_MidPlateV2.SLDPRT", "Components/IgliCoating.SLDPRT"]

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
    m, d, mirror, liner = [open_doc(root + "/" + r) for r in EDITS]
    activate(liner)
    rounds = fillet_record(liner)
    activate(m)
    pocket(m)
    assert not rebuild(m), whats_wrong(m)
    activate(d)
    rec = fillet_record(d)
    old = [e for e in whats_wrong(d)]
    rebuild(d)
    g = groove(d)
    step(d, g, "StowStep1", 29.5, (-13.271, 236.516, 4), (-9.41, 239.22, 4), 1)
    step(d, g, "StowStep2", 29.85, (-13.47, 236.80, 4), (-9.6, 239.5, 4), 0.8)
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
    activate(liner)
    rebuild(liner)
    relief(liner)
    print(fillet_reapply(liner, rounds))
    for q in (mirror, liner):
        activate(q)
        print(q.GetTitle(), rebuild(q), mass(q)["volume_mm3"])
        assert not whats_wrong(q), whats_wrong(q)
    assert not whats_wrong(d), whats_wrong(d)
    return {q.GetTitle(): mass(q)["volume_mm3"] for q in (d, mirror, liner)}
