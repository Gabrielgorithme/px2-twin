"""The editable-CAD proof of EDITABLE.md for the parts this task changed: sketch_quality of the sketches made or edited, edit_test on named dimensions, patch_audit. Reads the
edited files under ROOT (edit_test works on its own copy); saves nothing. ROOT, OUT set by the caller."""
PARTS = [("Components/LimbClamp.SLDPRT", None, [("Axle_Y@Sketch2", 7.95), ("Drift_D@Sketch_DriftHole", 2.2, "-"), ("Edge_W@OuterEdges", 0.6, "-")]),
         ("Bearings/6X25.SLDPRT", None, [("Axle_L@Boss-Extrude1", 26.4, "+")]),
         ("Components/SliderBody_MidPlateV2.SLDPRT", ["Sketch_MagnetSlot", "Sketch_LugPockets"], [("Slot_H@Sketch_MagnetSlot", 2.3, "-"), ("Slot_Depth@Cut-MagnetSlot", 1.8, "-")]),
         ("Components/SliderBody_OutPlateV2.SLDPRT", [], [("Mouth_R@PivotHole_Mouth", 0.4, "-")]),
         ("Components/PlateArm.SLDPRT", ["Sketch1", "Sketch6"], [("Hub_D@Sketch1", 11.6, "+"), ("Mouth_R@HingeBore_Mouth", 0.4, "-")]),
         ("Fasteners/3mm/3x33 Dowel.SLDPRT", ["Sketch1"], [("Head_R@Sketch1", 3.2, "+"), ("Head_To_Clip@Sketch1", 30.0, "+")]),
         ("Fasteners/5mm/5x33 Dowel.SLDPRT", ["Sketch1"], [("Head_R@Sketch1", 5.2, "+")]),
         ("Fasteners/3mm/3x31.4 Dowel.SLDPRT", None, []),
         ("Fasteners/Magnet 10x3x2 N52.SLDPRT", None, [("Magnet_L@Sketch_Magnet", 10.5, "+")]),
         ("Components/SafetyBolt.SLDPRT", ["Sketch_TurnSlots"], [("Slot_W_H@Sketch_TurnSlots", 0.9, "-")]),
         ("Components/PlateMidarmV2.SLDPRT", ["TriggerPocketSketch", "Sketch10"], [("NotchTip_R@TriggerPocketSketch", 5.6), ("ScallopFoot_R@ScallopFoot", 0.9)]),
         ("Components/TriggerLeft.SLDPRT", ["Sketch1", "Sketch5"], [("Tip_R@Sketch1", 1.9), ("LowerScrew_dX@Sketch5", 0.9)])]
rows = {}
for f, sk, ds in PARTS:
    t = time.time()
    r = rows[f] = {}
    try:
        d = open_doc(ROOT + "/" + f, readonly=True)
        with quiet(check_dialogs=False):
            r["quality"] = sketch_quality_table(sketch_quality(d, sketches=sk) if sk else sketch_quality(d))
            r["patch"] = patch_audit_table(patch_audit(d))
            r["edit"] = edit_test(d, ds) if ds else None
    except Exception as e:  # noqa: BLE001
        r["failed"] = repr(e)[:600]
    r["s"] = round(time.time() - t)
    swApp.CloseAllDocuments(True)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), indent=1, default=str)
    q = r.get("quality", "").split("\n")[0]
    print(f, r["s"], "s", q, [(x["dimension"], x["ok"], x["errors"]) for x in (r.get("edit") or {}).get("rows", [])], r.get("patch", "").split("\n")[0], r.get("failed", ""))
