"""LEVER-RING, cocking arms: a low ring round the crank hole on the inner face, the hole closed on the outside, the old pin head's recess gone.
Left arm drawn, right arm (PlateArm_ M) derived. Part frame: part z = 6.5 - |y|; crank hole at (-25.1, 0); inner level z -1, outer face z -8.
Tree: the crank circle he drew becomes construction (its centre still places everything); one boss, one round, one bore. The recess's cut is deleted.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: 2. The records don't say which of the later bosses repeat the crank circle; the script finds them by place and prints them.
If a later sketch copied its circle from the hole's edge, SolidWorks reports a lost reference: then close without saving, take that copy out first."""
import math

EDITS = ["Components/PlateArm.SLDPRT", "Components/PlateArm_ M.SLDPRT"]
NEEDS = ["Components/ArmSpacer.SLDPRT"]
VOLUME = {"left": (15420.032, 15459.07), "right": (15199.725, 15264.88)}         # new: lever_geo.py's solid less the export's, on the CAD's own number
C_X = -25.1
WALL = 2.836                                                                     # the stow step's wall, distance from the crank hole
N = (-0.12187, 0.99255)                                                          # that wall's normal


def bore(d, r):
    """Area of the hole of radius r round the crank axis, mm2."""
    return round(sum(i["area_mm2"] for _, i in find_faces(d, type="cylinder", radius_mm=r) if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6
                     and math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), (C_X, 0)) < 0.01), 2)


def model(sk):
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    return lambda p: [1e3 * (p.X * t[i] + p.Y * t[3 + i] + t[9 + i]) for i in range(3)]


def crank_circles(d):
    """[(sketch, how many)]: solid circles of 3 mm on the crank axis, first in the tree first."""
    out = []
    for f in features(d, sub=True):
        if f.GetTypeName2() != "ProfileFeature" or f.Name in [n for n, _ in out]:
            continue
        sk = cast(f.GetSpecificFeature2(), "ISketch")
        out += [(f.Name, k) for k in [len(on_axis(sk))] if k]
    return out


def on_axis(sk):
    at, out = model(sk), []
    for s in sk.GetSketchSegments() or ():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1 and not s.ConstructionGeometry:
            a = cast(s, "ISketchArc")
            if a.IsCircle() and abs(a.GetRadius() * 1e3 - 1.5) < 0.005 and math.dist(at(cast(a.GetCenterPoint2(), "ISketchPoint"))[:2], (C_X, 0)) < 0.01:
                out.append(s)
    return out


def to_construction(d, sketch):
    """The crank circle he drew becomes construction; a later copy of it, converted from the hole's edge, goes: its edge no longer exists."""
    d.ClearSelection2(True)
    f = feature(d, sketch)
    was = cast(f.GetSpecificFeature2(), "ISketch").GetConstrainedStatus()
    assert f.Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    for s in on_axis(sk):
        kinds = [cast(r, "ISketchRelation").GetRelationType() for r in s.GetRelations() or ()]
        if 32 not in kinds:                                                      # 32: converted edge
            s.ConstructionGeometry = True
            continue
        assert kinds == [32] and not cast(cast(s, "ISketchArc").GetCenterPoint2(), "ISketchPoint").GetRelations(), (sketch, "something hangs on the copy", kinds)
        d.ClearSelection2(True)
        assert s.Select4(False, None) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), sketch
    now = sk.GetConstrainedStatus()
    d.ClearSelection2(True)
    sm.InsertSketch(True)
    assert now == was, (sketch, was, now)


def centre_ref(d, sketch="Sketch1"):
    """The crank circle's centre in his first sketch."""
    t = cast(cast(feature(d, sketch).GetSpecificFeature2(), "ISketch").ModelToSketchTransform, "IMathTransform").ArrayData
    p = [C_X / 1e3, 0.0, 0.0]
    return sketch_ref(d, sketch, near=tuple(1e3 * (sum(p[i] * t[3 * i + k] for i in range(3)) + t[9 + k]) for k in (0, 1)))


