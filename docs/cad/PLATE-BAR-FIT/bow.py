"""PLATE-BAR-FIT: PX2 opened read-only, never saved: errors, every part's place, what touches or nears the bar and both middle plates, Load and Preload (handle as each opens).
Inside SolidWorks with nothing open: state["pb_out"] (json). mm, mm3. Compare two readings with ../TENS-BAR-CAD/bow_diff.py's method in bow_cmp.py."""
T0 = time.time()
assert not docs(), len(docs())
A = open_doc(r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM", readonly=True)
activate(A)
WHO = ["A. Handles-1/Tensioner-1", "A. Slider-1/SliderBody_MidPlateV2-1", "A. Slider-1/MirrorSliderBody_MidPlateV2-2"]
OUT = {"opened_with": whats_wrong(A), "opened_in": A.ConfigurationManager.ActiveConfiguration.Name, "rows": {}}
place = lambda c: [*(round(v, 7) for v in cast(c.Transform2, "IMathTransform").ArrayData[:9]), *(round(v * 1e3, 5) for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12])]  # noqa: E731
for cfg in ("Load", "Preload"):
    if A.ConfigurationManager.ActiveConfiguration.Name != cfg:
        assert A.ShowConfiguration2(cfg)
    A.EditRebuild3()
    live = comps(A, resolved_only=True)
    r = dict(wrong=whats_wrong(A), sub_wrong=[w for s in ("A. Handles-1", "A. Slider-1") for w in whats_wrong(comp_doc(comp(s)))], handle=comp("A. Handles-1").ReferencedConfiguration, parts=len(live),
             status={n: comp(n).GetConstrainedStatus() for n in WHO}, places={q.Name2: place(q) for q in live if q.Transform2 is not None}, gaps={}, overlaps={})
    for n in WHO:
        c = comp(n)
        b, near = [v * 1e3 for v in c.GetBox(False, False)], []
        for q in live:
            if q.Name2 == n or q.GetChildren():
                continue
            g = q.GetBox(False, False)
            if g and all(b[i] - 2 <= g[i + 3] * 1e3 and g[i] * 1e3 <= b[i + 3] + 2 for i in range(3)):
                near.append(q)
        r["gaps"][n] = {q.Name2: round(clearance(A, c, q)["distance_mm"], 3) for q in near}
        h = interference(A, c)["hits"]
        r["overlaps"][n] = {(x["a"] if x["b"].endswith(n.split("/")[1]) else x["b"]): round(x["volume_mm3"], 4) for x in h if n.split("/")[1] in (x["a"] + " " + x["b"]).replace("/", " ").split()}
    OUT["rows"][cfg] = r
    print(cfg, round(time.time() - T0), r["wrong"], r["sub_wrong"], r["handle"], r["parts"], r["overlaps"], {k: v for k, v in r["gaps"][WHO[0]].items() if "MidPlate" in k})
json.dump(OUT, open(state["pb_out"], "w", newline="\n"), indent=1)
close_own()
print("left open", len(docs()))
