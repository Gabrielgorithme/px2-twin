"""Run on Winder after the rehearsals: sketch_quality of the edited sketches, edit_test, patch_audit and STEP of each folded part."""
import shutil
BASE = "C:/PX2work/sw_jobs/SKETCH-SWEEP-DRAFT/"
PARTS = {
    "Sear": ("r_20261224_003023", ["Sketch1"],
             [("Lug_Tip_R@Sketch1", 9.9, "+"), ("Lug_Foot_R@Sketch1", 1.8, "+"), ("Lug_TipRound_R@Sketch1", 0.8, "-"), ("Lug_Front_A@Sketch1", 10, "+")]),
    "SliderBody_OutPlateV2": ("r_20261224_003345", ["Sketch1", "Sketch4", "Sketch6"],
                              [("NutStop_R@Sketch1", 3.2, "+"), ("NutStop_Round_R@Sketch1", 1.5, "+"), ("Corner_R@Sketch4", 5, "+"),
                               ("InnerRound_R@Sketch4", 4, "-"), ("FootRound_R@Sketch4", 1.3, "+"), ("Wall_X@Sketch4", 17.8, "+")]),
    "TriggerLeft": ("r_20261224_003958", ["Sketch1"],
                    [("StopSlot_End_R@Sketch1", 2.3, "-"), ("StopSlot_Up_Y@Sketch1", 1.9, "-"), ("StopSlot_Up_Y@Sketch1", 1.5, "+")])}
os.makedirs(BASE + "step", exist_ok=True)
rep = {}
for p, (run, sks, tests) in PARTS.items():
    d = open_doc(BASE + run + "/Components/" + p + ".SLDPRT", readonly=True)
    a = patch_audit(d)
    print("\n### " + p + "\n\n" + sketch_quality_table(sketch_quality(d, sketches=sks)) + "\n\n" + patch_audit_table(a))
    t = edit_test(d, tests)
    print("\n| Dimension | Old | New | Volume change (mm3) | Errors | Came back | OK |\n|---|---|---|---|---|---|---|")
    for r in t["rows"]:
        print("| %s | %g | %g | %+.2f | %d | %s | %s |" % (r["dimension"], r["old"], r["new"], r["volume_change_mm3"], len(r["errors"]),
              "yes" if r["came_back"] else "no", "yes" if r["ok"] else "NO"), r["errors"] or "", r["not_defined"] or "")
    for x in list(docs()):
        swApp.CloseDoc(x.GetTitle())
for p, run in (("Sear", "r_20261224_003023"), ("SliderBody_OutPlateV2", "r_20261224_003345"), ("TriggerLeft", "r_20261224_003958"),
               ("TriggerRight", "r_20261224_003958")):
    for tag, src in (("before", BASE), ("after", BASE + run + "/")):
        d = open_doc(src + "Components/" + p + ".SLDPRT", readonly=True)
        out = BASE + "step/" + p + "_" + tag + ".step"
        activate(d)
        print(p, tag, d.SaveAs3(out, 0, 0), os.path.getsize(out), round(mass(d)["volume_mm3"], 4))
        for x in list(docs()):
            swApp.CloseDoc(x.GetTitle())
