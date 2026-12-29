"""BOLT-HINGE: the bolt hold arm turns on an M3 x 10 screw instead of the M2 x 10. This script: the arm's hole 2.0 -> 3.0 (reamed H7) and the screw in A. Handles.
The bracket's own hole (tap drill 1.6 -> 2.5) is in docs/cad/FEWER-SCREWS/bracket_edit.py: run that FIRST, in the same session.
NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files.
The arm hung on the old screw (mate Concentric_Arm_M2), so it is mated to the new one before anything is checked.
Not on record, so read and refused if different: where the M3x10 part has its origin (taken as M3x8: head top at 0, shank down -z).
V2 for POSTS-SCREWS-CAD (28 December): EditRebuild3 only. All its places come from the bracket's own transform, so A. Handles' turned frame doesn't matter. Run spring_edit.py just before it."""
import math

EDITS = ["Components/BoltHoldArm.SLDPRT", "Assemblies/A. Handles.SLDASM"]
NEEDS = ["Fasteners/M3/M3x10.SLDPRT", "Components/BoltHoldBracket.SLDPRT", "Components/*.SLDPRT", "Fasteners/**/*.SLDPRT"]
VOLUME = (624.681, 612.900)             # the arm; less pi / 4 (3^2 - 2^2) x 3.0
HINGE = (15.147, 12.5)                  # bracket part x, z
HEAD_TOP = 4.7                          # bracket part y of the head's top: arm's face 1.5 + 0.2 free + head 3.0
OLD = "M2x10-1"


def xf(c):
    return [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]]


def to_asm(c, p):
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + j] for i in range(3)) + 1e3 * t[9 + j] for j in range(3)]


def bores(c, r, axis):
    """Round faces of radius r whose axis runs along the part's axis 0, 1 or 2."""
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - r) < 0.002 and abs(abs(s.CylinderParams[3 + axis]) - 1) < 1e-6:
                out.append(f)
    return out


def flats(c, axis, at):
    """Flat faces across the part's axis at `at` mm."""
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if s.IsPlane() and abs(abs(s.PlaneParams[axis]) - 1) < 1e-6 and abs(s.PlaneParams[3 + axis] * 1e3 - at) < 0.002:
                out.append(f)
    return sorted(out, key=lambda f: -cast(f, "IFace2").GetArea())


def mate(a, kind, e1, e2, name, dist=0.0):
    old = {m["name"] for m in mates(a)}
    a.ClearSelection2(True)
    assert cast(e1, "IEntity").Select4(False, None) and cast(e2, "IEntity").Select4(True, None), name
    m, err = cast(a, "IAssemblyDoc").AddMate5(kind, 2, False, dist, dist, dist, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), (name, err)
    new = [m for m in mates(a) if m["name"] not in old]
    assert len(new) == 1, new
    new[0]["feature"].Name = name


def arm(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(mass(d)["volume_mm3"] - VOLUME[0]) < 0.05, (mass(d), "is SMALL-PARTS' arm in?")
    for n, v in (("D3@Sketch_Profile", 2.0), ("D4@Sketch_Profile", 2.2)):
        assert abs(dim(d, n)["value_mm"] - v) < 1e-5, (n, dim(d, n))
    set_dim(d, "D3@Sketch_Profile", value_mm=3.0)
    dim_rename(d, "D3@Sketch_Profile", "Hinge_D")
    assert not rebuild(d), whats_wrong(d)
    assert cast(feature(d, "Sketch_Profile").GetSpecificFeature2(), "ISketch").GetConstrainedStatus() == 3
    v = mass(d)["volume_mm3"]
    assert abs(v - VOLUME[1]) < 0.05 and len(body_list(d)) == 1, v
    hole = [i for _, i in find_faces(d, type="cylinder", radius_mm=1.5) if i["concave"]]
    assert abs(sum(i["area_mm2"] for i in hole) - math.pi * 9.0) < 0.02, hole
    return {"volume_mm3": v}


def assembly(root):
    path = root + "/" + NEEDS[0]
    screw = open_doc(path)
    box = [i for _, i in find_faces(screw, type="cylinder", radius_mm=1.5)]
    assert box, "M3x10 has no 3.0 shank"
    a = open_doc(root + "/" + EDITS[1])
    activate(a)
    a.EditRebuild3()
    mine = {m["name"]: [e["composant"] or "" for e in m["entites"]] for m in mates(a) if any((e["composant"] or "").split("/")[-1] == OLD for e in m["entites"])}
    print("mates of the old screw:", mine)
    assert {w["fonction"] for w in whats_wrong(a)} <= set(mine), whats_wrong(a)
    pos = {c.Name2: xf(c) for c in components(a, True)}
    br, ar = comp(a, "BoltHoldBracket-1"), comp(a, "BoltHoldArm-1")
    held = ar.GetConstrainedStatus()
    tap = bores(br, 1.25, 1)                            # along y: the hinge, not the stop screw's hole (along z)
    assert len(tap) >= 1, "the bracket's hinge hole is not 2.5: bracket_edit.py first"
    a.ClearSelection2(True)
    assert comp(a, OLD).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
    w = to_asm(br, (HINGE[0], HEAD_TOP, HINGE[1]))
    c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", *[v / 1e3 for v in w]), "IComponent2")
    assert c is not None, path
    # head up the bracket's +y, shank through the arm into the ear
    b = cast(br.Transform2, "IMathTransform").ArrayData
    own = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    t = list(b)
    t[0:9] = [sum(own[i][k] * b[3 * k + j] for k in range(3)) for i in range(3) for j in range(3)]
    t[9:12] = [v / 1e3 for v in w]
    c.Transform2 = cast(swApp.GetMathUtility(), "IMathUtility").CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, t))
    shank, under, face, bore = bores(c, 1.5, 2), flats(c, 2, -3.0), flats(ar, 1, 1.5), bores(ar, 1.5, 1)
    assert shank and under and face and bore, ("the M3x10's head is not 0 to -3 along z, or the arm's hole is not 3.0", len(shank), len(under), len(face), len(bore))
    mate(a, 1, tap[0], shank[0], "Concentric_M3_Hinge")
    mate(a, 1, bore[0], shank[0], "Concentric_Arm_M3")
    mate(a, 5, under[0], face[0], "Distance_M3Head_Arm", 0.0002)
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    now = {x.Name2: xf(x) for x in components(a, True)}
    assert set(pos) - set(now) == {OLD}, set(pos) ^ set(now)
    moved = [n for n in now if n in pos and max(abs(x - y) for x, y in zip(now[n], pos[n])) > 1e-6]
    assert not moved, moved
    got, tip = to_asm(c, (0, 0, 0)), to_asm(c, (0, 0, -13.0))
    want = to_asm(br, (HINGE[0], HEAD_TOP - 13.0, HINGE[1]))
    assert math.dist(got, w) < 0.005 and math.dist(tip, want) < 0.005, (got, w, tip, want)
    assert comp(a, "BoltHoldArm-1").GetConstrainedStatus() == held, "the arm is held differently than before"
    n = c.Name2
    # drawn, the spring's ear leg comes 1.46 from the axis: it reads 0 against the 3.0 shank; the wound spring is bent clear of it
    near = [x.Name2 for x in components(a, True) if any(k in x.Name2 for k in ("HoldSpring", "BoltHoldBracket", "BoltHoldArm", "M3x8-", "Tensioner"))]
    return {"screw": n, "to": {k: clearance(a, n, k) for k in near}}


def edit(root):
    return {"arm": arm(root), "A. Handles": assembly(root)}
