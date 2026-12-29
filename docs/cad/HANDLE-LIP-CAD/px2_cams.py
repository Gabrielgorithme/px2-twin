"""PX2, configuration Preload: each cam's place by mates with one solution, as HANDLE-LOOK-CAD did for Load (its px2_cams.py).
AnglePreloadCam and AnglePreloadRightCam (angle between cam flat and limb face) go. New, active in Preload only: a plane hung on the same limb face at the same angle (Cam_A on the plane, his to edit) and the cam's flat parallel to it, side fixed.
The right clamp also gets the roll mate the left one has (ClampRollPreload, CAD-GAB3): without it the right cam could stand rolled 0.14 deg either way about the clamp's bolt, and did.
state["px2_root"]; state["px2_ref"]: places before the task (places.py); state["px2_save"]: how many saves."""
R_ = state["px2_root"]
REF = json.load(open(state["px2_ref"]))
for x in docs():
    assert x.GetPathName().lower().startswith(R_.lower()), x.GetPathName()
d = activate(open_doc(R_ + r"\Assemblies\PX2.SLDASM"))
A = cast(d, "IAssemblyDoc")
cm = cast(d.ConfigurationManager, "IConfigurationManager")
fm = cast(d.FeatureManager, "IFeatureManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
first = now()
wrong = lambda: [(w["fonction"], w["nom"]) for w in whats_wrong(d) if w["fonction"] != "A. Slider-1"]
CAMS = ("A. Cam-1/LeftCam-1", "MirrorA. Cam-3/MirrorLeftCam-1")
place = lambda n: [float(q) for q in cast(comp(n).Transform2, "IMathTransform").ArrayData][:12]


def far(v, o):
    s = math.sqrt(sum((p - q) ** 2 for p, q in zip(v[:9], o[:9])) / 2)
    return math.dist(v[9:12], o[9:12]) * 1e3, math.degrees(2 * math.asin(min(1, s / 2)))


def off():
    """how far every part stands from its place before the task (mm, deg): both cams, the worst of the right cam assembly, the worst of all the rest"""
    b, out, right, rest = REF["PX2|" + now()], {}, (0, ""), (0, "")
    for c in components(d):
        if c.GetSuppression2() == 0 or c.Name2 not in b:
            continue
        mm, deg = far([float(q) for q in cast(c.Transform2, "IMathTransform").ArrayData][:12], b[c.Name2])
        if c.Name2 in CAMS:
            out[c.Name2.split("/")[1]] = (round(mm, 5), round(deg, 5))
        w = (round(max(mm, deg), 5), c.Name2)
        if c.Name2.startswith("MirrorA. Cam-3"):
            right = max(right, w)
        else:
            rest = max(rest, w)
    return out, right, rest


def mirrored():
    """the right cam against the left one's mirror image across the bow's middle (y -0.05): axis direction (deg) and place (mm)"""
    l, r = place(CAMS[0]), place(CAMS[1])
    dot = abs(sum(p * q for p, q in zip(l[6:9], r[6:9])))
    return round(math.degrees(math.acos(min(1, dot))), 5), round(math.hypot(l[9] - r[9], l[10] + r[10] + 1e-4) * 1e3, 5), "z", round((r[11] - l[11]) * 1e3, 5)


def ents(name):
    m = cast(feature(d, name).GetSpecificFeature2(), "IMate2")
    return [m.MateEntity(k) for k in (0, 1)]


def twin_face(name, params):
    """the flat face of a component that faces and lies as the mirror image of a left one (world point and normal, metres)"""
    p, n = [params[0], -params[1] - 1e-4, params[2]], [params[3], -params[4], params[5]]
    c, best = comp(name), []
    for b in bodies(c):
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsPlane():
                q = list(s.PlaneParams)
                fn, fp = world_vector(c, q[:3]), world_point(c, q[3:6])
                fn = [v for v in fn]
                if abs(abs(sum(a * b_ for a, b_ in zip(fn, n))) - 1) < 1e-4:
                    best.append((abs(sum((a - b_) * m for a, b_, m in zip(fp, p, n))) * 1e3, -f.GetArea() * 1e6, f))
    best.sort(key=lambda t: (round(t[0], 1), t[1]))
    print("   faces of", name, [(round(a, 4), round(-b_, 1)) for a, b_, _ in best[:4]])
    return best[0][2]


def parallel(name, a, b, aligned):
    d.ClearSelection2(True)
    assert cast(a, "IEntity").Select4(False, None)
    assert b.Select2(True, 0) if hasattr(b, "Select2") else cast(b, "IEntity").Select4(True, None)
    had = {q["nom"] for q in mates(d)}
    m, st = A.AddMate5(3, 0 if aligned else 1, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0, 0)
    assert st == 1 and m is not None, (name, st)
    new = [q for q in mates(d) if q["nom"] not in had]
    assert len(new) == 1, new
    cast(new[0]["feature"], "IFeature").Name = name
    d.EditRebuild3()
    print(name, off(), mirrored(), wrong(), flush=True)


JOBS = (("AnglePreloadCam", "Left"), ("AnglePreloadRightCam", "Right"))
with quiet():
    if now() != "Preload":
        d.ShowConfiguration2("Preload")
    print("before, Preload", off(), mirrored(), wrong())
    J = {}
    for old, side in JOBS:                                             # everything read before anything is built
        cam, limb = ents(old)
        nc = list(cam.EntityParams)[3:6]
        nc = [nc[0], nc[1], 0.0]                                       # the right one is rolled 0.14 deg out of the bow's plane: that part goes
        nc = [v / math.hypot(*nc[:2]) for v in nc]
        J[side] = [old, cam.Reference, limb.Reference, nc]
    roll = [list(e.EntityParams) for e in ents("ClampRollPreload")]
    roll_n = [e.ReferenceComponent.Name2 for e in ents("ClampRollPreload")]
    print("roll, left", roll_n)
    ang = math.degrees(math.acos(sum(p * q for p, q in zip(J["Left"][3], list(ents("AnglePreloadCam")[1].EntityParams)[3:6]))))
    ang = min(ang, 180 - ang)
    print("angle cam flat to limb face", ang, "his mate", [math.degrees(cast(cast(cast(feature(d, o).GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension"), "IDimension").SystemValue) for o, _ in JOBS])
    for side, (old, cf, lf, nc) in J.items():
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
            if fm.InsertRefPlane(16 | flip, math.radians(state.get("px2_angle") or round(ang, 3)), 4, 0, 0, 0) is None:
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
        plane.Name = "Plane_CamPreload" + side
        cast(cast(plane.GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension").Name = "Cam_A"
        J[side] += [plane, dot]
    for old, _ in JOBS:
        d.ClearSelection2(True)
        assert feature(d, old).Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    # the right cam assembly turns with its mates in Preload too, as the left one and as both do in Load
    d.ClearSelection2(True)
    c = comp("MirrorA. Cam-3")
    if c.Solving != 1 if not callable(c.Solving) else c.Solving() != 1:
        assert c.Select4(False, None, False)
        print("right cam assembly flexible", A.CompConfigProperties5(2, 1, True, True, c.ReferencedConfiguration, bool(c.ExcludeFromBOM), False))
    limb, clamp = twin_face("A. Riser-1/25mm Limb Preload-2", roll[0]), twin_face("MirrorA. Cam-3/MirrorLimbClamp-1", roll[1])
    parallel("RightClamp_ClampRollPreload", limb, clamp, False)
    for side, (old, cf, lf, nc, plane, dot) in J.items():
        parallel("CamPreload_" + side, cf, plane, dot > 0)
    NEW = ("RightClamp_ClampRollPreload", "CamPreload_Left", "CamPreload_Right", "Plane_CamPreloadLeft", "Plane_CamPreloadRight")
    d.ShowConfiguration2("Load")
    for n in NEW:
        print("  off in Load", n, feature(d, n).IsSuppressed() or feature(d, n).SetSuppression2(0, 1, None))
    for c in ("Load", "Preload", "Load", "Preload"):
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        print(c, off(), mirrored(), wrong(), [bool(feature(d, n).IsSuppressed()) for n in NEW], {n: (comp(n).GetConstrainedStatus(), comp(n).Solving) for n in ("A. Cam-1", "MirrorA. Cam-3", *CAMS)})
