"""DRYFIRE-PARTS-CAD: Tensioner, the slim shape w13 (docs/handoffs/DRYFIRE-PARTS-SLIM.md) drawn by correcting his own sketches.
Part frame, mm: X forward, Y up (0 = the plate's top), Z sideways. u, v of Sketch10 are X, Z."""
EDITS = ["Components/Tensioner.SLDPRT"]


SKETCHES = {"Sketch10": "Sketch_Arm", "Sketch7": "Sketch_KnobSlot", "Sketch6": "Sketch_Plate"}
HIS = "Gabriel's own value, unchanged"
NAMES = {"Sketch10": {"D1": "RootCorner_R", "D3": "RearEnd_R", "D5": "RootStep_X", "D6": "RootStep_Z", "D7": "Root_X"},
         "Sketch7": {"D1": "Slot_R", "D2": "SlotFront_X", "D3": "SlotFront_Z", "D4": "LegFront_L", "D5": "LegRear_L", "D6": "LegFront_A", "D7": "LegRear_A", "D8": "Knob_Place"},
         "Sketch6": {"D1": "Front_R", "D2": "Front_X", "D3": "FrontFlat_Z", "D4": "FrontRound_Z", "D5": "FrontCorner_X", "D6": "FrontCorner_Z", "D7": "FrontEdge_Z", "D8": "PlateSide_Z",
                     "D9": "BlockSide_Z", "D10": "Inner_X", "D11": "FrontCorner_R"}}
ODD = ("RootStep_X", "RootStep_Z", "Root_X", "SlotFront_X", "SlotFront_Z", "LegFront_L", "LegFront_A", "LegRear_A", "Knob_Place", "FrontFlat_Z", "FrontCorner_X", "Inner_X")


def names(d):
    """Say what each dimension of the three corrected sketches is."""
    for s, q in NAMES.items():
        rename(d, s, SKETCHES[s])
        for a, b in q.items():
            dim_rename(d, a + "@" + SKETCHES[s], b, why=HIS if b in ODD else None)
    dim_rename(d, "RearEdge_A@Sketch_Arm", why="the arm's rear edge as Gabriel drew it")


def drop(d, name):
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0), name
    assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(C.swDelete_Absorbed), name


def drop_dim(d, sketch, name):
    feature(d, sketch).Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
    done = False
    for r in rm.GetRelations(0):
        r = cast(r, "ISketchRelation")
        g = r.GetDisplayDimension()
        if g is not None and cast(cast(g, "IDisplayDimension").GetDimension2(0), "IDimension").Name == name:
            done = rm.DeleteRelation(r)
            break
    sm.InsertSketch(True)
    assert done, (sketch, name)


def free(d, sketch, pairs):
    """Take out the relations between the named pairs of segments."""
    feature(d, sketch).Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
    n = 0
    for r in rm.GetRelations(0) or []:
        r = cast(r, "ISketchRelation")
        names = set()
        for e in r.GetEntities() or []:
            try:
                names.add(cast(e, "ISketchSegment").GetName())
            except Exception:  # a point
                pass
        if names in [set(p) for p in pairs]:
            assert rm.DeleteRelation(r)
            n += 1
    sm.InsertSketch(True)
    assert n == len(pairs), (sketch, n)


def near(d, sketch, p):
    sk = cast(feature(d, sketch).GetSpecificFeature2(), "ISketch")
    q = [cast(x, "ISketchPoint") for x in sk.GetSketchPoints2()]
    assert min(math.hypot(x.X * 1e3 - p[0], x.Y * 1e3 - p[1]) for x in q) < 0.1, (sketch, p)


def wing(d):
    """Sketch10, the arm's outline: nose R14, R11 at the slot's bend, R8 where the nose meets the front edge, R8 in the rear corner."""
    free(d, "Sketch10", [("Arc20", "Arc21"), ("Arc20", "Line123")])
    sketch_edit(d, "Sketch10", remove=["Arc20"],
                points={"BC": (62.022, -16.349), "Q": (58.755, -23.652), "N": (63.223, -25.65), "Line123.end": (56.03, -21.65)},
                entities={"Blend": ("arc", "BC", "Line123.end", "Q", "ccw"), "Flank": ("line", "Q", "N"), "Nose": ("arc", "Line119.start", "N", "Line124.start", "cw")},
                relations=[("tangent", "Line123", "Blend"), ("tangent", "Blend", "Flank"), ("tangent", "Flank", "Nose"), ("tangent", "Nose", "Line124")],
                dims={"FrontEdge_A": ("angle", "Line122", "Line123", 131.5), "Blend_Z": ("z", "O", "Line123.end", 21.65), "Blend_R": ("rad", "Blend", 8),
                      "Nose_R": ("rad", "Nose", 14), "Bend_R": ("rad", "Arc21", 11)})
    near(d, "Sketch10", (63.22, -25.65))                         # the flank has two tangent places: the one that turns least
    drop_dim(d, "Sketch10", "D4")
    sketch_edit(d, "Sketch10", remove=["Line120"],
                points={"CC": (21.77, -17.55), "Line126.end": (29.51, -15.53), "E": (28.91, -13.95)},
                entities={"Corner": ("arc", "CC", "Line126.end", "E", "ccw"), "WingFace": ("line", "E", "Line121.start")},
                relations=[("tangent", "Line126", "Corner"), ("along_x", "WingFace")],
                dims={"WingFace_Z": ("z", "O", "E", 13.95), "RearEdge_A": ("angle", "WingFace", "Line126", 75.4), "Corner_R": ("rad", "Corner", 8), "Corner_Z": ("z", "O", "CC", 17.55)},
                why={"RearEdge_A": "see names()"})


