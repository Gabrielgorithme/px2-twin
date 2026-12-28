"""HANDLE-EASY-CAD: the proofs of the saved parts -> proofs.json. Reads his files, tries on copies, saves nothing.
state["proof_parts"]: names; state["proof_do"]: any of "sketch", "mill", "edit", "patch"."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py", encoding="utf8").read())
OUT = r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/proofs.json"
res = json.load(open(OUT, encoding="utf8")) if os.path.exists(OUT) else {}
WANT = {"HandleKey": {"Tip_R@Sketch_Wedge": 1.1, "Foot_R@Fillet_BarFeet": 1.1, "Groove_W@Sketch_Groove": 8.5, "Slot_R@Sketch_CrankSlot": 2.15},
        "HandleBowPiece": {"Pin_D@Sketch_Pins": 8.12, "EarA_R@Sketch_Ears": 7.1, "EarB_R@Sketch_Ears": 7.7},
        "HandleLinkLong": {"Corner_R@Sketch_Link": 1.7, "Tip_R@Sketch_Link": 0.9, "Half_T@Boss_Link": 2.6},
        "HandleLinkShort": {"Edge_A@Sketch_SetScrewBow": 136, "Half_T@Boss_Link": 4.1, "Edge_R@Fillet_Edges": 1.4},
        "HandleLever": {"Neck_R@Sketch_Arm": 2.3, "Tip_R@Sketch_Lip": 0.9, "CrankEnd_R@Sketch_Arm": 3.9},
        "HandlePinLong": {"Thread_L@Cut_PullThread_M5": 12.5, "TapDrill_D@Sketch_PullThread": 4.3, "Pin_D@Sketch_Pin": 7.9},
        "HandleStock": {"Step_R@Fillet_PocketStep": 2.2, "Floor_R@Fillet_RoomFloor": 2.1, "Corner_R@Sketch_Pocket": 2.4},
        "HandleMiddle": {"Hook_T@Sketch_Outline": 5.6, "In_R@Sketch_Outline": 2.2, "Edge_R@Fillet_Groove": 5.0},
        "HandleBoneRight": {"Pin_D@Sketch_Pins": 8.12, "Slot1_L@Sketch_KeySlots": 13.3, "Slot2_L@Sketch_KeySlots": 17.9},
        "HandleBoneLeft": {"Pin_D@Sketch_Pins": 8.12, "Slot1_L@Sketch_KeySlots": 13.3, "Slot2_L@Sketch_KeySlots": 17.9},
        "HandleWoodMiddle": {"SpacerHole_D@Sketch_Holes": 10.15, "Half_T@Boss_Wood": 4.1, "Corner_R@Fillet_SpringRoomEnd": 1.2},
        "HandleWoodRight": {"Floor_Y@Cut_Inside": 9.3, "Heel_R@Fillet_Butt": 10.2, "PlateEdge_D@Sketch_PlateRoom": 2.3}, "HandleWoodLeft": {"Floor_Y@Cut_Inside": 9.3, "Heel_R@Fillet_Butt": 10.2, "PlateEdge_D@Sketch_PlateRoom": 2.3},
        "HandleLeft": {"Head_From@Cut_FrontHead": 2.7, "Thru Hole Dia.@Sketch3": 3.4, "D1@CrankRelief140_A": 7.0},
        "HandleRight": {"Nut_W@Sketch_NutPocket": 7.4, "Nut_R@Fillet_NutPocket": 1.2, "Front_D@Sketch_FrontHole": 3.4},
        "HandleCheekLeft": {"RearTop_X@Sketch_Outline": 9.6, "StepCorner_R@Sketch_Step": 2.4, "Step_T@Cut_Step": 2.7}, "HandleCheekRight": {"RearTop_X@Sketch_Outline": 9.6, "StepCorner_R@Sketch_Step": 2.4, "Step_T@Cut_Step": 2.7}}
if {"HandleLeft", "HandleRight"} & set(state["proof_parts"]):        # their blank: rebuilt without it open, the copies lose it and show errors
    open_doc(PARTS + r"\HandleStock.SLDPRT")
for n in state["proof_parts"]:
    r = res.setdefault(n, {})
    with opened(PARTS + "\\" + n + ".SLDPRT") as d:
        if "sketch" in state["proof_do"]:
            q = sketch_quality(d)
            r["sketch_quality"] = sketch_quality_table(q)
        if "mill" in state["proof_do"]:
            m = flat_mill_check(d, "all")
            r["flat_mill"] = {"best_axis": m.get("best_axis"), "fails_per_axis": m.get("fails_per_axis")}
            a = (m.get("per_axis") or {}).get(m.get("best_axis"))
            r["flat_mill"]["fails"] = [i for i in (a or {}).get("items", []) if i.get("level") == "FAIL"]
        if "edit" in state["proof_do"]:
            ch = [(k.strip(), v) for k, v in WANT.get(n, {}).items()]
            try:
                r["edit_test"] = edit_test(d, ch)
            except Exception as e:
                r["edit_test"] = {"tried": ch, "error": repr(e)[:300]}
        if "patch" in state["proof_do"]:
            try:
                r["patch_audit"] = patch_audit_table(patch_audit(d, since="2026-12-28"))
            except Exception as e:
                r["patch_audit"] = "error " + repr(e)[:300]
    json.dump(res, open(OUT, "w", encoding="utf8", newline="\n"), indent=1, default=str)
    print("%5.1f s" % (time.time() - T0), n, json.dumps({k: v for k, v in r.items() if k != "sketch_quality"}, default=str)[:1500], r.get("sketch_quality", "")[:160])
close_own()
