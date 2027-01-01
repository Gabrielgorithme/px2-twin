"""HandleLeft and HandleRight take the new HandleStock: nothing edited here, only rebuilt. state["skin_save"]: save both. Their older sketches (crank relief) are not to the agents' sketch standard and are not touched, so save() is not used."""
exec(open(r"C:/PX2work/wt2/w4/docs/cad/HANDLE-SKIN-CAD/lib.py", encoding="utf-8").read())
master = begin("HandleStock")
for n in ("HandleLeft", "HandleRight"):
    d = begin(n)
    with quiet():
        v0 = mass(d)["volume_mm3"]
        d.ForceRebuild3(False)
        refs = {r["modele"] for r in external_refs(d)}
        assert refs == {PARTS + "\\HandleStock.SLDPRT"}, refs
        m = mass(d)
        print(n, v0, "->", m["volume_mm3"], m["mass_g"], m["material"], len(bodies(d)), rebuild(d), whats_wrong(d), [x for x, _ in tree_names(d) if "Rear" in x])
        assert not rebuild(d) and not whats_wrong(d) and len(bodies(d)) == 1
    step_out(n, "_a")
    if state.get("skin_save"):
        assert d.GetPathName().lower().startswith(ROOT.lower())
        print(save_verified(d))
