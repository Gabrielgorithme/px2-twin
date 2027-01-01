"""SCREW-HEADS-CAD, the parts. Runs inside SolidWorks (sw_run_script): state["sh_root"] = the CAD folder (a copy by default), state["sh_do"] = the steps.
Each step: open, check what is there, edit, rebuild with 0 messages, read back, save, close. Sizes: docs/screws/SIZES.md. Outer face of the front holder and of the left plate: z 0."""
import shutil
ROOT = state.get("sh_root") or r"C:\PX2work\sw_jobs\SCREW-HEADS-CAD\r1"
PI4 = math.pi / 4


def near(got, want, tol, what):
    assert abs(got - want) < tol, (what, "got", got, "expected", want)


def start(path):
    d = open_doc(ROOT + "\\" + path)
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    return d, mass(d)["volume_mm3"], inventory(d)


def finish(d, v0, inv, want_dv=None, tol=0.05):
    assert not rebuild(d), whats_wrong(d)
    assert len(body_list(d)) == 1, "bodies"
    v = mass(d)["volume_mm3"]
    if want_dv is not None:
        near(v - v0, want_dv, tol, "volume change")
    print("  volume", round(v0, 3), "->", round(v, 3), round(v - v0, 3))
    print("  diff", inventory_diff(inv, inventory(d)))
    print("  saved", save_verified(d))
    swApp.CloseDoc(d.GetTitle())
    return [v0, v]


def sizes(d, want):
    for n, v in want.items():
        near(dim(d, n)["value_mm"], v, 1e-4, n)


def planes_at(d, axis):
    return sorted({(round(f.GetClosestPointOn(0, 0, 0)[axis] * 1e3, 3), round(i["normal"][axis])) for f, i in find_faces(d, type="plane") if abs(abs(i["normal"][axis]) - 1) < 1e-6})


def cone_cut(d, sketch, name, deep_mm):
    """90 degree countersink from a sketch of circles on the outer face, as his drill's countersink makes it."""
    d.ClearSelection2(True)
    assert feature(d, sketch).Select2(False, 0)
    with quiet(check_dialogs=False):
        f = cast(d.FeatureManager, "IFeatureManager").FeatureCut4(True, False, False, 0, 0, deep_mm / 1e3, 0.0, True, False, False, False, PI4, 0, False, False, False, False,
                                                                  False, True, True, True, True, False, 0, 0, False, False)
    assert f is not None, name
    cast(f, "IFeature").Name = name
    assert not rebuild(d), whats_wrong(d)
    dd, mine = cast(f, "IFeature").GetFirstDisplayDimension(), []
    while dd is not None:
        m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        mine.append((m.FullName.split("@"), m.SystemValue))
        dd = cast(f, "IFeature").GetNextDisplayDimension(dd)
    for n, v in mine:
        if n[1] == name and re.match(r"D\d+$", n[0]):
            dim_rename(d, n[0] + "@" + name, "Csk_HalfAngle" if abs(v - PI4) < 1e-6 else "Csk_Deep")
    return [(round(i["area_mm2"], 3)) for _, i in find_faces(d, type="cone", feature_name=name)]


def equation(d, text):
    em = cast(d.GetEquationMgr(), "IEquationMgr")
    assert em.Add2(-1, text, True) >= 0, text
    assert not rebuild(d), (text, whats_wrong(d))


def outer(d, z=0.0):
    g = [f for f, i in find_faces(d, type="plane") if abs(i["normal"][2]) > 0.999 and abs(f.GetClosestPointOn(0, 0, 0)[2] * 1e3 - z) < 1e-4]
    return max(g, key=lambda f: f.GetArea())


