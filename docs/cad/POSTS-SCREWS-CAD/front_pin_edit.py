"""FEWER-SCREWS, front of the body: the lower M3x25 and its nut give way to a 3 x 24 hardened pin (StopDowel3x24, the file of the sear group), reamed 3H7
through the front lock, both spacers and the four plates together with the other body pins, and kept in by BODY-PINS' bond and three punch dents per end.
Parts: ONE number, D2 (the lower hole's diameter) 3.2 -> 3.0 in sketch FrontBolts of SliderBody_SlotMaster; the seven parts inherit it.
A. Slider: M3x25-2 and M3 Nut-2 out, the pin in, its middle on the body's middle plane (ends 0.5 under the outer plates).
NOT RUN YET: first on a copy of the CAD folder (docs/cad/SMALL-EDITS-CAD/run_edit.py), then on his files. The master must be open while the others rebuild.
V2 for POSTS-SCREWS-CAD (28 December): the lower hole's place in A. Slider is read from FrontLock-1 (the old AXIS (9.5, 1.0) is frame B; A. Slider's own x is 132.44 less, about -122.94);
EditRebuild3 only. OTHER-EDGES-CAD changes FrontSpacer (and perhaps A. Slider) first: this script works with differences, so it only needs that job finished."""
import math

MASTER = "Components/SliderBody_SlotMaster.SLDPRT"
PARTS = {"Components/FrontLock.SLDPRT": 7.0, "Components/FrontSpacer.SLDPRT": 3.0, "Components/SliderBody_MidPlateV2.SLDPRT": 4.0,
         "Components/SliderBody_OutPlateV2.SLDPRT": 2.0, "Components/MirrorSliderBody_MidPlateV2.SLDPRT": 4.0, "Components/MirrorSliderBody_OutPlateV2.SLDPRT": 2.0}
