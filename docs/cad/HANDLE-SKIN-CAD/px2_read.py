"""PX2 and A. Handles opened from state["skin_root"], rebuilt, read, closed, never saved: rebuild messages and every part's place in each configuration, the tensioner's configuration -> scratch/cad/px2_<state["tag"]>.json"""
ROOT = state.get("skin_root") or r"C:\PX2work\sw_jobs\HANDLE-SKIN-CAD\r1"
out = {}
for a in ("A. Handles", "PX2"):
    t0 = time.time()
    d = open_doc(ROOT + "\\Assemblies\\" + a + ".SLDASM")
    act = lambda: cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
    first = act()
    for c in [first] + [c for c in d.GetConfigurationNames() if c != first]:
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        cs = [x for x in components(d) if x.GetSuppression2() != 0]
        out[a + "|" + c] = {"messages": [[w["fonction"], w["nom"], w["avertissement"]] for w in whats_wrong(d)], "places": {x.Name2: [float(v) for v in cast(x.Transform2, "IMathTransform").ArrayData][:12] for x in cs},
                            "tensioner": sorted({x.ReferencedConfiguration for x in cs if x.Name2.split("/")[-1].startswith("Tensioner")}), "elsewhere": sorted({x.GetPathName() for x in cs if not x.GetPathName().lower().startswith(ROOT.lower())})[:20]}
        o = out[a + "|" + c]
        print(a, c, len(cs), "parts", o["messages"], o["tensioner"], "from another folder:", len(o["elsewhere"]), round(time.time() - t0, 1), "s")
    d.ShowConfiguration2(first)
    swApp.CloseDoc(d.GetTitle())
json.dump(out, open("C:/PX2work/wt2/w4/scratch/cad/px2_%s.json" % state["tag"], "w"))
