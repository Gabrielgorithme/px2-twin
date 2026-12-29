"""SMALL-PARTS, the assemblies, after the parts: A. Slider loses the two washers beside the sear's roller; A. Handles loses the arm's set screw and stop pin
and gets the M3 x 8 socket screw in the bracket's tongue, head up, the arm resting on its head.
tools/cad_rehearse.py was only tried on parts: run this one with sw_run_script on a copy of the folder first (ROOT there), then on his files."""
import math

EDITS = ["Assemblies/A. Slider.SLDASM", "Assemblies/A. Handles.SLDASM"]
NEEDS = ["Fasteners/M3/M3x8.SLDPRT", "Components/BoltHoldBracket.SLDPRT", "Components/BoltHoldArm.SLDPRT", "Components/Sear.SLDPRT"]


def xf(c):
    return [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]]


def to_asm(c, p):
    """Part mm to assembly mm."""
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + j] for i in range(3)) + 1e3 * t[9 + j] for j in range(3)]


def faces(c, test):
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if test(s, cast(f, "IFace2")):
                out.append(f)
    return out


def drop(a, names):
    """Takes components out; their mates go with them. Nothing else may lose a mate."""
    all_ = {m["name"]: [e["composant"] for e in m["entites"]] for m in mates(a)}
    theirs = {n for n, cs in all_.items() if any(x.split("/")[-1] in names for x in cs if x)}
    for n in names:
        a.ClearSelection2(True)
        assert comp(a, n).Select4(False, None, False), n
        assert cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
    a.EditRebuild3()
    left = {m["name"] for m in mates(a)}
    assert set(all_) - left == theirs, ("other mates went too", set(all_) - left - theirs)
    print("out:", names, "with mates", sorted(theirs))


def mate(a, kind, e1, e2, align, name):
    old = {m["name"] for m in mates(a)}
    a.ClearSelection2(True)
    assert cast(e1, "IEntity").Select4(False, None) and cast(e2, "IEntity").Select4(True, None), name
    m, err = cast(a, "IAssemblyDoc").AddMate5(kind, align, False, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), (name, err)
    new = [m for m in mates(a) if m["name"] not in old]
    assert len(new) == 1, new
    new[0]["feature"].Name = name


def slider(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    assert not whats_wrong(a), whats_wrong(a)
    pos = {c.Name2: xf(c) for c in components(a, True)}
    held = comp(a, "SearRoller-1").GetConstrainedStatus()
    print("roller's mates", [(m["name"], m["type"], [e["composant"] for e in m["entites"]]) for m in mates(a) if any("SearRoller-1" in (e["composant"] or "") for e in m["entites"])])
    drop(a, ["M2 Washer-1", "M2 Washer-2"])
    print("roller held before / after", held, comp(a, "SearRoller-1").GetConstrainedStatus())
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    moved = [n for n in now if max(abs(x - y) for x, y in zip(now[n], pos[n])) > 1e-6]
    assert not moved and len(now) == len(pos) - 2, moved
    assert comp(a, "SearRoller-1").GetConstrainedStatus() == held, "the roller is no longer held sideways: mate it to a pad face, |y| 3.2"
    return {"roller to sear": clearance(a, "SearRoller-1", "Sear-1"), "sear to release block": clearance(a, "Sear-1", "TriggerReleaseBlock-1")}


def handles(root):
    path = root + "/" + NEEDS[0]
    open_doc(path)
    a = open_doc(root + "/" + EDITS[1])
    activate(a)
    # the set screw's and stop pin's own mates have lost their holes by now (arm_edit, bracket_edit); they go with them
    assert {w["fonction"] for w in whats_wrong(a)} <= {"Concentric_SS_Arm", "Concentric_D10_Stop"}, whats_wrong(a)
    arm, br = comp(a, "BoltHoldArm-1"), comp(a, "BoltHoldBracket-1")
    pos = {c.Name2: xf(c) for c in components(a, True)}
    held = arm.GetConstrainedStatus()
    # the arm where the design had it: its underside 7.8 above the bracket's top face, its pivot at bracket part (15.147, 12.5)
    p0, p1 = to_asm(arm, (0, 0, -2.2)), to_asm(br, (15.147, 0, 10.3))
    assert abs(p0[0] - p1[0]) < 0.01 and abs(p0[2] - p1[2]) < 0.01, (p0, p1)
    drop(a, ["M2x4 SetScrew-1", "2x10 Dowel-2"])
    assert not whats_wrong(a), whats_wrong(a)
    w = to_asm(br, (21.65, 1.0, 10.3))                  # the head's top
    c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", *[v / 1e3 for v in w]), "IComponent2")
    assert c is not None, path
    t = list(cast(br.Transform2, "IMathTransform").ArrayData)
    t[9:12] = [v / 1e3 for v in w]
    c.Transform2 = cast(swApp.GetMathUtility(), "IMathUtility").CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, t))
    hole = faces(comp(a, "BoltHoldBracket-1"), lambda s, f: s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.25) < 0.001)
    shank = faces(c, lambda s, f: s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.5) < 0.001)
    under = faces(comp(a, "BoltHoldArm-1"), lambda s, f: s.IsPlane() and abs(abs(s.PlaneParams[2]) - 1) < 1e-6 and abs(s.PlaneParams[5] * 1e3 + 2.2) < 0.001 and f.GetArea() * 1e6 > 50)
    top = faces(c, lambda s, f: s.IsPlane() and abs(abs(s.PlaneParams[2]) - 1) < 1e-6 and abs(s.PlaneParams[5]) < 1e-7)
    assert hole and shank and len(under) == 1 and len(top) == 1, (len(hole), len(shank), len(under), len(top))
    mate(a, 1, hole[0], shank[0], 2, "Concentric_ArmStop_Tongue")
    mate(a, 0, under[0], top[0], 2, "Coincident_ArmStop_Arm")
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    moved = [n for n in now if n in pos and max(abs(x - y) for x, y in zip(now[n], pos[n])) > 1e-6]
    assert not moved, moved
    got = to_asm(c, (0, 0, 0))
    assert max(abs(x - y) for x, y in zip(got, w)) < 0.001 and to_asm(c, (0, 0, -11))[2] < got[2] - 10.9, (got, w)
    assert comp(a, "BoltHoldArm-1").GetConstrainedStatus() == held, "the arm is held differently: look at Parallel_Arm_StopPose"
    n = c.Name2
    return {"screw": n, "to arm": clearance(a, n, "BoltHoldArm-1"), "to spring": [clearance(a, n, x.Name2) for x in components(a, True) if "HoldSpring" in x.Name2],
            "to pivot screw": clearance(a, n, "M2x10-1")}


def edit(root):
    return {"A. Slider": slider(root), "A. Handles": handles(root)}
