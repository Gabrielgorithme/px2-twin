"""PAD-TURN: the carriage's travel limit also holds the rear-pin pads the right way round.

`RearPin_TravelLimit` (A. Slider) measured point to point, from the front end of the path line to a point on the pin's axis: a pad turned end for
end about its pin gave the same distance, and the path mate takes a pad either way along a straight line. The same mate now measures plane to plane:
the outer plate's Right Plane (xs = 0 of the slot sketch, behind the whole travel) to the pad's own Right Plane through the pin. Planes face one way,
so the mate's fixed alignment allows one way round only. Same two ends of travel: 52.367 (rear stop, B -183.52) and 216.807 (0.1 past stow).
The other three pads follow this one (Parallel15 and the mirror)."""
EDITS = ["Assemblies/A. Slider.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT", "Bearings/*.SLDPRT"]
PLATE, PAD, LIMIT = "SliderBody_OutPlateV2-1", "2x2 Oblong Slider-2", "RearPin_TravelLimit"
PATH_END = 217.707          # xs of the path line's front end, the old mate's zero
OLD = (0.9, 165.34)
NEW = (52.367, 216.807)     # PATH_END - OLD, turned round


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    top = {c.Name2: c for c in components(d, top_only=True)}
    f = [m for m in mates(d) if m["name"] == LIMIT][0]["feature"]
    x = cast(f.GetDefinition(), "IDistanceMateFeatureData")
    assert abs(x.MinimumDistance * 1e3 - OLD[0]) < 1e-3 and abs(x.MaximumDistance * 1e3 - OLD[1]) < 1e-3, (x.MinimumDistance, x.MaximumDistance)
    assert all(abs(PATH_END - o - n) < 1e-9 for o, n in zip(OLD, reversed(NEW)))
    a, b = top[PLATE].Transform2.ArrayData, top[PAD].Transform2.ArrayData
    assert a[3] > 0.999999 and b[3] < -0.999999, "the pad is not the right way round in A. Slider"
    here = b[9] - a[9]
    ents = []
    for c in (PLATE, PAD):
        d.ClearSelection2(True)
        assert cast(d.Extension, "IModelDocExtension").SelectByID2(f"Right Plane@{c}@A. Slider", "PLANE", 0, 0, 0, False, 0, None, 0), c
        ents.append(cast(d.SelectionManager, "ISelectionMgr").GetSelectedObject6(1, -1))
    d.ClearSelection2(True)
    x.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, ents)
    x.MateAlignment = 1
    x.MaximumDistance, x.MinimumDistance, x.Distance = NEW[1] / 1e3, NEW[0] / 1e3, here
    assert f.ModifyDefinition(x, d, None), "ModifyDefinition refused"
    d.EditRebuild3()
    after = top[PAD].Transform2.ArrayData
    off = max(abs(p - q) for p, q in zip(after[:12], b[:12]))
    assert off < 1e-6, f"the pad moved {off}"
    m = [m for m in mates(d) if m["name"] == LIMIT][0]
    assert not m["error"], m["error"]
    x = cast(m["feature"].GetDefinition(), "IDistanceMateFeatureData")
    return {"limits_mm": [x.MinimumDistance * 1e3, x.MaximumDistance * 1e3], "now_mm": x.Distance * 1e3, "alignment": x.MateAlignment,
            "flip": x.FlipDimension, "entities": [str(e) for e in m["entities"]], "type": m["type_name"]}
