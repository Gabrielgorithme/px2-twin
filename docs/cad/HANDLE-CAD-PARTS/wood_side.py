"""HandleWoodRight and HandleWoodLeft: the walnut on the outside of the two bones, two pieces each (finger side and back) in one file. Frame of HandleWoodMiddle.
state["bone_side"]: -1 right (-y), 1 left (+y). Borders, top and outside carry the same named values as bone.py. state["stop"]: as there. The knurl is the last group (knurl.py)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/grip_loft.py").read())


class Stop(Exception):
    pass


def step(r):
    done(r)
    if r.get("feature") == state.get("stop"):
        raise Stop(r["feature"])


SD = state.get("bone_side", -1)
OUT_, IN_ = ("+y", "-y") if SD > 0 else ("-y", "+y")
state["loft"] = True                                              # no STL out of SolidWorks for this shape: step_out.py, step_stl.py


def AT(y, **k):
    """rough places in the side view on the plane |y|, on this wood's side"""
    return {n: (v[0], abs(y) * SD, v[1]) for n, v in k.items()}


d = new_part()
SIDE = plane_facing(d, "y")
with quiet():
    half_grip(SD)
    SK("Sketch_Butt", SIDE, XZ(a=(-15, -109.05), b=(75, -132.8), c=(75, -145), e=(-15, -145)), {"Butt": ("line", "a", "b"), "End1": ("line", "b", "c"), "Low": ("line", "c", "e"), "End2": ("line", "e", "a")},
       [("along_x", "Low"), ("along_z", "End1"), ("along_z", "End2")], {"Butt_A": ("angle", "Low", "Butt", 14.75), "Butt_Z": ("dist", "Butt", "O", 109.3), "Back_X": ("x", "O", "a", 15), "Front_X": ("x", "O", "b", 75), "Low_Z": ("z", "O", "c", 145)}, why={"Butt_A": "the butt's line of the solved grip"})
    step(extrude_named(d, "Sketch_Butt", "Cut_Butt", cut=True, through=True))
    step(butt_round(heel=10.0 if SD > 0 else 11.0))
    if state.get("knurl", True):
        # the knurl's floor: the grip's skin, moved 0.8 straight inwards
        d.ClearSelection2(True)
        n = 0
        for b in cast(d, "IPartDoc").GetBodies2(C.swSolidBody, False):
            for f in cast(b, "IBody2").GetFaces():
                f = cast(f, "IFace2")
                if cast(f.GetFeature(), "IFeature").Name == "Boss_Grip" and not cast(f.GetSurface(), "ISurface").IsPlane():
                    n += bool(cast(f, "IEntity").Select4(True, None))
        d.InsertOffsetSurface(0.0, False)
        f = cast(d.FeatureByPositionReverse(0), "IFeature")
        f.Name = "Surface_Skin"
        d.ClearSelection2(True)
        sd = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
        sd.Mark = 1
        sf = cast(d, "IPartDoc").GetBodies2(C.swSheetBody, False)
        assert len(sf) == 1 and cast(sf[0], "IBody2").Select2(True, sd), len(sf or ())
        f = cast(cast(d.FeatureManager, "IFeatureManager").InsertMoveCopyBody2(0, -SD * 0.8e-3, 0, 0, 0, 0, 0, 0, 0, 0, False, 1), "IFeature")
        f.Name = "Move_KnurlFloor"
        for n0, new in (("Surface_Skin", ["Skin_Offset"]), ("Move_KnurlFloor", ["Move_X", "Depth", "Move_Z"])):
            dd = feature(d, n0).GetFirstDisplayDimension()
            while dd:
                q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
                if "@" + n0 + "@" in q.FullName and q.Name[0] == "D":
                    q.Name = new[int(q.Name[1:]) - 1]
                    print("  ", q.FullName, q.Value)
                dd = feature(d, n0).GetNextDisplayDimension(dd)
        d.ClearSelection2(True)
        print("%5.1f s knurl floor from" % (time.time() - T0), n, "faces", rebuild(d))
    # floor of the wood, 3 below the bone's plate face
    SK("Sketch_Inside", SIDE, XZ(a=(-60, 30), b=(75, 30), c=(75, -140), e=(-60, -140)), {"T": ("line", "a", "b"), "F": ("line", "b", "c"), "L": ("line", "c", "e"), "B": ("line", "e", "a")}, [("along_x", "T"), ("along_x", "L"), ("along_z", "F"), ("along_z", "B")],
       {"Top_Z": ("z", "O", "a", 30), "Low_Z": ("z", "O", "c", 140), "Back_X": ("x", "O", "a", 60), "Front_X": ("x", "O", "c", 75)})
    step(extrude_named(d, "Sketch_Inside", "Cut_Inside", 6.2, "Floor_Y", cut=True, toward=OUT_))
    plane_named(d, "Plane_Floor", SIDE, offset_mm=6.2, flip=SD < 0, offset_name="Floor_Y")
    plane_named(d, "Plane_PlateFace", SIDE, offset_mm=9.2, flip=SD < 0, offset_name="Outside_Y")
    # top: under the bow body, and lower where the frame's side plates pass
    SK("Sketch_Top", SIDE, XZ(b=(-60, -13.7), c=(60, 25.3), j=(60, 45), k=(-60, 45)), {"Top": ("line", "b", "c"), "F": ("line", "c", "j"), "Over": ("line", "j", "k"), "Bk": ("line", "k", "b")}, [("along_x", "Over"), ("along_z", "F"), ("along_z", "Bk")],
       {"Top_A": ("angle", "Over", "Top", 18), "Top_D": ("dist", "Top", "O", 5.5), "Front_X": ("x", "O", "c", 60), "Back_X": ("x", "O", "b", 60), "Over_Z": ("z", "O", "j", 45)})
    step(extrude_named(d, "Sketch_Top", "Cut_Top", cut=True, through=True))
    SK("Sketch_PlateRoom", SIDE, XZ(h=(-40, -16.05), i=(62, 31.05), j=(62, 35), a=(-40, 35)), {"PlateEdge": ("line", "h", "i"), "Fr": ("line", "i", "j"), "Over": ("line", "j", "a"), "Rear": ("line", "a", "h")}, [("along_z", "Rear"), ("along_z", "Fr"), ("along_x", "Over")],
       {"PlateEdge_A": ("angle", "Fr", "PlateEdge", 114.8), "PlateEdge_D": ("dist", "PlateEdge", "O", 2.2), "Front_X": ("x", "O", "i", 62), "Rear_X": ("x", "O", "h", 40), "Over_Z": ("z", "O", "j", 35)}, why={"PlateEdge_A": "lower edge of the frame's side plates at the down stop"})
    step(extrude_named(d, "Sketch_PlateRoom", "Cut_PlateRoom", 11, "Plate_Y", cut=True, toward=OUT_))
    # the metal band and the toe between the two pieces: the bone's own borders (Sketch_BackField, Sketch_FrontField)
    pl = SK("Sketch_Places", SIDE, XZ(b2=(-141.2, -33.85), b4=(-3.95, -95.15), f1=(61.25, -46.15), f3=(81.6, -72.35)), {"Back2": ("point", "b2"), "Back4": ("point", "b4"), "Front1": ("point", "f1"), "Front3": ("point", "f3")}, [],
            {"Back2_X": ("x", "O", "b2", 141.2), "Back2_Z": ("z", "O", "b2", 33.85), "Back4_X": ("x", "O", "b4", 3.95), "Back4_Z": ("z", "O", "b4", 95.15), "Front1_X": ("x", "O", "f1", 61.25), "Front1_Z": ("z", "O", "f1", 46.15), "Front3_X": ("x", "O", "f3", 81.6), "Front3_Z": ("z", "O", "f3", 72.35)})
    bd = SK("Sketch_Band", SIDE, XZ(a=(-2.3, 22), b=(9.15, -1.8), c=(12.2, -43.95), e=(11.28, -94.7), f=(-5, -110.3), g=(-65, -110.3), h=(-65, -145), i=(75, -145), j=(75, -119.3), k=(49.1, -119.3), l=(25.2, -81.7), m=(26.3, -38.5), n=(42.15, -15.9), o=(75, -15.9), p=(75, 22),
                                    c1=(-43.85, -13.1), c2=(-141.2, -33.85), c3=(542.6, -78.9), c4=(-3.95, -95.15), f1=(61.25, -46.15), f2=(138.3, -62.9), f3=(81.6, -72.35)),
            {"Back1": cw("c1", "a", "b"), "Back2": cw("c2", "b", "c"), "Back3": ccw("c3", "c", "e"), "Back4": cw("c4", "e", "f"), "HeelLow": ("line", "f", "g"), "Bk": ("line", "g", "h"), "Low": ("line", "h", "i"), "Fr": ("line", "i", "j"), "ToeTop": ("line", "j", "k"),
             "Front3": cw("f3", "k", "l"), "Front2": cw("f2", "l", "m"), "Front1": cw("f1", "m", "n"), "FrontTop": ("line", "n", "o"), "Fr2": ("line", "o", "p"), "Over": ("line", "p", "a")},
            [("along_x", x) for x in ("HeelLow", "Low", "ToeTop", "FrontTop", "Over")] + [("along_z", x) for x in ("Bk", "Fr", "Fr2")] + [("same_x", "j", "o"), ("coincident", "c2", "Pb2"), ("coincident", "c4", "Pb4"), ("coincident", "f1", "Pf1"), ("coincident", "f3", "Pf3")] + [("tangent", *x) for x in (("Back1", "Back2"), ("Back2", "Back3"), ("Back3", "Back4"), ("Back4", "HeelLow"), ("Front1", "Front2"), ("Front2", "Front3"))],
            {"Back1_R": ("rad", "Back1", 54), "Back1_Z": ("z", "O", "b", 1.8), "Back2_R": ("rad", "Back2", 153.7), "Back3_R": ("rad", "Back3", 530), "Back4_R": ("rad", "Back4", 15.2), "Over_Z": ("z", "O", "a", 22), "Back_X": ("x", "O", "h", 65), "Low_Z": ("z", "O", "h", 145),
             "Front1_R": ("rad", "Front1", 35.8), "Front2_R": ("rad", "Front2", 114.6), "Front3_R": ("rad", "Front3", 57.1), "FrontTop_Z": ("z", "O", "n", 15.9), "ToeTop_Z": ("z", "O", "k", 119.3), "Front_X": ("x", "O", "j", 75)}, refs={"P" + k: sketch_ref(d, pl, k) for k in ("b2", "b4", "f1", "f3")})
    step(extrude_named(d, "Sketch_Band", "Cut_Band", cut=True, through=True))
    # the ledge that lies on the plate face: only the deeper middles of the bone's fields are filled below it
    SK("Sketch_BackLedge", "Plane_Floor", AT(6.2, a=(1.35, -27.5), b=(.85, -41.5), c=(.8, -91.95), e=(2.8, -105.5), f=(20, -105.5), g=(20, -145), h=(-65, -145), i=(-65, 30), j=(20, 30), k=(20, -27.5), c1=(-59.65, -32.25), c2=(167, -66.8)),
       {"Rim1": cw("c1", "a", "b"), "Rim2": ccw("c2", "b", "c"), "Rim3": ("line", "c", "e"), "Low": ("line", "e", "f"), "InLow": ("line", "f", "g"), "Under": ("line", "g", "h"), "Bk": ("line", "h", "i"), "Over": ("line", "i", "j"), "InTop": ("line", "j", "k"), "Top": ("line", "k", "a")},
       [("along_x", x) for x in ("Low", "Under", "Over", "Top")] + [("along_z", x) for x in ("InLow", "Bk", "InTop")] + [("same_x", "f", "k"), ("tangent", "Rim1", "Rim2"), ("tangent", "Rim2", "Rim3")],
       {"Rim1_R": ("rad", "Rim1", 61.2), "Rim1_Z": ("z", "O", "b", 41.5), "Rim2_R": ("rad", "Rim2", 168.1), "Rim2_X": ("x", "O", "c2", 167), "Rim2_Z": ("z", "O", "c2", 66.8), "Rim3_Z": ("z", "O", "c", 91.95), "Top_Z": ("z", "O", "a", 27.5), "Low_Z": ("z", "O", "e", 105.5), "In_X": ("x", "O", "f", 20), "Under_Z": ("z", "O", "g", 145), "Back_X": ("x", "O", "h", 65), "Over_Z": ("z", "O", "i", 30)})
    step(extrude_named(d, "Sketch_BackLedge", "Cut_BackLedge", 3, "Deep_T", cut=True, toward=OUT_))
    SK("Sketch_FrontLedge", "Plane_Floor", AT(6.2, a=(34.54, -27.6), b=(32.4, -38.8), c=(32.5, -82.85), e=(37.14, -103), f=(21, -103), g=(21, -145), h=(75, -145), i=(75, 0), j=(21, 0), k=(21, -27.6), c1=(98.8, -45.55), c2=(243.6, -60.3), c3=(117.8, -73.75)),
       {"Rim1": ccw("c1", "a", "b"), "Rim2": ccw("c2", "b", "c"), "Rim3": ccw("c3", "c", "e"), "Low": ("line", "e", "f"), "InLow": ("line", "f", "g"), "Under": ("line", "g", "h"), "Fr": ("line", "h", "i"), "Over": ("line", "i", "j"), "InTop": ("line", "j", "k"), "Top": ("line", "k", "a")},
       [("along_x", x) for x in ("Low", "Under", "Over", "Top")] + [("along_z", x) for x in ("InLow", "Fr", "InTop")] + [("same_x", "f", "k"), ("tangent", "Rim1", "Rim2"), ("tangent", "Rim2", "Rim3")],
       {"Rim1_R": ("rad", "Rim1", 66.7), "Rim1_Z": ("z", "O", "b", 38.8), "Rim2_R": ("rad", "Rim2", 212.3), "Rim2_X": ("x", "O", "c2", 243.6), "Rim2_Z": ("z", "O", "c2", 60.3), "Rim3_Z": ("z", "O", "c", 82.85), "Rim3_R": ("rad", "Rim3", 85.8), "Top_Z": ("z", "O", "a", 27.6), "Low_Z": ("z", "O", "e", 103), "In_X": ("x", "O", "f", 21), "Under_Z": ("z", "O", "g", 145), "Front_X": ("x", "O", "h", 75), "InTop_L": ("len", "InTop", 27.6)})
    step(extrude_named(d, "Sketch_FrontLedge", "Cut_FrontLedge", 3, "Deep_T", cut=True, toward=OUT_))
    # corners as the cutter leaves them in the bone (one round for each piece: a fillet stays in one body)
    for n, at in (("Fillet_BackCorners", ((12.37, -27.5), (1.32, -27.5), (7.18, -105.5), (2.84, -105.5))), ("Fillet_FrontCorners", ((30.63, -27.6), (34.51, -27.6), (33.42, -103), (37.16, -103)))):
        step(fillet_named(d, n, 1.6, near=[(x, 7.7 * SD, z) for x, z in at], radius_name="Corner_R", tangent=False))
    if SD > 0:
        # the thumb lever's room: round the lever's pin at the bottom, as the pocket in the bone
        SK("Sketch_LeverRoom", SIDE, XZ(PV=(9.2, -3.05), a=(20, -15.35), b=(14, -15.35), c=(5.97, -15.86), C=(6.85, -11.12), e=(2.05, -11.1), R=(-8.4, -8.1), f=(1.3, -3.3), T=(5.8, -1.7), g=(2.8, 2.05), W=(9.45, -8.15), h=(9.45, 4.05), i=(20, 4.05)),
           {"Low": ("line", "a", "b"), "PinRound": cw("PV", "b", "c"), "RearLow": cw("C", "c", "e"), "Rear": ccw("R", "e", "f"), "RearTop": cw("T", "f", "g"), "TopRound": cw("W", "g", "h"), "Top": ("line", "h", "i"), "Fr": ("line", "i", "a")},
           [("along_x", "Low"), ("along_x", "Top"), ("along_z", "Fr"), ("equal", "RearLow", "RearTop")] + [("tangent", *x) for x in (("PinRound", "RearLow"), ("RearLow", "Rear"), ("Rear", "RearTop"), ("RearTop", "TopRound"), ("TopRound", "Top"))],
           {"LeverPin_X": ("x", "O", "PV", 9.2), "LeverPin_Z": ("z", "O", "PV", 3.05), "PinRound_R": ("rad", "PinRound", 13.2), "Low_Z": ("z", "O", "a", 15.35), "Rear_R": ("rad", "RearLow", 4.8), "RearLow_X": ("x", "O", "C", 6.85), "Waist_R": ("rad", "Rear", 10.8), "RearTop_X": ("x", "O", "T", 5.8), "TopRound_R": ("rad", "TopRound", 12.2), "Top_Z": ("z", "O", "h", 4.05), "Front_X": ("x", "O", "i", 20), "RearTop_Z": ("z", "O", "T", 1.7)})
        step(extrude_named(d, "Sketch_LeverRoom", "Cut_LeverRoom", cut=True, through=True))
    if state.get("knurl", True):
        plane_named(d, "Plane_Passes", SIDE, offset_mm=26, flip=SD < 0, offset_name="Passes_Y")
        exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/knurl.py").read())
state["surfaces"] = "patch feature(s): Surface_Skin 0.000 mm3, Move_KnurlFloor 0.000 mm3"
WHERE = "left" if SD > 0 else "right"
finish("HandleWood" + WHERE.capitalize(), (SMDB, "Teak"), "Walnut (drawn with Teak, 630 kg/m3: no walnut in the material lists), grain along the grip, two pieces: finger side and back. Leave 0.5 on the outside, glue into the bone's fields, take down flush with the metal. Then 2 mm ball mill: the knurl along the middle of the drawn grooves, 0.8 deep (drawn flat-bottomed), and one pass 0.7 deep along the joint between wood and metal (not drawn).",
       f"Folding handle: walnut on the {WHERE} side of the grip, finger side and back")
