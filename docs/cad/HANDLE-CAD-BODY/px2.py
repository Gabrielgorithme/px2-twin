"""PX2: the one mate that sat in a hole that goes (Concentric8, middle plate to HandleLeft) moves to the lower cross hole that stays. Preload is the open configuration; Load is looked at afterwards on the saved file (px2_check.py), because switching to it and back moves cam parts by 0.12 mm by itself, on the old file too."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
t0 = time.time()
d = open_doc(ROOT + r"\Assemblies\PX2.SLDASM") if os.path.exists(ROOT + r"\Assemblies\PX2.SLDASM") else open_doc(ROOT + r"\PX2.SLDASM")
activate(d)
print("open", round(time.time() - t0, 1), "s, configuration", cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name)


def places():
    return {c.Name2: [round(v, 8) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0}


def moved(a, lim=1e-6):
    now = places()
    return {k: round(max(abs(x - y) for x, y in zip(v, now[k])) * 1e3, 4) for k, v in a.items() if k in now and max(abs(x - y) for x, y in zip(v, now[k])) > lim}, sorted(set(a) - set(now)), sorted(set(now) - set(a))


def back(a):
    """the solver lets the free carriage creep a few microns along its slots: put back what moved, then rebuild"""
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    for _ in range(4):
        far = [k for k in moved(a)[0] if "Handles-1/M4x30" not in k]
        if not far:
            break
        K = {c.Name2: c for c in components(d)}
        for n in far:
            if K[n].GetPathName().upper().endswith(".SLDPRT"):
                K[n].SetTransformAndSolve2(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(x) for x in a[n]] + [1.0, 0, 0, 0])))
        d.EditRebuild3()
    return moved(a)


HOME = "Preload"
A = {HOME: json.load(open(r"C:/PX2work/wt2/w2/scratch/px2_ref_places.json"))[HOME]}      # read from the untouched file before anything
print("components", len(A[HOME]), "errors on opening", [(w["fonction"], w["nom"]) for w in whats_wrong(d)])
with quiet():
    drop(d, ["Concentric8"])                                       # first: a deletion makes the faces picked before it stale
    par = cast(feature(d, "Parallel1").GetSpecificFeature2(), "IMate2")
    ents = [cast(par.MateEntity(i), "IMateEntity2").Reference for i in range(2)]
    d.ClearSelection2(True)
    for e in ents:
        assert cast(e, "IEntity").Select4(True, None)
    m, st = cast(d, "IAssemblyDoc").AddMate5(1, 2, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0, 0)
    assert st == 1, st
    g, s, last = next(f for f in features(d) if f.GetTypeName2() == "MateGroup"), None, None
    s = g.GetFirstSubFeature()
    while s is not None:
        s = cast(s, "IFeature")
        last = s if s.GetTypeName2().startswith("Mate") else last
        s = s.GetNextSubFeature()
    print("new mate", last.Name)
    last.Name = "Conc_MidPlateLeft_Low"
    d.EditRebuild3()
    print("Preload", moved(A[HOME])[0])
    print("Preload put back", back(A[HOME]))
state["px2_places"] = A
print("errors", [(w["fonction"], w["nom"]) for w in whats_wrong(d)], round(time.time() - t0, 1), "s")
