"""Read-only, on his files freshly opened from disk (nothing rebuilt, nothing saved): the six parts, then the two assemblies.
Run through sw_run_script with TAG = "before" or "after" put in front. The first run keeps copies of the bodies in memory
(state), the second measures the distance to them."""
import hashlib
CAD = "C:/Users/gabri/OneDrive/PX2/"
PARTS = ["Sear", "SliderBody_OutPlateV2", "SliderBody_MidPlate2", "MirrorSliderBody_OutPlateV2", "TriggerLeft", "TriggerRight"]
assert not docs(), [d.GetPathName() for d in docs()]


def close_all():
    while docs():                     # closing an assembly closes its parts too: ask again each time
        swApp.CloseDoc(min(docs(), key=lambda q: q.GetType() != 2).GetTitle())


def listing():
    return {r + "/" + f: hashlib.sha256(open(os.path.join(CAD, r, f), "rb").read()).hexdigest()
            for r in ("Components", "Bearings", "SDSliderTest", "Assemblies", "Fasteners") for f in sorted(os.listdir(CAD + r))
            if f.lower().endswith((".sldprt", ".sldasm")) and not f.startswith("~$")}


rep = {"sha256": listing(), "parts": {}, "assemblies": {}}
try:
    for p in PARTS:
        d = open_doc(CAD + "Components/" + p + ".SLDPRT", readonly=True)
        r = {"volume_mm3": round(mass(d)["volume_mm3"], 4), "errors": [str(e) for e in whats_wrong(d)], "dirty_on_open": bool(d.GetSaveFlag())}
        if TAG == "before":
            state.setdefault("sweep_snap", {})[p] = shape_snapshot(d)
        else:
            q = shape_compare(state["sweep_snap"][p], d)
            r.update({k: q[k] for k in ("ok", "max_gap_mm", "volume_change_mm3", "box_change_mm", "features")})
        r["features_now"] = len(features(d))
        rep["parts"][p] = r
        close_all()
    for a in ("A. Slider", "PX2"):
        d = open_doc(CAD + "Assemblies/" + a + ".SLDASM", readonly=True)
        rep["assemblies"][a] = {
            "errors": [str(e) for e in whats_wrong(d)], "pos": snapshot_positions(d),
            "mates": sorted([m["name"], str(m["type"]), m["suppressed"], (m["error"] or {}).get("code", 0)] for m in mates(d)),
            "part_errors": {os.path.basename(x.GetPathName()): [str(e) for e in whats_wrong(x)] for x in docs() if x.GetType() == 1 and whats_wrong(x)},
            "part_volumes": {os.path.basename(x.GetPathName()): round(mass(x)["volume_mm3"], 4) for x in docs()
                             if x.GetType() == 1 and os.path.basename(x.GetPathName())[:-7] in PARTS},
            "outside": [x.GetPathName() for x in docs() if "OneDrive" not in x.GetPathName()]}
        close_all()
finally:
    close_all()
rep["files_changed_by_this_read"] = [k for k, v in listing().items() if rep["sha256"].get(k) != v]
os.makedirs(OUT, exist_ok=True)
json.dump(rep, open(OUT + "/" + TAG + ".json", "w"), indent=1, default=str)
print(json.dumps({"parts": rep["parts"], "changed": rep["files_changed_by_this_read"], "asm": {a: {
    "components": len(v["pos"]), "mates": len(v["mates"]), "mate_errors": [m for m in v["mates"] if m[3]], "errors": v["errors"],
    "part_errors": v["part_errors"], "part_volumes": v["part_volumes"], "outside": v["outside"]} for a, v in rep["assemblies"].items()}}, indent=1))
