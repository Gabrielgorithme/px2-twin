"""The three slider plates that carry the nut-stop bump (spec, "two leftovers"): the unused Sketch_NutStopBoss goes from MidPlate2 and OutPlateV2, and the
sketch that draws the bump says in its name which other two plates draw the same one, with the same dimension names in all three.
No link to SliderBody_SlotMaster: MidPlate2 has none today, and in the other two the master comes in after the sketch that draws the outline.
Saved only when nothing but names changed. Run through sw_run_script."""
import hashlib
R = "C:/Users/gabri/OneDrive/PX2/Components/"
PLATES = {"SliderBody_MidPlate2": ("Sketch1", "Sketch1_NutStop_also_OutPlateV2_MidPlateV2", {}),
          "SliderBody_OutPlateV2": ("Sketch1", "Sketch1_NutStop_also_MidPlate2_MidPlateV2", {}),
          "SliderBody_MidPlateV2": ("Sketch_NutStopBoss", "Sketch_NutStop_also_MidPlate2_OutPlateV2", {"D1": "NutStop_D", "D2": "NutStop_Y", "D3": "NutStop_X"})}
PIN = "the nut stop pin's place, from the solved stop angle"
assert not docs(), [x.GetPathName() for x in docs()]


def sha(p):
    return hashlib.sha256(open(R + p + ".SLDPRT", "rb").read()).hexdigest()


result = {}
for p, (old, new, dims) in PLATES.items():
    r = result[p] = {"sha_before": sha(p)}
    d = open_doc(R + p + ".SLDPRT")
    try:
        activate(d)
        rebuild(d)                                                # an equation flag on opening, gone after the first rebuild
        assert not whats_wrong(d)
        snap = shape_snapshot(d)
        g0 = mass(d)["mass_g"]
        if p != "SliderBody_MidPlateV2":
            f = feature(d, "Sketch_NutStopBoss")
            assert not (f.GetChildren() or ()), "used"
            d.ClearSelection2(True)
            assert f.Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
            assert "Sketch_NutStopBoss" not in [x.Name for x in features(d)]
        for a, b in dims.items():
            dim_rename(d, a + "@" + old, b, why=PIN if b == "NutStop_Y" else None)
        feature(d, old).Name = new
        cm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
        for n in list(cm.GetNames() or ()):                       # the recorded reasons follow the sketch's new name
            if n.startswith("WHY ") and n.endswith("@" + old):
                cm.Add3(n[:-len(old)] + new, 30, cm.Get(n), 2)
                cm.Delete2(n)
        bad = rebuild(d) or whats_wrong(d)
        q = shape_compare(snap, d)
        r.update({k: q[k] for k in ("ok", "max_gap_mm", "volume_change_mm3", "box_change_mm", "features")}, errors=[str(e) for e in bad or []],
                 mass_g=[round(g0, 4), round(mass(d)["mass_g"], 4)], reasons=len([n for n in cm.GetNames() or () if n.endswith("@" + new)]))
        assert q["ok"] and not bad, r
        if SAVE:
            r["saved"] = save_verified(d)
    finally:
        swApp.CloseDoc(d.GetTitle())
    r["sha_after"] = sha(p)
print(json.dumps(result, indent=1, default=str))
