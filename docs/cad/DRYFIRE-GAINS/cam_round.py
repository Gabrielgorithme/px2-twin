"""DRYFIRE-GAINS: round on the cable groove's sharp end corner in the cam (coordinator 12-23, from CAM-STRONGER-CAD's audit), floor to
wall, from (1.5777, 10.8762, -0.6) to (1.6356, 11.2751, -0.6) part mm. Runs in SolidWorks on the ACTIVE part, at the end of the tree.
Saves nothing. RADII: largest first, the first clean one stays."""
d = active_doc()
m = cast(d, "IModelDoc2")
fm = cast(m.FeatureManager, "IFeatureManager")
SX = globals().get("SX", 1)
ENDS = [(1.5777, 10.8762, -0.6), (1.6356, 11.2751, -0.6)]


def corner():
    hits = []
    for b in cast(d, "IPartDoc").GetBodies2(0, True):
        for e in cast(b, "IBody2").GetEdges():
            e = cast(e, "IEdge")
            c = e.GetCurveParams3()
            c = cast(c, "ICurveParamData")
            q = [[abs(v) * 1e3 if i == 0 else v * 1e3 for i, v in enumerate(p)] for p in (c.StartPoint, c.EndPoint)]
            for a, z in (q, q[::-1]):
                if all(abs(abs(a[i]) - abs(ENDS[0][i])) < 2e-3 and abs(abs(z[i]) - abs(ENDS[1][i])) < 2e-3 for i in range(3)):
                    hits.append(e)
    assert len(hits) == 1, len(hits)
    return hits[0]


v0, inv0, got, log = mass(d)["volume_mm3"], inventory(d), None, []
with quiet():
    for r, opt in [(r, o) for r in globals().get("RADII", [0.2, 0.15, 0.1]) for o in (2 | 64 | 128, 1 | 2 | 64 | 128, 2 | 64)]:
        m.ClearSelection2(True)
        cast(corner(), "IEntity").Select4(False, None)
        n0 = {x.Name for x in features(d)}
        fm.FeatureFillet3(opt, r / 1e3, 0, 0, 0, 0, 0, None, None, None, None, None, None, None)
        new = [x for x in features(d) if x.Name not in n0]
        ww = whats_wrong(d)
        log.append([r, opt, [x.Name for x in new], mass(d)["volume_mm3"], str(ww)])
        if new and not ww:
            new[-1].Name = "Fillet_GrooveEnd_R" + str(r).replace(".", "")
            faces = [[round(v * 1e3, 3) for v in cast(f, "IFace2").GetBox()] for f in new[-1].GetFaces()]
            got = dict(R=r, option=opt, faces=faces)
            break
        for x in new:
            m.ClearSelection2(True)
            x.Select2(False, 0)
            m.Extension.DeleteSelection2(0)
result = dict(got=got, log=log, volume=[v0, mass(d)["volume_mm3"]], bodies=len(bodies(d)), errors=whats_wrong(d), diff=inventory_diff(inv0, inventory(d)))
