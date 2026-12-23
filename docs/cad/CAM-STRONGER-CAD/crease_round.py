"""CAM-STRONGER-CAD, the one small correction: a round on the sharp inside corner where the pad's R3 run-out (toward the window's tip) meets
the hub foot, from (1.15, 11.217, -0.6) to (1.708, 11.460, -0.269) part mm. Without it that corner has no converged stress.
Runs in SolidWorks on the ACTIVE part, at the end of the tree. Saves nothing. RADII: tried largest first, the first clean one stays."""
d = active_doc()
m = cast(d, "IModelDoc2")
fm = cast(m.FeatureManager, "IFeatureManager")
P = [(1.339, 11.261, -0.469), (1.528, 11.344, -0.359)]        # two points of the same edge


def crease():
    for b in cast(d, "IPartDoc").GetBodies2(0, True):
        for e in cast(b, "IBody2").GetEdges():
            e = cast(e, "IEdge")
            if all(math.dist(e.GetClosestPointOn(*[x / 1e3 for x in p])[:3], [x / 1e3 for x in p]) < 2e-6 for p in P):
                return e
    raise LookupError("crease")


v0, inv0, got = mass(d)["volume_mm3"], inventory(d), None
with quiet():
    for r, opt in [(r, o) for r in globals().get("RADII", [0.4, 0.3, 0.25, 0.2]) for o in (2 | 64 | 128, 1 | 2 | 64 | 128, 2 | 64)]:
        m.ClearSelection2(True)
        cast(crease(), "IEntity").Select4(False, None)
        n0 = {x.Name for x in features(d)}
        f = fm.FeatureFillet3(opt, r / 1e3, 0, 0, 0, 0, 0, None, None, None, None, None, None, None)
        new = [x for x in features(d) if x.Name not in n0]
        ww = whats_wrong(d)
        print("R", r, "options", opt, "made", [x.Name for x in new], "volume", mass(d)["volume_mm3"], ww)
        if new and not ww:
            new[-1].Name = "Fillet_RunoutCrease_R" + str(r).replace(".", "")
            got = r
            break
        for x in new:
            m.ClearSelection2(True)
            x.Select2(False, 0)
            m.Extension.DeleteSelection2(0)
print("round R", got, "volume", v0, "->", mass(d)["volume_mm3"], "bodies", len(bodies(d)), "errors", whats_wrong(d))
print("diff", inventory_diff(inv0, inventory(d)))
