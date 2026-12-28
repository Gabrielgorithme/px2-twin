"""PX2.SLDASM with the new handle in it. state["px2_root"]: the folder; places in both configurations -> state["px2_out"]; with state["px2_before"] the rest must stand where it stood (0.001 mm). Saves only with state["px2_save"]."""
T0 = time.time()
R, BEFORE = state["px2_root"], state.get("px2_before")
wrong = lambda d: [(w["fonction"], w["nom"]) for w in whats_wrong(d)]
places = lambda d: {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0}
d = activate(open_doc(R + r"\Assemblies\PX2.SLDASM"))
cm = cast(d.ConfigurationManager, "IConfigurationManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
first = now()
print("%.0f s open, at" % (time.time() - T0), first, "from elsewhere", sorted({c.GetPathName() for c in components(d) if c.GetSuppression2() != 0 and not c.GetPathName().lower().startswith(R.lower())}))
out = {}
with quiet():
    for n in [k for k in ("Preload", "Load") if k != first] + [first]:
        if now() != n:
            d.ShowConfiguration2(n)
        assert now() == n
        if state.get("px2_rebuild", True):
            d.EditRebuild3()
        out[n] = places(d)
        h = next(c for c in components(d, top_only=True) if c.Name2 == "A. Handles-1")
        print("%.0f s" % (time.time() - T0), n, "handle at", h.ReferencedConfiguration, "errors", wrong(d), len(out[n]))
        if BEFORE:
            b = json.load(open(BEFORE))[n]
            far = {k: round(max(max(abs(p - q) for p, q in zip(v[:9], out[n][k][:9])) * 100, max(abs(p - q) for p, q in zip(v[9:], out[n][k][9:])) * 1e3), 4) for k, v in b.items() if k in out[n]}
            own = re.compile(r"A\. Handles-1/(Handle(Bone|Wood|Link|Pin|Key|Lever|Spring|Spacer|BowPiece)|M5x20 L|M3x3 S|6x20|4x16|M4x6 F)")
            print("   moved, not of the handle:", {k: v for k, v in far.items() if v > 1e-3 and not own.match(k)}, "| gone", sorted(set(b) - set(out[n])), "| new", sorted(set(out[n]) - set(b)))
json.dump(out, open(state["px2_out"], "w"))
print("changed in memory", [os.path.basename(x.GetPathName()) for x in docs() if x.GetSaveFlag()])
if state.get("px2_save"):
    assert not wrong(d) and now() == first
    print(save_verified(d))
