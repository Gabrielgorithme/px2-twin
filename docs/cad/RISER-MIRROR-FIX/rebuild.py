"""A. Riser rebuilt from the 17 December file (f8f758b033, the last one that draws its mirrored parts) with HOLDER-CAD's and HOLDER-PINHOLE's
edits, this time closing the mirror edit with ReleaseSelectionAccess. Target = today's places and mates (mates_full.json)."""
import shutil
exec(open(r"C:\PX2work\cad_scratch\limb_display\h.py").read())
R = json.load(open(W + "mates_full.json")); T = R["todayPreload_p"]
PX = r"C:\Users\gabri\OneDrive\PX2"
OUT = W + "rebuilt.SLDASM"
def comp_(d, n): return [c for c in components(d) if c.Name2 == n][0]
def allfaces(c):
    out = []; b = c.GetBodies3(0, 0); b = b[0] if isinstance(b, tuple) and b and isinstance(b[0], (tuple, list)) else b
    for x in b or []: out += [cast(f, "IFace2") for f in cast(x, "IBody2").GetFaces() or []]
    return out
def world(c, p, u):
    t = cast(c.Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + j] for i in range(3)) + t[9 + j] for j in range(3)], [sum(u[i] * t[3 * i + j] for i in range(3)) for j in range(3)]
def pick(c, P):
    """The largest face of c on the plane / axis P (assembly frame, m), radius P[6] for a hole or pin; r1/r2 0 = plane."""
    hit = []
    for f in allfaces(c):
        s = cast(f.GetSurface(), "ISurface")
        if P[6] > 0 and s.IsCylinder():
            q = s.CylinderParams; p, u = q[:3], q[3:6]
            if abs(q[6] - P[6]) > 2e-6: continue
        elif P[6] == 0 and s.IsPlane():
            q = s.PlaneParams; p, u = q[3:6], q[:3]
        else: continue
        p, u = world(c, p, u)
        if abs(abs(sum(a * b for a, b in zip(u, P[3:6]))) - 1) > 1e-6: continue
        e = [a - b for a, b in zip(p, P[:3])]; k = sum(a * b for a, b in zip(e, u))
        off = abs(k) if P[6] == 0 else sum((a - k * b) ** 2 for a, b in zip(e, u)) ** 0.5
        if off < 3e-6: hit.append((f.GetArea(), f))
    assert hit, (c.Name2, P); return max(hit, key=lambda h: h[0])[1]
def add(d, path, name, want):
    open_doc(path); activate(d)
    c = cast(cast(d, "IAssemblyDoc").AddComponent5(path, 0, "", False, "", 0, 0, 0), "IComponent2")
    assert c.Name2 == name, (c.Name2, name)
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(want) + [1.0, 0, 0, 0])); return c
def setT(d, c, want):
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(want) + [1.0, 0, 0, 0]))
def off(d, n):
    g = cast(comp_(d, n).Transform2, "IMathTransform").ArrayData
    return max(abs(a - b) for a, b in zip(g[:12], T[n][2]))
def matefeats(d):
    g = [f for f in features(d) if ftype(f) == "MateGroup"][0]; out = []
    f = g.GetFirstSubFeature()
    while f is not None: f = cast(f, "IFeature"); out.append(f); f = f.GetNextSubFeature()
    return out
def addmate(d, name, M, who):
    """who: the new part this mate places; it sits on its target place before, and must after."""
    D = M["dist"] or 0.0; was = {f.Name for f in matefeats(d)}
    if name in was: print(name, "there"); return
    if cast(d, "IAssemblyDoc").FeatureByName(name) is not None: print(name, "there"); return
    for flip in ((False, True) if D else (False,)):
        setT(d, comp_(d, who), T[who][2]) if D else None
        d.ClearSelection2(True)
        for i, (cn, _, P) in enumerate(M["ents"]): assert cast(pick(comp_(d, cn), P), "IEntity").Select4(i > 0, None), (name, cn)
        m, err = cast(d, "IAssemblyDoc").AddMate5(M["type"], M["align"], flip, D, D, D, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
        assert m is not None and err in (0, 1), (name, err)
        new = [f for f in matefeats(d) if f.Name not in was]; assert len(new) == 1, [f.Name for f in new]; f = new[0]; d.EditRebuild3()
        if off(d, who) < 2e-6: break
        print(name, "flip", flip, "off", off(d, who))
        d.ClearSelection2(True); assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
        d.EditRebuild3()
    else: raise AssertionError((name, "part off its place on either side"))
    f.Name = name; assert f.Name == name; assert d.Save3(1, 0, 0)[0]; print(name, "flip", flip, "off mm", round(off(d, who) * 1e3, 6))
nv = lambda d: len(cast(d, "IAssemblyDoc").GetVisibleComponentsInView() or [])

def log(t): open(W + "log.txt", "a").write(time.strftime("%H:%M:%S ") + t + "\n")
def rebuild(d):
    d.ShowConfiguration2("Preload")
    print("start", nv(d))
    F, g, raw, ori = seeds(d, "MirrorComponent2"); names = [cast(c, "IComponent2").Name2 for c in raw]; print(names)
    stay = [i for i, n in enumerate(names) if n not in ("RearLimbHolder-1", "M4x8-5")]
    g.ComponentsToInstanceAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [raw[i] for i in stay])
    g.ComponentOrientationsAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, [ori[i] for i in stay])
    assert F.ModifyDefinition(g, d, None); log("modified"); g.ReleaseSelectionAccess(); log("released"); del raw, g; d.EditRebuild3(); log("rebuilt")
    print("mirror", nv(d), [c.Name2 for c in components(d) if "RearLimb" in c.Name2 or "M4x8" in c.Name2])
    f = feature(d, "LocalLPattern2"); g = cast(f.GetDefinition(), "ILocalLinearPatternFeatureData"); assert g.AccessSelections(d, None)
    g.D1TotalInstances = 2; g.D1Spacing = 0.023
    assert f.ModifyDefinition(g, d, None); log("p mod"); g.ReleaseSelectionAccess(); d.EditRebuild3(); print("pattern", nv(d))

def fit(d):
    L = R["todayPreload"]
    have = {c.Name2 for c in components(d)}
    for n in (1, 2):
        if f"10x12 Dowel-{n}" not in have: add(d, PX + r"\Fasteners\10mm\10x12 Dowel.SLDPRT" if DOWEL is None else DOWEL, f"10x12 Dowel-{n}", T[f"10x12 Dowel-{n}"][2])
    if "RearLimbHolder-3" not in have: add(d, PX + r"\Components\RearLimbHolder.SLDPRT", "RearLimbHolder-3", T["RearLimbHolder-3"][2])
    d.ClearSelection2(True); assert d.Save3(1, 0, 0)[0]
    for n in ("HolderDowel1_InHole", "HolderDowel1_OutOfFace"): addmate(d, n, L[n], "10x12 Dowel-1")
    for n in ("RightHolder_OnRiser", "RightHolder_Hole1", "RightHolder_Hole2"): addmate(d, n, L[n], "RearLimbHolder-3")
    for n in ("HolderDowel2_InHole", "HolderDowel2_OutOfFace"): addmate(d, n, L[n], "10x12 Dowel-2")
    print("fitted", nv(d))
