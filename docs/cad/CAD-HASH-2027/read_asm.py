"""Step 2, assemblies: PX2 of one folder in one configuration (Load or Preload), read-only, nothing rebuilt on purpose, nothing saved.
Run inside the SolidWorks MCP after P = dict(root=<folder>, config=..., out=<json>). Every component (file, configuration, suppression,
flexible, fixed, hidden, place) and, for each loaded assembly, its configurations, feature list (type, suppressed, error, dimensions)
and mates (type, alignment, each entity's type, component and geometry). Every loaded document must come from P["root"].
Component and feature code after docs/cad/CAD-RESYNC-NEXT/colour_save_dump.py.
"""
ROOT = os.path.normcase(os.path.normpath(P["root"])) + os.sep


def _rel(p):
    q = os.path.normpath(p)
    return q[len(ROOT):].replace("\\", "/") if os.path.normcase(q).startswith(ROOT) else "OUTSIDE:" + q


def _dims_of(f):
    out, dd = {}, f.GetFirstDisplayDimension()
    while dd is not None:
        dd = cast(dd, "IDisplayDimension")
        d = cast(dd.GetDimension2(0), "IDimension")
        if d is not None:
            out[d.FullName] = d.SystemValue
        dd = f.GetNextDisplayDimension(dd)
    return out


def _mate(f):
    m = f.GetSpecificFeature2()
    if m is None:
        return None
    m = cast(m, "IMate2")
    ents = []
    for i in range(m.GetMateEntityCount()):
        e = cast(m.MateEntity(i), "IMateEntity2")
        c = e.ReferenceComponent
        ents.append([e.ReferenceType2, None if c is None else cast(c, "IComponent2").Name2, [float(v) for v in (e.EntityParams or ())]])
    return dict(type=m.Type, alignment=m.Alignment, flipped=bool(m.Flipped), entities=ents)


def _features(doc):
    out = []

    def row(f, depth, in_mates):
        r = dict(depth=depth, name=f.Name, type=f.GetTypeName2(), suppressed=bool(f.IsSuppressed()), error=f.GetErrorCode2())
        for key, fn in (("dims", _dims_of),) + ((("mate", _mate),) if in_mates else ()):
            try:
                r[key] = fn(f)
            except Exception as exc:
                r[key] = f"unread: {type(exc).__name__}: {str(exc)[:80]}"
        out.append(r)

    f = doc.FirstFeature()
    while f is not None:
        f = cast(f, "IFeature")
        row(f, 0, False)
        s, inm = f.GetFirstSubFeature(), f.GetTypeName2() == "MateGroup"
        while s is not None:
            s = cast(s, "IFeature")
            row(s, 1, inm)
            s = s.GetNextSubFeature()
        f = f.GetNextFeature()
    return out


def _go():
    t0 = time.time()
    path = os.path.normpath(os.path.join(P["root"], "Assemblies/PX2.SLDASM"))
    doc, err, warn = swApp.OpenDoc6(path, 2, 1 | 2, P["config"], 0, 0)
    try:
        if doc is None:
            raise RuntimeError(f"OpenDoc6 error {err} warning {warn}")
        doc = cast(doc, "IModelDoc2")
        cfg = cast(cast(doc.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
        rec = dict(root=P["root"], config=cfg, wanted=P["config"], open=[err, warn], read_only=bool(doc.IsOpenedReadOnly()), components={}, assemblies={})
        for c in cast(doc, "IAssemblyDoc").GetComponents(False) or ():
            c = cast(c, "IComponent2")
            t = cast(c.Transform2, "IMathTransform")
            rec["components"][c.Name2] = dict(path=_rel(c.GetPathName()), config=c.ReferencedConfiguration, suppression=c.GetSuppression2(),
                                              solving=c.Solving, fixed=bool(c.IsFixed()), hidden=bool(c.IsHidden(False)),
                                              transform=None if t is None else list(t.ArrayData))
        docs = [cast(d, "IModelDoc2") for d in swApp.GetDocuments()]
        rec["loaded"] = sorted(_rel(d.GetPathName()) for d in docs)
        for d in docs:
            if d.GetType() == 2:
                rec["assemblies"][_rel(d.GetPathName())] = dict(
                    configs=sorted(d.GetConfigurationNames()),
                    active=cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name,
                    features=_features(d))
        with open(P["out"], "w", encoding="utf-8", newline="\n") as fh:
            json.dump(rec, fh)
        fs = [f for a in rec["assemblies"].values() for f in a["features"]]
        return dict(config=cfg, open=rec["open"], components=len(rec["components"]), assemblies=list(rec["assemblies"]),
                    outside=[x for x in rec["loaded"] if x.startswith("OUTSIDE")][:20], n_loaded=len(docs),
                    outside_comp=sum(c["path"].startswith("OUTSIDE") for c in rec["components"].values()),
                    mates=sum(isinstance(f.get("mate"), dict) for f in fs),
                    unread=[(f["name"], f["type"], f.get("mate")) for f in fs if isinstance(f.get("mate"), str)][:8],
                    dims_unread=sum(isinstance(f["dims"], str) for f in fs), s=round(time.time() - t0, 1))
    finally:
        swApp.CloseAllDocuments(True)


assert not (swApp.GetDocuments() or ()), "documents are open: not mine to close"
result = _go()
