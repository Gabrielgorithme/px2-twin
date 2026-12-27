"""HANDLE-CAD-BODY: what the scripts here share. Runs inside SolidWorks (sw_run_script), executed at the top of each.
state["body_root"]: the CAD folder to work in (a copy by default, his own for the replay). Nothing here saves."""
ROOT = state.get("body_root") or r"C:\PX2work\sw_jobs\HANDLE-CAD-BODY\r1"
PARTS = ROOT + r"\Components"
STOCK_AT = (-255.887, 23.0)                                          # HandleStock's origin in frame B, x and z; its y is frame B's -x, its x frame B's y - 10.5


def S(x, z, t=0.0):
    """a place of frame B's side view in HandleStock: (thickness from the inside face, y, z)"""
    return (t, STOCK_AT[0] - x, z - STOCK_AT[1])


def drop(d, names):
    """delete features with their own sketches; the features that hang on them stay and are looked at afterwards"""
    for n in names:
        try:
            f = feature(d, n)
        except LookupError:
            f = None
        if f is None:
            print("  already gone", n)
            continue
        d.ClearSelection2(True)
        assert f.Select2(False, 0), n
        ok = cast(d.Extension, "IModelDocExtension").DeleteSelection2(2)
        print("  deleted" if ok else "  NOT deleted", n)
    d.ClearSelection2(True)


def names(d):
    skip = ("Folder", "Light", "RefPlane", "OriginProfileFeature", "DetailCabinet")
    out, f = [], cast(d.FirstFeature(), "IFeature")
    while f is not None:
        t = f.GetTypeName2()
        if not any(s in t for s in skip):
            out.append((f.Name, t, f.GetErrorCode2()[0] if f.GetErrorCode2() else 0))
        f = f.GetNextFeature()
        f = cast(f, "IFeature") if f is not None else None
    return out


def loosen(d, name, keep):
    """an old sketch whose references are gone: every relation, dimension and segment out but the named circles, which the parts hang on"""
    d.ClearSelection2(True)
    f = feature(d, name)
    f.Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    rm.DeleteAllRelations() if hasattr(rm, "DeleteAllRelations") else None
    dims, dd = [], f.GetFirstDisplayDimension()
    while dd is not None:
        dims.append(cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension").FullName)
        dd = f.GetNextDisplayDimension(dd)
    for k in dims:
        k = "@".join(k.split("@")[:2]) + "@" + d.GetTitle().split(".")[0] + ".Part"
        d.ClearSelection2(True)
        if d.Extension.SelectByID2(k, "DIMENSION", 0, 0, 0, False, 0, None, 0):
            d.Extension.DeleteSelection2(0)
    segs = [cast(g, "ISketchSegment") for g in sk.GetSketchSegments()]
    d.ClearSelection2(True)
    for g in segs:
        if g.GetName() not in keep:
            g.Select4(True, None)
    d.Extension.DeleteSelection2(0)
    left = [cast(g, "ISketchSegment").GetName() for g in sk.GetSketchSegments()]
    sm.InsertSketch(False)
    print("  loosened", name, "dimensions out", len(dims), "left", left)


def sk_point(d, name, p):
    """the point of a sketch nearest a place of the part (mm)"""
    sk = cast(cast(feature(d, name), "IFeature").GetSpecificFeature2(), "ISketch")
    T = cast(sk.ModelToSketchTransform, "IMathTransform").ArrayData
    q = [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1e3 for j in range(2)]
    return sketch_ref(d, name, near=q)


def report_state(d, what=""):
    print(what, "volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)), "errors", [(w["fonction"], w["nom"]) for w in rebuild(d)])
