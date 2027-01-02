"""PLATE-BAR-FIT: the one pass on his files (run inside sw_run_script, nothing open): edit.py's redraw on SliderBody_MidPlateV2, saved only if it equals the rehearsal; then the mirror."""
H = r"C:\PX2work\wt2\w2\docs\cad\PLATE-BAR-FIT" + "\\"
exec(compile(open(H + "edit.py", encoding="utf-8").read(), "edit.py", "exec"), globals())
K = "C:\\Users\\gabri\\OneDrive\\PX2\\Components\\"
assert not docs(), "something is open"
d = open_doc(K + "SliderBody_MidPlateV2.SLDPRT")
inv, tree0 = inventory(d), [(f.Name, ftype(f)) for f in features(d)]
R = {"label": "read in SolidWorks, mm3, g", "before": mass(d)["volume_mm3"]}
try:
    redraw(d)
    print("rebuild", rebuild(d))
    R["wrong"], R["after"] = whats_wrong(d), mass(d)["volume_mm3"]
    R["diff"] = inventory_diff(inv, inventory(d))
    R["tree"] = {"before": [n for n, t in tree0], "after": [f.Name for f in features(d)]}
    q = sketch_quality(d, sketches=["Sketch13"])
    print(sketch_quality_table(q))
    assert not R["wrong"] and abs(R["after"] - 12627.26) < 0.05, R
    R["part_check"] = part_check(d, rebuild=False)
    R["flat_mill"] = str(flat_mill_check(d, "all"))[:3000]
    R["saved"] = str(save_verified(d))
except BaseException:
    swApp.CloseAllDocuments(True)
    raise
m = open_doc(K + "MirrorSliderBody_MidPlateV2.SLDPRT")
m.EditRebuild3() if hasattr(m, "EditRebuild3") else None
rebuild(m)
R["mirror"] = {"wrong": whats_wrong(m), "volume": mass(m)["volume_mm3"], "mass_g": mass(m)["mass_g"]}
assert not R["mirror"]["wrong"] and abs(R["mirror"]["volume"] - R["after"]) < 0.05, R["mirror"]
R["mirror"]["saved"] = str(save_verified(m))
print(json.dumps(R, indent=1, default=str))
json.dump(R, open(H + "applied.json", "w", encoding="utf-8", newline="\n"), indent=1, default=str)
swApp.CloseAllDocuments(True)
print("open", len(docs()))
