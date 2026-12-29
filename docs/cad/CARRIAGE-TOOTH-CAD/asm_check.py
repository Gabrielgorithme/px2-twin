"""CARRIAGE-TOOTH-CAD: A. Slider and PX2 opened read-only on the edited plates: errors, and every part's place against state["tooth_ref"] (written when it does not exist yet). Nothing saved."""
ROOT = state["tooth_root"]; REF = state["tooth_ref"]; out = {}
for name in ("A. Slider", "PX2"):
    swApp.CloseAllDocuments(True)
    d = activate(open_doc(ROOT + "\\Assemblies\\" + name + ".SLDASM", readonly=True))
    cm = cast(d.ConfigurationManager, "IConfigurationManager")
    for cfg in (("Preload", "Load") if name == "PX2" else (cast(cm.ActiveConfiguration, "IConfiguration").Name,)):
        if cast(cm.ActiveConfiguration, "IConfiguration").Name != cfg: d.ShowConfiguration2(cfg)
        d.EditRebuild3()
        out[name + " " + cfg] = {c.Name2: list(cast(c.Transform2, "IMathTransform").ArrayData)[:12] for c in components(d) if c.GetSuppression2() != 0}
        print(name, cfg, "parts", len(out[name + " " + cfg]), "errors", [(w["fonction"], w["nom"]) for w in whats_wrong(d)])
swApp.CloseAllDocuments(True)
if not os.path.exists(REF): json.dump(out, open(REF, "w")); print("reference written")
ref = json.load(open(REF))
for k, P in out.items():
    assert set(P) == set(ref[k]), "parts differ"
    w = max((max(math.dist(v[9:], ref[k][n][9:]) * 1e3, max(math.degrees(abs(a - b)) for a, b in zip(v[:9], ref[k][n][:9]))), n) for n, v in P.items())
    print(k, "largest move (mm or deg)", round(w[0], 6), w[1], "| cams", [(n, round(math.dist(P[n][9:], ref[k][n][9:]) * 1e3, 6)) for n in P if n.endswith(("/LeftCam-1", "/MirrorLeftCam-1"))])
