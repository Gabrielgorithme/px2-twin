"""TENSIONER-SLOT-NOSE: PX2 read-only, Load and Preload: distance from the Tensioner to every resolved part within 30 mm of its
box (IModelDoc2.ClosestDistance), then the overlaps. state["tag"] = before | after -> scratch/tn/asm_<tag>.json. Nothing saved."""
out, p = {}, r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM"
top = as_specific(open_doc(p))
m = cast(top, "IModelDoc2")
start = cast(m.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
for cfg in ("Load", "Preload"):
    if start != cfg or cfg == "Preload":
        m.ShowConfiguration2(cfg)
    t = comps(top, r"(^|/)Tensioner-\d+$")
    r = {"tensioner": [c.Name2 for c in t]}
    r["clearance"] = clearances(top, t[0], None, 5.0, 200)
    r["interference"] = interference(top, t[0])["hits"]
    out[cfg] = r
    print(cfg, r["tensioner"], [(x["b"], x["distance_mm"]) for x in r["clearance"] if x["distance_mm"] is None or 0 < x["distance_mm"] < 6], r["interference"])
json.dump(out, open(r"C:\PX2work\wt2\w1\scratch\tn\asm_%s.json" % state["tag"], "w"), indent=1)
swApp.CloseAllDocuments(True)
print("open after:", [x.GetTitle() for x in docs()])
