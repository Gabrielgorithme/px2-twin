"""Run on a copy, then on his files, 28 December. A. Cam and MirrorA. Cam after limbclamp_edit.py and axle_edit.py: caps, spacers, all screws, nuts and washers leave the limb tips (40 pieces).
The clamp's place along the axle hangs on the cap today (cam - Distance1 - cap - screw hole - clamp), so the cam gets its 0.4 mm from the clamp's own face first.
For run_edit.py, on a copy of the folder first. FN="look" prints mates, fixed parts and gaps, changes nothing.
Mate names below are from 7 December and only printed: the script finds mates by the parts they join. In MirrorA. Cam several parts are Fixed, not mated: they are only deleted.
Riskiest: in A. Cam the lower clamp's parts are copies of a mirror feature (MirrorComponent1) and the screws of a pattern. When a seed goes its copy should go too, as in FRONT-SAFE's
asm_edit.py; if the feature then keeps an error, take the parts out of its own list, don't suppress it."""

EDITS = ["Assemblies/A. Cam.SLDASM", "Assemblies/MirrorA. Cam.SLDASM"]
NEEDS = ["Components/LimbClamp.SLDPRT", "Components/MirrorLimbClamp.SLDPRT", "SDSliderTest/MirrorLimbClamp1.SLDPRT", "Bearings/6X25.SLDPRT", "Bearings/Mirror6X25.SLDPRT"]
OUT = ("ExtLimbClamp", "MirrorExtLimbClamp", "LimbClampSpacer", "MirrorLimbClampSpacer", "M3x8 Countersunk", "MirrorM3x8 Countersunk", "M4x14", "M4 Nut", "MirrorM4 Nut", "M4 Washer", "MirrorM4 Washer")
ROW = {EDITS[0]: ("LeftCam-1", "LimbClamp-1", "LimbClamp-2", "6X25-1"), EDITS[1]: ("MirrorLeftCam-1", "MirrorLimbClamp-1", "MirrorLimbClamp1-3", "Mirror6X25-1")}
GAP = 0.4


def xf(c):
    return [v * (1e3 if i >= 9 else 1) for i, v in enumerate(list(cast(c.Transform2, "IMathTransform").ArrayData)[:12])]


def base(n):
    return n.split("/")[-1].rpartition("-")[0]


def leaving(a):
    return sorted(c.Name2 for c in components(a, True) if base(c.Name2) in OUT)


def rows(a):
    return [(m["name"], m["type_name"], [e["composant"] for e in m["entites"]], m["error"]) for m in mates(a)]


def faces(c, test):
    """[(face, normal in the assembly, point mm in the assembly, area)] of the plane faces that pass."""
    t = cast(c.Transform2, "IMathTransform").ArrayData
    got = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            if cast(f.GetSurface(), "ISurface").IsPlane():
                n, p = f.Normal, f.GetClosestPointOn(0, 0, 0)[:3]
                q = (f, [sum(n[i] * t[3 * i + k] for i in range(3)) for k in range(3)], [1e3 * (sum(p[i] * t[3 * i + k] for i in range(3)) + t[9 + k]) for k in range(3)], f.GetArea() * 1e6)
                if test(q):
                    got.append(q)
    return got


def look(root):
    out = {}
    for e in EDITS:
        a = open_doc(root + "/" + e)
        activate(a)
        cam, c1, c2, axle = ROW[e]
        out[e] = {"mates": rows(a), "fixed": [c.Name2 for c in components(a, True) if c.IsFixed()], "out": leaving(a), "patterns": [(f.Name, f.GetTypeName2()) for f in features(a) if "attern" in f.GetTypeName2() or "irror" in f.GetTypeName2()],
                  "gaps": {n: clearance(a, cam, n)["distance_mm"] for n in (c1, c2)}, "axle": {n: clearance(a, axle, n) for n in (c1, c2)}, "errors": whats_wrong(a)}
    print(json.dumps(out, indent=1, default=str))
    return {e: len(out[e]["out"]) for e in out}


