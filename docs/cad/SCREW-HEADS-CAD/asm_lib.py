"""SCREW-HEADS-CAD: helpers shared by riser_asm.py and slider_asm.py, which set ROOT, a (the assembly) and OUT["L"] (the direction the heads look, in the assembly)."""
base = lambda n: n.rpartition("-")[0]
act = lambda: cast(cast(a.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name


def places():
    return {c.Name2: [v * (1 if i < 9 else 1e3) for i, v in enumerate(cast(c.Transform2, "IMathTransform").ArrayData[:12])] for c in components(a, True) if c.GetSuppression2() != 0}


def shift(p, q):
    return round(math.dist(p[9:], q[9:]), 4)


def world(c, p, vec=False):
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + k] for i in range(3)) + (0 if vec else t[9 + k]) for k in range(3)]


def plane(c, toward, largest=True, at=None):
    """Flat face of a component whose normal points to `toward` (assembly axes); at: its distance along that direction in mm, as the face nearest to it."""
    g = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            if cast(f.GetSurface(), "ISurface").IsPlane():
                n = world(c, f.Normal, True)
                if sum(x * y for x, y in zip(n, toward)) > 0.999999:
                    s = sum(x * y for x, y in zip(world(c, f.GetClosestPointOn(0, 0, 0)[:3]), toward)) * 1e3
                    g.append((f.GetArea(), s, f))
    assert g, (c.Name2, toward)
    return max(g, key=lambda x: x[0]) if at is None else min(g, key=lambda x: abs(x[1] - at))


def mate_feats():
    out, s = [], cast(feature(a, "Mates"), "IFeature").GetFirstSubFeature()
    while s is not None:
        s = cast(s, "IFeature")
        out.append(s)
        s = s.GetNextSubFeature()
    return out


def swap(name, new):
    a.ClearSelection2(True)
    assert comp(a, name).Select4(False, None, False), name
    assert cast(a, "IAssemblyDoc").ReplaceComponents2(ROOT + "\\" + new, "", False, 0, True), name
    a.EditRebuild3()


def cyl(c, axis_pt, r):
    """Cylinder face of radius r (mm) on the line through axis_pt (assembly, m) along OUT["L"]: (face, its axis in the assembly)"""
    u, g = OUT["L"], []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - r) < 1e-4:
                q, d = world(c, s.CylinderParams[:3]), world(c, s.CylinderParams[3:6], True)
                w = [x - y for x, y in zip(q, axis_pt)]
                k = sum(x * y for x, y in zip(w, u))
                if abs(abs(sum(x * y for x, y in zip(d, u))) - 1) < 1e-6 and math.dist(w, [k * x for x in u]) < 2e-5:
                    g.append((f.GetArea(), f, d))
    assert g, (c.Name2, r)
    return max(g, key=lambda x: x[0])[1:]


def stand(c, top_at):
    """Puts a screw with its head's top at top_at (assembly, m), head outwards, before its mates hold it again."""
    f = [(cast(q, "IFace2")) for b in c.GetBodies3(0)[0] for q in cast(b, "IBody2").GetFaces()]
    s = [x for x in f if cast(x.GetSurface(), "ISurface").IsCylinder()]
    thread = max(s, key=lambda x: x.GetArea())
    q = cast(thread.GetSurface(), "ISurface").CylinderParams
    ax = max(range(3), key=lambda i: abs(q[3 + i]))
    ends = [(x.GetClosestPointOn(0, 0, 0)[ax], abs(x.Normal[ax]), x.GetArea(), x.Normal[ax]) for x in f if cast(x.GetSurface(), "ISurface").IsPlane() and abs(x.Normal[ax]) > 0.999]
    e = sorted([(z, sg) for z, _, _, sg in ends])
    lo, hi = e[0], e[-1]                                                   # the head is the end farther from the thread's middle face
    mid = thread.GetBox()
    m = (mid[ax] + mid[ax + 3]) / 2
    head, sign = (hi[0], 1) if hi[0] - m > m - lo[0] else (lo[0], -1)
    u = [sign * v for v in OUT["L"]]
    v = [0.0, 0.0, 1.0]
    w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]       # u x v
    rows = [None] * 3
    rows[ax], rows[(ax + 1) % 3], rows[(ax + 2) % 3] = u, v, w
    local = list(q[:3])
    local[ax] = head
    t = [top_at[k] - sum(local[i] * rows[i][k] for i in range(3)) for k in range(3)]
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*rows[0], *rows[1], *rows[2], *t, 1.0, 0.0, 0.0, 0.0]))


def point(name, kind, f1, f2, align):
    """The same mate, on the new screw's faces. align 0 = same way, 1 = opposite."""
    f, = [x for x in mate_feats() if x.Name == name]
    g = cast(f.GetDefinition(), kind)
    g.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [f1, f2])
    g.MateAlignment = align
    assert f.ModifyDefinition(g, a, None), name
    a.EditRebuild3()