def front():
    d, v0, inv = start(r"Components\FrontLimbHolder.SLDPRT")
    near(v0, 2816.041, 0.02, "his part")
    sizes(d, {"Plate_T@Boss-Extrude1": 6, "D1@Cut-Extrude1": 1.5, "ArmPocket_Depth@Cut-Extrude3": 3.3, "D3@Sketch2": 4.1, "D4@Sketch2": 4.1, "D2@Sketch4": 3.1})
    set_dim(d, "Plate_T@Boss-Extrude1", value_mm=7.0)
    for n, new in (("D3@Sketch2", "Screw_D"), ("D4@Sketch2", "Screw2_D")):
        set_dim(d, n, value_mm=3.2)
        dim_rename(d, n, new)
    near(mass(d)["volume_mm3"] - v0, 777.597 + 2 * PI4 * (4.1 ** 2 - 3.2 ** 2) * 5.5, 0.05, "plate and holes")
    print("  before the cones", mass(d)["volume_mm3"])
    s = sketch_from_intent(d, "Sketch_Csk", outer(d), {"A": (0, 4, 0), "B": (0, -4, 0), "C": (18, 0, 0), "E": (-18, 0, 0)},
                           {k: ("circle", k2, 6.4) for k, k2 in (("ScrewA", "A"), ("ScrewB", "B"), ("StudA", "C"), ("StudB", "E"))},
                           [("concentric", "ScrewA", "HA"), ("concentric", "ScrewB", "HB"), ("concentric", "StudA", "HC"), ("concentric", "StudB", "HE"), ("equal", "ScrewA", "ScrewB"), ("equal", "ScrewA", "StudA"), ("equal", "ScrewA", "StudB")],
                           {"Csk_D": ("dia", "ScrewA", 6.4)}, refs={"HA": (1.6, 4, 0), "HB": (1.6, -4, 0), "HC": (18, 1.55, 0), "HE": (-18, 1.55, 0)})
    print("  ", s["status"], "cones", cone_cut(d, "Sketch_Csk", "Cut-Csk", 1.65))
    equation(d, '"Csk_Deep@Cut-Csk" = ("Csk_D@Sketch_Csk" - "D2@Sketch4") / 2')
    z = planes_at(d, 2)
    assert z == [(0.0, -1), (3.7, 1), (5.5, 1), (7.0, 1)], z
    return finish(d, v0, inv, 3580.2 - 2816.0, 0.3)


def rear():
    d, v0, inv = start(r"Components\RearLimbHolder.SLDPRT")
    near(v0, 12874.436, 0.02, "his part")
    sizes(d, {"Height@Sketch_Profile": 6, "Lip_Depth@Boss-Extrude2": 10.35, "D1@Cut-Extrude2": 1, "Head_D@Sketch_Heads": 7.5})
    a = planes_at(d, 1)
    set_dim(d, "Height@Sketch_Profile", value_mm=7.0)
    print("  after the height", planes_at(d, 1), dim(d, "Lip_Depth@Boss-Extrude2")["value_mm"], mass(d)["volume_mm3"] - v0)
    set_dim(d, "D1@Cut-Extrude2", value_mm=2.8)
    set_dim(d, "Head_D@Sketch_Heads", value_mm=7.7)
    dim_rename(d, "D1@Cut-Extrude2", "Head_Deep")
    b = planes_at(d, 1)
    print("  faces along y", a, "->", b)
    assert (5.5, 1) in b and (2.7, 1) in b and {x for x in a if x[1] < 0} == {x for x in b if x[1] < 0}, b
    return finish(d, v0, inv)


def riser():
    d, v0, inv = start(r"Components\RiserStock.SLDPRT")
    sizes(d, {"D2@Sketch9": 3.3, "FrontHole_Deep@Cut-Extrude4": 6, "D1@Cut-Extrude5": 6})
    set_dim(d, "D2@Sketch9", value_mm=2.5)
    dim_rename(d, "D2@Sketch9", "FrontTap_D")
    out = {"RiserStock": finish(d, v0, inv)}
    for n in ("RiserLeft", "RiserRight"):
        d, v0, inv = start("Components\\" + n + ".SLDPRT")
        out[n] = finish(d, v0, inv)
    return out


