"""The proofs the lock asks for, on the saved parts (read only): edit_test on named dimensions, patch_audit, flat_mill_check for each metal part. state["proof"] = list of names to run; -> scratch/cad/proof_<part>.json"""
DIR = state.get("proof_dir") or r"C:/PX2work/sw_jobs/HANDLE-CAD-PARTS"
TESTS = {
    "HandleBowPiece": [("PinA0_X@Sketch_Pivots", 19.8), ("SeatToPin@Sketch_Pocket", 6.9), ("Foot_R@Fillet_EarFoot", 2.5, "-"), ("Plate_T@Sketch_Plate", 12.5, "+")],
    "HandleLinkShort": [("Pins_L@Sketch_Link", 20.6, "+"), ("BowEnd_R@Sketch_Link", 6.6, "-")],
    "HandleLinkLong": [("Pins_L@Sketch_Link", 33, "+"), ("DownWedge_A@Sketch_Link", 5), ("Outer_R@Fillet_EdgeOuter", 1.5, "+")],
    "HandleKey": [("Crown_X@Plane_Crown", 24.2), ("NoseStock_Z@Sketch_Rod", 13.4), ("Foot_R@Fillet_FirstBarFoot", 0.9, "+"), ("Slot_X@Sketch_CrankSlot", 44)],
    "HandleBoneRight": [("Slot2_L@Sketch_KeySlots", 18, "-"), ("PlateEdge_D@Sketch_PlatePocket", 2.4), ("Deep_T@Cut_BackDeep", 3.2, "-"), ("Screw_D@Sketch_Screws", 5, "-"), ("Plate_T@Boss_Neck", 5.2, "+")],
    "HandleBoneLeft": [("Corner_X@Sketch_LeverPocket", 32.2), ("PlateEdge_D@Sketch_PlatePocket", 2.4), ("Seat_D@Sketch_HeadSeats", 9.3, "-"), ("End_R@Sketch_CrankWindow", 2.5, "-"), ("Slot2_L@Sketch_KeySlots", 18, "-")],
    "HandleWoodRight": [("Pitch@Sketch_PassesDown", 4.5), ("Depth@Move_KnurlFloor", 0.7, "+"), ("Width@Cut_PassesUp", 1.6, "-"), ("Back2_R@Sketch_Band", 153.5)],
    "HandleWoodLeft": [("PinRound_R@Sketch_LeverRoom", 13.4, "-"), ("Pitch@Sketch_PassesUp", 4.3), ("Deep_T@Cut_BackLedge", 3.2)],
    "HandleCheekRight": [("Cheek_T@Boss_Cheek", 6.2, "-"), ("FrontEnd_Y@Sketch_Level3", 23.2, "-"), ("Step_Z@Sketch_Step", 9), ("Front_R@Sketch_Outline", 50.8, "-")],
    "HandleCheekLeft": [("Cheek_T@Boss_Cheek", 6.1, "-"), ("Corner_R@Sketch_Level4", 12.5), ("Step_T@Cut_Step", 2.7, "+")],
    "HandleLever": [("Pad_H@Sketch_Arm", 11, "+"), ("Crank_L@Sketch_Arm", 8.6), ("Ball_R", 4.8)],
}
import glob
for n in state.get("proof") or TESTS:
    f = max((p for p in glob.glob(DIR + "/" + n + "*.SLDPRT")), key=os.path.getmtime)
    x = open_doc(f)
    out = {"file": os.path.basename(f)}
    try:
        if n == "HandleLever" and not TESTS[n]:
            print([(a, b) for a, b in [(g.Name, None) for g in features(x)]])
        else:
            out["edit"] = edit_test(x, TESTS[n])
        a = patch_audit(x)
        out["patch"] = a
        print(n, patch_audit_table(a))
        q = sketch_quality(x)
        open("C:/PX2work/wt2/w3/scratch/cad/quality_%s.md" % n, "w", encoding="utf-8").write(sketch_quality_table(q))
        if state.get("wood"):
            json.dump(out, open("C:/PX2work/wt2/w3/scratch/cad/proof_%s.json" % n, "w"), indent=1, default=str)
            print(out.get("edit", {}).get("rows"))
            continue
        m = flat_mill_check(x, "all")
        out["mill"] = {"best": m["best_axis"], "fails": m["fails_per_axis"], "items": m["per_axis"][m["best_axis"]]["items"]}
        print(n, "mill best", m["best_axis"], m["fails_per_axis"], sorted({(i["level"], i["feature"], i["radius_mm"]) for i in out["mill"]["items"] if i["level"] != "INFO"}))
        for r in out.get("edit", {}).get("rows", []):
            print(r)
    finally:
        close_doc(x)
    json.dump(out, open("C:/PX2work/wt2/w3/scratch/cad/proof_%s.json" % n, "w"), indent=1, default=str)
