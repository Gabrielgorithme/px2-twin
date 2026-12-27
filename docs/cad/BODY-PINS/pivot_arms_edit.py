"""BODY-PINS 2 of 5, cocking arms: the hinge hole stops 1.0 short of the outer face, so the pivot pin can't leave. Left arm drawn, right arm (PlateArm_ M) derived.
Run after LEVER-RING's arms_edit.py. The circle he drew for the hole becomes construction (it still places everything); one bore from the inside replaces it,
flat at the bottom (his 2.5 end mill, same set-up as LEVER-RING's crank bore). Part frame: part z = 6.5 - |y|, hinge at (-111.5, 0), hub from z -6.1 to -10.4.
NOT RUN YET: copy first. Riskiest step: which sketches repeat the hinge circle; they are found by place and printed."""
import math

EDITS = ["Components/PlateArm.SLDPRT", "Components/PlateArm_ M.SLDPRT"]
NEEDS = ["Components/ArmSpacer.SLDPRT"]
C_X, R, INNER, OUTER, FLOOR = -111.5, 1.525, -6.1, -10.4, 1.0


def bore(d):
    return round(sum(i["area_mm2"] for _, i in find_faces(d, type="cylinder", radius_mm=R) if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6
                     and math.dist((i["origin"][0] * 1e3, i["origin"][1] * 1e3), (C_X, 0)) < 0.01), 2)


def on_axis(sk):
    t = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    out = []
    for s in sk.GetSketchSegments() or ():
        s = cast(s, "ISketchSegment")
        if s.GetType() == 1 and not s.ConstructionGeometry:
            a = cast(s, "ISketchArc")
            p = cast(a.GetCenterPoint2(), "ISketchPoint")
            at = [1e3 * (p.X * t[i] + p.Y * t[3 + i] + t[9 + i]) for i in range(2)]
            if a.IsCircle() and abs(a.GetRadius() * 1e3 - R) < 0.005 and math.dist(at, (C_X, 0)) < 0.01:
                out.append(s)
    return out


def circles(d):
    out = []
    for f in features(d, sub=True):
        if f.GetTypeName2() == "ProfileFeature" and f.Name not in out and on_axis(cast(f.GetSpecificFeature2(), "ISketch")):
            out.append(f.Name)
    return out


def to_construction(d, sketch):
    d.ClearSelection2(True)
    f = feature(d, sketch)
    was = cast(f.GetSpecificFeature2(), "ISketch").GetConstrainedStatus()
    assert f.Select2(False, 0)
    d.EditSketch()
    sm = cast(d.SketchManager, "ISketchManager")
    sk = cast(sm.ActiveSketch, "ISketch")
    for s in on_axis(sk):
        s.ConstructionGeometry = True
    now = sk.GetConstrainedStatus()
    d.ClearSelection2(True)
    sm.InsertSketch(True)
    assert now == was, (sketch, was, now)


def edit(root):
    left, right = [open_doc(root + "/" + e) for e in EDITS]
    spacer = open_doc(root + "/" + NEEDS[0])
    through = math.pi * 2 * R * (INNER - OUTER)
    v0 = {}
    for k, d in (("left", left), ("right", right), ("bar", spacer)):
        activate(d)
        assert not whats_wrong(d), (k, whats_wrong(d))
        v0[k] = mass(d)["volume_mm3"]
        assert k == "bar" or abs(bore(d) - through) < 0.05, (k, "hinge hole", bore(d), through)
    activate(left)
    where = circles(left)
    print("hinge circles in:", where)
    assert where, "the hinge hole is not a plain circle in a sketch"
    first = where[0]
    t = cast(cast(feature(left, first).GetSpecificFeature2(), "ISketch").ModelToSketchTransform, "IMathTransform").ArrayData
    p = [C_X / 1e3, 0.0, 0.0]
    centre = tuple(1e3 * (sum(p[i] * t[3 * i + k] for i in range(3)) + t[9 + k]) for k in (0, 1))
    for n in reversed(where):
        to_construction(left, n)
    assert not rebuild(left) and bore(left) == 0 and not circles(left), whats_wrong(left)
    assert abs(mass(left)["volume_mm3"] - v0["left"] - math.pi * R ** 2 * (INNER - OUTER)) < 0.05, "the hole filled more or less than itself"

    face = find_faces(left, type="plane", normal=(0, 0, 1), near=((C_X + 3) / 1e3, 0, INNER / 1e3))[0]
    assert abs(cast(face[0].GetSurface(), "ISurface").PlaneParams[5] * 1e3 - INNER) < 1e-4, face[1]
    s = sketch_from_intent(left, "Sketch_HingeBore", face[0], points={"C": (C_X, 0, INNER)}, entities={"Bore": ("circle", "C", 3)},
                           relations=[("coincident", "C", "P")], dims={"Hinge_D": ("dia", "Bore", 2 * R)}, refs={"P": sketch_ref(left, first, near=centre)})
    r = extrude_named(left, s, "HingeBore", INNER - OUTER - FLOOR, "Hinge_Depth", cut=True, toward="-z")
    assert r["bodies"] == 1 and not r["errors"], r

    out = {}
    for k, d in (("left", left), ("right", right), ("bar", spacer)):
        activate(d)
        assert not rebuild(d), (k, whats_wrong(d))
        out[k] = mass(d)["volume_mm3"]
        gain = 0 if k == "bar" else math.pi * R ** 2 * FLOOR
        assert len(body_list(d)) == 1 and abs(out[k] - v0[k] - gain) < 0.05, (k, v0[k], out[k], gain)
        assert k == "bar" or abs(bore(d) - through * (1 - FLOOR / (INNER - OUTER))) < 0.05, (k, bore(d))
    print(sketch_quality_table(sketch_quality(left, sketches=["Sketch_HingeBore"])))
    return {"volume_mm3": out, "hinge_circles": where}
