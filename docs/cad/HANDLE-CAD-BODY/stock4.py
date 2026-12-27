"""Fourth part of stock.py: the arm's round top edge, one variable fillet: R6.1 along the body, R1 round the tip and under it (as it was)."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)


def mark(d, m):
    q = cast(cast(d.SelectionManager, "ISelectionMgr").CreateSelectData(), "ISelectData")
    q.Mark = m
    return q


HALF = 18.2                                                          # the R6.1 holds to here, half-way along the taper, as in the old fillet's points
NEAR = [(13, 28, 0), (12.45, 0.1, 0), (8.7, -12.3, 0), (6.8, -17.7, 0), (4.5, -24.2, 0), (1.3, -33.5, -1.4), (0.75, -35, -5.33), (1.4, -33, -9.0), (5.1, -22.4, -9.8)]
with quiet():
    if any(n == "Fillet_TopRound" for n, t, e in names(d)):
        drop(d, ["Fillet_TopRound", "Split_RoundMark", "Sketch_RoundMark"])
    fm = cast(d.FeatureManager, "IFeatureManager")
    assert fm.EditRollback(C.swMoveRollbackBarToAfterFeature, "Fillet_RoomFloor")
    # a small mark on the top face's outer edge: the fillet needs a corner point there to hold its radius, and takes the whole mark away
    s = sketch_from_intent(d, "Sketch_RoundMark", plane_facing(d, "z"), points={"a": (5, -HALF, 0), "b": (8, -HALF, 0), "c": (8, 1 - HALF, 0), "e": (5, 1 - HALF, 0)},
        entities={"Mark": ("line", "a", "b"), "Out": ("line", "b", "c"), "Back": ("line", "c", "e"), "In": ("line", "e", "a")}, relations=[("along_x", "Mark"), ("along_x", "Back"), ("along_y", "In"), ("along_y", "Out")],
        dims={"Hold_Y": ("y", "O", "a", HALF), "Mark_W": ("y", "a", "e", 1), "In_X": ("x", "O", "a", 5), "Out_X": ("x", "O", "b", 8)})
    d.ClearSelection2(True)
    top = [cast(x, "IFace2") for b in as_specific(d).GetBodies2(0, True) for x in cast(b, "IBody2").GetFaces()]
    top = [x for x in top if cast(x.GetSurface(), "ISurface").IsPlane() and max(abs(v) for v in (x.GetBox()[2], x.GetBox()[5])) < 1e-6]
    assert len(top) == 1, len(top)
    assert cast(top[0], "IEntity").Select4(False, mark(d, 1))
    assert d.Extension.SelectByID2("Sketch_RoundMark", "SKETCH", 0, 0, 0, True, 4, None, 0)
    d.InsertSplitLineProject(False, False)
    f = next(x for x in features(d) if x.Name.startswith("Split Line"))
    f.Name = "Split_RoundMark"
    d.ClearSelection2(True)
    for p in NEAR:
        e = min([cast(x, "IEdge") for b in as_specific(d).GetBodies2(0, True) for x in cast(b, "IBody2").GetEdges()],
                key=lambda x: math.dist([v * 1e3 for v in x.GetClosestPointOn(p[0] / 1e3, p[1] / 1e3, p[2] / 1e3)[:3]], p))
        gap = math.dist([v * 1e3 for v in e.GetClosestPointOn(p[0] / 1e3, p[1] / 1e3, p[2] / 1e3)[:3]], p)
        assert gap < 0.8, (p, gap)
        assert cast(e, "IEntity").Select4(True, None), p
    n = len(NEAR) + 1
    D = lambda k, v=0.0: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [v] * k)
    f = cast(d.FeatureManager, "IFeatureManager").FeatureFillet3(1 | 4 | 64 | 128, 0.001, 0.001, 0, 1, 0, 0, D(n, 0.001), D(n), D(n), D(n), D(0), D(0), D(0))      # refused without tangent propagation (1)
    print("fillet", f is not None, [(w["fonction"], w["nom"]) for w in rebuild(d)])
    if f is not None:
        f = cast(f, "IFeature")
        f.Name = "Fillet_TopRound"
        v = cast(f.GetDefinition(), "IVariableFilletFeatureData2")
        assert v.AccessSelections(d, None)
        try:
            v.DefaultRadius = 0.001                              # what the tangent edges beyond the picked ones get
            v.TransitionType = 0
            seen = {}
            for i in range(v.FilletEdgeCount):
                e = cast(v.GetFilletEdgeAtIndex(i), "IEdge")
                for q in (e.GetStartVertex(), e.GetEndVertex()):
                    q = cast(q, "IVertex")
                    p = [round(c * 1e3, 2) for c in q.GetPoint()]
                    r = 6.1 if p[0] > 5 and p[2] > -0.01 else 1.0
                    v.SetRadius(q, r / 1e3)
                    seen[tuple(p)] = r
            print(seen)
            print("modified", f.ModifyDefinition(v, d, None))
        except Exception:
            v.ReleaseSelectionAccess()
            raise
    fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    print([(w["fonction"], w["nom"]) for w in rebuild(d)], mass(d)["volume_mm3"], len(bodies(d)))
