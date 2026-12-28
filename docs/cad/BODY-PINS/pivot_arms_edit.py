"""BODY-PINS 2 of 5, cocking arms: (a) the hinge hole stops 1.0 short of the outer face, so the pivot pin can't leave; (b) the hub grows from R5.0 to R5.7, so that it stands
0.85 over the end of the trigger's stop bolt at every lever angle (0.15 today). Left arm drawn, right arm (PlateArm_ M) derived. Run after LEVER-RING's arms_edit.py.
(a) his hole feature on Sketch6 (3.05, through, placed on the outer face) is placed on the inner face, 3.3 deep, flat bottom (his 2.5 end mill, same set-up as LEVER-RING's crank bore).
(c) the hole's inner edge gets a 0.3 round (corner-rounding cutter, or a countersink and a stone).
(b) is one number too, in Sketch1; the scan of 23 December gives the values, not which is the hub: the candidates are tried and the hub's face is measured.
Look at the result: if the arm's two straight edges follow the bigger round (they are tangent to it) all is well, run the swing check once; if they stay, the round leaves
two shallow inside corners, which get R2. NOT RUN YET: copy first. If the hole feature refuses a blind depth, or leaves a drill tip, the script stops: close without saving."""
import math

EDITS = ["Components/PlateArm.SLDPRT", "Components/PlateArm_ M.SLDPRT"]
NEEDS = ["Components/ArmSpacer.SLDPRT"]
C_X, R, INNER, OUTER, FLOOR, HUB, MOUTH = -111.5, 1.525, -6.1, -10.4, 1.0, (5.0, 5.7), 0.3
DEPTH = "Thru Hole Depth@Sketch6"


def on_hinge(d, r):
    return [i for _, i in find_faces(d, type="cylinder", radius_mm=r) if abs(abs(i["axis"][2]) - 1) < 1e-6
            and math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), (C_X, 0)) < 0.01]


def bore(d):
    return round(sum(i["area_mm2"] for i in on_hinge(d, R) if i["concave"]), 2)


def blind(d):
    """The hole's place moves from the outer face to the inner one, so it is drilled from the inside and stops FLOOR short of the outer face.
    (Found on the copy, 12-28: his hole starts on the OUTER face, a shorter depth alone would have left it open there.)"""
    hole = [f for f in features(d) if f.GetTypeName2() == "HoleWzd"]
    assert len(hole) == 1, [f.Name for f in hole]
    faces = [(i["area_mm2"], f) for f, i in find_faces(d, type="plane", normal=(0, 0, 1)) if abs(cast(f, "IFace2").GetClosestPointOn((C_X + 3) / 1e3, 0, INNER / 1e3)[2] * 1e3 - INNER) < 1e-4]
    inner = max(faces, key=lambda q: q[0])[1]
    sm = cast(d.SketchManager, "ISketchManager")
    d.ClearSelection2(True)
    assert feature(d, "3DSketch1").Select2(False, 0)
    d.EditSketch()
    sk = cast(sm.ActiveSketch, "ISketch")
    rm = cast(sk.RelationManager, "ISketchRelationManager")
    old = [r for r in (cast(q, "ISketchRelation") for q in rm.GetRelations(0) or ()) if r.GetRelationType() == C.swConstraintType_COINCIDENT]
    assert sk.Is3D() and len(old) == 1 and rm.DeleteRelation(old[0])
    p = [q for q in (cast(q, "ISketchPoint") for q in sk.GetSketchPoints2()) if abs(q.Z * 1e3 - OUTER) < 1e-3]
    assert len(p) == 1 and p[0].SetCoords(C_X / 1e3, 0, INNER / 1e3)
    d.ClearSelection2(True)
    assert p[0].Select4(False, None) and cast(inner, "IEntity").Select4(True, None)
    d.SketchAddConstraints("sgCOINCIDENT")
    st = sk.GetConstrainedStatus()
    sm.InsertSketch(False)
    assert st == 3 and not rebuild(d), (st, whats_wrong(d))
    x = cast(hole[0].GetDefinition(), "IWizardHoleFeatureData2")
    assert x.AccessSelections(d, None)
    x.EndCondition = 0                                                   # blind
    x.ThruHoleDepth = (INNER - OUTER - FLOOR) / 1e3
    assert hole[0].ModifyDefinition(x, d, None), "the hole feature refuses a blind depth"
    return "drilled from the inside, %.1f deep" % (INNER - OUTER - FLOOR)


def grow(d):
    for n, k in (("D7", 1), ("D5", 2), ("D13", 2)):
        full = n + "@Sketch1"
        old = dim(d, full)["value_mm"]
        if abs(old - HUB[0] * k) > 1e-4:
            continue
        try:
            set_dim(d, full, value_mm=HUB[1] * k)
        except RuntimeError as e:
            print(full, "is not it:", e)
            continue
        if on_hinge(d, HUB[1]) and not on_hinge(d, HUB[0]):
            return full
        set_dim(d, full, value_mm=old)
    raise AssertionError("no dimension of Sketch1 moves the hub alone")


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    spacer = open_doc(root + "/" + NEEDS[0])
    docs = (("left", left), ("right", right), ("bar", spacer))
    through = math.pi * 2 * R * (INNER - OUTER)
    v = {}
    for k, d in docs:
        activate(d)
        assert not whats_wrong(d), (k, whats_wrong(d))
        v[k] = [mass(d)["volume_mm3"]]
        assert k == "bar" or (abs(bore(d) - through) < 0.05 and on_hinge(d, HUB[0])), (k, "hinge hole or hub", bore(d), through)
    activate(left)
    assert abs(dim(left, DEPTH)["value_mm"] - 12.4) < 1e-4, dim(left, DEPTH)
    how = blind(left)
    for step in ("hole", "hub", "mouth"):
        if step == "mouth":                                              # the hole's inner edge, where the pin leans hardest when the lever snaps back
            activate(left)
            r = fillet_named(left, "HingeBore_Mouth", MOUTH, near=[(C_X + R, 0, INNER)], radius_name="Mouth_R")
            assert not r["errors"], r
        if step == "hub":
            activate(left)
            name = grow(left)
        for k, d in docs:
            activate(d)
            assert not rebuild(d), (step, k, whats_wrong(d))
            v[k].append(mass(d)["volume_mm3"])
            gain = v[k][-1] - v[k][-2]
            want = (0, 0) if k == "bar" else (math.pi * R ** 2 * FLOOR,) * 2 if step == "hole" else (15, 250) if step == "hub" else (-0.4, -0.1)      # a drill tip would leave 2.2 less: refused
            assert len(body_list(d)) == 1 and want[0] - 0.05 < gain < want[1] + 0.05, (step, k, gain, want)
            assert k == "bar" or abs(bore(d) - 2 * math.pi * R * (INNER - OUTER - FLOOR - (MOUTH if step == "mouth" else 0))) < 0.05, (step, k, bore(d))
    activate(left)
    dim_rename(left, name, "Hub_R" if name.startswith("D7") else "Hub_D")
    return {"volume_mm3": v, "hole closed by": how, "hub's dimension": name}
