"""SMALL-PARTS, sear: inside the roller's pocket the cheeks are 0.3 thicker (inner face |y| 3.5 -> 3.2), so the two washers go.
The pocket's wall goes from R3.8 to R4.05 round the axle (RollerClear_R in Sketch1): the R0.75 round at its foot then starts at 3.30, and the roller's flat end
(to 3.2) runs on the flat. Only inside the pocket: higher up the nut, 3.31 half wide, runs between the cheeks, so Cheek-Extrude can't carry it.
Tree: the two pads go just before the first round; the two "layer steps" rounds then take the pocket's new foot edge instead of the one now buried.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: the rounds (step 4). If one refuses, close without saving: today's sear with its two washers stays valid.
Never leave the old round at the new depth, or a sharp foot: u 0.87 (simulated, fe_stop_notch)."""
import math

EDITS = ["Components/Sear.SLDPRT"]
VOLUME = (959.171, 963.151)             # new: shapes.py's +3.980 on the CAD's own number
AX = (6.4122, 8.9442)
#        name        cheek face  new face  grows   the round, its edges today
HALVES = (("Roller pad +Y", 1.75, 2.05, "+z", "Fillet layer steps R0.75 +Y", 12), ("Roller pad -Y", 8.75, 8.45, "-z", "Fillet layer steps R0.75 -Y", 9))
POCKET_MM2 = 21.545                     # inside R4.05, before the rounds


def cyl(d, r):
    return [i for _, i in find_faces(d, type="cylinder", radius_mm=r)
            if abs(i["origin"][0] * 1e3 - AX[0]) < 0.01 and abs(i["origin"][1] * 1e3 - AX[1]) < 0.01]


def wall(d, x, y, r):
    """Total wall of a bore, mm2."""
    return round(sum(i["area_mm2"] for _, i in find_faces(d, type="cylinder", radius_mm=r)
                     if abs(i["origin"][0] * 1e3 - x) < 0.01 and abs(i["origin"][1] * 1e3 - y) < 0.01), 2)


def pocket_face(d, z):
    """The flat of the pocket at part z (mm), found at a point 1.6 beside the axle."""
    p = ((AX[0] + 1.6) / 1e3, AX[1] / 1e3, z / 1e3)
    f, i = find_faces(d, type="plane", near=p)[0]
    q = cast(f, "IFace2").GetClosestPointOn(*p)
    assert math.dist(q[:3], p) < 1e-6 and abs(abs(i["normal"][2]) - 1) < 1e-6, (z, i, q)
    return f, i


def foot_edge(d, z):
    """The pocket's foot: the arc of R4.05 round the axle at part z."""
    got = []
    for e, i in find_edges(d, kind="circle", radius_mm=4.05):
        c = cast(e.GetCurve(), "ICurve").CircleParams
        if abs(c[0] * 1e3 - AX[0]) < 0.01 and abs(c[1] * 1e3 - AX[1]) < 0.01 and abs(c[2] * 1e3 - z) < 0.002:
            got.append(e)
    return got