ASM = "Assemblies/A. Slider.SLDASM"
PIN = "Components/StopDowel3x24.SLDPRT"
EDITS = ["Components/SliderBody_SlotMaster.SLDPRT", "Components/FrontLock.SLDPRT", "Components/FrontSpacer.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT",
         "Components/SliderBody_OutPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_OutPlateV2.SLDPRT",
         "Assemblies/A. Slider.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]
LOWER = (-1.0, 245.387)                                                # the two holes in the parts' own x, y
UPPER = (-18.0, 246.187)
AREA = 0.97389                                                         # mm2 between a 3.2 and a 3.0 hole
OUT = ("M3x25-2", "M3 Nut-2")


def holes(d, r):
    return sorted({(round(i["origin"][0] * 1e3, 3), round(i["origin"][1] * 1e3, 3)) for _, i in find_faces(d, type="cylinder", radius_mm=r)
                   if i["concave"] and abs(abs(i["axis"][2]) - 1) < 1e-6})


def has(places, p):
    return any(math.dist(p, q) < 0.005 for q in places)


def places(a):
    return {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(a, top_only=True)}


def faces(c, test):
    return [f for b in c.GetBodies3(0)[0] for f in cast(b, "IBody2").GetFaces() if test(cast(cast(f, "IFace2").GetSurface(), "ISurface"))]


def edit(root):
    master = open_doc(root + "/" + MASTER)
    docs = {e: open_doc(root + "/" + e) for e in PARTS}
    was = {}
    for e, d in docs.items():
        activate(d)
        assert not rebuild(d) and not whats_wrong(d), (e, whats_wrong(d))
        h = holes(d, 1.6)
        assert has(h, LOWER) and has(h, UPPER), (e, h)
        was[e] = mass(d)["volume_mm3"]
    activate(master)
    for n, v in (("D1@FrontBolts", 3.2), ("D2@FrontBolts", 3.2), ("D4@FrontBolts", 1.0), ("D6@FrontBolts", 17.0)):
        assert abs(dim(master, n)["value_mm"] - v) < 1e-4, (n, dim(master, n))
    set_dim(master, "D2@FrontBolts", value_mm=3.0)                      # D4 (1.0) places this circle, D5 and D6 the upper one from it
    assert not rebuild(master), whats_wrong(master)
    out = {}
    for e, t in PARTS.items():
        d = docs[e]
        activate(d)
        assert not rebuild(d), whats_wrong(d)
        assert has(holes(d, 1.5), LOWER) and has(holes(d, 1.6), UPPER) and not has(holes(d, 1.6), LOWER), (e, holes(d, 1.5), holes(d, 1.6))
        v = mass(d)["volume_mm3"]
        assert abs(v - was[e] - AREA * t) < 0.05, (e, was[e], v, "expected", AREA * t)
        out[e] = [was[e], v]

    path = root + "/" + PIN
    open_doc(path)
    a = open_doc(root + "/" + ASM)
    activate(a)
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    pos = places(a)
    k = pos["FrontLock-1"]
    axis = [1e3 * k[9 + j] + LOWER[0] * k[j] + LOWER[1] * k[3 + j] for j in range(3)]      # the lock's lower hole, in A. Slider
    assert abs(k[7]) > 0.999999, ("the holes run along y", k)
    AXIS = (axis[0], axis[2])
    print("lower hole in A. Slider, x z:", AXIS)
    rows = {m["name"]: [(e["composant"] or "").split("/")[-1] for e in m["entites"]] for m in mates(a)}
    theirs = {n for n, cs in rows.items() if set(cs) & set(OUT)}
    for n in OUT:
        t = pos[n][9:12]
        assert math.dist((t[0] * 1e3, t[2] * 1e3), AXIS) < 0.01, (n, t, "is not the lower screw")
        a.ClearSelection2(True)
        assert comp(a, n).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
    a.EditRebuild3()
    assert set(rows) - {m["name"] for m in mates(a)} == theirs, "other mates went too"

    c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", AXIS[0] / 1e3, 0.0, AXIS[1] / 1e3), "IComponent2")
    assert c is not None, path
    twin = pos["StopDowel3x24-2"][:9]                                  # same way round as the pins already there: middle of the pin at its origin
    c.Transform2 = cast(swApp.GetMathUtility(), "IMathUtility").CreateTransform(
        VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*twin, AXIS[0] / 1e3, 0.0, AXIS[1] / 1e3, 1.0, 0, 0, 0]))
    lock = comp(a, "FrontLock-1")
    bore = faces(lock, lambda s: s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.5) < 1e-3 and math.dist([v * 1e3 for v in s.CylinderParams[:2]], LOWER) < 0.005)
    side = faces(lock, lambda s: s.IsPlane() and abs(abs(s.PlaneParams[2]) - 1) < 1e-6 and abs(s.PlaneParams[5] * 1e3 - 7.0) < 0.001)
    shank = faces(c, lambda s: s.IsCylinder() and abs(s.CylinderParams[6] * 1e3 - 1.5) < 1e-3)
    ends = [f for f in faces(c, lambda s: s.IsPlane()) if cast(f, "IFace2").GetArea() * 1e6 > 3]
    assert bore and side and shank and len(ends) == 2, (len(bore), len(side), len(shank), len(ends))
    lone = [("Concentric_FrontPin", 1, bore[0], shank[0], 0.0)]
    old = {m["name"] for m in mates(a)}
    ok = False
    for end in ends:                                                   # 12.0 from the middle to the end, 3.5 to the lock's side: 8.5 apart
        for align, flip in ((0, False), (0, True), (1, False), (1, True)):
            for q in [m for m in mates(a) if m["name"] not in old]:
                a.ClearSelection2(True)
                assert q["feature"].Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
            for name, kind, x, y, dist in (*lone, ("FrontPin_Middle", 5, side[0], end, 0.0085)):
                before = {m["name"] for m in mates(a)}
                a.ClearSelection2(True)
                assert cast(x, "IEntity").Select4(False, None) and cast(y, "IEntity").Select4(True, None), name
                m, err = cast(a, "IAssemblyDoc").AddMate5(kind, 2 if kind == 1 else align, flip, dist, dist, dist, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
                got = [q for q in mates(a) if q["name"] not in before]
                if m is None or len(got) != 1:
                    break
                got[0]["feature"].Name = name
            a.EditRebuild3()
            t = [v * 1e3 for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]]
            ok = not whats_wrong(a) and math.dist(t, (AXIS[0], 0.0, AXIS[1])) < 0.002
            print("pin mate", align, flip, t, ok)
            if ok:
                break
        if ok:
            break
    assert ok, "the pin is not in the middle"
    now = places(a)
    moved = [n for n in now if n in pos and max(abs(p - q) for p, q in zip(now[n], pos[n])) > 1e-6]
    assert not moved and set(pos) - set(now) == set(OUT), (moved, set(pos) - set(now))
    near = ("FrontLock-1", "FrontSpacer-1", "FrontSpacer-2", "M3x25-1")
    return {"volume_mm3": out, "pin": c.Name2, "mates_gone": sorted(theirs), "gaps": {k: clearance(a, c.Name2, k) for k in near}}