def plate(d):
    """Sketch6, the plate's outline: the rear corner follows the arm's R8, 1 mm into the block's side."""
    sketch_edit(d, "Sketch6", remove=["Arc6"], refs={"CC10": sketch_ref(d, "Sketch10", near=(21.77, -17.55))},
                points={"CC": (-21.77, -17.55), "Line24.end": (-29.51, -15.53), "Line25.start": (-25.64, -10.55)},
                entities={"Corner": ("arc", "CC", "Line24.end", "Line25.start", "cw")},
                relations=[("coincident", "CC", "CC10"), ("tangent", "Line24", "Corner")])


def corner_rib(d):
    """Metal under the new rear corner: a sloped wall with a R4 round into the arm's side, climbing forward until it runs out in the
    plate's underside. Then the cutter's pass: D16 through everything, on the corner's own centre."""
    fm = cast(d.FeatureManager, "IFeatureManager")
    assert fm.EditRollback(3, "Mirror1")
    plane_named(d, "Plane_CornerRib", "Right Plane", 25, offset_name="Rib_X")
    sketch_from_intent(d, "Sketch_CornerRib", "Plane_CornerRib",
                       points={"A": (25, -6.65, -10.55), "T1": (25, -7.2, -11.65), "C": (25, -10.8, -9.95), "T2": (25, -10.8, -13.95), "E": (25, -5, -13.95), "F": (25, -5, -10.55)},
                       entities={"Slope": ("line", "A", "T1"), "Round": ("arc", "C", "T1", "T2", "cw"), "Wing": ("line", "T2", "E"), "Top": ("line", "E", "F"), "Block": ("line", "F", "A")},
                       relations=[("along_y", "Wing"), ("along_y", "Block"), ("along_z", "Top"), ("tangent", "Slope", "Round"), ("tangent", "Round", "Wing")],
                       dims={"Block_Z": ("z", "O", "F", 10.55), "Wing_Z": ("z", "O", "E", 13.95), "Top_Y": ("y", "O", "F", 5), "Rib_Y": ("y", "O", "A", 6.65),
                             "Rib_R": ("rad", "Round", 4), "Slope_A": ("angle", "Block", "Slope", 116.5)})
    sketch_from_intent(d, "Sketch_RibDirection", "Front Plane",
                       points={"A": (25, -6.65, 0), "B": (38.2, -2, 0), "H": (38.2, -6.65, 0)},
                       entities={"Dir": ("line", "A", "B"), "Level": ("c-line", "A", "H")},
                       relations=[("along_x", "Level"), ("same_x", "B", "H")],
                       dims={"Start_X": ("x", "O", "A", 25), "Start_Y": ("y", "O", "A", 6.65), "Climb_A": ("angle", "Level", "Dir", 19.5), "Dir_L": ("len", "Dir", 14)})
    d.ClearSelection2(True)
    assert feature(d, "Sketch_CornerRib").Select2(False, 0)
    sd = cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
    sd.Mark = 16                                                  # the direction of an extrusion
    for g in cast(feature(d, "Sketch_RibDirection").GetSpecificFeature2(), "ISketch").GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if not g.ConstructionGeometry:
            assert g.Select4(True, sd)
    f = fm.FeatureExtrusion3(True, False, False, 0, 0, 0.014, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
    assert f is not None
    cast(f, "IFeature").Name = "Boss_CornerRib"
    dim_rename(d, "D1@Boss_CornerRib", "Rib_L")
    s = sketch_from_intent(d, "Sketch_CornerPass", "Top Plane", points={"CC": (21.77, 0, -17.55)}, entities={"Cutter": ("circle", "CC", 16)},
                           relations=[("coincident", "CC", "CC10")], refs={"CC10": sketch_ref(d, "Sketch10", near=(21.77, -17.55))}, dims={"Corner_D": ("dia", "Cutter", 16)})
    extrude_named(d, s, "Cut_CornerPass", cut=True, through=True)
    fm.EditRollback(1, "")


def edges(d):
    """Every edge with its two faces: (feature, kind, normal or axis, box in mm, radius)."""
    out = []
    for e in cast(bodies(d)[0], "IBody2").GetEdges():
        e = cast(e, "IEdge")
        fs = []
        for f in e.GetTwoAdjacentFaces2():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            kind, v, r = ("plane", s.PlaneParams[:3], 0) if s.IsPlane() else ("cylinder", s.CylinderParams[3:6], round(s.CylinderParams[6] * 1e3, 3)) if s.IsCylinder() else ("other", (0, 0, 0), 0)
            fs.append((cast(f.GetFeature(), "IFeature").Name, kind, v, [q * 1e3 for q in f.GetBox()], r))
        out.append((e, fs))
    return out


def level(f, y):
    return f[1] == "plane" and abs(abs(f[2][1]) - 1) < 1e-6 and abs(f[3][1] - y) < 1e-3


def slot_wall(f):
    n, kind, v, b, r = f
    z = sorted((abs(b[2]), abs(b[5])))
    return kind != "other" and abs(abs(v[1]) - (kind == "cylinder")) < 1e-6 and b[0] > 40 and b[3] < 64 and z[0] > 32 and z[1] < 47


def slot_edges(d):
    out = [e for e, (f, g) in edges(d) if slot_wall(f) != slot_wall(g) and any(level(q, y) for q in (f, g) for y in (-4, -14))]
    assert len(out) == 28, len(out)
    return out


def rim(f):
    """A wall of the outline a cutter goes round: the front, the arm and its rear edge; not the block, the arm's root nor the rear corner."""
    n, kind, v, b, r = f
    if not n.startswith(("Boss-Extrude", "Mirror1")) or slot_wall(f):
        return False
    if kind == "plane":
        return abs(v[1]) < 1e-6 and abs(abs(v[2]) - 1) > 1e-6 and b[3] > 35
    z = max(abs(b[2]), abs(b[5]))
    return kind == "cylinder" and abs(abs(v[1]) - 1) < 1e-6 and b[3] > 35 and not (r == 3 and z > 17)


def is_rear(w):
    return w[1] == "plane" and w[3][0] < 31


def chamfer(d, name, width, picked):
    d.ClearSelection2(True)
    for e in picked:
        assert cast(e, "IEntity").Select4(True, None)
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(0, 1, width / 1e3, math.pi / 4, 0, 0, 0, 0)
    assert f is not None, (name, len(picked), whats_wrong(d))
    cast(f, "IFeature").Name = name
    dim_rename(d, "D1@" + name, "Edge_W")
    dim_rename(d, "D2@" + name, "Edge_A")


def break_edges(d):
    one = []
    for e, (f, g) in edges(d):
        a, b = rim(f), rim(g)
        if a and b:
            continue
        if not (a or b):
            continue
        w, o = (f, g) if a else (g, f)
        rear = is_rear(w)
        if level(o, -14):
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
        elif rear:
            continue
        elif level(o, 0) or (level(o, -5.1) and w[3][3] > 46.5) or o[0] == "Fillet22" or o[4] == 1.5:
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
        elif o[1] == "plane" and abs(abs(o[2][2]) - 1) < 1e-6 and o[3][0] > 46:
            one.append((0 if level(o, -14) else 2 if level(o, 0) else 1, len(one), e))
    assert len(one) == 41, len(one)
    chamfer(d, "Chamfer1", 1, [e for _, _, e in sorted(one)])     # the arm's underside first: SolidWorks refuses the set in another order


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    v0 = mass(d)["volume_mm3"]
    assert abs(v0 - 21312.323) < 0.01, v0
    rec = [r for r in fillet_record(d) if r["feature"] in ("Fillet_RootIn", "Fillet24", "Fillet22")]
    for n in ("Chamfer1", "Fillet_RearCornerEdge", "Fillet25", "Cut-Extrude8"):
        drop(d, n)
    wing(d)
    plate(d)
    set_dim(d, "D1@Boss-Extrude5", value_mm=8.9)
    set_dim(d, "D2@Boss-Extrude5", value_mm=1.1)
    set_dim(d, "D1@Sketch7", value_mm=5.05)
    fillet_reapply(d, rec)
    assert not whats_wrong(d), whats_wrong(d)
    corner_rib(d)
    finish(d)
    names(d)
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]]}


def finish(d):
    set_dim(d, "D8@Sketch6", value_mm=18.9)
    set_dim(d, "D1@Fillet_RootOut", value_mm=3.95)               # as high as the step, less 0.05: it runs into Fillet23's R3
    fillet_named(d, "Fillet_Pocket", 0.75, near=[(38, -4.1, 0)], radius_name="Pocket_R")
    assert not whats_wrong(d), whats_wrong(d)
    chamfer(d, "Chamfer_Slot", 0.5, slot_edges(d))
    break_edges(d)
    assert not whats_wrong(d), whats_wrong(d)
