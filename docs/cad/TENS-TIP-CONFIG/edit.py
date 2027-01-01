"""TENS-TIP-CONFIG: two more configurations of the bar (Tensioner). Run in SolidWorks (sw_run_script) with ROOT (a PX2 folder) and NEW (folder of clean_full.step, fusion_full.step); nothing open.
Both new shapes: his own features stay; Cut_KeepOld keeps of his metal the mount and a 7.6 sleeve round each knob hole (every face a mate holds), the imported metal is joined to it."""
OLD, TIPS = "Default", (("Tip B clean", "clean"), ("Tip B Fusion", "fusion"))
SHAPE = lambda d: (round(mass(d)["volume_mm3"], 3), round(mass(d)["area_mm2"], 3), [b.GetFaceCount() for b in bodies(d)])  # noqa: E731


def on(d, n):
    if d.ConfigurationManager.ActiveConfiguration.Name != n:
        assert d.ShowConfiguration2(n), n


def only_in(f, names):
    """Feature f works in the configurations named, suppressed in the others."""
    a = [n for n in d.GetConfigurationNames()]
    for s, w in ((C.swSuppressFeature, [n for n in a if n not in names]), (C.swUnSuppressFeature, names)):
        assert f.SetSuppression2(s, C.swSpecifyConfiguration, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, list(w))), (f.Name, s, w)


assert not docs(), [x.GetTitle() for x in docs()]
tmp = {}
for _, n in TIPS:                                                # the imported solids, each read once from its STEP
    r = swApp.LoadFile4(os.path.normpath(NEW + f"/{n}_full.step"), "r", None, 0)
    q = r[0] if isinstance(r, tuple) else r
    assert q is not None, (n, r)
    assert len(bodies(q)) == 1 and bodies(q)[0].GetType() == 0, n
    tmp[n] = (q, cast(cast(bodies(q)[0], "IBody2").Copy(), "IBody2"))
d = open_doc(os.path.normpath(ROOT + "/Components/Tensioner.SLDPRT"))
activate(d)
before, names0 = SHAPE(d), [f.Name for f in features(d)]
fm = cast(d.FeatureManager, "IFeatureManager")
with quiet():
    for c, n in TIPS:
        assert d.AddConfiguration3(c, "Tip shape to compare, 1 January 2027; strength not checked", "", C.swConfigOption_DontActivate | C.swConfigOption_SuppressByDefault) is not None, c
    on(d, TIPS[0][0])
    W, K = 24.5, 7.6
    pts = {"A": (-6, 0, 30), "B": (W, 0, 30), "C": (W, 0, 8.8), "D": (33, 0, 8.8), "E": (33, 0, 1.9), "F": (36.6, 0, 1.9)}
    pts |= {k + "m": (x, y, -z) for k, (x, y, z) in pts.items()} | {"H": (57, 0, 38.55), "Hm": (57, 0, -38.55), "R": (36.6, 0, 0)}
    seq = ["A", "B", "C", "D", "E", "F", "Fm", "Em", "Dm", "Cm", "Bm", "Am"]
    lines = {a + b: ("line", a, b) for a, b in zip(seq, seq[1:] + seq[:1])}
    s = sketch_from_intent(d, "Sketch_KeepOld", "Top Plane", points=pts, entities=lines | {"Mid": ("c-line", "O", "R"), "Sleeve": ("circle", "H", 2 * K), "SleeveM": ("circle", "Hm", 2 * K)},
                           relations=[("along_x", "Mid"), *[("symmetric", k, k + "m", "Mid") for k in "ABCDEFH"], ("same_x", "R", "F"), ("along_x", "AB"), ("along_z", "BC"), ("along_x", "CD"), ("along_z", "DE"), ("along_x", "EF"), ("equal", "Sleeve", "SleeveM")],
                           dims={"Mount_X": ("x", "O", "B", W), "Mount_W": ("len", "AmA", 60), "Rear_X": ("x", "A", "O", 6), "Bridge_X": ("x", "O", "D", 33), "Bridge_W": ("z", "D", "Dm", 17.6), "Nose_X": ("x", "O", "F", 36.6), "Nose_W": ("z", "F", "Fm", 3.8),
                                 "Sleeve_D": ("dia", "Sleeve", 2 * K), "Knob_X": ("x", "O", "H", 57), "Knob_W": ("z", "H", "Hm", 77.1)})
    print("sketch", {k: s[k] for k in ("status", "moved_mm", "relations_not_added", "free")})
    d.ClearSelection2(True)
    assert feature(d, "Sketch_KeepOld").Select2(False, 0)
    cut = fm.FeatureCut4(False, True, False, 1, 1, .01, .01, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    assert cut is not None
    cut.Name = "Cut_KeepOld"
    only_in(cut, [c for c, _ in TIPS])
    only_in(feature(d, "Sketch_KeepOld"), [c for c, _ in TIPS])
    kept = [(round(cast(b, "IBody2").GetMassProperties(1)[3] * 1e9, 1), b.GetFaceCount()) for b in bodies(d)]
    print("his metal kept", kept)
    assert len(kept) == 3, kept
    for c, n in TIPS:
        on(d, c)
        f = cast(cast(d, "IPartDoc").CreateFeatureFromBody3(tmp[n][1], False, C.swCreateFeatureBodyCheck | C.swCreateFeatureBodySimplify), "IFeature")
        f.Name = "Import_" + c.replace(" ", "_")
        only_in(f, [c])
        t = sorted(bodies(d), key=lambda b: b.GetBodyBox()[0])
        assert len(t) == 4, len(t)
        m = fm.InsertCombineFeature(C.SWBODYADD, None, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, t))      # all four as tools: a body given as the main one is left out
        assert m is not None, c
        m.Name = "Join_" + c.replace(" ", "_")
        only_in(m, [c])
        d.EditRebuild3()
        b = bodies(d)
        print(c, SHAPE(d), "g", mass(d)["mass_g"], "faults", [cast(x, "IBody2").Check3.Count for x in b], whats_wrong(d))
        assert len(b) == 1, len(b)
    for c in (*[c for c, _ in TIPS], OLD):
        on(d, c)
        d.ForceRebuild3(False)
        print(c, SHAPE(d), whats_wrong(d), [f.Name for f in features(d) if f.Name not in names0 and not f.IsSuppressed()])
    assert SHAPE(d) == before, (before, SHAPE(d))
    now = [f.Name for f in features(d) if f.GetTypeName2() != "CommentsFolder" and not f.Name.startswith("Commentaires de conf")]
    assert now[:len(names0) - 1] == [n for n in names0 if n != "Comments"], "his features stay first"
    print("save", save_verified(d))
for n, (q, _) in tmp.items():
    swApp.CloseDoc(q.GetTitle())
