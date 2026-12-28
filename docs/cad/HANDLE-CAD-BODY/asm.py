"""A. Handles: the mates of the three changed parts re-pointed to the faces that took over; nothing moves. The old grip's own hardware keeps its broken mates until HANDLE-CAD-ASM takes it out."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
d = open_doc(ROOT + r"\Assemblies\A. Handles.SLDASM")
activate(d)
ASM = cast(d, "IAssemblyDoc")
D_ARR = lambda a: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, a)


def places():
    return {c.Name2: [round(v, 8) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(d)}


if state.get("asm_places") is None:
    state["asm_places"] = places()                                   # as the file stores them, before the first rebuild
K = {c.Name2: c for c in components(d)}


def faces(name):
    return [cast(f, "IFace2") for b in (K[name].GetBodies3(0)[0] or ()) for f in cast(b, "IBody2").GetFaces()]


def plane(name, n, at, near=None):
    """the largest flat face with this normal (either way) through at (part mm)"""
    out = []
    for f in faces(name):
        s = cast(f.GetSurface(), "ISurface")
        if s.IsPlane():
            p = s.PlaneParams
            if abs(abs(sum(a * b for a, b in zip(p[:3], n))) - 1) < 1e-4 and abs(sum((p[3 + i] * 1e3 - at[i]) * n[i] for i in range(3))) < 0.01:
                out.append(f)
    if near:
        out = [f for f in out if math.dist([v * 1e3 for v in f.GetClosestPointOn(at[0] / 1e3, near[0] / 1e3, near[1] / 1e3)[1:3]], near) < 4]
    assert out, (name, n, at)
    return max(out, key=lambda f: f.GetArea())


def other(mate, part):
    """the entity of a mate that is not on this part"""
    m = cast(feature(d, mate).GetSpecificFeature2(), "IMate2")
    for i in range(m.GetMateEntityCount()):
        e = cast(m.MateEntity(i), "IMateEntity2")
        c = e.ReferenceComponent
        if c is not None and not cast(c, "IComponent2").Name2.startswith(part):
            return e.Reference
    raise LookupError(mate)


def hex_flat():
    """the flat of the nut pocket the nut was parallel to: normal (0.5, 0, -0.866) in the assembly"""
    T = cast(K[RIGHT].Transform2, "IMathTransform").ArrayData
    for f in faces(RIGHT):
        s = cast(f.GetSurface(), "ISurface")
        if s.IsPlane():
            p = s.PlaneParams
            n = [sum(p[i] * T[3 * i + j] for i in range(3)) for j in range(3)]
            if abs(abs(n[0] * 0.5 - n[2] * 0.866) - 1) < 1e-3 and abs(p[4] * 1e3 + 100.122) < 6:
                return f
    raise LookupError("hex flat")


def bore(name, r, at, axis):
    out = []
    for f in faces(name):
        s = cast(f.GetSurface(), "ISurface")
        if s.IsCylinder():
            p = s.CylinderParams
            v = [p[i] * 1e3 - at[i] for i in range(3)]
            t = sum(v[i] * p[3 + i] for i in range(3))
            if abs(p[6] * 1e3 - r) < 0.01 and abs(abs(sum(p[3 + i] * axis[i] for i in range(3))) - 1) < 1e-4 and math.sqrt(max(sum(x * x for x in v) - t * t, 0)) < 0.02:
                out.append(f)
    assert out, (name, r, at)
    return max(out, key=lambda f: f.GetArea())


def edge(name, at):
    E = [cast(e, "IEdge") for b in (K[name].GetBodies3(0)[0] or ()) for e in cast(b, "IBody2").GetEdges()]
    e = min(E, key=lambda e: math.dist([v * 1e3 for v in e.GetClosestPointOn(*[c / 1e3 for c in at])[:3]], at))
    assert math.dist([v * 1e3 for v in e.GetClosestPointOn(*[c / 1e3 for c in at])[:3]], at) < 0.01, (name, at)
    return e


def point_mate(name, kind, ents):
    f = feature(d, name)
    m = cast(f.GetDefinition(), kind)
    m.EntitiesToMate = D_ARR(ents)
    print("  re-pointed", name, cast(f, "IFeature").ModifyDefinition(m, d, None))


def add(kind, ents, name, align=2, dist=0.0, flip=False):
    d.ClearSelection2(True)
    for e in ents:
        assert cast(e, "IEntity").Select4(True, None)
    m, st = ASM.AddMate5(kind, align, flip, dist, dist, dist, 0, 0, 0, 0, 0, False, False, 0, 0)
    assert m is not None and st == 1, (name, st)
    f = mate_features()[-1]
    f.Name = name
    d.ClearSelection2(True)
    print("  added", name)


def mate_features():
    g = next(f for f in features(d) if f.GetTypeName2() == "MateGroup")
    out, s = [], g.GetFirstSubFeature()
    while s is not None:
        s = cast(s, "IFeature")
        if s.GetTypeName2().startswith("Mate"):
            out.append(s)
        s = s.GetNextSubFeature()
    return out


def moved(lim=1e-6):
    now = places()
    return {k: round(max(abs(a - b) for a, b in zip(v, now[k])) * 1e3, 4) for k, v in state["asm_places"].items() if k in now and max(abs(a - b) for a, b in zip(v, now[k])) > lim}


MID, LEFT, RIGHT, STOCK = "HandleMiddle-1", "HandleLeft-1", "HandleRight-1", "HandleStock-1"
with quiet():
    drop(d, ["Coincident5", "Coincident156"])                      # the old thick part of HandleMiddle against both halves
    X = (1, 0, 0)
    add(5, [plane(MID, X, (-36.0524, 30, 0)), plane(RIGHT, X, (26.86, -50, 0))], "Dist_MiddleRight", 1, 0.0031)
    print(moved())
    add(5, [plane(MID, X, (-21.1524, 30, 0)), plane(LEFT, X, (13.221, 0, 0))], "Dist_MiddleLeft", 1, 0.0031)
    print(moved())
    point_mate("Coincident154", "ICoincidentMateFeatureData", [plane(LEFT, (0, 0, 1), (13, 0, 3.147)), plane(STOCK, (0, 0, 1), (0, 0, 0))])
    point_mate("Coincident155", "ICoincidentMateFeatureData", [edge(LEFT, (14.2, 20.893, 3.147)), edge(STOCK, (1, 50, 0))])
    add(1, [bore(MID, 2.05, (-30, 35.8235, -9.6043), X), bore(RIGHT, 2.15, (26, -53.882, -3.282), X)], "Conc_MiddleRight_Low")
    add(1, [bore(MID, 2.05, (-30, 42.4921, -1.0058), X), bore(RIGHT, 2.15, (26, -47.213, 5.317), X)], "Conc_MiddleRight_High")
    # the front nut in its new pocket
    point_mate("Coincident158", "ICoincidentMateFeatureData", [plane(RIGHT, X, (25.8759, 0, 0)), other("Coincident158", "HandleRight")])
    point_mate("Parallel1", "IParallelMateFeatureData", [hex_flat(), other("Parallel1", "HandleRight")])
    # the pattern's first cross screw sat in a hole that goes: it takes the lower hole that stays, the pattern then fills the upper one
    low = (-53.882, -3.282)
    point_mate("Concentric8", "IConcentricMateFeatureData", [other("Concentric8", "HandleRight"), bore(RIGHT, 3.75, (20,) + low, X)])
    point_mate("Coincident8", "ICoincidentMateFeatureData", [plane(RIGHT, X, (25.86, 0, 0), near=low), other("Coincident8", "HandleRight")])
    point_mate("Concentric24", "IConcentricMateFeatureData", [bore(MID, 2.05, (-30, 35.8235, -9.6043), X), other("Concentric24", "HandleMiddle")])
    d.EditRebuild3()
    want = state["asm_places"]["M4x30-3"]
    for pos in (0, 1, 2):
        f = feature(d, "DerivedLPattern1")
        q = cast(f.GetDefinition(), "IDerivedPatternFeatureData")
        assert q.AccessSelections(d, None)
        q.SeedPosition = pos
        print("  seed position", pos, cast(f, "IFeature").ModifyDefinition(q, d, None))
        d.EditRebuild3()
        if "M4x30-3" not in moved():
            break
    # the three M6 of the old handle repeat along the top rear edge, a new one now
    for rev in (False, True):
        f = feature(d, "LocalLPattern1")
        q = cast(f.GetDefinition(), "ILocalLinearPatternFeatureData")
        assert q.AccessSelections(d, None)
        q.D1Axis = edge(LEFT, (14.2, 20.893, 3.147))
        q.D1ReverseDirection = rev
        print("  M6 pattern", cast(f, "IFeature").ModifyDefinition(q, d, None))
        d.EditRebuild3()
        if not any(k.startswith("M6") for k in moved()):
            break
    d.EditRebuild3()
    print(moved())
    print([(w["fonction"], w["nom"]) for w in whats_wrong(d)])
