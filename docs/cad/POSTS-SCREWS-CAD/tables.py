"""sketch_quality of the sketches made or edited, edit_test on named sizes, patch_audit, for EDITABLE.md. Run on the rehearsal copy (same scripts, same volumes as his files); saves nothing. ROOT, OUT set by the caller."""
C_ = "Components/"
PARTS = [(C_ + "CylLimbRetainerStock.SLDPRT", ["Sketch2", "Sketch4", "Sketch_PinHoles", "Sketch_FlatEdge"], [("Pin_Apart@Sketch_PinHoles", 15.5, "+"), ("Post_R@Sketch2", 4.95), ("Back_N@Sketch4", 3.1), ("Flat_N@Sketch_FlatEdge", 9.6)]),
         (C_ + "BottomCylLimbRetainer.SLDPRT", ["Sketch3"], []),
         (C_ + "RiserStock.SLDPRT", ["Sketch_PostPins", "Sketch_PocketFlat", "Sketch5"], [("Pin_S@Sketch_PostPins", 7.6), ("Flat_N@Sketch_PocketFlat", 9.7), ("PostScrew_D@Sketch5", 6.1, "-")]),
         (C_ + "FrontLimbHolder.SLDPRT", [], [("Plate_T@Boss-Extrude1", 6.2, "+")]),
         (C_ + "LimbCushion.SLDPRT", ["Sketch_Stud"], [("Neck_L@Sketch_Stud", 2.9)]),
         (C_ + "BoltHoldBracket.SLDPRT", ["Sketch_MountHoles", "Sketch_Base", "Sketch_EarBend", "Sketch_EarUpper", "Sketch_EarHoles", "Sketch_Csk"], [("MountFront_X@Sketch_MountHoles", 8.8), ("LowEar_Z@Sketch_EarBend", 9.2, "+"), ("Csk_D@Sketch_Csk", 6.6, "-")]),
         (C_ + "Tensioner.SLDPRT", ["Sketch12"], [("BracketFront_X@Sketch12", 35.2)]),
         (C_ + "BoltHoldArm.SLDPRT", ["Sketch_Profile"], [("Hinge_D@Sketch_Profile", 3.1, "-")]),
         (C_ + "SliderBody_SlotMaster.SLDPRT", ["FrontBolts"], []),
         (C_ + "PlateMidarmV2.SLDPRT", ["Sketch1", "Sketch10"], [("NeckBack_R@Sketch1", 25.4), ("NeckEdge_R@NeckEdgeBreak", 0.3, "-")]),
         (C_ + "PlateMidarmV2_M.SLDPRT", ["Sketch1", "Sketch2"], []),
         ("Fasteners/5mm/5x13.5 Dowel.SLDPRT", None, [("End_R@EndRound", 0.5, "-")])]
rows = {}
for f, sk, ds in PARTS:
    t = time.time()
    r = rows[f] = {}
    try:
        d = open_doc(ROOT + "/" + f)
        activate(d)
        with quiet(check_dialogs=False):
            r["quality"] = sketch_quality_table(sketch_quality(d, sketches=sk) if sk else sketch_quality(d)) if sk != [] else ""
            r["patch"] = patch_audit_table(patch_audit(d))
            r["edit"] = edit_test(d, ds) if ds else None
    except Exception as e:  # noqa: BLE001
        r["failed"] = repr(e)[:600]
    r["s"] = round(time.time() - t)
    swApp.CloseAllDocuments(True)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), indent=1, default=str)
    print(f, r["s"], "s", [(x["dimension"], x["ok"], x["errors"]) for x in (r.get("edit") or {}).get("rows", [])], r.get("failed", ""))
