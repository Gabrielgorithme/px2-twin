"""CARRIAGE-TAPE-CAD: PX2. state["tape_root"], state["tape_save"]; state["px2_ref"]: every part's place before the task (json, per configuration).
PX2 keeps its own shown/hidden marks: the right-hand tape (IgliCoating-6) was hidden in it. Shown in both configurations and both display states. Nothing else.
Saves only if in Load and in Preload every part stands where it was, but for the carriage's own shift (0.1 outward a side; the right plate's origin 0.6) and tape -6 (0.2)."""
ROOT = state["tape_root"]
REF = json.load(open(state["px2_ref"]))
OK = {"PlateSliderV3-4": 0.1, "PlateSliderV3_M-2": 0.6, "SliderSpacer-1": 0.1, "M2.5x16-1": 0.1, "3x7.5 Dowel-1": 0.1, "3x7.5 Dowel-2": 0.1, "IgliCoating-6": 0.2}
CAMS = ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1")
swApp.CloseAllDocuments(True)
d = activate(open_doc(ROOT + r"\Assemblies\PX2.SLDASM"))
cm = cast(d.ConfigurationManager, "IConfigurationManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
first = now()
def off():
    """biggest shift of a part that should stand still, each cam's, and the parts that should move but moved otherwise"""
    worst, cams, bad = (0, ""), {}, []
    for c in components(d):
        if c.GetSuppression2() == 0 or c.Name2 not in REF[now()]: continue
        v, o = list(cast(c.Transform2, "IMathTransform").ArrayData)[:12], REF[now()][c.Name2]
        mm = math.dist(v[9:], o[9:]) * 1e3
        turn = math.degrees(max(abs(p - q) for p, q in zip(v[:9], o[:9])))
        n = c.Name2.split("/")[-1]
        if c.Name2.startswith("A. Slider-1/") and n in OK:
            if abs(mm - OK[n]) > 1e-3 or turn > 1e-3: bad.append((n, round(mm, 4), round(turn, 4)))
            continue
        if c.Name2 in CAMS: cams[n] = (round(mm, 5), round(turn, 5))
        worst = max(worst, (round(max(mm, turn), 5), c.Name2))
    return worst, cams, bad
def good():
    w, _, bad = off(); return w[0] < 1e-3 and not bad and not whats_wrong(d)
with quiet():
    for cfg in ("Preload", "Load"):
        if now() != cfg: d.ShowConfiguration2(cfg)
        d.EditRebuild3()
        cf = cast(cm.ActiveConfiguration, "IConfiguration"); st = list(cf.GetDisplayStates())
        for s in st:
            cf.ApplyDisplayState(s)
            for n in ("IgliCoating-1", "IgliCoating-6"): comp("A. Slider-1/" + n).Visible = 1
            print(cfg, s, [(n, comp("A. Slider-1/" + n).Visible) for n in ("IgliCoating-1", "IgliCoating-6")])
        cf.ApplyDisplayState(st[0]); d.EditRebuild3()
        print(cfg, off(), whats_wrong(d)); assert good(), "not saved"
    if now() != first: d.ShowConfiguration2(first); d.EditRebuild3()
    assert good(), "not saved"
    if state.get("tape_save"):
        print(save_verified(d)); swApp.CloseAllDocuments(True)
        d = activate(open_doc(ROOT + r"\Assemblies\PX2.SLDASM", readonly=True)); cm = cast(d.ConfigurationManager, "IConfigurationManager")
        for cfg in ("Preload", "Load", "Preload"):
            if now() != cfg: d.ShowConfiguration2(cfg)
            d.EditRebuild3(); cf = cast(cm.ActiveConfiguration, "IConfiguration")
            print("read back", cfg, off(), whats_wrong(d), cf.GetDisplayStates()[0], comp("A. Slider-1/IgliCoating-6").Visible)
        swApp.CloseAllDocuments(True)
