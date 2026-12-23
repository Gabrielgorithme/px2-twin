"""Run on Winder after the rehearsals: the copied assemblies with the old parts, then with the folded ones.
Compares rebuild errors, every mate's error and suppression, and every component's position."""
import shutil
BASE = "C:/PX2work/sw_jobs/SKETCH-SWEEP-DRAFT/"
RUNS = {"r_20261224_003023": ["Sear"], "r_20261224_003345": ["SliderBody_OutPlateV2"],
        "r_20261224_003958": ["TriggerLeft", "TriggerRight"]}
NAMES = ["A. Slider", "PX2"]


def read(root):
    out = {}
    for a in NAMES:
        d = open_doc(root + "/Assemblies/" + a + ".SLDASM")
        for x in docs():
            if os.path.basename(x.GetPathName()) in ("MirrorSliderBody_OutPlateV2.SLDPRT", "TriggerRight.SLDPRT"):
                x.ForceRebuild3(False)
        d.EditRebuild3()
        out[a] = {"errors": [str(e) for e in whats_wrong(d)], "pos": snapshot_positions(d),
                  "mates": sorted((m["name"], str(m["type"]), m["suppressed"], str((m["error"] or {}).get("code", 0))) for m in mates(d)),
                  "outside": [x.GetPathName() for x in docs() if "SKETCH-SWEEP-DRAFT" not in x.GetPathName()]}
        out[a]["mirror"] = [(os.path.basename(x.GetPathName()), round(mass(x)["volume_mm3"], 4), whats_wrong(x)) for x in docs()
                            if x.GetType() == 1 and any(n in x.GetPathName() for n in ("Sear.", "OutPlateV2.", "TriggerLeft.", "TriggerRight."))]
        while docs():                 # closing an assembly closes its parts too: ask again each time
            swApp.CloseDoc(min(docs(), key=lambda q: q.GetType() != 2).GetTitle())
    return out


stamp = time.strftime("asm_%H%M%S")
res = {}
for tag in ("old", "new"):
    root = BASE + stamp + "_" + tag
    for s in ("Assemblies", "Bearings", "Components", "Fasteners", "SDSliderTest"):
        shutil.copytree(BASE + s, root + "/" + s)
    if tag == "new":
        for r, ps in RUNS.items():
            for p in ps:
                shutil.copy2(BASE + r + "/Components/" + p + ".SLDPRT", root + "/Components/" + p + ".SLDPRT")
    res[tag] = read(root)
rep = {}
for a in NAMES:
    o, n = res["old"][a], res["new"][a]
    worst = max((max(abs(x - y) for x, y in zip(o["pos"][k][9:12], n["pos"][k][9:12])) * 1e3, k) for k in o["pos"])
    turn = max((max(abs(x - y) for x, y in zip(o["pos"][k][:9], n["pos"][k][:9])), k) for k in o["pos"])
    rep[a] = {"components": len(n["pos"]), "same_components": set(o["pos"]) == set(n["pos"]), "mates": len(n["mates"]), "same_mates": o["mates"] == n["mates"],
              "mate_errors": [m for m in n["mates"] if m[3] != "0"], "errors_old": o["errors"], "errors_new": n["errors"],
              "largest_shift_mm": worst, "largest_turn": turn, "outside": n["outside"], "parts_old": o["mirror"], "parts_new": n["mirror"]}
json.dump(rep, open(BASE + "assemblies.json", "w"), indent=1, default=str)
print(json.dumps(rep, indent=1, default=str))
