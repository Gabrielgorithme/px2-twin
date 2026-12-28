"""HANDLE-CAD-PARTS: what every part script here shares. Runs inside SolidWorks (sw_run_script), executed at the top of each script.
OUTDIR: where the part is written (rehearsal folder by default; state["handle_out"] = the Components folder for the real run). Never overwrites a file."""
OUTDIR = state.get("handle_out") or r"C:/PX2work/sw_jobs/HANDLE-CAD-PARTS"
STLDIR = r"C:/PX2work/wt2/w3/scratch/cad"
T0 = time.time()
SMDB = "SOLIDWORKS Materials"


def ccw(c, p, q):
    """arc counter-clockwise in the side view as we draw it (x right, z up, seen from the right of the bow, -y); the helper looks from +y"""
    return ("arc", c, p, q, "cw")


def cw(c, p, q):
    return ("arc", c, p, q, "ccw")


def new_part():
    for t in [x.GetTitle() for x in docs_open() if not x.GetPathName()]:      # an unsaved part left by a script that stopped
        x = activate(t)
        sm = cast(x.SketchManager, "ISketchManager")
        if sm.ActiveSketch is not None:
            sm.InsertSketch(False)
        x.ClearSelection2(True)
        swApp.CloseDoc(t)
    dd = cast(swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2")
    return dd


def done(r):
    if state.get("loud") or r.get("errors") or r.get("relations_not_added") or "feature" in r:
        print("%5.1f s" % (time.time() - T0), r.get("feature") or r.get("sketch"), r.get("volume_mm3"), r.get("bodies"), r.get("errors") or "")
    assert not r.get("errors"), r
    if "status" in r:
        assert r["status"] == 3 and not r.get("relations_not_added"), r
    return r


def SK(name, plane, pts, ent, rel=(), dims=None, refs=None, why=None):
    return done(sketch_from_intent(d, name, plane, pts, ent, list(rel), dims or {}, refs=refs or {}, why=why or {}))


def XZ(**k):
    """rough places in the side view (x, z of the part), mid-plane"""
    return {n: (v[0], 0.0, v[1]) for n, v in k.items()}


def mirror_features(name, plane, names):
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2(plane, "PLANE", 0, 0, 0, False, 2, None, 0)
    for n in names:
        assert feature(d, n).Select2(True, 1), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertMirrorFeature2(False, False, True, False, 0)
    assert f is not None, "mirror refused"
    f = cast(f, "IFeature")
    f.Name = name
    d.ClearSelection2(True)
    print("%5.1f s" % (time.time() - T0), name, "volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)), rebuild(d))


def set_prop(name, text):
    d.Extension.CustomPropertyManager("").Add3(name, 30, text, 2)


def docs_open():
    v = swApp.GetDocuments() or ()
    return [cast(x, "IModelDoc2") for x in v]


def finish(name, material, note, description):
    """material, note, checks, save; fine STL for the comparison, except for the lofted parts (state["loft"]): those go through step_out.py and step_stl.py"""
    pd = cast(d, "IPartDoc")
    if material:
        for c in d.GetConfigurationNames():                          # "" is the open configuration only: the long link's second one had none (audit 12-27)
            pd.SetMaterialPropertyName2(c, *material)
    set_prop("Description", description)
    set_prop("Note", note)
    q = sketch_quality(d)
    if state.get("loud") or not (q["editable"] and q["agent_ok"]):
        print(sketch_quality_table(q))
    why = [w for w in q["agent_why"] if not (state.get("surfaces") and w == state["surfaces"])]      # the knurl's floor is a surface: no volume of its own, and not a patch
    assert q["editable"] and not why, (q["why"], q["agent_why"])
    m = mass(d)
    print({k: m[k] for k in ("mass_g", "volume_mm3", "material", "com_mm")}, "check", part_check(d))
    path = os.path.join(OUTDIR, name + ".SLDPRT")
    if os.path.exists(path):
        assert "sw_jobs" in path.replace("\\", "/"), "never overwrite a CAD file"
        path = path.replace(".SLDPRT", time.strftime("_%H%M%S.SLDPRT"))
    e = d.SaveAs3(path.replace("/", "\\"), 0, 0)
    assert e == 0 and os.path.exists(path), e
    if not state.get("loft"):
        stl(name)
    print("saved", path)
    closeup()
    return path


def two_configs(names, dims):
    """the open configuration becomes names[0], names[1] is added; dims: {dimension: (value in the first, value in the second)}, mm"""
    cm = d.ConfigurationManager
    cast(cm.ActiveConfiguration, "IConfiguration").Name = names[0]
    c = d.AddConfiguration3(names[1], "", "", 0)
    assert c is not None
    for i, n in enumerate(names):
        assert d.ShowConfiguration2(n)
        for k, v in dims.items():
            print(n, k, v[i], cast(d.Parameter(k), "IDimension").SetSystemValue3(v[i] / 1e3, 1, None))
        d.ForceRebuild3(False)
        print(n, "volume", mass(d)["volume_mm3"], part_check(d)["clean"])
        stl(state["part"] + "_" + n)
    assert d.ShowConfiguration2(names[0])


def stl(name):
    """not for the parts that share the lofted grip: SolidWorks' STL translator (sldstlu.dll) crashed twice on HandleBoneRight, 12-27"""
    keep = [(C.swSTLDeviation, swApp.GetUserPreferenceDoubleValue(C.swSTLDeviation)), (C.swSTLAngleTolerance, swApp.GetUserPreferenceDoubleValue(C.swSTLAngleTolerance))]
    ints = [(k, swApp.GetUserPreferenceIntegerValue(k)) for k in (C.swSTLQuality, C.swExportStlUnits)]
    tog = [(k, swApp.GetUserPreferenceToggle(k)) for k in (C.swSTLDontTranslateToPositive, C.swSTLBinaryFormat, C.swSTLShowInfoOnSave)]
    try:
        swApp.SetUserPreferenceIntegerValue(C.swSTLQuality, C.swSTLQuality_Custom)
        swApp.SetUserPreferenceIntegerValue(C.swExportStlUnits, 0)
        swApp.SetUserPreferenceDoubleValue(C.swSTLDeviation, 4e-6)
        swApp.SetUserPreferenceDoubleValue(C.swSTLAngleTolerance, math.radians(5))
        swApp.SetUserPreferenceToggle(C.swSTLDontTranslateToPositive, True)
        swApp.SetUserPreferenceToggle(C.swSTLBinaryFormat, True)
        swApp.SetUserPreferenceToggle(C.swSTLShowInfoOnSave, False)
        r = d.Extension.SaveAs3(os.path.join(STLDIR, name + ".stl").replace("/", "\\"), 0, 1 | 2, None, None, 0, 0)
        print("stl", r)
    finally:
        for k, v in keep:
            swApp.SetUserPreferenceDoubleValue(k, v)
        for k, v in ints:
            swApp.SetUserPreferenceIntegerValue(k, v)
        for k, v in tog:
            swApp.SetUserPreferenceToggle(k, v)


def closeup():
    swApp.CloseDoc(d.GetTitle())
