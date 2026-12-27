W = r"C:\PX2work\cad_scratch\limb_display" + "\\"
def op(p, ro=False):
    sp = swApp.GetOpenDocSpec(p); sp.Silent = True; sp.ReadOnly = ro
    swApp.OpenDoc7(sp); d = cast(swApp.ActiveDoc, "IModelDoc2"); assert d.GetPathName().lower() == p.lower(), d.GetPathName(); return d
def shot(d, n, w=600, h=400, view=("*Top", 5)):
    d.ShowNamedView2(*view); d.ViewZoomtofit2(); d.GraphicsRedraw2(); d.SaveBMP(W + "t\\%s.bmp" % n, w, h)
def cfgname(d): return cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
def plc(d):
    return {c.Name2: (c.GetSuppression2(), c.ReferencedConfiguration, [round(x, 9) for x in cast(c.Transform2, "IMathTransform").ArrayData[:12]]) for c in components(d)}
def diff(a, b):
    out = [("only", k) for k in set(a) ^ set(b)]
    for k in set(a) & set(b):
        if list(a[k][:2]) != list(b[k][:2]): out.append((k, a[k][:2], b[k][:2]))
        m = max(abs(x - y) for x, y in zip(a[k][2][:9], b[k][2][:9])); t = max(abs(x - y) for x, y in zip(a[k][2][9:], b[k][2][9:])) * 1e3
        if m > 1e-6 or t > 1e-3: out.append((k, "rot", m, "mm", t))
    return out
def seeds(d, n):
    F = feature(d, n); g = cast(F.GetDefinition(), "IMirrorComponentFeatureData"); assert g.AccessSelections(d, None)
    raw = list(g._oleobj_.Invoke(g._oleobj_.GetIDsOfNames("ComponentsToInstanceAlignToComponentOrigin"), 0, 2, True) or [])
    return F, g, raw, list(g.ComponentOrientationsAlignToComponentOrigin or [])
def errs(d): return [(f.Name, f.GetErrorCode2()) for f in features(d) if (f.GetErrorCode2() or (0,))[0]] + [(m["name"], m["error"]) for m in mates(d) if m["error"]]
def matedump(d):
    out = {}
    for m in mates(d):
        q = cast(m["mate"], "IMate2"); es = []
        for i in range(q.GetMateEntityCount()):
            e = cast(q.MateEntity(i), "IMateEntity2"); c = e.ReferenceComponent
            es.append([cast(c, "IComponent2").Name2 if c is not None else None, e.ReferenceType2, [round(x, 6) for x in (e.EntityParams or ())]])
        dist = None
        f = m["feature"]; dd = cast(f, "IFeature").GetFirstDisplayDimension() if q.Type in (5, 6) else None
        if dd is not None: dist = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension").SystemValue
        out[m["name"]] = dict(type=q.Type, align=q.Alignment, flip=bool(q.Flipped), sup=bool(cast(f, "IFeature").IsSuppressed()), dist=dist, ents=es, err=m["error"])
    return out