def cushion():
    d, v0, inv = start(r"Components\LimbCushion.SLDPRT")
    sizes(d, {"Head_L@Sketch_Stud": 3.5, "Tip_R@Sketch_Stud": 1.3, "Neck_L@Sketch_Stud": 2.8})
    assert cast(d.ConfigurationManager, "IConfigurationManager").AddConfiguration2("Fitted", "stud pulled through the holder and its nose cut flush; print from Default", "", 0, "", "as fitted, nose cut flush", True)
    v = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, ["Fitted"])
    d.ShowConfiguration2("Fitted")
    for n, mm in (("Tip_R@Sketch_Stud", 2.0), ("Head_L@Sketch_Stud", 0.85)):
        assert cast(d.Parameter(n), "IDimension").SetSystemValue3(mm / 1e3, 3, v) == 0, n
    assert not rebuild(d), whats_wrong(d)
    sizes(d, {"Head_L@Sketch_Stud": 0.85, "Tip_R@Sketch_Stud": 2.0})
    print("  Fitted", mass(d)["volume_mm3"], "stud's end at z", min(x[0] for x in planes_at(d, 2)))
    d.ShowConfiguration2("Default")
    sizes(d, {"Head_L@Sketch_Stud": 3.5, "Tip_R@Sketch_Stud": 1.3})
    return finish(d, v0, inv, 0.0, 0.001)


def dowel():
    d, v0, inv = start(r"Fasteners\10mm\10x12 Dowel.SLDPRT")
    sizes(d, {"Dowel_L@Dowel": 12})
    a = planes_at(d, 2) or planes_at(d, 1) or planes_at(d, 0)
    set_dim(d, "Dowel_L@Dowel", value_mm=12.5)
    print("  ends", a, "->", planes_at(d, 2) or planes_at(d, 1) or planes_at(d, 0))
    return finish(d, v0, inv, 0.5 * PI4 * 100, 0.01)


def screws():
    out = {}
    # DIN 7991 M3: head 6.0 across, 1.7 high, key 2, 1.2 deep (catalogue figures). Body screw: as fitted, 0.1 taken off the head's top, see CHANGE_LOG.md
    for name, (long, head) in {"M3x10 Countersunk": (10.0, 1.7), "M3x25 Countersunk": (24.9, 1.6)}.items():
        p = r"Fasteners\M3\%s.SLDPRT" % name
        assert not os.path.exists(ROOT + "\\" + p), p
        shutil.copy2(ROOT + r"\Fasteners\M3\M3x20 Countersunk.SLDPRT", ROOT + "\\" + p)
        d, v0, inv = start(p)
        for n, v, new in (("D5@Sketch1", long, "Screw_L"), ("D4@Sketch1", 3.0, "Head_R"), ("D2@Sketch1", head, "Head_H"), ("D1@Sketch1", 1.5, "Thread_R"), ("D1@Cut-Extrude1", 1.2, "Socket_L"), ("D1@Sketch2", 2.0, "Key_S")):
            set_dim(d, n, value_mm=v)
            dim_rename(d, n, new)
        near(mass(d)["volume_mm3"], math.pi * (2.25 * (long - head) + 9 * (head - 1.5) + (9 + 4.5 + 2.25) * 1.5 / 3) - 1.2 * 3.4641, 0.05, name)
        out[name] = finish(d, v0, inv)
    p = r"Fasteners\M4\M4x10 LowHead.SLDPRT"
    assert not os.path.exists(ROOT + "\\" + p), p
    shutil.copy2(ROOT + r"\Fasteners\M5\M5x20 LowHead.SLDPRT", ROOT + "\\" + p)
    d, v0, inv = start(p)
    # DIN 7984 M4: head 7.0 x 2.8, key 2.5, drawn as a round hole of the same size as in the M5 file
    for n, v in (("Screw_L@Sketch_Profile", 10), ("Thread_R@Sketch_Profile", 2), ("Socket_L@Sketch_Profile", 2.0), ("Socket_R@Sketch_Profile", 1.25), ("Head_H@Sketch_Profile", 2.8), ("Head_R@Sketch_Profile", 3.5)):
        set_dim(d, n, value_mm=v)
    out["M4x10 LowHead"] = finish(d, v0, inv, math.pi * (4 * 10 + 12.25 * 2.8 - 1.25 ** 2 * 2.0) - v0, 0.05)
    return out


