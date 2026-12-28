"""FRONT-SAFE, A. Riser, after cushion_edit.py: the four M3x8 of the cushions go (M3x8-1 to -4), the printed studs stand in their holes.
tools/cad_rehearse.py was only tried on parts: run this one with sw_run_script on a copy of the folder first (ROOT there), then on his files.

Run on his files 2026-12-28 (docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md). Riskiest step: M3x8-1 is the seed of a pattern or a mirror (CAD-13), perhaps the same one that copies the cushions. The script seats the cushion on its stud, deletes the screws, checks
that nothing else went or moved, and stops otherwise. Then take the screw out of the pattern's own component list instead; don't suppress it."""
EDITS = ["Assemblies/A. Riser.SLDASM"]
NEEDS = ["Components/LimbCushion.SLDPRT", "Components/FrontLimbHolder.SLDPRT"]


def xf(c):
    return [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]]


def screws(a):
    return sorted(c.Name2 for c in components(a, True) if c.Name2.startswith("M3x8-"))


def cyl(c, r):
    """The component's holes or pegs of radius r: [(face, point, axis)] in the assembly, mm."""
    t = cast(c.Transform2, "IMathTransform").ArrayData
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            q = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if q.IsCylinder() and abs(q.CylinderParams[6] * 1e3 - r) < 0.002:
                v = q.CylinderParams
                out.append((f, [1e3 * (sum(v[k] * t[3 * k + j] for k in range(3)) + t[9 + j]) for j in range(3)],
                            [sum(v[3 + k] * t[3 * k + j] for k in range(3)) for j in range(3)]))
    return out


def off_line(p, q, ax):
    """Distance of point p from the line through q along ax."""
    w = [a - b for a, b in zip(p, q)]
    k = sum(a * b for a, b in zip(w, ax))
    return sum((a - k * b) ** 2 for a, b in zip(w, ax)) ** 0.5


def seat(a):
    """The cushion was centred by its screw hole; now by its stud's neck in the same hole of the holder."""
    neck = cyl(comp(a, "LimbCushion-1"), 1.5)
    assert len(neck) == 1, len(neck)
    hole = [h for h in cyl(comp(a, "FrontLimbHolder-1"), 1.55) if off_line(h[1], neck[0][1], neck[0][2]) < 0.01 and abs(abs(sum(x * y for x, y in zip(h[2], neck[0][2]))) - 1) < 1e-6]
    assert hole, "the stud is not in line with a 3.1 hole of the holder"
    f = [m for m in mates(a) if m["name"] == "Concentric14"][0]["feature"]
    x = cast(f.GetDefinition(), "IConcentricMateFeatureData")
    for turn in (x.MateAlignment, 1 - x.MateAlignment if x.MateAlignment in (0, 1) else 0):
        x = cast(f.GetDefinition(), "IConcentricMateFeatureData")
        x.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [hole[0][0], neck[0][0]])
        x.MateAlignment = turn
        f.ModifyDefinition(x, a, None)
        a.EditRebuild3()
        if not [w for w in whats_wrong(a) if w["fonction"] == "Concentric14"]:
            f.Name = "Concentric_Stud_Holder"
            return
    raise AssertionError(whats_wrong(a))


def edit(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    # the cushion's hole is gone by now: its own centring and its screw's are in error, nothing else may be
    assert {w["fonction"] for w in whats_wrong(a)} <= {"Concentric14", "Concentric20"}, whats_wrong(a)
    assert screws(a) == ["M3x8-1", "M3x8-2", "M3x8-3", "M3x8-4"], screws(a)
    pos = {c.Name2: xf(c) for c in components(a, True)}
    seat(a)
    for _ in range(4):
        left = screws(a)
        if not left:
            break
        a.ClearSelection2(True)
        assert comp(a, left[0]).Select4(False, None, False), left
        cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
        a.EditRebuild3()
        print("screws left", screws(a))
    assert not screws(a), screws(a)
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    assert set(pos) - set(now) == {"M3x8-1", "M3x8-2", "M3x8-3", "M3x8-4"} and not set(now) - set(pos), (set(pos) ^ set(now))
    moved = [n for n in now if max(abs(x - y) for x, y in zip(now[n], pos[n])) > 1e-6]
    assert not moved, moved
    return {"cushion to holder": {n: [clearance(a, n, h) for h in now if h.startswith("FrontLimbHolder-")] for n in now if n.startswith("LimbCushion-")}}
