"""Sketch quality, patch audit and edit test on copies of the saved parts (CAD-SKETCH-SWEEP). ROOT: the folder of copies. Saves nothing."""
ROOT = "C:/PX2work/wt2/w6/scratch/editcopy/"
PARTS = {
    "Sear": (["Sketch1"], [("Lug_Tip_R@Sketch1", 9.9), ("Lug_Foot_R@Sketch1", 1.8), ("Lug_TipRound_R@Sketch1", 0.8), ("Lug_Front_A@Sketch1", 10)]),
    "SliderBody_OutPlateV2": (["Sketch1", "Sketch4", "Sketch6"],
                              [("NutStop_R@Sketch1", 3.2), ("NutStop_Round_R@Sketch1", 1.5), ("Corner_R@Sketch4", 5), ("Wall_X@Sketch4", 17.8)]),
    "SliderBody_MidPlate2": (["Sketch1", "Sketch7"],
                             [("NutStop_R@Sketch1", 3.2), ("NutStop_Round_R@Sketch1", 1.5), ("Corner_R@Sketch7", 5), ("Wall_X@Sketch7", 17.8)]),
    "TriggerLeft": (["Sketch1"], [("StopSlot_End_R@Sketch1", 2.3), ("StopSlot_Up_Y@Sketch1", 1.9), ("D1@Boss-Extrude1", None)])}
assert not docs()
rep = {}
try:
    for p, (sks, tests) in PARTS.items():
        d = open_doc(ROOT + "Components/" + p + ".SLDPRT", readonly=True)
        assert ROOT.replace("/", "\\").lower() in d.GetPathName().lower()
        print("\n### " + p + "\n\n" + sketch_quality_table(sketch_quality(d, sketches=sks)) + "\n\n" + patch_audit_table(patch_audit(d)))
        loose = [q["esquisse"] for q in sketch_audit(d, all_sketches=True) if q["statut"] != "totalement contrainte"]
        print("\nUnder-defined before the edit test:", loose)
        tests = [(n, v if v is not None else dim(d, n)["value_mm"] + 0.2) for n, v in tests]
        t = edit_test(d, tests)
        for r in t["rows"]:
            print("| %s | %g | %g | %+.2f | errors %d | came back %s | newly loose %s |" % (
                r["dimension"], r["old"], r["new"], r["volume_change_mm3"], len(r["errors"]), r["came_back"], sorted(set(r["not_defined"]) - set(loose))))
        rep[p] = t["rows"]
        for x in [x.GetTitle() for x in docs()]:
            swApp.CloseDoc(x)
finally:
    for x in [x.GetTitle() for x in docs()]:
        swApp.CloseDoc(x)
json.dump(rep, open(ROOT + "edit_test.json", "w"), indent=1, default=str)
