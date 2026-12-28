"""LEVER-MAGNET, the assemblies, last: strip and upper magnet into A. Slider, lower magnet into A. Arm.
Strip and upper magnet are held by three plane-to-plane mates each to SliderBody_MidPlateV2-1 (no Lock mates: PX2 moved lock-mated parts, CAD-D5).
The lower magnet sits on the hand bar's pocket floor: one concentric, one coincident.
tools/cad_rehearse.py was only tried on parts: send this with sw_run_script on a copy of the folder first (result = edit(ROOT)), then on his files.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: the side a distance mate takes. Each mate is made with the part already in place; if the part jumps, the mate is made again flipped."""
import math

EDITS = ["Assemblies/A. Slider.SLDASM", "Assemblies/A. Arm.SLDASM"]
NEEDS = ["Components/MagnetStrip.SLDPRT", "Fasteners/Magnet 6x2 N52.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT",
         "Components/MirrorSliderBody_MidPlateV2.SLDPRT", "Components/ArmSpacer.SLDPRT"]
PLATE = "SliderBody_MidPlateV2-1"
MIRROR = "MirrorSliderBody_MidPlateV2-2"
BAR = "ArmSpacer-1"
# in the plate's own frame (x down, y to the front, z to the other plate; bow's middle z 7.5): the new part's three axes, then its origin
STRIP_AT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1), (-3.45, 225.3, 7.5))             # centred in its pockets, 0.05 play above and below, 0.1 at each end
MAGNET_AT = ((0, 1, 0), (0, 0, -1), (-1, 0, 0), (-0.45, 226.0, 7.5))           # its upper face on the strip's lower face


def tr(c):
    return list(cast(c.Transform2, "IMathTransform").ArrayData)


def xf(c):
    return [v * (1e3 if i >= 9 else 1) for i, v in enumerate(tr(c)[:12])]


def out(c, p, vec=False):
    """Part mm (or a direction) in the assembly."""
    t = xf(c)
    return [sum(p[i] * t[3 * i + k] for i in range(3)) + (0 if vec else t[9 + k]) for k in range(3)]


def put(c, axes, origin):
    data = [v for a in axes for v in a] + [v / 1e3 for v in origin] + [1.0, 0.0, 0.0, 0.0]
    c.Transform2 = cast(swApp.GetMathUtility(), "IMathUtility").CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(v) for v in data]))


