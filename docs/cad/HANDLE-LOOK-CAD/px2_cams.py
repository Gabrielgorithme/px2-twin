"""PX2: each cam's place in configuration Load by a mate with one solution. Angle1 and AngleRightCam (angle between cam flat and limb face) had two, 85.5 deg apart, and an ordinary save flipped the left cam twice.
Now: a plane of PX2 hung on the same limb face at the same angle (dimension Cam_A on the plane, his to edit), and the cam's flat parallel to it with the side fixed. Old mates out. Active in Load only, as the limbs are.
state["px2_root"]; state["px2_ref"]: places of places.py before the task; state["px2_save"]."""
R_ = state["px2_root"]
REF = json.load(open(state["px2_ref"]))
for x in docs():
    assert x.GetPathName().lower().startswith(R_.lower()), x.GetPathName()
d = activate(open_doc(R_ + r"\Assemblies\PX2.SLDASM"))
A = cast(d, "IAssemblyDoc")
cm = cast(d.ConfigurationManager, "IConfigurationManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
first = now()
wrong = lambda: [(w["fonction"], w["nom"]) for w in whats_wrong(d) if w["fonction"] != "A. Slider-1"]
CAMS = ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1")


def off(own=r"^A\. Handles-1/(M6x18|M6x20)"):
    """how far every part stands from its place before the task: the cams (mm, deg), the worst of the rest"""
    b, out, worst = REF["PX2|" + now()], {}, (0, "")
    for c in components(d):
        if c.GetSuppression2() == 0 or c.Name2 not in b or re.match(own, c.Name2):
            continue
        v, o = [float(q) for q in cast(c.Transform2, "IMathTransform").ArrayData][:12], b[c.Name2]
        mm = math.dist(v[9:], o[9:]) * 1e3
        s = math.sqrt(sum((p - q) ** 2 for p, q in zip(v[:9], o[:9])) / 2)
        deg = math.degrees(2 * math.asin(min(1, s / 2)))
        if c.Name2 in CAMS:
            out[c.Name2.split("/")[1]] = (round(mm, 5), round(deg, 5))
        worst = max(worst, (round(max(mm, deg), 5), c.Name2))
    return out, worst


def flat(cam):
    """the cam's flat and the limb's face the old angle mate held"""
    m = cast(feature(d, cam).GetSpecificFeature2(), "IMate2")
    return [m.MateEntity(k) for k in (0, 1)]


JOBS = (("Angle1", "Left"), ("AngleRightCam", "Right"))
with quiet():
    if now() != "Load":
        d.ShowConfiguration2("Load")
    print("before, Load", off(), wrong())
    fm = cast(d.FeatureManager, "IFeatureManager")
    todo = []
    assert off()[1][0] < 1e-3, off()
    N0 = {old: [list(e.EntityParams)[3:6] for e in flat(old)] for old, _ in JOBS}      # read before anything is built: while the old mates are in, any change to the tree can flip a cam (it did on his file, not on the copy)
    for old, side in JOBS:                                             # both planes first: taking one old mate out flips the other cam
        cam, limb = flat(old)
        nc, nl = N0[old]
        ang = math.acos(sum(p * q for p, q in zip(nc, nl)))
        cf, lf = cam.Reference, limb.Reference
        # an edge of the limb's face across the limb (the plane turns about it)
        edge = None
        for e in cast(lf, "IFace2").GetEdges():
            e = cast(e, "IEdge")
            if cast(e.GetCurve(), "ICurve").IsLine():
                t = list(cast(e.GetCurve(), "ICurve").LineParams)[3:6]
                if abs(abs(t[2]) - 1) < 1e-6:
                    edge = e
                    break
        assert edge is not None
        plane = None
        for flip in (256, 0):
            was = {f.Name for f in features(d)}
            d.ClearSelection2(True)
            sm = cast(d.SelectionManager, "ISelectionMgr")
            for k, ent in ((0, lf), (1, edge)):
                sd = sm.CreateSelectData()
                sd.Mark = k
                assert cast(ent, "IEntity").Select4(k > 0, sd), k
            f = fm.InsertRefPlane(16 | flip, math.radians(42.751), 4, 0, 0, 0)
            if f is None:
                print("plane refused", flip)
                continue
            f = next(x for x in features(d) if x.Name not in was)
            t = list(cast(cast(f.GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData)
            dot = sum(p * q for p, q in zip(t[6:9], nc))
            print(side, "flip", flip, "plane to cam flat, deg", round(math.degrees(math.acos(min(1, abs(dot)))), 5))
            if abs(abs(dot) - 1) < 1e-9:
                plane = f
                break
            d.ClearSelection2(True)
            f.Select2(False, 0)
            cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
        assert plane is not None, side
        plane.Name = "Plane_CamLoad" + side
        dd = cast(cast(plane.GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension")
        dd.Name = "Cam_A"
        todo.append((old, side, cf, plane, dot))
    for old, *_ in todo:
        d.ClearSelection2(True)
        assert feature(d, old).Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    for old, side, cf, plane, dot in todo:
        d.ClearSelection2(True)
        assert cast(cf, "IEntity").Select4(False, None) and plane.Select2(True, 0)
        had = {q["nom"] for q in mates(d)}
        m, st = A.AddMate5(3, 0 if dot > 0 else 1, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0, 0)
        print("mate", side, st, "aligned" if dot > 0 else "opposed")
        assert st == 1 and m is not None, (side, st)
        new = [q for q in mates(d) if q["nom"] not in had]
        assert len(new) == 1, new
        cast(new[0]["feature"], "IFeature").Name = "CamLoad_" + side
        d.EditRebuild3()
        print(side, off(), wrong())
    d.ShowConfiguration2("Preload")                                   # active only where the drawn limbs are
    print("Preload, new ones still on", off(), wrong())
    for n in ("CamLoad_Left", "CamLoad_Right", "Plane_CamLoadLeft", "Plane_CamLoadRight"):
        print("  off in Preload", n, feature(d, n).IsSuppressed() or feature(d, n).SetSuppression2(0, 1, None))
    for c in ("Preload", "Load", "Preload"):
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        print(c, off(), wrong(), [(n, bool(feature(d, n).IsSuppressed())) for n in ("Plane_CamLoadLeft", "CamLoad_Left", "Plane_CamLoadRight", "CamLoad_Right")])
    if now() != first:
        d.ShowConfiguration2(first)
    good = lambda: off()[1][0] < 1e-3 and not wrong()
    if state.get("px2_save"):
        for k in range(state["px2_save"]):
            assert good(), off()
            d.ShowConfiguration2("Load")
            d.EditRebuild3()
            assert good(), ("Load, not saved", off())
            d.ShowConfiguration2(first)
            d.EditRebuild3()
            assert good(), off()
            print("save", k + 1, save_verified(d), off())
            d.ShowConfiguration2("Load")
            d.EditRebuild3()
            print("   Load", off(), wrong())
            d.ShowConfiguration2(first)
            d.EditRebuild3()