def plate():
    d, v0, inv = start(r"Components\SliderBody_OutPlateV2.SLDPRT")
    near(v0, 7883.379, 0.02, "his part")
    BASE, M = "M3 thread side", "FrontBolts-SliderBody_SlotMaster"
    # 1. his cut keeps only the lower pin hole; the upper screw hole gets its own sketch, hung on the master's circle
    c = [cast(x, "ISketchContour") for x in cast(feature(d, M).GetSpecificFeature2(), "ISketch").GetSketchContours()]
    low = [x for x in c if any(abs(cast(s, "ISketchArc").GetRadius() * 1e3 - 1.5) < 1e-6 for s in x.GetSketchSegments())]
    assert len(c) == 2 and len(low) == 1, (len(c), len(low))
    f = feature(d, "Cut-FrontBolts")
    g = cast(f.GetDefinition(), "IExtrudeFeatureData2")
    assert g.AccessSelections(d, None)
    g.Contours = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, low)
    ok = f.ModifyDefinition(g, d, None)
    if not ok:
        g.ReleaseSelectionAccess()
    assert ok, "contours"
    assert not rebuild(d), whats_wrong(d)
    near(mass(d)["volume_mm3"] - v0, PI4 * 3.2 ** 2 * 2, 0.01, "the screw hole is closed")
    big = [cast(q, "ISketchArc") for q in cast(feature(d, M).GetSpecificFeature2(), "ISketch").GetSketchSegments() if cast(q, "ISketchSegment").GetType() == 1]
    big = [cast(q.GetCenterPoint2(), "ISketchPoint") for q in big if abs(q.GetRadius() * 1e3 - 1.6) < 1e-6]
    at = (big[0].X * 1e3, big[0].Y * 1e3)
    s = sketch_from_intent(d, "Sketch_FrontScrew", outer(d), {"S": (-18, 246.187, 0)}, {"Screw": ("circle", "S", 3.2)}, [("coincident", "S", "At")], {"FrontScrew_D": ("dia", "Screw", 3.2)},
                           refs={"At": sketch_ref(d, M, near=at)})
    print("  ", s["status"], extrude_named(d, s, "Cut-FrontScrew", cut=True, through=True))
    near(mass(d)["volume_mm3"], v0, 0.01, "the same plate as before")
    s = sketch_from_intent(d, "Sketch_Csk", outer(d), {"S": (-18, 246.187, 0)}, {"Csk": ("circle", "S", 6.2)}, [("concentric", "Csk", "Hole")], {"Csk_D": ("dia", "Csk", 6.2)}, refs={"Hole": (-16.4, 246.187, 0)})
    print("  ", s["status"], "cone", cone_cut(d, "Sketch_Csk", "Cut-Csk", 1.5))
    equation(d, '"Csk_Deep@Cut-Csk" = ("Csk_D@Sketch_Csk" - "FrontScrew_D@Sketch_FrontScrew") / 2')
    # 2. the configuration the right plate (mirror) takes: 2.5 for the M3 thread, no countersink
    assert cast(d.ConfigurationManager, "IConfigurationManager").AddConfiguration2(BASE, "the right plate is the mirror of this one: drill 2.5 for its M3 thread, no countersink", "", 0, "", "for MirrorSliderBody_OutPlateV2 only", True)
    v = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, [BASE])
    d.ShowConfiguration2(BASE)
    assert feature(d, "Cut-Csk").SetSuppression2(0, 3, v), "suppress"
    assert cast(d.Parameter("FrontScrew_D@Sketch_FrontScrew"), "IDimension").SetSystemValue3(0.0025, 3, v) == 0
    assert not rebuild(d), whats_wrong(d)
    near(mass(d)["volume_mm3"], v0 + 2 * PI4 * (3.2 ** 2 - 2.5 ** 2), 0.01, BASE)
    d.ShowConfiguration2("Default")
    near(dim(d, "FrontScrew_D@Sketch_FrontScrew")["value_mm"], 3.2, 1e-6, "Default's hole")
    assert not feature(d, "Cut-Csk").IsSuppressed2(1, None)[0]
    cone = math.pi * 1.5 / 3 * (3.1 ** 2 + 3.1 * 1.6 + 1.6 ** 2) - math.pi * 1.6 ** 2 * 1.5
    return finish(d, v0, inv, -cone, 0.02)


