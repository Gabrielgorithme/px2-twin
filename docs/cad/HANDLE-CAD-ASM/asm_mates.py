"""A. Handles, third step: the mates of the folding handle. Pins, bores, seats and flats; the only planes are the parts' own middle planes. Needs state["hn"] from asm_new.py."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
ASM = cast(d, "IAssemblyDoc")
N = state["hn"]
T0 = time.time()
CO, CC, PA, DI, AN = 0, 1, 3, 5, 6
_pf = {}


def face(k, kind, at, n=None, r=None, y=None):
    """a face of a new part (short name) or an old one (its component name), by place in the part's frame, mm: 'cyl' = axis through `at` along n with radius r (y: near this place along the axis); 'pl' = flat through `at` with normal +-n"""
    c = comp(N.get(k, k))
    if k not in _pf:
        _pf[k] = [(cast(f, "IFace2"), cast(cast(f, "IFace2").GetSurface(), "ISurface")) for b in c.GetBodies3(0)[0] for f in cast(b, "IBody2").GetFaces()]
    out = []
    for f, s in _pf[k]:
        if kind == "cyl" and s.IsCylinder():
            p = s.CylinderParams
            v = [p[i] * 1e3 - at[i] for i in range(3)]
            t = sum(v[i] * p[3 + i] for i in range(3))
            if abs(p[6] * 1e3 - r) < 0.02 and abs(abs(sum(p[3 + i] * n[i] for i in range(3))) - 1) < 1e-4 and math.sqrt(max(sum(x * x for x in v) - t * t, 0)) < 0.03:
                out.append(f)
        elif kind == "pl" and s.IsPlane():
            p = s.PlaneParams
            if abs(abs(sum(p[i] * n[i] for i in range(3))) - 1) < 1e-4 and abs(sum((p[3 + i] * 1e3 - at[i]) * n[i] for i in range(3))) < 0.02:
                out.append(f)
    assert out, (k, kind, at, n, r)
    if y is not None:
        near = lambda f: math.dist([v * 1e3 for v in f.GetClosestPointOn(*[q / 1e3 for q in y])[:3]], y)
        return min(out, key=near)
    return max(out, key=lambda f: f.GetArea())


def pick(e, app, mark=0):
    if isinstance(e, tuple):                                       # (part, axis): its middle plane; (part, "origin")
        k, ax = e
        c = N.get(k, k)
        if ax == "origin":
            ok = d.Extension.SelectByID2("Point1@Origin@%s@A. Handles" % c, "EXTSKETCHPOINT", 0, 0, 0, app, mark, None, 0)
        else:
            pl = plane_facing(comp_doc(comp(c)), ax)
            ok = d.Extension.SelectByID2("%s@%s@A. Handles" % (pl, c), "PLANE", 0, 0, 0, app, mark, None, 0)
        assert ok, e
    else:
        assert cast(e, "IEntity").Select4(app, None), e


def last_mate():
    g = next(f for f in features(d) if f.GetTypeName2() == "MateGroup")
    s, out = g.GetFirstSubFeature(), None
    while s is not None:
        s = cast(s, "IFeature")
        out = s if s.GetTypeName2().startswith("Mate") else out
        s = s.GetNextSubFeature()
    return out


log = []


def mate(name, kind, a, b, dist=0.0, dim=None, ang=None, lim=0.15):
    """closest alignment; a distance or angle is tried both ways round and the one that moves nothing is kept"""
    ref = places(d)
    why = None
    for flip in ((False, True) if kind in (DI, AN) else (False,)):
        for al in ((2,) if kind not in (DI, AN) else (0, 1)):
            d.ClearSelection2(True)
            pick(a, False)
            pick(b, True)
            x, q = dist / 1e3, math.radians(ang or 0)
            m, st = ASM.AddMate5(kind, al, flip, x, x, x, 0, 0, q, q, q, False, False, 0, 0)
            d.ClearSelection2(True)
            if m is None or st != 1:
                why = st
                if m is not None:                                  # refused, but left in the tree
                    drop(d, [last_mate().Name])
                    back(ref)
                continue
            far = moved(d, ref, lim)[0]
            if kind in (DI, AN) and far:
                why = far
                drop(d, [last_mate().Name])
                back(ref)
                continue
            f = last_mate()
            f.Name = name
            if dim:
                cast(cast(f.GetFirstDisplayDimension(), "IDisplayDimension").GetDimension2(0), "IDimension").Name = dim
            log.append((name, max(far.values()) if far else 0))
            return f
    raise RuntimeError("%s refused: %s" % (name, why))


def back(ref):
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    for k in moved(d, ref, 1e-6)[0]:
        comp(k).Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(x) for x in ref[k]] + [1.0, 0, 0, 0]))


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
O = (0, 0, 0)
cyl = lambda k, at=O, r=4.0, n=Y, **q: face(k, "cyl", at, n, r, **q)
pl = lambda k, at, n, **q: face(k, "pl", at, n, **q)
MID = lambda k: (k, "y")
mid_face = None
BA0, BB0 = (19.6, 0, -18.06), (33.69, 0, -15.57)                      # the bow piece's pin bores
GA, GB = (-53.01, 0, -18.8), (-36.73, 0, -15.83)                      # the bones' pin bores
SCR = ((19, 0, -30), (18, 0, -56), (18, 0, -90))


def middle_faces():
    """HandleMiddle: its rear face, the M6 bore in it, one side"""
    c = comp("HandleMiddle-1")
    T = cast(c.Transform2, "IMathTransform").ArrayData
    w = lambda v: [sum(v[i] * T[3 * i + j] for i in range(3)) for j in range(3)]
    o = {}
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsPlane():
                n = w(s.PlaneParams[:3])
                k = "rear" if abs(abs(n[0] * .919 + n[2] * .394) - 1) < 1e-3 else "side" if abs(abs(n[1]) - 1) < 1e-6 else "front" if abs(abs(n[0]) - 1) < 1e-4 else None
                if k and (k not in o or f.GetArea() > o[k].GetArea()):
                    o[k] = f
            elif s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 2.6) < .01:
                o["m6"] = f
    return o
