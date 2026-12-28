"""HandleStock: the shared blank of HandleLeft and HandleRight, 21 mm shorter. Part axes: x = thickness from the inside face, y = frame B's -x, z = frame B's z.
Old grip features go; the outline and the lever's room are corrected in their own sketches."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
T0 = time.time()


def ok(what):
    bad = [(w["fonction"], w["nom"]) for w in rebuild(d)]
    print("%5.1f s" % (time.time() - T0), what, "volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)), "errors", bad)
    return bad


def show_sketch(n):
    sk = cast(cast(feature(d, n), "IFeature").GetSpecificFeature2(), "ISketch")
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        o = cast(g, "ISketchLine" if g.GetType() == 0 else "ISketchArc")
        a, b = (cast(x, "ISketchPoint") for x in (o.GetStartPoint2(), o.GetEndPoint2()))
        print("   ", g.GetName(), "c" if g.ConstructionGeometry else "", [round(v * 1e3, 3) for v in (a.X, a.Y, b.X, b.Y)], "" if g.GetType() == 0 else round(o.GetRadius() * 1e3, 3))


close_own(discard=True)
d = open_doc(PARTS + r"\HandleStock.SLDPRT")
activate(d)
with quiet():
    # 1. what only made the old grip, and the arm's old pieces (loft, chamfer, helper planes): the two sketches below draw the arm in one go
    drop(d, ["Chamfer11", "VarFillet3", "Cut-Extrude5", "Chamfer10", "VarFillet1", "Fillet6", "Chamfer6", "Fillet2", "Fillet1", "Chamfer5", "Axis1", "Sketch5", "Axis2", "Sketch3", "Fillet12", "VarFillet2", "Fillet11", "Loft1",
             "Sketch10", "Sketch9", "Sketch11", "Plane2", "Plane1", "Axis3", "Fillet7", "Chamfer3", "Cut-Loft1", "Cut-Extrude1", "Sketch2"])
    print([n for n, t, e in names(d)])
    # 2. the side view: joint 26 under the top, front corner 13 x 15 mm, arm to its tip
    d.ClearSelection2(True)
    f = feature(d, "Sketch1")
    f.Select2(False, 0)
    d.EditSketch()
    sk = cast(cast(d.SketchManager, "ISketchManager").ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    n = 0
    for r in rm.GetRelations(0) or ():
        r = cast(r, "ISketchRelation")
        if r.GetRelationType() == C.swConstraintType_FIXED:
            rm.DeleteRelation(r)
            n += 1
    for k in ("D2", "D3"):                                         # drawn again below, from the origin
        d.ClearSelection2(True)
        if d.Extension.SelectByID2(k + "@Sketch1@" + d.GetTitle().split(".")[0] + ".Part", "DIMENSION", 0, 0, 0, False, 0, None, 0):
            print("dimension", k, "out", d.Extension.DeleteSelection2(0))
    cast(d.SketchManager, "ISketchManager").InsertSketch(False)
    print("fixed points freed", n)
    r = sketch_edit(d, "Sketch1", remove=["Arc5", "Arc3", "Arc4", "Line3", "Line4", "Line5", "Line6", "Line7", "Line8", "Line9", "Line10"],
        points={"Line1.start": (0, 61.156, -26), "Line2.end": (0, -30, 0), "G": (0, 1.1, -26), "F": (0, 1.1, -24), "c1": (0, -15.5, -24), "J": (0, -3.18, -12.88), "c2": (0, -11.9, -20.75), "T": (0, -11.9, -9), "B": (0, -16.14, -9),
                "E3": (0, -29.391, -10.626), "c4": (0, -30, -5.664), "E2": (0, -35, -5.664), "E1": (0, -35, -5), "c3": (0, -30, -5), "K": (0, -8, -8)},
        entities={"Joint": ("line", "G", "Line1.start"), "Foot": ("line", "F", "G"), "Low": ("arc", "c1", "J", "F", "cw"), "High": ("arc", "c2", "T", "J", "cw"), "Lip": ("line", "B", "T"), "Under": ("line", "E3", "B"),
                  "TipLow": ("arc", "c4", "E2", "E3", "ccw"), "Tip": ("line", "E1", "E2"), "TipHigh": ("arc", "c3", "Line2.end", "E1", "ccw"), "Under_On": ("c-line", "B", "K")},
        relations=[("coincident", "O", "Line2"), ("along_y", "Joint"), ("along_z", "Foot"), ("along_y", "Lip"), ("along_z", "Tip"), ("tangent", "Foot", "Low"), ("tangent", "Low", "High"), ("tangent", "High", "Lip"),
                   ("tangent", "Line2", "TipHigh"), ("tangent", "TipHigh", "Tip"), ("tangent", "Tip", "TipLow"), ("tangent", "TipLow", "Under"), ("equal", "TipHigh", "TipLow"), ("collinear", "Under_On", "Under")],
        dims={"Body_H": ("z", "O", "Line1.start", 26), "Rear_A": ("angle", "Joint", "Line1", 66.77618), "Tip_Y": ("y", "O", "E1", 35), "Tip_R": ("rad", "TipHigh", 5), "Under_A": ("angle", "Tip", "Under", 83), "Room_Y": ("y", "O", "K", 8), "Room_Z": ("z", "O", "K", 8),
              "Foot_H": ("len", "Foot", 2), "Corner_Y": ("y", "O", "T", 11.9), "Low_R": ("rad", "Low", 16.6), "High_R": ("rad", "High", 11.75), "Corner_L": ("y", "F", "T", 13), "Rear_Y": ("y", "O", "Line2.start", 50)},
        why={"Rear_A": "the rear face as it was: the bow piece sits on it"})
    print({k: r[k] for k in ("status", "moved_mm", "relations_not_added", "free")})
    show_sketch("Sketch1")
    ok("outline")
