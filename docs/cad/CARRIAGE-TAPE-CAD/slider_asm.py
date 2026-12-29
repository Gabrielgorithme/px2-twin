"""CARRIAGE-TAPE-CAD: A. Slider. state["tape_root"], state["tape_save"] as in plates.py.
Carriage's outer face 0.40 from the outer plate (0.30 tape + 0.10 play), was 0.50. The two inner sheets out with their mates, the two outer tapes shown."""
ROOT = state["tape_root"]
swApp.CloseAllDocuments(True)
d = activate(open_doc(ROOT + r"\Assemblies\A. Slider.SLDASM"))
outside = {c.GetPathName() for c in components(d) if c.GetSuppression2() != 0 and not c.GetPathName().lower().startswith(ROOT.lower())}
assert not outside, outside
ext = cast(d.Extension, "IModelDocExtension")
pos = lambda: {c.Name2: [round(v, 9) for v in list(cast(c.Transform2, "IMathTransform").ArrayData)[:12]] for c in components(d) if c.GetSuppression2() != 0}
P0, W0 = pos(), [(w["fonction"], w["nom"]) for w in whats_wrong(d)]
N0 = len(mates(d))
with quiet():
    inner = ("IgliCoating-5", "IgliCoating-7")
    gone = [m["nom"] for m in mates(d) if any(e["composant"] in inner for e in m["entites"])]
    print("mates of the inner sheets", gone)
    for n in gone:
        d.ClearSelection2(True); assert feature(d, n).Select2(False, 0) and ext.DeleteSelection2(0), n
    for n in inner:
        d.ClearSelection2(True); assert comp(n).Select4(False, None, False) and ext.DeleteSelection2(0), n
    dist = cast(cast(feature(d, "Distance2").GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension")
    print("Distance2", dist.SystemValue * 1e3, "->", 0.4, dist.SetSystemValue3(0.0004, 1, None))
    d.EditRebuild3()
    cm = cast(d.ConfigurationManager, "IConfigurationManager"); cfg = cast(cm.ActiveConfiguration, "IConfiguration")
    print("display states", cfg.GetDisplayStates())
    cur = cfg.GetDisplayStates()[0]
    for s in cfg.GetDisplayStates():
        cfg.ApplyDisplayState(s)
        for n in ("IgliCoating-1", "IgliCoating-6"): comp(n).Visible = 1
        print("  ", s, [(n, comp(n).Visible) for n in ("IgliCoating-1", "IgliCoating-6")])
    cfg.ApplyDisplayState(cur)
    d.EditRebuild3()
P1 = pos()
moved = {n: [round(math.dist(P0[n][9:], P1[n][9:]) * 1e3, 4), [round((b - a) * 1e3, 4) for a, b in zip(P0[n][9:], P1[n][9:])]] for n in P1 if max(abs(a - b) for a, b in zip(P0[n], P1[n])) > 1e-7}
print("moved (mm)", json.dumps(moved))
print("mates", N0, "->", len(mates(d)), "errors before", W0, "after", [(w["fonction"], w["nom"]) for w in whats_wrong(d)])
for n in ("PlateSliderV3-4", "PlateSliderV3_M-2", "SliderSpacer-1", "M2.5x16-1", "3x7.5 Dowel-1", "3x7.5 Dowel-2", "2x1 Oblong Slider Trimmed-1", "Mirror2x1 Oblong Slider Trimmed-2", "IgliCoating-1", "IgliCoating-6"):
    b = comp(n).GetBox(False, False); print("  y", n, [round(b[1] * 1e3, 3), round(b[4] * 1e3, 3)], "status", comp(n).GetConstrainedStatus())
if state.get("tape_save"): print(save_verified(d))