def pad(d, name, z, z_new, toward):
    f, i = pocket_face(d, z)
    assert abs(i["area_mm2"] - POCKET_MM2) < 0.1, ("the pocket is not the face this was worked out on", i)
    had = {x.Name for x in features(d)}
    sm = cast(d.SketchManager, "ISketchManager")
    d.ClearSelection2(True)
    assert cast(f, "IEntity").Select4(False, None)
    sm.InsertSketch(True)
    assert sm.ActiveSketch is not None, "no sketch opened on the pocket's face"
    d.ClearSelection2(True)
    edges = cast(f, "IFace2").GetEdges()                 # the face as a whole converts only its hole: edge by edge instead
    assert len(edges) == 5, len(edges)
    for k, e in enumerate(edges):
        assert cast(e, "IEntity").Select4(k > 0, None)
    assert sm.SketchUseEdge3(False, False), "the face's outline did not convert"
    sm.InsertSketch(True)
    new = [x for x in features(d) if x.Name not in had and x.GetTypeName2() == "ProfileFeature"]
    assert len(new) == 1, new
    new[0].Name = "Sketch " + name
    assert cast(new[0].GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3, "the converted outline is not fully defined"
    r = extrude_named(d, "Sketch " + name, name, 0.3, "CheekPad_T", toward=toward)
    assert r["bodies"] == 2 and not r["errors"], r
    _, j = pocket_face(d, z_new)
    assert abs(j["area_mm2"] - POCKET_MM2) < 0.1, j
    assert len(foot_edge(d, z_new)) == 1, (name, len(foot_edge(d, z_new)))


def refit(d, name, z_new, count):
    """The round takes the pocket's new foot edge; the other edges stay."""
    f = feature(d, name)
    g = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
    assert abs(g.DefaultRadius * 1e3 - 0.75) < 1e-6, name
    assert g.AccessSelections(d, None), name
    try:
        keep = [e for e in (cast(x, "IEdge") for x in (g.Edges or ()) if x is not None) if e is not None]
        new = foot_edge(d, z_new)                       # read once: every edge of the part is looked at
        keep = [e for e in keep if not any(swApp.IsSame(e, n) == 1 for n in new)]
        print(name, "edges held", len(keep), "foot edge", len(new))
        assert len(new) == 1 and len(keep) == count - 1, (name, len(keep), len(new), "edges kept / new")
        g.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, keep + new)
        ok = f.ModifyDefinition(g, d, None)
    except Exception:
        g.ReleaseSelectionAccess()
        raise
    if not ok:
        g.ReleaseSelectionAccess()
    assert ok, name + " refused the new edge"


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)

    # 1. the sear this was worked out on
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.02, mass(d)
    for n, v in (("RollerClear_R@Sketch1", 3.8), ("RollerBoss_R@Sketch1", 2.2), ("Roller_X@Sketch1", 6.4122), ("Roller_Y@Sketch1", 8.9442)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-4, n
    order = [f.Name for f in features(d)]
    assert order.index(HALVES[0][4]) < order.index(HALVES[1][4]), order
    rec = {r["feature"]: len(r["edges"]) for r in fillet_record(d)}
    for h in HALVES:
        assert rec[h[4]] == h[5], rec
    bores = [(0.0, 0.0, 1.5), (-3.299, -5.6006, 1.5), (2.51, 2.98, 0.75)]
    before = [wall(d, *b) for b in bores]

    # 2. the pocket's wall
    set_dim(d, "RollerClear_R@Sketch1", value_mm=4.05)
    assert not rebuild(d), whats_wrong(d)
    assert cast(feature(d, "Sketch1").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    print("wall moved, volume", mass(d)["volume_mm3"])

    # 3. the pads, before the first round
    fm = cast(d.FeatureManager, "IFeatureManager")
    with quiet(check_dialogs=False):
        assert fm.EditRollback(C.swMoveRollbackBarToBeforeFeature, HALVES[0][4]), "no rollback"
        for name, z, z_new, toward, _, _ in HALVES:
            pad(d, name, z, z_new, toward)
        # 4. the rounds, one at a time, the bar just behind each
        for _, _, z_new, _, fillet, count in HALVES:
            fm.EditRollback(C.swMoveRollbackBarToAfterFeature, fillet)
            refit(d, fillet, z_new, count)
        fm.EditRollback(C.swMoveRollbackBarToEnd, "")
    assert not rebuild(d), whats_wrong(d)

    # 5. read back
    rec2 = {r["feature"]: len(r["edges"]) for r in fillet_record(d)}
    assert rec2 == rec, (rec, rec2)
    assert len(body_list(d)) == 2, "not two halves any more"
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.1, v
    assert [wall(d, *b) for b in bores] == before, "another hole changed"
    axle = wall(d, *AX, 1.0)
    assert abs(axle - 2 * math.pi * 2 * 2.05) < 0.1, axle
    flats = [pocket_face(d, h[2])[1]["area_mm2"] for h in HALVES]
    assert all(abs(a - 17.71) < 0.05 for a in flats), flats
    rounds = [i for _, i in find_faces(d, type="torus", radius_mm=0.75) if abs(i["major_mm"] - 3.30) < 0.01]
    assert len(rounds) >= 2 and all(i["concave"] for i in rounds), rounds
    assert len(cyl(d, 3.8)) == 0 and len(cyl(d, 4.05)) == 2, "the pocket's wall"
    return {"volume_mm3": v, "axle_bore_mm2": axle, "pocket_flats_mm2": flats, "edges": rec2}
