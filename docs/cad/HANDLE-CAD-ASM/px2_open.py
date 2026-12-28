"""PX2: the handle taken over in both configurations. state["px2_step"]: "ref" = places and errors read from the file named in state["px2_ref"] (nothing saved); "edit" = the edit."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
T0 = time.time()
STEP = state["px2_step"]
d = activate(open_doc((state.get("px2_ref") or ASMS) + r"\PX2.SLDASM"))
cm = cast(d.ConfigurationManager, "IConfigurationManager")
out = {}
info = lambda: {c.Name2: (c.ReferencedConfiguration, c.Solving, c.GetSuppression2()) for c in components(d, top_only=True)}
with quiet():
    for n in ("Preload", "Load", "Preload"):
        d.ShowConfiguration2(n)
        assert cast(cm.ActiveConfiguration, "IConfiguration").Name == n
        k = n if n not in out else n + " again"
        out[k] = {"places": places(d), "errors": wrong(d), "handles": info()["A. Handles-1"]}
        print("%.0f s" % (time.time() - T0), k, out[k]["errors"], out[k]["handles"], len(out[k]["places"]))
json.dump(out, open(state["px2_out"], "w"))
for m in mates(d):
    if m["suppressed"] or m["error"]:
        print(m["nom"], m["suppressed"], m["error"], [e["composant"] for e in m["entites"]])
