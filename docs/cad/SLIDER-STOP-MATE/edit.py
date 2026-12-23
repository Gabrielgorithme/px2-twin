"""SLIDER-STOP-MATE: BackerFlatHSS2x4-1 held in A. Slider by three plain mates instead of the Lock mate `Lock1`."""

EDITS = ["Assemblies/A. Slider.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]

PLATE = "SliderBody_MidPlateV2-1"
BACKER = "BackerFlatHSS2x4-1"


def rot(c, v):
    a = c.Transform2.ArrayData
    return [sum(v[j] * a[3 * j + i] for j in range(3)) for i in range(3)]


def world(c, p):
    a = c.Transform2.ArrayData
    return [w + a[9 + i] for i, w in enumerate(rot(c, p))]


def faces(c):
    bs = c.GetBodies3(0)
    if isinstance(bs, tuple) and not hasattr(bs[0], "GetFaces"):
        bs = bs[0]
    out = []
    for b in bs:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            out.append((f, cast(f.GetSurface(), "ISurface")))
    return out


def planes(c):
    """(face, outward normal, a point on it), in the assembly's coordinates."""
    return [(f, rot(c, f.Normal), world(c, s.PlaneParams[3:6])) for f, s in faces(c) if s.IsPlane()]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def the_one(found, what):
    assert len(found) == 1, f"{what}: {len(found)} found, 1 expected"
    return found[0]


def mate_features(d):
    """{name: feature} of the mates, folders included (mates() reads every entity: 20 s here)."""
    out = {}

    def walk(f):
        s = cast(f.GetFirstSubFeature(), "IFeature")
        while s is not None:
            if s.GetTypeName2() == "FtrFolder":
                walk(s)
            else:
                out[s.Name] = s
            s = cast(s.GetNextSubFeature(), "IFeature")

    for f in features(d):
        if f.GetTypeName2() == "MateGroup":
            walk(f)
    return out


def select(d, x, append):
    if isinstance(x, str):
        return cast(d.Extension, "IModelDocExtension").SelectByID2(x, "EXTSKETCHPOINT", 0, 0, 0, append, 0, None, 0)
    return cast(x, "IEntity").Select4(append, None)


def mate(d, a, b, name, kind, align, flip=False, distance=0.0):
    old = mate_features(d)
    d.ClearSelection2(True)
    for i, x in enumerate((a, b)):
        assert select(d, x, i > 0), f"{name}: entity {i + 1} not selected"
    r = cast(d, "IAssemblyDoc").AddMate5(kind, align, flip, distance, distance, distance, 0, 0, 0, 0, 0, False, False, 0, 0)
    m, status = r if isinstance(r, tuple) else (r, 1)
    d.ClearSelection2(True)
    assert m is not None and status == 1, f"{name}: AddMate5 status {status}"
    new = the_one([f for n, f in mate_features(d).items() if n not in old], f"{name}: new mate")
    new.Name = name


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), "the assembly has rebuild errors before the edit"
    top = {c.Name2: c for c in components(d, top_only=True)}
    plate, backer = top[PLATE], top[BACKER]
    lock = mate_features(d)["Lock1"]
    m = cast(lock.GetSpecificFeature2(), "IMate2")
    held = [cast(m.MateEntity(i), "IMateEntity2").ReferenceComponent.Name2 for i in range(2)]
    assert m.Type == 16 and sorted(held) == sorted([PLATE, BACKER]), f"Lock1 is not the expected mate: {m.Type} {held}"
    plate_planes, backer_planes = planes(plate), planes(backer)
    before = list(backer.Transform2.ArrayData)
    pivot = before[9:12]                                   # the backer is drawn from the sear pivot

    # 1. the backer's end face (its Front Plane) 0.1 mm inside the plate's outer face: across the slider, and square to it
    end = the_one([p for p in backer_planes if p[1][1] > 0.999], "backer end face")
    skin = the_one([p for p in plate_planes if p[1][1] > 0.999 and abs(p[2][1] - end[2][1] - 1e-4) < 1e-6], "plate face")
    # 2. the backer's origin on the axis of the plate's sear pivot hole
    holes = []
    for f, s in faces(plate):
        if s.IsCylinder():
            q, r = world(plate, s.CylinderParams[:3]), s.CylinderParams[6]
            if abs(r - 1.5e-3) < 1e-6 and max(abs(q[0] - pivot[0]), abs(q[2] - pivot[2])) < 1e-5:
                holes.append(f)
    hole = the_one(holes, "sear pivot hole")
    # 3. the backer's back face parallel to the slot wall it faces (0.05 mm apart): the last rotation. A point 0.05 mm off
    #    the wall instead left PX2's Load at constraint status 5 (no solution) after each switch
    longs = [p for p in backer_planes if abs(p[1][1]) < 1e-6 and p[0].GetArea() > 5e-5]
    pairs = [(p, w) for p in longs for w in plate_planes
             if dot(p[1], w[1]) < -0.999999 and abs(abs(dot(w[1], [x - y for x, y in zip(p[2], w[2])])) - 5e-5) < 1e-5]
    back, wall = the_one(pairs, "back face against its slot wall")
    origin = "Point1@Origin@" + backer.GetSelectByIDString()

    d.ClearSelection2(True)
    assert lock.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    mate(d, end[0], skin[0], "Backer_Side", 5, 0, False, 1e-4)
    mate(d, origin, hole, "Backer_SearPivot", 1, 2)
    mate(d, back[0], wall[0], "Backer_SlotWall", 3, 1)
    d.EditRebuild3()
    after = list(backer.Transform2.ArrayData)
    off = max(abs(a - b) for a, b in zip(after[9:12], before[9:12])) * 1e3
    assert off < 0.01, f"the backer moved {off} mm"
    return {"backer_moved_mm": off}
