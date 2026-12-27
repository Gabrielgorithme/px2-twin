"""HandleLeft and HandleRight after their blank changed: the holes, seats and reliefs of the old grip go, everything else hangs on the same sketches as before."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())


NUT_FLOOR = 25.8759                                               # from the plane x = 0, as before


def keep_points(d, name, keep):
    """a hole's place sketch: only the points at these places (y, z of the part) stay"""
    d.ClearSelection2(True)
    f = feature(d, name)
    f.Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    X = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    n = 0
    for q in sk.GetSketchPoints2() or ():
        q = cast(q, "ISketchPoint")
        p = [(q.X * X[j] + q.Y * X[3 + j] + q.Z * X[6 + j] + X[9 + j]) * 1e3 for j in range(3)]
        if min(math.dist(p[1:], k) for k in keep) > 0.01:
            d.ClearSelection2(True)
            assert q.Select4(False, None)
            d.Extension.DeleteSelection2(0)
            n += 1
    left = [[round((cast(q, "ISketchPoint").X * X[j] + cast(q, "ISketchPoint").Y * X[3 + j] + X[9 + j]) * 1e3, 3) for j in range(3)] for q in sk.GetSketchPoints2() or ()]
    st = sk.GetConstrainedStatus()
    sm.InsertSketch(True)
    print("  ", name, "points out", n, "left", left, "status", st)


L, R = open_doc(PARTS + r"\HandleLeft.SLDPRT"), open_doc(PARTS + r"\HandleRight.SLDPRT")
if "left" in state.get("sides_do", ("left", "right")):
    d = activate(L)
    with quiet():
        drop(d, ["Tap Drill for M4 Tap2", "CrankRelief140_DogBone", "CrankRelief140_DogBone_Sketch", "CrankRelief140_B", "CrankRelief140_B_Sketch"])
        keep_points(d, "Sketch2", [(-12.366, -15.451), (-5.698, -6.853)])
        report_state(d, "HandleLeft")
if "right" in state.get("sides_do", ("left", "right")):
    d = activate(R)
    with quiet():
        drop(d, ["Cut-Extrude3", "Sketch24", "M4 Clearance Hole2", "CrankRelief140_B", "CrankRelief140_B_Sketch"])
        for n in ("Sketch15", "Sketch17"):
            keep_points(d, n, [(-53.882, -3.282), (-47.213, 5.317)])
        report_state(d, "HandleRight")
for d in (L, R):
    print(d.GetTitle(), [x for x in names(d) if not x[0].endswith("-HandleStock")])
if "nut" in state.get("sides_do", ("left", "right", "nut")):
    # the front nut's pocket, drawn again on this part's own hole: the old one hung on an edge and ended at a corner of the blank, both gone
    d = activate(R)
    with quiet():
        drop(d, ["Fillet1", "Cut-Extrude2", "Sketch13", "Sketch19", "Cut_NutPocket", "Sketch_NutPocket"])
        y0, z0, r = -100.122, 9.985, 7 / math.sqrt(3)
        H = {"P%d" % i: (0, y0 + r * math.sin(math.radians(60 * i)), z0 + r * math.cos(math.radians(60 * i))) for i in range(6)}
        s = sketch_from_intent(d, "Sketch_NutPocket", plane_facing(d, "x"), points=dict(H, c=(0, y0, z0)),
            entities=dict({"L%d" % i: ("line", "P%d" % i, "P%d" % ((i + 1) % 6)) for i in range(6)}, In=("c-circle", "c", 7)),
            relations=[("coincident", "c", "Hole"), ("along_z", "L1")] + [("tangent", "L%d" % i, "In") for i in range(6)] + [("along_z", "L4"), ("parallel", "L0", "L3"), ("parallel", "L2", "L5")],
            dims={"Nut_W": ("dia", "In", 7), "Hex_A": ("angle", "L0", "L1", 120), "Hex_B": ("angle", "L1", "L2", 120)}, refs={"Hole": sk_point(d, "Sketch12", (26.86, -100.122, 9.985))})
        print(s["status"], s["relations_not_added"])
        print(extrude_named(d, s, "Cut_NutPocket", NUT_FLOOR, "Floor_X", cut=True, toward="+x"))
        x = 25.7
        print(fillet_named(d, "Fillet_NutPocket", 0.5, near=[(x, y0 + r * math.sin(math.radians(60 * i)), z0 + r * math.cos(math.radians(60 * i))) for i in range(6)], radius_name="Nut_R", tangent=False))
        report_state(d, "HandleRight")
        print(whats_wrong(d))
if "relief" in state.get("sides_do", ("left", "right", "nut", "relief")):
    # the Tensioner's corner relief lies on the blank's top face and hung on its inside edge: both are new ones now
    for d, p in ((L, (13.221, -30, 3.147)), (R, (26.86, -72, 15.317))):
        activate(d)
        with quiet():
            feature(d, "Sk_TensionerCornerRelief").Select2(False, 0)
            d.EditSketch()
            sm = cast(d.SketchManager, "ISketchManager")
            rm = cast(cast(sm.ActiveSketch, "ISketch").RelationManager, "ISketchRelationManager")
            for r in rm.GetRelations(0) or ():
                r = cast(r, "ISketchRelation")
                if r.GetRelationType() == C.swConstraintType_COLINEAR:
                    rm.DeleteRelation(r)
            sm.InsertSketch(False)
            print(d.GetTitle(), sketch_edit(d, "Sk_TensionerCornerRelief", relations=[("collinear", "Line1", "TopEdge")], refs={"TopEdge": p})["status"])
            tops = [cast(x, "IFace2") for b in as_specific(d).GetBodies2(0, True) for x in cast(b, "IBody2").GetFaces()]
            tops = [x for x in tops if cast(x.GetSurface(), "ISurface").IsPlane() and abs(abs(cast(x.GetSurface(), "ISurface").PlaneParams[2]) - 1) < 1e-6 and abs(cast(x.GetSurface(), "ISurface").PlaneParams[5] * 1e3 - p[2]) < 0.01]
            assert len(tops) == 1
            d.ClearSelection2(True)
            feature(d, "Sk_TensionerCornerRelief").Select2(False, 0)
            cast(tops[0], "IEntity").Select4(True, cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData"))
            print("sketch plane", d.Extension.ChangeSketchPlane(C.swThisConfiguration, None))
            report_state(d, d.GetTitle())