def off(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def add(a, path, axes, origin):
    open_doc(path)
    activate(a)
    c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", *[v / 1e3 for v in origin]), "IComponent2")
    assert c is not None, path
    if c.IsFixed():
        c.Select4(False, None, False)
        cast(a, "IAssemblyDoc").UnfixComponent()
    put(c, axes, origin)
    want = [v for q in axes for v in q] + list(origin)
    assert off(xf(c), want) < 1e-6, (xf(c), want)
    return c, want


def planes(c):
    """The part's three own planes: [(feature, normal, point)] in the assembly."""
    got, f = [], cast(c.FirstFeature(), "IFeature")
    while f is not None and len(got) < 3:
        if f.GetTypeName2() == "RefPlane":
            t = cast(cast(f.GetSpecificFeature2(), "IRefPlane").Transform, "IMathTransform").ArrayData
            got.append((f, out(c, t[6:9], True), out(c, [v * 1e3 for v in t[9:12]])))
        f = cast(f.GetNextFeature(), "IFeature")
    assert len(got) == 3, (c.Name2, len(got))
    return got


def mate(a, c, want, pick, mm, name):
    """One mate that leaves c where it is: coincident at 0, else a distance, flipped if it jumps."""
    before = {m["name"] for m in mates(a)}
    for flip in (False, True):
        pick()
        kind = 0 if mm < 1e-6 else 5
        m, err = cast(a, "IAssemblyDoc").AddMate5(kind, 2, flip, mm / 1e3, mm / 1e3, mm / 1e3, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
        assert m is not None and err in (0, 1), (name, err)
        a.EditRebuild3()
        new = [q for q in mates(a) if q["name"] not in before]
        assert len(new) == 1, (name, new)
        if off(xf(c), want) < 1e-3 and not (new[0]["error"] or {}).get("code", 0):
            new[0]["feature"].Name = name
            return
        a.ClearSelection2(True)
        assert new[0]["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), name
        put(c, [want[0:3], want[3:6], want[6:9]], want[9:12])
    raise AssertionError((name, "moves the part both ways round"))


def hold(a, c, want, base, tag):
    mine = planes(c)
    for f, n, p in planes(base):
        g, m, q = max(mine, key=lambda x: abs(sum(u * v for u, v in zip(x[1], n))))
        assert abs(abs(sum(u * v for u, v in zip(m, n))) - 1) < 1e-6, tag
        mm = abs(sum((u - v) * w for u, v, w in zip(q, p, n)))

        def pick(f=f, g=g):
            a.ClearSelection2(True)
            assert g.Select2(False, 0) and f.Select2(True, 0), tag
        mate(a, c, want, pick, round(mm, 6), tag + "_" + "xyz"[max(range(3), key=lambda k: abs(sum(u * v for u, v in zip(out(base, [int(k == j) for j in range(3)], True), n))))])


def seat(base, at):
    """Axes and origin given in base's own frame, in the assembly."""
    return [out(base, v, True) for v in at[:3]], out(base, at[3])


def checked(a, was, new):
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    moved = [n for n in was if off(now[n], was[n]) > 1e-3]
    assert not moved and set(now) - set(was) == set(new), (moved, set(now) - set(was))


def slider(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    assert not whats_wrong(a), whats_wrong(a)
    was = {c.Name2: xf(c) for c in components(a, True)}
    base, other = comp(a, PLATE), comp(a, MIRROR)
    # the two plates 7 mm apart, face to face, as the design assumed
    assert off(out(base, (0, 0, 7.5), True), out(other, (0, 0, 7.5), True)) < 1e-6
    apart = math.dist(out(base, (0, 0, 0)), out(other, (0, 0, 0)))
    assert abs(apart - 15.0) < 0.01, ("plates' origins", apart)
    s, want = add(a, root + "/" + NEEDS[0], *seat(base, STRIP_AT))
    hold(a, s, want, base, "MagnetStrip")
    g, want = add(a, root + "/" + NEEDS[1], *seat(base, MAGNET_AT))
    hold(a, g, want, base, "UpperMagnet")
    checked(a, was, [s.Name2, g.Name2])
    r = {n: clearance(a, s.Name2, n)["distance_mm"] for n in (PLATE, MIRROR)}
    assert all(0.03 < v < 0.11 for v in r.values()), ("strip in its pockets", r)
    q = {n: clearance(a, g.Name2, n)["distance_mm"] for n in (PLATE, MIRROR)}
    assert all(abs(v - 0.5) < 0.02 for v in q.values()), ("magnet between the plates", q)
    return {"strip": s.Name2, "to plates": r, "upper magnet": g.Name2, "to the plates": q}


def surfaces(c):
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            yield f, cast(f.GetSurface(), "ISurface")


def arm(root):
    a = open_doc(root + "/" + EDITS[1])
    activate(a)
    assert not whats_wrong(a), whats_wrong(a)
    was = {c.Name2: xf(c) for c in components(a, True)}
    bar = comp(a, BAR)
    wall = [(f, s.CylinderParams) for f, s in surfaces(bar) if s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 3.1) < 1e-3]
    assert wall, "no magnet pocket in the hand bar"
    ax = wall[0][1][3:6]
    floor = [(f, s.PlaneParams) for f, s in surfaces(bar) if s.IsPlane() and abs(abs(sum(u * v for u, v in zip(s.PlaneParams[:3], ax))) - 1) < 1e-6
             and abs(f.GetArea() * 1e6 - math.pi * 3.1**2) < 0.01]
    assert len(floor) == 1 and abs(sum(f.GetArea() for f, _ in wall) * 1e6 - math.pi * 6.2 * 2.2) < 0.02, "the pocket is not 2.2 deep: run bar_edit.py first"
    f0, pp = floor[0]
    # the floor's middle, on the pocket's axis; out of the pocket is where the wall lies
    o = [v * 1e3 for v in wall[0][1][:3]]
    k = sum((v * 1e3 - u) * w for v, u, w in zip(pp[3:6], o, ax))
    mid = [u + k * w for u, w in zip(o, ax)]
    box = [cast(f, "IFace2").GetBox() for f, _ in wall]
    c = [sum((b[i] + b[i + 3]) / 2 for b in box) / len(box) * 1e3 for i in range(3)]
    z = [w * (1 if sum((u - v) * q for u, v, q in zip(c, mid, ax)) > 0 else -1) for w in ax]
    x = [0.0, 0.0, 1.0]                                                         # the bar's own z, across the bow
    y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
    g, want = add(a, root + "/" + NEEDS[1], *seat(bar, (x, y, z, mid)))
    round_ = [f for f, s in surfaces(g) if s.IsCylinder()]
    under = [f for f, s in surfaces(g) if s.IsPlane() and abs(s.PlaneParams[5]) < 1e-7]
    assert len(round_) >= 1 and len(under) == 1, (len(round_), len(under))

    def turn():
        a.ClearSelection2(True)
        assert cast(round_[0], "IEntity").Select4(False, None) and cast(wall[0][0], "IEntity").Select4(True, None)
    old = {m["name"] for m in mates(a)}
    turn()
    m, err = cast(a, "IAssemblyDoc").AddMate5(1, 2, False, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, False, True, 0)        # it can't spin in the drawing either
    assert m is not None and err in (0, 1), err
    new = [q for q in mates(a) if q["name"] not in old]
    assert len(new) == 1, new
    new[0]["feature"].Name = "LowerMagnet_Round"

    def sit():
        a.ClearSelection2(True)
        assert cast(under[0], "IEntity").Select4(False, None) and cast(f0, "IEntity").Select4(True, None)
    mate(a, g, want, sit, 0.0, "LowerMagnet_Floor")
    checked(a, was, [g.Name2])
    top = [want[9 + i] + 2.0 * want[6 + i] for i in range(3)]
    return {"lower magnet": g.Name2, "its upper face, middle": top}


def edit(root):
    return {"A. Slider": slider(root), "A. Arm": arm(root)}