def mirror():
    """The right plate takes the left one's configuration "M3 thread side". The left file must be open: without it SolidWorks ignores the call and says nothing."""
    left = open_doc(ROOT + r"\Components\SliderBody_OutPlateV2.SLDPRT")
    assert left.GetConfigurationNames() == ("Default", "M3 thread side"), left.GetConfigurationNames()
    d = open_doc(ROOT + r"\Components\MirrorSliderBody_OutPlateV2.SLDPRT")
    activate(d)
    cast(d.Extension, "IModelDocExtension").UpdateExternalFileReferences(2, "M3 thread side", 0)
    d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)
    f = [x for x in features(d) if x.GetTypeName2() == "MirrorStock"][0]
    assert f.ListExternalFileReferences2()[7:] == (2, "M3 thread side"), f.ListExternalFileReferences2()[7:]
    near(mass(d)["volume_mm3"], 7883.379 + 2 * PI4 * (3.2 ** 2 - 2.5 ** 2), 0.02, "right plate, 2.5 hole, no countersink")
    print("  saved", mass(d)["volume_mm3"], save_verified(d))
    swApp.CloseDoc(d.GetTitle())
    d = open_doc(ROOT + r"\Components\MirrorSliderBody_OutPlateV2.SLDPRT")
    near(mass(d)["volume_mm3"], 7889.646, 0.02, "after reopening")
    assert len(find_faces(d, type="cylinder", radius_mm=1.25)) == 1 and not find_faces(d, type="cylinder", radius_mm=1.6)
    swApp.CloseDoc(d.GetTitle())
    return [7883.379, 7889.646]


NOTES = {
    r"Components\RearLimbHolder.SLDPRT": ("AssemblyNote", [("2 screws M4x8 ISO 4762, grade 12.9 ONLY (8.8 is over its limit in a dry fire)", "2 low head screws M4x10 DIN 7984, grade 10.9, never 8.8, heads flush with the outer face"),
                                                           ("cut to 12 +-0.1", "cut to 12.5 +-0.1"), ("the CUT end outside, 0.5 mm OUT of the holder's outer face", "the CUT end outside, flush with the holder's outer face")]),
    r"Fasteners\10mm\10x12 Dowel.SLDPRT": ("Description", [("cut to 12 +-0.1", "cut to 12.5 +-0.1, flush with the holder (the file keeps its old name)")]),
    r"Fasteners\M4\M4x10 LowHead.SLDPRT": ("Description", [("Screw M5x20, low head. Folding handle: clamps the two bones on a spacer (three)", "Screw M4x10, low head, DIN 7984, 10.9. Rear limb holders (four)")]),
    r"Fasteners\M3\M3x10 Countersunk.SLDPRT": ("Description", "Screw M3x10, countersunk, DIN 7991, 10.9. Front limb holders (four)"),
    r"Fasteners\M3\M3x25 Countersunk.SLDPRT": ("Description", "Screw M3x25, countersunk, DIN 7991, 10.9. Front of the bow body (one). Drawn as fitted: 0.1 filed off the head's top, so 24.9 long"),
}


def notes():
    """What the files say about themselves: the old screws and the old pin length out."""
    for path, (key, ch) in NOTES.items():
        d = open_doc(ROOT + "\\" + path)
        pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
        t = ch if isinstance(ch, str) else pm.Get(key)
        for a, b in [] if isinstance(ch, str) else ch:
            assert t.count(a) == 1, (path, a, t)
            t = t.replace(a, b)
        pm.Add3(key, 30, t, 2)
        assert pm.Get(key) == t
        assert not whats_wrong(d)
        print("  ", path, save_verified(d))
        swApp.CloseDoc(d.GetTitle())


result = {}
for step in state["sh_do"]:
    print("==", step)
    result[step] = globals()[step]()
