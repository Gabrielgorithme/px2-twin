"""TENS-BAR-CAD: A. Handles after the new bar: the two mates whose face was made by the old arms get the same surface again (same names, same places). Runs inside SolidWorks with nothing open; state["tb_root"], state["tb_save"]. About a minute."""
T0 = time.time()
assert not docs()
A = open_doc(state["tb_root"] + r"\Assemblies\A. Handles.SLDASM")
activate(A)
place = lambda c: [round(v, 8) for v in cast(c.Transform2, "IMathTransform").ArrayData]  # noqa: E731
DISP = lambda v: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, v)  # noqa: E731
ten, rig = comp("Tensioner-1"), comp("HandleRight-1")
was = {c.Name2: place(c) for c in comps(A, resolved_only=True)}
first = A.ConfigurationManager.ActiveConfiguration.Name


def mate(n):
    return next(m for m in mates(A) if m["nom"] == n)


def plane_world(c, f):
    """normal and offset in the assembly, mm, of a flat face of a component"""
    p = cast(cast(f, "IFace2").GetSurface(), "ISurface").PlaneParams
    n, q = world_vector(c, p[:3]), world_point(c, p[3:6])
    return [float(v) for v in n], sum(float(a) * float(b) for a, b in zip(n, q)) * 1e3


def again(name, pick):
    f = feature(A, name)
    x = cast(f.GetDefinition(), "ICoincidentMateFeatureData")
    e = list(x.EntitiesToMate or ())
    print(name, "holds", len(e), "align", x.MateAlignment)
    x.EntitiesToMate = DISP(pick)
    ok = f.ModifyDefinition(x, A, None)
    print("  ", ok, f.GetErrorCode2())
    return ok


with quiet():
    # the mount's side against the right handle half
    m = mate("Coincident11")
    for i in range(2):
        e = cast(cast(m["mate"], "IMate2").MateEntity(i), "IMateEntity2")
        print("  entity", i, e.ReferenceComponent.Name2, [round(v, 5) for v in e.EntityParams][:6], e.Reference is not None)
        if e.ReferenceComponent.Name2.endswith("HandleRight-1"):
            hr = e.Reference
    n, o = plane_world(rig, hr)
    side = []
    for b in bodies(ten):
        for q in cast(b, "IBody2").GetFaces():
            if cast(cast(q, "IFace2").GetSurface(), "ISurface").IsPlane():
                n2, o2 = plane_world(ten, q)
                s = sum(a * b_ for a, b_ in zip(n, n2))
                if abs(abs(s) - 1) < 1e-6 and abs(o2 * s - o) < .002:
                    side.append((cast(q, "IFace2").GetArea() * 1e6, q))
    side.sort(key=lambda t: -t[0])
    print("  same plane on the bar, mm2", [round(a, 1) for a, _ in side])
    assert side and again("Coincident11", [hr, side[0][1]])
    m = mate("Coincident_Knob_Arm")
    for i in range(2):
        e = cast(cast(m["mate"], "IMate2").MateEntity(i), "IMateEntity2")
        if "CableKnob" in e.ReferenceComponent.Name2:
            foot = e.Reference
    top = ten.FeatureByName("Plane_ArmTop")
    assert top is not None and again("Coincident_Knob_Arm", [cast(top, "IFeature"), foot])
for c in ("Folded", "Down") if first == "Down" else ("Down", "Folded"):
    A.ShowConfiguration2(c)
    A.EditRebuild3()
    print("%5.1f" % (time.time() - T0), c, whats_wrong(A))
assert A.ConfigurationManager.ActiveConfiguration.Name == first
off = {n: max(abs(a - b) for a, b in zip(was[n], place(c))) for n, c in ((c.Name2, c) for c in comps(A, resolved_only=True)) if n in was}
print("moved (m, or matrix terms)", {n: v for n, v in off.items() if v > 1e-7}, len(off), len(was))
assert not whats_wrong(A) and not [1 for v in off.values() if v > 1e-6]
if state.get("tb_save"):
    print(save_verified(A))
