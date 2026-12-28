"""Run on a copy, then on his files, 28 December. A. Slider, after midplate_edit.py and magnet_part.py: steel strip out, block magnet in, the round 6 x 2 magnet moved under it (MAGNET-DISC).
Uses the helpers of docs/cad/LEVER-MAGNET/asm_edit.py, which ran on his files on 28 December. On a copy of the folder first. MagnetStrip.SLDPRT goes to _archive only after PX2 opens without it."""
exec(compile(open(REPO + "docs/cad/LEVER-MAGNET/asm_edit.py", encoding="utf-8").read(), "asm_edit.py", "exec"), globals())
EDITS = ["Assemblies/A. Slider.SLDASM"]
NEEDS = ["Fasteners/Magnet 10x3x2 N52.SLDPRT", "Fasteners/Magnet 6x2 N52.SLDPRT", "Components/SliderBody_MidPlateV2.SLDPRT", "Components/MirrorSliderBody_MidPlateV2.SLDPRT"]
STRIP, ROUND = "MagnetStrip-1", "Magnet 6x2 N52-1"
BLOCK_AT = ((0, 0, 1), (0, 1, 0), (-1, 0, 0), (-3.5, 225.3, 7.5))         # in the plate's frame: its x across, y to the front, z up
ROUND_AT = ((0, 1, 0), (0, 0, -1), (-1, 0, 0), (-0.5, 225.8, 7.5))        # its upper face on the block's lower one (part x -2.5), 0.5 further forward than the block's middle


def edit(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    # the strip's plane mates hang on default planes: no error expected from the plate's edit
    assert not whats_wrong(a), whats_wrong(a)
    was = {c.Name2: xf(c) for c in components(a, True)}
    plate, other, disc = comp(a, PLATE), comp(a, MIRROR), comp(a, ROUND)
    ms = {m["name"]: [e["composant"] for e in m["entites"]] for m in mates(a)}
    theirs = sorted(n for n, c in ms.items() if any(x and x.split("/")[-1] in (STRIP, ROUND) for x in c))
    assert theirs == sorted("%s_%s" % (t, k) for t in ("MagnetStrip", "UpperMagnet") for k in "xyz"), theirs
    a.ClearSelection2(True)
    assert comp(a, STRIP).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), STRIP
    for n in ("UpperMagnet_x", "UpperMagnet_y", "UpperMagnet_z"):
        a.ClearSelection2(True)
        f = [m for m in mates(a) if m["name"] == n][0]["feature"]
        assert f.Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
    axes, origin = seat(plate, ROUND_AT)
    put(disc, axes, origin)
    hold(a, disc, [v for q in axes for v in q] + list(origin), plate, "UpperMagnet")
    b, want = add(a, root + "/" + NEEDS[0], *seat(plate, BLOCK_AT))
    hold(a, b, want, plate, "BlockMagnet")
    a.EditRebuild3()
    assert not whats_wrong(a), whats_wrong(a)
    now = {c.Name2: xf(c) for c in components(a, True)}
    assert set(was) - set(now) == {STRIP} and set(now) - set(was) == {b.Name2}, set(was) ^ set(now)
    moved = [n for n in now if n in was and n != ROUND and off(now[n], was[n]) > 1e-3]
    assert not moved, moved
    r = {n: clearance(a, b.Name2, n)["distance_mm"] for n in (PLATE, MIRROR)}
    assert all(0.05 < v < 0.11 for v in r.values()), ("block in its slots, 0.08 expected", r)
    q = clearance(a, b.Name2, ROUND)
    assert q["distance_mm"] < 0.001 and not [h for h in interference(a, b.Name2)["hits"] if h["volume_mm3"] > 0.001], q
    return {"block": b.Name2, "to the plates": r, "round one to the plates": {n: clearance(a, ROUND, n)["distance_mm"] for n in (PLATE, MIRROR)},
            "still to read in PX2, folded": "round magnet to the hand bar's: 2.44"}
