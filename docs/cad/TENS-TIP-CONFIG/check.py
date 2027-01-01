"""TENS-TIP-CONFIG: PX2 opened read-only, never saved: the three bars swapped in Load and Preload, handle down and folded.
Run in SolidWorks with ROOT, OUTFILE and nothing open. Errors, every part's place, the bar's gaps (mm) and overlaps (mm3), mass."""
assert not docs(), len(docs())
A = open_doc(os.path.normpath(ROOT + "/Assemblies/PX2.SLDASM"), readonly=True)
activate(A)
bar = lambda: comp("A. Handles-1/Tensioner-1")  # noqa: E731
assert bar().GetPathName().replace("\\", "/").lower().startswith(ROOT.lower()), bar().GetPathName()
OUT = {"opened_with": whats_wrong(A), "as_opened": [A.ConfigurationManager.ActiveConfiguration.Name, comp("A. Handles-1").ReferencedConfiguration, bar().ReferencedConfiguration], "rows": {}}
OUT["mass_as_opened_g"] = mass(A)["mass_g"]
T0 = time.time()
place = lambda c: [*(round(v, 7) for v in cast(c.Transform2, "IMathTransform").ArrayData[:9]), *(round(v * 1e3, 5) for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12])]  # noqa: E731


def boxes(c, pad):
    b, o = [v * 1e3 for v in c.GetBox(False, False)], []
    for q in comps(A):
        if q.Name2 == c.Name2 or q.GetSuppression2() not in (2, 3) or q.GetChildren():
            continue
        g = q.GetBox(False, False)
        if g and all(b[i] - pad <= g[i + 3] * 1e3 and g[i] * 1e3 <= b[i + 3] + pad for i in range(3)):
            o.append(q)
    return o


for cfg in CFGS:
    if A.ConfigurationManager.ActiveConfiguration.Name != cfg:
        assert A.ShowConfiguration2(cfg)
    for pos in ("Down", "Folded"):
        h = comp("A. Handles-1")
        if h.ReferencedConfiguration != pos:
            h.ReferencedConfiguration = pos
        for tip in ("Default", "Tip B clean", "Tip B Fusion", "Default"):
            key = f"{cfg}/{pos}/{tip}"
            key += " again" if key in OUT["rows"] else ""
            bar().ReferencedConfiguration = tip
            A.EditRebuild3()
            c = bar()
            assert c.ReferencedConfiguration == tip, key
            r = dict(wrong=whats_wrong(A), handles_wrong=whats_wrong(comp_doc(comp("A. Handles-1"))), parts=len(comps(A, resolved_only=True)), bar_g=round(sum(cast(b, "IBody2").GetMassProperties(2810)[5] for b in bodies(c)) * 1e3, 3),
                     places={q.Name2: place(q) for q in comps(A, resolved_only=True) if q.Transform2 is not None})
            if not key.endswith("again"):
                n = boxes(c, 3)
                r["gaps"] = sorted([round(clearance(A, c, q)["distance_mm"], 3), q.Name2] for q in n)
                r["overlaps"] = sorted([x["a"] if x["b"].endswith("Tensioner-1") else x["b"], round(x["volume_mm3"], 4)] for x in interference(A, c)["hits"] if "Tensioner-1" in x["a"] + x["b"])
            OUT["rows"][key] = r
            print(key, round(time.time() - T0), r["wrong"], r["handles_wrong"], r["parts"], r["bar_g"], r.get("overlaps"), r.get("gaps", [])[:12])
json.dump(OUT, open(OUTFILE, "w", newline="\n"), indent=1)
