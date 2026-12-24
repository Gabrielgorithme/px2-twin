"""One assembly, opened alone from disk: read as saved, then rebuilt in memory; never saved. NAME and OUT are put in front."""
import hashlib
R = "C:/Users/gabri/OneDrive/PX2/"
PARTS = ["Sear", "SliderBody_OutPlateV2", "SliderBody_MidPlate2", "MirrorSliderBody_OutPlateV2", "TriggerLeft", "TriggerRight"]
assert not docs(), [x.GetPathName() for x in docs()]


def read(d):
    return {"documents": len(docs()), "errors": {x.GetTitle(): [str(e) for e in whats_wrong(x)] for x in docs() if whats_wrong(x)},
            "mate_errors": {x.GetTitle(): [m["name"] for m in mates(x) if (m["error"] or {}).get("code", 0)] for x in docs() if x.GetType() == 2},
            "mates": sorted([m["name"], str(m["type"]), m["suppressed"], (m["error"] or {}).get("code", 0)] for m in mates(d)),
            "pos": snapshot_positions(d),
            "part_volumes": {n: round(mass(x)["volume_mm3"], 4) for x in docs() if x.GetType() == 1
                             for n in [os.path.basename(x.GetPathName())[:-7]] if n in PARTS},
            "outside": [x.GetPathName() for x in docs() if "OneDrive" not in x.GetPathName()]}


rep = {}
try:
    d = open_doc(R + "Assemblies/" + NAME + ".SLDASM", readonly=True)
    rep["from_disk"] = read(d)
    json.dump(rep, open(OUT, "w"), indent=1, default=str)
    t = time.time()
    ok = d.EditRebuild3()
    rep["rebuild"] = {"ok": ok, "seconds": round(time.time() - t, 1)}
    rep["rebuilt"] = read(d)
    if NAME == "A. Slider":
        rep["interference_midplate2"] = interference(d, "SliderBody_MidPlate2-1")
        rep["interference_sear"] = interference(d, "Sear-1")
    json.dump(rep, open(OUT, "w"), indent=1, default=str)
finally:
    while docs():
        swApp.CloseDoc(min(docs(), key=lambda q: q.GetType() != 2).GetTitle())
print({k: ({q: w for q, w in v.items() if q not in ("pos", "mates")} if isinstance(v, dict) else v) for k, v in rep.items()})
