"""Step 2, the parts with no body (HandleLayout and SliderBody_SlotMaster are layout sketches only): every feature with its dimensions, and
every sketch point and segment with its coordinates. Read-only, nothing saved. Run inside the SolidWorks MCP after
P = dict(root=<folder>, files=[...], out=<json>).
"""


def _dims_of(f):
    out, dd = {}, f.GetFirstDisplayDimension()
    while dd is not None:
        dd = cast(dd, "IDisplayDimension")
        d = cast(dd.GetDimension2(0), "IDimension")
        if d is not None:
            out[d.FullName] = d.SystemValue
        dd = f.GetNextDisplayDimension(dd)
    return out


def _sketch(f):
    sk = cast(f.GetSpecificFeature2(), "ISketch")
    pts = [[q.X * 1e3, q.Y * 1e3, q.Z * 1e3] for q in (cast(p, "ISketchPoint") for p in sk.GetSketchPoints2() or ())]
    seg = []
    for s in sk.GetSketchSegments() or ():
        s = cast(s, "ISketchSegment")
        seg.append([s.GetType(), bool(s.ConstructionGeometry), s.GetLength() * 1e3])
    return dict(points_mm=pts, segments=seg, plane=[float(v) for v in cast(sk.ModelToSketchTransform, "IMathTransform").ArrayData],
                constrained=sk.GetConstrainedStatus())


def _go():
    out = {}
    for rel in P["files"]:
        d, err, warn = swApp.OpenDoc6(os.path.normpath(os.path.join(P["root"], rel)), 1, 1 | 2, "", 0, 0)
        d = cast(d, "IModelDoc2")
        rec, f = dict(path_ok=os.path.normcase(d.GetPathName()) == os.path.normcase(os.path.normpath(os.path.join(P["root"], rel))), features=[]), d.FirstFeature()
        while f is not None:
            f = cast(f, "IFeature")
            stack, s = [f], f.GetFirstSubFeature()
            while s is not None:
                s = cast(s, "IFeature")
                stack.append(s)
                s = s.GetNextSubFeature()
            for g in stack:
                r = dict(name=g.Name, type=g.GetTypeName2(), suppressed=bool(g.IsSuppressed()), error=g.GetErrorCode2(), dims=_dims_of(g))
                if r["type"] in ("ProfileFeature", "3DProfileFeature"):
                    r["sketch"] = _sketch(g)
                rec["features"].append(r)
            f = f.GetNextFeature()
        out[rel] = rec
        swApp.CloseAllDocuments(True)
    with open(P["out"], "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh)
    return {k: dict(path_ok=v["path_ok"], features=len(v["features"]), sketches=sum("sketch" in f for f in v["features"]),
                    points=sum(len(f["sketch"]["points_mm"]) for f in v["features"] if "sketch" in f),
                    dims=sum(len(f["dims"]) for f in v["features"])) for k, v in out.items()}


assert not (swApp.GetDocuments() or ()), "documents are open: not mine to close"
try:
    result = _go()
finally:
    swApp.CloseAllDocuments(True)
