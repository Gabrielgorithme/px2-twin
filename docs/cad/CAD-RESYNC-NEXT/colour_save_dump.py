"""Colour save of 2026-12-23 00:37: dump of the PX2 assembly as SolidWorks has it, read-only (no rebuild, no save).

Runs inside the SolidWorks MCP (sw_run_script), after `P = dict(px2=<PX2.SLDASM>, config="Load"|"Preload", out=<json>)`:
closes nothing, opens P["px2"] read-only and silent in P["config"] (P["open"] = False: the document already active), and writes every component (path, configuration,
suppression, flexible/rigid, fixed, hidden, colour override, transform) and every assembly's feature list (name, type,
suppressed; assembly dimensions). colour_save_check.py compares two such dumps.
"""
RO_SILENT = 1 | 2


def _colour(c):
    """The component's appearances in the active display state: [[material file, primary colour], ...], sorted."""
    out = []
    for m in c.GetRenderMaterials2(1, None) or ():
        m = cast(m, "IRenderMaterial")
        out.append([os.path.basename(m.FileName), m.PrimaryColor])
    return sorted(out)


def _tr(c):
    t = cast(c.Transform2, "IMathTransform")
    return None if t is None else list(t.ArrayData)


def dump_components(asm):
    out = {}
    for c in cast(asm, "IAssemblyDoc").GetComponents(False) or ():
        c = cast(c, "IComponent2")
        out[c.Name2] = dict(path=c.GetPathName(), config=c.ReferencedConfiguration, suppression=c.GetSuppression2(),
                            solving=c.Solving, fixed=bool(c.IsFixed()), hidden=bool(c.IsHidden(False)),
                            colour=_colour(c), transform=_tr(c))
    return out


def _dims(f):
    out, dd = {}, f.GetFirstDisplayDimension()
    while dd is not None:
        dd = cast(dd, "IDisplayDimension")
        d = cast(dd.GetDimension2(0), "IDimension")
        if d is not None:
            out[d.FullName] = d.SystemValue
        dd = f.GetNextDisplayDimension(dd)
    return out


def dump_features(doc):
    out = []

    def row(f, depth):
        r = [depth, f.Name, f.GetTypeName2(), bool(f.IsSuppressed()), f.GetErrorCode2()]
        try:
            r.append(_dims(f))
        except Exception as exc:  # noqa: BLE001
            r.append(f"dims: {type(exc).__name__}")
        out.append(r)

    f = doc.FirstFeature()
    while f is not None:
        f = cast(f, "IFeature")
        row(f, 0)
        s = f.GetFirstSubFeature()
        while s is not None:
            s = cast(s, "IFeature")
            row(s, 1)
            s = s.GetNextSubFeature()
        f = f.GetNextFeature()
    return out


t0 = time.time()
opened_err = None
if P.get("open", True):
    doc, err, warn = swApp.OpenDoc6(P["px2"], 2, RO_SILENT, P["config"], 0, 0)
    opened_err = [err, warn]
doc = cast(swApp.ActiveDoc, "IModelDoc2")
assert os.path.normcase(doc.GetPathName()) == os.path.normcase(P["px2"]), doc.GetPathName()
assert doc.IsOpenedReadOnly(), "not read-only"
active = cast(cast(doc.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
t1 = time.time()
rec = dict(px2=P["px2"], config=active, open=opened_err, configs=list(doc.GetConfigurationNames()),
           display_states=list(cast(doc.GetActiveConfiguration(), "IConfiguration").GetDisplayStates() or ()),
           components=dump_components(doc), assemblies={})
t2 = time.time()
for d in swApp.GetDocuments():
    d = cast(d, "IModelDoc2")
    if d.GetType() == 2:
        rec["assemblies"][os.path.basename(d.GetPathName())] = dict(
            path=d.GetPathName(), configs=list(d.GetConfigurationNames()),
            active=cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name,
            features=dump_features(d))
with open(P["out"], "w", encoding="utf-8", newline="\n") as fh:
    json.dump(rec, fh, indent=1)
result = dict(config=active, open=opened_err, n=len(rec["components"]), assemblies=list(rec["assemblies"]),
              s=[round(t1 - t0, 1), round(t2 - t1, 1), round(time.time() - t2, 1)], dirty=bool(doc.GetSaveFlag()),
              stop={k: [round(x * 1e3, 5) for x in (v["transform"] or [0] * 12)[9:12]] for k, v in rec["components"].items()
                    if "StopBlock98A" in k or "BackerFlat" in k})
