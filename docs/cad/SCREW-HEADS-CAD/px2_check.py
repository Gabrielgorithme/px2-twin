"""SCREW-HEADS-CAD: PX2 opened from state["sh_root"], rebuilt, read, closed, never saved: messages, places, clashes round the changed parts, in both configurations -> state["sh_out"] (json)"""
ROOT = state.get("sh_root") or r"C:\PX2work\sw_jobs\SCREW-HEADS-CAD\r1"
d = open_doc(ROOT + r"\Assemblies\PX2.SLDASM")
act = lambda: cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
first, out = act(), {}
leaf = lambda n: n.split("/")[-1].rpartition("-")[0]
KEYS = ("FrontLimbHolder", "RearLimbHolder", "M3x10 Countersunk", "M4x10 LowHead", "M4x10", "M4x8", "10x12 Dowel", "LimbCushion", "M3x25 Countersunk", "M3x25", "SliderBody_OutPlateV2", "MirrorSliderBody_OutPlateV2")
for cfg in [first] + [c for c in d.GetConfigurationNames() if c != first]:
    d.ShowConfiguration2(cfg)
    o = {"messages opened": [[w["fonction"], w["nom"], w["avertissement"]] for w in whats_wrong(d)]}
    d.EditRebuild3()
    o["messages"] = [[w["fonction"], w["nom"], w["avertissement"]] for w in whats_wrong(d)]
    cs = [c for c in components(d) if c.GetSuppression2() != 0]
    o["places"] = {c.Name2: [float(v) for v in cast(c.Transform2, "IMathTransform").ArrayData][:12] for c in cs}
    o["elsewhere"] = sorted({c.GetPathName() for c in cs if not c.GetPathName().lower().startswith(ROOT.lower())})
    o["configs"] = {c.Name2: c.ReferencedConfiguration for c in cs}
    o["hits"] = {}
    for c in cs:
        if leaf(c.Name2) in KEYS:
            r = interference(d, c.Name2)
            o["hits"][c.Name2] = r["hits"] if isinstance(r, dict) else r
    out[cfg] = o
    print(cfg, len(cs), "parts", o["messages opened"], o["messages"], "elsewhere", o["elsewhere"])
    for k, v in o["hits"].items():
        print("  ", k, v)
d.ShowConfiguration2(first)
json.dump(out, open(state["sh_out"], "w"), default=str)
close_own(discard=True)
