"""HANDLE-LOOK-CAD: what every script here shares (from HANDLE-EASY-CAD/lib.py). Runs inside SolidWorks (sw_run_script), executed at the top of each.
state["look_root"]: the CAD folder to work in (a copy by default; his own for the replay). Files are saved only by save()."""
ROOT = state.get("look_root") or r"C:\PX2work\sw_jobs\HANDLE-LOOK-CAD\r1"
PARTS, ASMS, FAST = ROOT + r"\Components", ROOT + r"\Assemblies", ROOT + r"\Fasteners"
STEP = r"C:/PX2work/wt2/w2/scratch/cad"
T0 = time.time()


def begin(name):
    """the saved file, fresh from disk (what a stopped script left in memory is dropped)"""
    for x in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
        if x.GetTitle().split(".")[0] == name:
            sm = cast(x.SketchManager, "ISketchManager")
            if sm.ActiveSketch is not None:
                activate(x)
                sm.InsertSketch(False)
            swApp.CloseDoc(x.GetTitle())
    return activate(open_doc(PARTS + "\\" + name + ".SLDPRT"))


def ccw(c, p, q):
    """arc counter-clockwise in the side view as we draw it (x right, z up, seen from -y); the helper looks from +y"""
    return ("arc", c, p, q, "cw")


def cw(c, p, q):
    return ("arc", c, p, q, "ccw")


def done(r):
    if r.get("errors") or r.get("relations_not_added") or "feature" in r:
        print("%5.1f s" % (time.time() - T0), r.get("feature") or r.get("sketch"), r.get("volume_mm3"), r.get("bodies"), r.get("errors") or "")
    assert not r.get("errors"), r
    if "status" in r:
        assert r["status"] == 3 and not r.get("relations_not_added"), r
    return r


def SK(name, plane, pts, ent, rel=(), dims=None, refs=None, why=None):
    return done(sketch_from_intent(d, name, plane, pts, ent, list(rel), dims or {}, refs=refs or {}, why=why or {}))


def XZ(y=0.0, **k):
    """rough places in the side view (x, z of the part)"""
    return {n: (v[0], y, v[1]) for n, v in k.items()}


def sk_point(d, name, p):
    """the point of an existing sketch nearest a place of the part (mm)"""
    sk = cast(cast(feature(d, name), "IFeature").GetSpecificFeature2(), "ISketch")
    T = cast(sk.ModelToSketchTransform, "IMathTransform").ArrayData
    return sketch_ref(d, name, near=[sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1e3 for j in range(2)])


def sk_line(d, name, p, q):
    """the straight line of an existing sketch between two places of the part (mm), either way round"""
    sk = cast(cast(feature(d, name), "IFeature").GetSpecificFeature2(), "ISketch")
    T = cast(sk.ModelToSketchTransform, "IMathTransform").ArrayData
    at = lambda p: [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] * 1e3 for j in range(2)]
    p, q, best = at(p), at(q), None
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if g.GetType() == 0:
            a, b = (cast(v, "ISketchPoint") for v in (cast(g, "ISketchLine").GetStartPoint2(), cast(g, "ISketchLine").GetEndPoint2()))
            a, b = (a.X * 1e3, a.Y * 1e3), (b.X * 1e3, b.Y * 1e3)
            e = min(math.dist(a, p) + math.dist(b, q), math.dist(a, q) + math.dist(b, p))
            if best is None or e < best[0]:
                best = (e, g)
    assert best[0] < 0.02, best
    return type(sketch_ref(d, name, near=p))(best[1], "ISketchSegment")


def chain(*names, closed=False):
    return [("tangent", a, b) for a, b in zip(names, names[1:] + (names[:1] if closed else ()))]



def drop(d, names):
    for n in names:
        d.ClearSelection2(True)
        assert feature(d, n).Select2(False, 0), n
        assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(2), ("not deleted", n)
    d.ClearSelection2(True)


def mirror_features(name, plane, names):
    d.ClearSelection2(True)
    assert d.Extension.SelectByID2(plane, "PLANE", 0, 0, 0, False, 2, None, 0)
    for n in names:
        assert feature(d, n).Select2(True, 1), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertMirrorFeature2(False, False, True, False, 0)
    assert f is not None, "mirror refused"
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    print(name, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))


def prop(name, text):
    d.Extension.CustomPropertyManager("").Add3(name, 30, text, 2)


def save(d, note=None, strict=True):
    """checks, then the same file saved again"""
    if note:
        prop("Note", note)
    q = sketch_quality(d)
    if not (q["editable"] and q["agent_ok"]):
        print(sketch_quality_table(q))
    assert q["editable"] and (q["agent_ok"] or not strict), (q["why"], q["agent_why"])
    assert not rebuild(d), rebuild(d)
    m = mass(d)
    print({k: m[k] for k in ("mass_g", "volume_mm3", "material", "com_mm")}, "bodies", len(bodies(d)), "check", part_check(d), "editable", q["editable"], "agent standard", q["agent_ok"])
    assert d.GetPathName().lower().startswith(ROOT.lower()), d.GetPathName()
    print(save_verified(d))


def bar(before=None):
    """rollback bar before a feature, or to the end"""
    assert cast(d.FeatureManager, "IFeatureManager").EditRollback(3 if before else 1, before or ""), before


def chamfer(name, near, mm, dim_name, tangent=True, kind=1):
    """equal bevel, 45 degrees, on the model edges nearest the given places (part mm); kind 1 = size and angle, 2 = the size on both faces"""
    import sketch_intent as SI
    d.ClearSelection2(True)
    for i, p in enumerate(near):
        e = SI._nearest_edge(d, p)
        assert e.select(i > 0), p
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(4 if tangent else 0, kind, mm / 1e3, math.pi / 4, mm / 1e3 if kind == 2 else 0, 0, 0, 0)
    assert f is not None, ("bevel refused", name)
    cast(f, "IFeature").Name = name
    import sketch_intent
    sketch_intent._name_feature_dims(d, cast(f, "IFeature"), [(mm, dim_name)])
    for k in ("D2", "D3"):                                            # SolidWorks adds the angle, or the size on the other face
        q = d.Parameter(k + "@" + name)
        if q is not None:
            v = cast(q, "IDimension").SystemValue
            dim_rename(d, k + "@" + name, dim_name + ("_OtherFace" if abs(v - mm / 1e3) < 1e-9 else "_Angle"))
    print("%5.1f s" % (time.time() - T0), name, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))


def tree_names(d):
    return [(f.Name, f.GetTypeName2()) for f in features(d) if not f.GetTypeName2().endswith("Folder")]


def plane_new(name, parallel_to, offset_mm, offset_name, flip=False):
    """plane_named takes the last plane of the whole tree, which is wrong with the rollback bar up: here the new one is found by its name"""
    import sketch_intent as SI
    was = {f.Name for f in features(d)}
    d.ClearSelection2(True)
    assert feature(d, parallel_to).Select2(False, 0)
    f = cast(d.FeatureManager, "IFeatureManager").InsertRefPlane(8 | (256 if flip else 0), offset_mm / 1e3, 0, 0, 0, 0)
    assert f is not None, name
    new = [f for f in features(d) if f.Name not in was]
    assert len(new) == 1, [f.Name for f in new]
    new[0].Name = name
    SI._name_feature_dims(d, new[0], [(offset_mm, offset_name)])
    d.ClearSelection2(True)
