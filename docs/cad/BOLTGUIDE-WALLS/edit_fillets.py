"""BOLTGUIDE-WALLS, after edit_sketch.py: give the part's own Fillet1 (R5) and Fillet2 (R2) the edges the slopes made.
Fillet1: the four top edges. Fillet2: the two concave edges where the rear slope starts.
Runs inside SolidWorks on the active document; does not save."""
d = active_doc()


def edges_at(X, z):
    return [e for e, i in find_edges(d, kind="line", along="y")
            if abs(i["mid"][0] * 1e3 - X) < 0.01 and abs(i["mid"][2] * 1e3 - z) < 0.01]


def reassign(name, pts, n):
    f = feature(d, name)
    dat = cast(f.GetDefinition(), "ISimpleFilletFeatureData2")
    dat.AccessSelections(d, None)
    es = [e for p in pts for e in edges_at(*p)]
    assert len(es) == n, (name, len(es))
    dat.Edges = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, es)
    ok = f.ModifyDefinition(dat, d, None)
    if not ok:
        dat.ReleaseSelectionAccess()
    print(name, "R", dat.DefaultRadius * 1e3, "edges", n, "ok", ok)


with quiet():
    reassign("Fillet1", [(152.078, 1.78), (155.766, 1.78)], 4)
    reassign("Fillet2", [(147.6, 0.15)], 2)
    d.ForceRebuild3(False)
print(whats_wrong(d))
