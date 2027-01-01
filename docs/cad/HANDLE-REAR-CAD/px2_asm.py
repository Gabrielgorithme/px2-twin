"""PX2: takes over the handle with its strip; the strip's colour in display state Colorful; nothing may move. state["rear_root"], state["px2_save"].
Refuses to save unless every part stands where it stood in every configuration (cams first) and the tensioner is shown in its configuration Default."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
REF = json.load(open(state["px2_ref"]))                              # places in PX2 before the task, as saved ...
OWN = json.load(open(state["px2_ref"].replace("_before", "_rebuilt")))    # ... and after one rebuild of that same file: loose parts creep up to 0.006 by themselves
for x in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
    assert x.GetPathName().lower().startswith(ROOT.lower()), x.GetPathName()
d = activate(open_doc(ASMS + r"\PX2.SLDASM"))
wrong = lambda: [(w["fonction"], w["nom"], w["avertissement"]) for w in whats_wrong(d)]
act = lambda: cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration")
first, st0 = act().Name, act().GetDisplayStates()
print("active", first, st0, wrong())
tens = lambda: sorted({(c.Name2, c.ReferencedConfiguration) for c in components(d) if "ensioner" in c.Name2})


def off():
    b, worst, loose, n = REF["PX2|" + act().Name], (0, ""), (0, ""), 0      # worst: beyond its own creep
    seen_ = set()
    for c in components(d):
        if c.GetSuppression2() == 0 or "HandleSeal" in c.Name2:
            continue
        seen_.add(c.Name2)
        if c.Name2 not in b:
            return ("new part", c.Name2)
        v, o = [float(q) for q in cast(c.Transform2, "IMathTransform").ArrayData][:12], b[c.Name2]
        gap = lambda v: max(math.dist(v[9:], o[9:]) * 1e3, math.degrees(2 * math.asin(min(1, math.sqrt(sum((p - q) ** 2 for p, q in zip(v[:9], o[:9])) / 2) / 2))))
        e, own, n = gap(v), gap(OWN["PX2|" + act().Name][c.Name2]), n + 1
        loose = max(loose, (round(e, 5), c.Name2))
        worst = max(worst, (round(e - own, 5), c.Name2))
    return worst, n, sorted(set(b) - seen_), loose


def colours():
    out = {}
    for s in act().GetDisplayStates():
        act().ApplyDisplayState(s)
        assert all(c.GetPathName().lower().startswith((ROOT.lower(), r"c:\users\gabri\onedrive\px2\components\handlestock", r"c:\users\gabri\onedrive\px2\sdslidertest")) for c in components(d) if c.GetSuppression2() != 0)
        for k in ("StopBlock98A", "NutStopSleeve", "HandleSeal", "HandleBoneLeft", "HandleWoodLeft", "HandleCheekLeft", "HandleMiddle"):
            for c in [c for c in components(d) if c.Name2.split("/")[-1].startswith(k + "-")][:1]:
                v = c.MaterialPropertyValues
                out[s, k] = None if v is None else [round(q, 2) for q in v[:3]]
    return out


with quiet():
    d.EditRebuild3()
    print("rebuilt", off(), wrong())
    for c in d.GetConfigurationNames():
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        print(c, off(), wrong(), tens())
    d.ShowConfiguration2(first)
    d.EditRebuild3()
    print(colours())
    if state.get("strip_colour"):
        seal = next(c for c in components(d) if c.Name2.split("/")[-1].startswith("HandleSeal-"))
        for s in act().GetDisplayStates():
            if "Colorful" in s:
                act().ApplyDisplayState(s)
                seal.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*state["strip_colour"], 1, 1, .2, .3, 0, 0])
        print("after", colours())
    act().ApplyDisplayState(st0[0])
    print("display state", act().GetDisplayStates()[0])
    if state.get("px2_save"):
        good = lambda: off()[0][0] < 2e-3 and off()[2] == [] and off()[3][0] < .02 and not [w for w in wrong() if w[0] != "A. Slider-1"] and all(c == "Default" for _, c in tens())
        for c in [c for c in d.GetConfigurationNames() if c != first] + [first]:
            d.ShowConfiguration2(c)
            d.EditRebuild3()
            assert good(), ("not saved", c, off(), wrong(), tens())
        print("saved", save_verified(d), off())
        for c in [c for c in d.GetConfigurationNames() if c != first] + [first]:
            d.ShowConfiguration2(c)
            d.EditRebuild3()
            print("   after the save", c, off(), wrong(), tens())
print("changed in memory", [os.path.basename(x.GetPathName()) for x in docs() if x.GetSaveFlag()])
