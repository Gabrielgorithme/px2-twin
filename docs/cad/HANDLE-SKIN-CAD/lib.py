"""HANDLE-SKIN-CAD: what every script here shares; the base is HANDLE-REAR-CAD/lib.py (and HANDLE-LOOK-CAD/lib.py under it). Runs inside SolidWorks (sw_run_script), executed at the top of each.
state["skin_root"]: the CAD folder to work in (a copy by default; his own for the replay). Files are saved only by save()."""
W4 = r"C:/PX2work/wt2/w4"
state["rear_root"] = state.get("skin_root") or r"C:\PX2work\sw_jobs\HANDLE-SKIN-CAD\r1"
exec(open(W4 + "/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
STEP = W4 + "/scratch/cad"
TOOLS = W4 + "/docs/handles/skin/cad/"


def body_list():
    return [cast(b, "IBody2") for b in cast(d, "IPartDoc").GetBodies2(C.swSolidBody, False) or ()]


def bring_tool(part, name="Skin_Tool"):
    """the skin as a cutting solid (docs/handles/skin/cad/Tool_<part>.step), a plain imported body in the part's own axes, no link to the file; returns the feature.
    Traps: InsertImportedFeature refuses STEP and Parasolid here, and with 3D Interconnect on it only links the file. So: the file opened by itself, its body copied in."""
    k = C.swMultiCAD_Enable3DInterconnect
    was_on, p = swApp.GetUserPreferenceToggle(k), (TOOLS + "Tool_%s.step" % part).replace("/", "\\")
    swApp.SetUserPreferenceToggle(k, False)
    try:
        t = cast(swApp.LoadFile4(p, "r", cast(swApp.GetImportFileData(p), "IImportStepData"), 0)[0], "IModelDoc2")
    finally:
        swApp.SetUserPreferenceToggle(k, was_on)
    b = cast(cast(t, "IPartDoc").GetBodies2(C.swSolidBody, False)[0], "IBody2")
    assert 8 <= b.GetFaceCount() <= 20, b.GetFaceCount()
    f = cast(d, "IPartDoc").CreateFeatureFromBody3(b.Copy(), False, 0)
    swApp.CloseDoc(t.GetTitle())
    assert f is not None, "body refused"
    f = cast(f, "IFeature")
    f.Name = name
    print("%5.1f s" % (time.time() - T0), name, f.GetTypeName2(), "bodies", len(body_list()), rebuild(d))
    return f


def body_of(name):
    """the solid body a feature made (its name may have been given to the body)"""
    f = feature(d, name)
    b = [cast(cast(q, "IFace2").GetBody(), "IBody2") for q in f.GetFaces() or ()]
    assert b, ("no body", name)
    return b[0]


def combine(name, main, tools, op):
    """op: "cut", or "add" (SolidWorks wants no main body then, all in the list)"""
    if op == "add":
        main, tools = None, [main, *tools]
    f = cast(d.FeatureManager, "IFeatureManager").InsertCombineFeature({"cut": 15902, "add": 15903}[op], main, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, tools))
    assert f is not None, ("combine refused", name, whats_wrong(d))
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    print("%5.1f s" % (time.time() - T0), name, mass(d)["volume_mm3"], "bodies", len(body_list()), rebuild(d))


def upto(name, sketch, which):
    """boss from a sketch to a flat face of the part; which(info) picks it: info normal (outward), area"""
    best = []
    for b in body_list():
        for f in b.GetFaces():
            f = cast(f, "IFace2")
            if cast(f.GetSurface(), "ISurface").IsPlane():
                i = {"normal": tuple(f.Normal), "area": f.GetArea()}
                if which(i):
                    best.append((i["area"], f))
    assert best, "no such face"
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2(sketch, "SKETCH", 0, 0, 0, False, 0, None, 0)
    sd = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
    sd.Mark = 1
    assert cast(max(best, key=lambda q: q[0])[1], "IEntity").Select4(True, sd)
    fm = cast(d.FeatureManager, "IFeatureManager")
    for flip in (False, True):
        f = fm.FeatureExtrusion3(True, False, flip, C.swEndCondUpToSurface, 0, 0, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
        if f is not None:
            break
    assert f is not None, ("boss refused", name, whats_wrong(d))
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    print("%5.1f s" % (time.time() - T0), name, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))


def begin(name):
    """the saved file, fresh from disk, in a window straight from OpenDoc6 (run with fast=False). Never ActivateDoc3: it crashed SolidWorks on HandleCheekLeft, 1 January 2027"""
    for x in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
        if x.GetTitle().split(".")[0] == name:
            sm = cast(x.SketchManager, "ISketchManager")
            if sm.ActiveSketch is not None:
                sm.InsertSketch(False)
            swApp.CloseDoc(x.GetTitle())
    r = swApp.OpenDoc6(PARTS + "\\" + name + ".SLDPRT", 1, 0, "", 0, 0)
    x = cast(r[0], "IModelDoc2")
    assert x.Visible, "run with fast=False"
    return x
