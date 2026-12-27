"""FRONT-SAFE, A. Riser, after cushion_edit.py: the four M3x8 of the cushions go (M3x8-1 to -4), the printed studs stand in their holes.
tools/cad_rehearse.py was only tried on parts: run this one with sw_run_script on a copy of the folder first (ROOT there), then on his files.

NOT RUN YET. Riskiest step: M3x8-1 is the seed of a pattern or a mirror (CAD-13), perhaps the same one that copies the cushions. The script only deletes screws, checks
that nothing else went or moved, and stops otherwise. Then take the screw out of the pattern's own component list instead; don't suppress it."""
EDITS = ["Assemblies/A. Riser.SLDASM"]
NEEDS = ["Components/LimbCushion.SLDPRT", "Components/FrontLimbHolder.SLDPRT"]


def xf(c):
    return [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]]


def screws(a):
    return sorted(c.Name2 for c in components(a, True) if c.Name2.startswith("M3x8-"))


def edit(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    assert not whats_wrong(a), whats_wrong(a)
    assert screws(a) == ["M3x8-1", "M3x8-2", "M3x8-3", "M3x8-4"], screws(a)
    pos = {c.Name2: xf(c) for c in components(a, True)}
    for _ in range(4):
        left = screws(a)
        if not left:
            break
        a.ClearSelection2(True)
        assert comp(a, left[0]).Select4(False, None, False), left
        cast(a.Extension, "IModelDocExtension").DeleteSelection2(0)
        a.EditRebuild3()
    assert not screws(a), screws(a)
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    assert set(pos) - set(now) == {"M3x8-1", "M3x8-2", "M3x8-3", "M3x8-4"}, set(pos) - set(now)
    moved = [n for n in now if max(abs(x - y) for x, y in zip(now[n], pos[n])) > 1e-6]
    assert not moved, moved
    return {"cushion to holder": {n: [clearance(a, n, h) for h in now if h.startswith("FrontLimbHolder-")] for n in now if n.startswith("LimbCushion-")}}