def cam_to_clamp(a, cam, clamp):
    """The 0.4 mm between the cam's flat and the clamp's cam-side face (part z -17), in place of the one to the cap."""
    cap = [m for m in mates(a) if sorted(base(e["composant"] or "").replace("Mirror", "") for e in m["entites"]) == ["ExtLimbClamp", "LeftCam"]]
    assert len(cap) == 1, ("the cam's distance to the cap", rows(a))
    # the pair of flats that look at each other across 0.4 mm (the mirrored clamp's own frame is turned over, so by place, not by part z -17)
    dot = lambda u, v: sum(p * q for p, q in zip(u, v))  # noqa: E731
    pairs = [(p, q) for p in faces(comp(a, clamp), lambda q: q[3] > 50) for q in faces(comp(a, cam), lambda q: q[3] > 20)
             if dot(p[1], q[1]) < -0.999999 and abs(dot(p[1], [u - v for u, v in zip(q[2], p[2])]) - GAP) < 0.002]
    assert pairs, "no cam face 0.4 from the clamp"
    f1, f2 = max(pairs, key=lambda k: k[0][3] * k[1][3])
    print("faces", f1[2:], f2[2:])
    was = {c.Name2: xf(c) for c in components(a, True)}
    known = {e["fonction"] for e in whats_wrong(a)}                     # the cap's and the cross pins' mates, still to go or to be repaired
    a.ClearSelection2(True)
    assert cap[0]["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), cap[0]["name"]
    # with the cap still between them the clamp is free along the axle now; the new mate finds it 0.4 away
    before = {m["name"] for m in mates(a)}
    for flip in (False, True):
        a.ClearSelection2(True)
        assert cast(f2[0], "IEntity").Select4(False, None) and cast(f1[0], "IEntity").Select4(True, None)
        m, err = cast(a, "IAssemblyDoc").AddMate5(5, 1, flip, GAP / 1e3, GAP / 1e3, GAP / 1e3, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
        assert m is not None and err in (0, 1), err
        a.EditRebuild3()
        new = [q for q in mates(a) if q["name"] not in before]
        assert len(new) == 1, new
        now = {c.Name2: xf(c) for c in components(a, True)}
        if {e["fonction"] for e in whats_wrong(a)} <= known and max(abs(p - q) for n in was if base(n) not in OUT for p, q in zip(was[n], now[n])) < 1e-3:
            new[0]["feature"].Name = "Distance_Cam_Clamp"
            return
        print("flip", flip, "errors", [e["fonction"] for e in whats_wrong(a)], {n: ([round(v, 4) for v in was[n][9:]], [round(v, 4) for v in now[n][9:]]) for n in was if max(abs(p - q) for p, q in zip(was[n], now[n])) > 1e-3})
        a.ClearSelection2(True)
        assert new[0]["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
    raise AssertionError("the cam's new distance moves something both ways round: close without saving")


def pin_on_wall(a, name):
    m = [q for q in mates(a) if q["name"] == name]
    assert len(m) == 1, name
    pin, clamp = sorted((e["composant"] for e in m[0]["entites"]), key=lambda n: "Dowel" not in n)
    dot = lambda u, v: sum(p * q for p, q in zip(u, v))  # noqa: E731
    pairs = [(p, q) for p in faces(comp(a, pin), lambda q: q[3] > 3) for q in faces(comp(a, clamp), lambda q: q[3] > 100)
             if abs(dot(p[1], q[1])) > 0.999999 and abs(dot(p[1], [u - v for u, v in zip(q[2], p[2])])) < 0.002]
    assert len(pairs) == 1, (name, pin, clamp, len(pairs))
    was = {c.Name2: xf(c) for c in components(a, True)}
    a.ClearSelection2(True)
    assert m[0]["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), name
    before = {q["name"] for q in mates(a)}
    a.ClearSelection2(True)
    assert cast(pairs[0][0][0], "IEntity").Select4(False, None) and cast(pairs[0][1][0], "IEntity").Select4(True, None)
    f, err = cast(a, "IAssemblyDoc").AddMate5(0, 2, False, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert f is not None and err in (0, 1), err
    a.EditRebuild3()
    new = [q for q in mates(a) if q["name"] not in before]
    assert len(new) == 1, new
    new[0]["feature"].Name = name
    now = {c.Name2: xf(c) for c in components(a, True)}
    # the pin may turn about its own axis: its place and its axis have to stay
    assert max(abs(p - q) for n in was if n != pin for p, q in zip(was[n], now[n])) < 1e-3 and max(abs(p - q) for p, q in zip(was[pin][9:], now[pin][9:])) < 1e-3, (name, was[pin], now[pin])


def one(a, name):
    activate(a)
    cam, c1, c2, axle = ROW[name]
    for f in [f for f in features(a) if f.GetTypeName2() == "MirrorCompFeat"]:
        # A. Cam's mirror placed the lower clamp by the middle of its box, which SolidWorks reads 0.23 off on the opened pocket: by the centre of mass it is exact
        x = cast(f.GetDefinition(), "IMirrorComponentFeatureData")
        assert x.MirrorType == C.swMirrorType_CenterOfBoundingBox and x.AccessSelections(a, None)
        try:
            x.MirrorType = C.swMirrorType_CenterOfMass
            assert f.ModifyDefinition(x, a, None), "mirror by the centre of mass refused"
        finally:
            x.ReleaseSelectionAccess()
    a.EditRebuild3()
    at = xf(comp(a, c2))[9:]
    assert name != EDITS[0] or max(abs(p - q) for p, q in zip(at, (10.0, 7.85, -21.6))) < 1e-3, ("the lower clamp moved", at)
    bad = whats_wrong(a)
    print(name, "in error on opening (screws whose holes are gone):", bad)
    lost = {m["name"]: [base(e["composant"] or "") for e in m["entites"]] for m in mates(a) if (m["error"] or {}).get("code", 0)}
    held_by_wall = {k: v for k, v in lost.items() if not set(v) & set(OUT)}
    assert all(any("3x10 Dowel" in c for c in v) and any("LimbClamp" in c for c in v) for v in held_by_wall.values()), ("a mate that must stay is broken", held_by_wall)
    go = leaving(a)
    assert len(go) == 20, (len(go), go)                                 # 2 caps, 4 countersunk, 2 spacers, 4 screws, 4 nuts, 4 washers
    was = {c.Name2: xf(c) for c in components(a, True)}
    held = {n: comp(a, n).GetConstrainedStatus() for n in (cam, c1, c2, axle)}
    # screws first: their holes are gone, their mates are the ones in error. Seeds before copies: a deleted seed takes its copies along
    order = lambda n: (("M4 Nut", "M4 Washer", "M4x14", "M3x8 Countersunk", "LimbClampSpacer", "ExtLimbClamp").index(base(n).replace("Mirror", "")), int(n.rpartition("-")[2]))  # noqa: E731

    def drop(which):
        for _ in range(40):
            left = sorted((n for n in leaving(a) if which(n)), key=order)
            if not left:
                return
            a.ClearSelection2(True)
            assert comp(a, left[0]).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), left[0]
            a.EditRebuild3()
        raise AssertionError(leaving(a))
    drop(lambda n: "ExtLimbClamp" not in n)
    cam_to_clamp(a, cam, c1)
    drop(lambda n: True)
    for k in held_by_wall:                                              # the cross pins' ends lie on the clamp's outer wall, which is a new face
        pin_on_wall(a, k)
    assert not rebuild(a, force=False), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    assert set(was) - set(now) == set(go) and not set(now) - set(was), set(was) ^ set(now)
    moved = {n: max(abs(p - q) for p, q in zip(now[n], was[n])) for n in now}
    assert max(moved.values()) < 1e-3, moved
    status = {n: comp(a, n).GetConstrainedStatus() for n in held}
    assert all(v in (held[n], 3) for n, v in status.items()), ("held differently: before", held, "now", status)
    drawn = cast(a, "IAssemblyDoc").GetVisibleComponentsInView()
    gaps = {n: clearance(a, cam, n)["distance_mm"] for n in (c1, c2)}
    ends = {n: clearance(a, axle, n)["distance_mm"] for n in (c1, c2)}
    assert all(abs(v - GAP) < 0.005 for v in gaps.values()) and all(v < 0.03 for v in ends.values()), (gaps, ends)
    hits = [h for h in interference(a, axle)["hits"] + interference(a, cam)["hits"] if h["volume_mm3"] > 0.001]
    assert not hits, hits
    return {"out": len(go), "left": sorted(now), "drawn": len(drawn or ()), "cam to clamps": gaps, "axle to clamps": ends}


def edit(root):
    return {e: one(open_doc(root + "/" + e), e) for e in EDITS}
