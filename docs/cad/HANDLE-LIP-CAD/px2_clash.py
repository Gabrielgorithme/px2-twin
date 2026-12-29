"""Overlaps of the right cam assembly with everything else in PX2, configuration Preload, read only -> state["clash_out"] (json). state["px2_root"]: his file before, or the new one."""
R_ = state["px2_root"]
assert not docs()
d = activate(open_doc(R_ + r"\Assemblies\PX2.SLDASM", readonly=True))
out = {}
with quiet():
    d.ShowConfiguration2("Preload")
    d.EditRebuild3()
    for c in components(d):
        if c.GetSuppression2() != 0 and c.Name2.startswith("MirrorA. Cam-3/") and bodies(c):
            for h in interference(d, c.Name2)["hits"]:
                out[" / ".join(sorted((h["a"], h["b"])))] = round(h["volume_mm3"], 3)
json.dump(out, open(state["clash_out"], "w"), indent=1)
print(len(out), sum(out.values()))
swApp.CloseAllDocuments(True)
