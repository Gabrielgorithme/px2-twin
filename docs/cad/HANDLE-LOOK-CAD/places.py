"""Places of every part of A. Handles and PX2 in each configuration, read only. state["places_root"], state["places_out"] (json). Nothing saved."""
ROOT_, OUT_ = state["places_root"], state["places_out"]
assert not docs(), [x.GetPathName() for x in docs()]
out = {}
for f in state.get("places_files") or ("A. Handles", "PX2"):
    a = open_doc(ROOT_ + "\\Assemblies\\" + f + ".SLDASM", readonly=True)
    activate(a)
    outside = {c.GetPathName() for c in components(a) if c.GetSuppression2() != 0 and not c.GetPathName().lower().startswith(ROOT_.lower())}
    assert not outside, sorted(outside)[:5]
    for cfg in a.GetConfigurationNames():
        a.ShowConfiguration2(cfg)
        if state.get("places_rebuild"):
            a.EditRebuild3()
        out[f + "|" + cfg] = {c.Name2: [round(v, 9) for v in list(cast(c.Transform2, "IMathTransform").ArrayData)[:12]] for c in components(a) if c.GetSuppression2() != 0}
        print(f, cfg, len(out[f + "|" + cfg]), [(w["fonction"], w["nom"]) for w in whats_wrong(a)])
    swApp.CloseAllDocuments(True)
json.dump(out, open(OUT_, "w"))