def recess(d):
    """The cut that holds only the old pin head's circle: (cut, sketch)."""
    f = feature(d, "Cut-Extrude4")
    assert f is not None and f.GetTypeName2() in ("Cut", "ICE"), "Cut-Extrude4 is not there"
    s = cast(f.GetFirstSubFeature(), "IFeature")
    segs = [cast(x, "ISketchSegment") for x in cast(s.GetSpecificFeature2(), "ISketch").GetSketchSegments()]
    solid = [x for x in segs if not x.ConstructionGeometry]
    assert len(solid) == 1 and solid[0].GetType() == 1 and abs(cast(solid[0], "ISketchArc").GetRadius() * 1e3 - 3.25) < 0.005, (s.Name, len(solid), "Cut-Extrude4 cuts more than the recess")
    return f.Name, s.Name


def drop_sketch(d, name):
    """fold_delete leaves the feature's own sketch behind when SolidWorks does not count it as absorbed (seen on the copy, 2026-12-28)."""
    f = feature(d, name) if name in [x.Name for x in features(d, sub=True)] else None
    if f is not None:
        assert not f.GetChildren(), name + " still carries something"
        d.ClearSelection2(True)
        assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), name


def free_old_sketch(d):
    """His unused Sketch5 on the right arm holds a copy of the crank hole's edge. The edge goes: the circle stays where it is, on two dimensions of its own."""
    d.ClearSelection2(True)
    assert feature(d, "Sketch5").Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    copies = [r for r in (cast(x, "ISketchRelation") for x in rm.GetRelations(0)) if r.GetRelationType() == 32]
    assert len(copies) == 1, len(copies)
    names = [s.GetName() for s in on_axis(sk)]
    assert len(names) == 1, names
    rm.DeleteRelation(copies[0])
    d.ClearSelection2(True)
    sm.InsertSketch(True)
    c = names[0]
    print(sketch_edit(d, "Sketch5", relations=[("same_y", "O", c + ".center")], dims={"Crank_X": ("x", "O", c + ".center", -C_X), "Crank_D": ("dia", c, 3.0)})["status"])


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    spacer = open_doc(root + "/" + NEEDS[0])
    activate(left)
    # 1. the arms this was worked out on
    for k, d in (("left", left), ("right", right)):
        assert not whats_wrong(d), (k, whats_wrong(d))
        assert abs(mass(d)["volume_mm3"] - VOLUME[k][0]) < 0.05, (k, mass(d))
    bar = mass(spacer)["volume_mm3"]
    assert abs(bore(left, 1.5) - math.pi * 3 * 7) < 0.05 and abs(bore(right, 1.5) - math.pi * 3 * 6) < 0.05 and abs(bore(right, 3.25) - math.pi * 6.5) < 0.05, "crank hole or recess"
    f, i = find_faces(left, type="plane", normal=(0, 0, 1), near=((C_X - 0.2) / 1e3, -2.5 / 1e3, -1e-3))[0]
    assert abs(cast(f.GetSurface(), "ISurface").PlaneParams[5] * 1e3 + 1) < 1e-4 and i["area_mm2"] > 800, i
    foot = [C_X + WALL * N[0], WALL * N[1]]
    wall = [e for e, k in find_edges(left, kind="line") if abs(k["dir"][2]) < 1e-6
            and math.dist(cast(e, "IEdge").GetClosestPointOn(foot[0] / 1e3, foot[1] / 1e3, -1e-3)[:3], (foot[0] / 1e3, foot[1] / 1e3, -1e-3)) < 1e-5]
    assert len(wall) == 1, ("the stow step's wall is not 2.84 from the hole", len(wall))
    old = {r["feature"]: len(r["edges"]) for r in fillet_record(left)}

    # 2. the recess goes, then the hole he drew through
    activate(right)
    cut, sk = recess(right)
    print("deleted:", cut, sk, fold_delete(right, cut))
    drop_sketch(right, sk)
    free_old_sketch(right)
    assert not rebuild(right) and feature(right, cut) is None and bore(right, 3.25) == 0, whats_wrong(right)
    assert abs(mass(right)["volume_mm3"] - VOLUME["right"][0] - math.pi * (3.25 ** 2 - 1.5 ** 2)) < 0.05, mass(right)
    activate(left)
    where = crank_circles(left)
    print("crank circles in:", where)
    assert where and "Sketch1" in [n for n, _ in where], where
    for n, _ in reversed(where):
        to_construction(left, n)
    assert not rebuild(left), whats_wrong(left)
    assert bore(left, 1.5) == 0 and not crank_circles(left), "a hole is left"
    assert abs(mass(left)["volume_mm3"] - VOLUME["left"][0] - math.pi * 2.25 * 7) < 0.05, mass(left)
    assert {r["feature"]: len(r["edges"]) for r in fillet_record(left)} == old, "a round or chamfer lost an edge"

    # 3. ring: a circle with one flat, in line with the stow step's wall, 0.95 high
    face = find_faces(left, type="plane", normal=(0, 0, 1), near=((C_X - 0.2) / 1e3, -2.5 / 1e3, -1e-3))[0][0]
    h = math.sqrt(3.5 ** 2 - WALL ** 2)
    a, b = [(foot[0] + s * h * N[1], foot[1] - s * h * N[0], -1.0) for s in (1, -1)]
    s = sketch_from_intent(left, "Sketch_CrankRing", face,
                           points={"C": (C_X, 0, -1.0), "A": a, "B": b},
                           entities={"Rim": ("arc", "C", "B", "A", "ccw"), "Flat": ("line", "A", "B")},
                           relations=[("same_x", "P", "C"), ("same_y", "P", "C"), ("collinear", "Flat", "Wall")],
                           dims={"Ring_R": ("rad", "Rim", 3.5)},
                           refs={"P": centre_ref(left), "Wall": (foot[0], foot[1], -1.0)})
    r = extrude_named(left, s, "CrankRing", 0.95, "Ring_H", toward="+z")
    assert r["bodies"] == 1 and not r["errors"], r
    r = fillet_named(left, "CrankRing_Root", 0.5, near=[(C_X - 3.5 * N[0], -3.5 * N[1], -1.0)], radius_name="Ring_Root_R")
    assert not r["errors"], r

    # 4. bore from the inside: 3 H7 to |y| 12.4, 118 deg drill tip, 1.5 punch hole through the rest
    tip = (1.5 - 0.75) / math.tan(math.radians(59))
    x = lambda q: C_X + q
    s = sketch_from_intent(left, "Sketch_CrankBore", plane_facing(left, "y"),
                           points={"T": (C_X, 0, 0), "T1": (x(1.5), 0, 0), "E": (x(1.5), 0, -5.9), "F": (x(.75), 0, -5.9 - tip), "G": (x(.75), 0, -8.5), "B": (C_X, 0, -8.5)},
                           entities={"Axis": ("c-line", "T", "B"), "Mid": ("line", "B", "T"), "Top": ("line", "T", "T1"), "Side": ("line", "T1", "E"), "Tip": ("line", "E", "F"),
                                     "Punch": ("line", "F", "G"), "End": ("line", "G", "B")},
                           relations=[("same_x", "P", "T"), ("same_z", "O", "T"), ("along_z", "Mid"), ("along_x", "Top"), ("along_z", "Side"), ("along_z", "Punch"), ("along_x", "End")],
                           dims={"Bore_R": ("len", "Top", 1.5), "Punch_R": ("len", "End", 0.75), "Bore_End": ("z", "O", "E", 5.9), "Through": ("z", "O", "B", 8.5),
                                 "Tip_HalfAngle": ("angle", "Tip", "Mid", 59)},
                           refs={"P": centre_ref(left)})
    r = revolve_named(left, s, "CrankBore", cut=True)
    assert r["bodies"] == 1 and not r["errors"], r

    # 5. read back, both arms and the bar
    out = {}
    for k, d in (("left", left), ("right", right), ("bar", spacer)):
        activate(d)
        assert not rebuild(d), (k, whats_wrong(d))
        out[k] = mass(d)["volume_mm3"]
        if k == "bar":
            assert abs(out[k] - bar) < 0.01, (bar, out[k])
            continue
        assert len(body_list(d)) == 1 and abs(out[k] - VOLUME[k][1]) < 0.3, (k, out[k])
        assert abs(bore(d, 1.5) - math.pi * 3 * 5.85) < 0.05 and abs(bore(d, 0.75) - math.pi * 1.5 * (8 - 5.9 - tip)) < 0.05, (k, bore(d, 1.5), bore(d, 0.75))
    now = {r["feature"]: len(r["edges"]) for r in fillet_record(left)}
    assert {n: v for n, v in now.items() if n in old} == old, (old, now)
    print(sketch_quality_table(sketch_quality(left, sketches=["Sketch_CrankRing", "Sketch_CrankBore"])))
    return {"volume_mm3": out, "crank_circles": where}
