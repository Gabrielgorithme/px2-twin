"""TENS-BAR-CAD: PX2 opened read-only, never saved: errors, every part's place, what touches or nears the bar, in Load and Preload, handle down and folded. Inside SolidWorks with nothing open: state["tb_root"], state["tb_out"] (json), state["tb_cfgs"].
Distances mm, overlaps mm3."""
T0 = time.time()
assert not docs(), len(docs())
A = open_doc(state["tb_root"] + r"\Assemblies\PX2.SLDASM", readonly=True)
activate(A)
BAR = "A. Handles-1/Tensioner-1"
assert comp(BAR).GetPathName().lower().startswith(state["tb_root"].lower()), comp(BAR).GetPathName()
OUT = {"opened_with": whats_wrong(A), "opened_in": [A.ConfigurationManager.ActiveConfiguration.Name, comp("A. Handles-1").ReferencedConfiguration], "rows": {}}
if os.path.exists(state["tb_out"]):
    OUT["rows"] = json.load(open(state["tb_out"]))["rows"]
place = lambda c: [*(round(v, 7) for v in cast(c.Transform2, "IMathTransform").ArrayData[:9]), *(round(v * 1e3, 5) for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12])]  # noqa: E731
for cfg in state["tb_cfgs"]:
    if A.ConfigurationManager.ActiveConfiguration.Name != cfg:
        assert A.ShowConfiguration2(cfg)
    for pos in ("Down", "Folded"):
        h = comp("A. Handles-1")
        if h.ReferencedConfiguration != pos:
            h.ReferencedConfiguration = pos
        A.EditRebuild3()
        c, live = comp(BAR), comps(A, resolved_only=True)
        r = dict(wrong=whats_wrong(A), handles_wrong=whats_wrong(comp_doc(comp("A. Handles-1"))), parts=len(live), places={q.Name2: place(q) for q in live if q.Transform2 is not None})
        b, near = [v * 1e3 for v in c.GetBox(False, False)], []
        for q in live:
            if q.Name2 == c.Name2 or q.GetChildren():
                continue
            g = q.GetBox(False, False)
            if g and all(b[i] - 3 <= g[i + 3] * 1e3 and g[i] * 1e3 <= b[i + 3] + 3 for i in range(3)):
                near.append(q)
        r["gaps"] = sorted([round(clearance(A, c, q)["distance_mm"], 3), q.Name2] for q in near)
        r["overlaps"] = sorted([x["a"] if x["b"].endswith("Tensioner-1") else x["b"], round(x["volume_mm3"], 4)] for x in interference(A, c)["hits"] if "Tensioner-1" in x["a"] + x["b"])
        OUT["rows"][cfg + "/" + pos] = r
        print(cfg, pos, round(time.time() - T0), r["wrong"], r["handles_wrong"], r["parts"], "near", len(near), r["overlaps"], [g for g in r["gaps"] if g[0] < 1.5])
json.dump(OUT, open(state["tb_out"], "w", newline="\n"), indent=1)
