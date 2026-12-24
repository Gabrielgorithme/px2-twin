"""Reads assemblies from disk, then rebuilds each in memory (EditRebuild3); never saves. TAG = "before" / "after", NAMES put in front. Out: scratch/asm_<TAG>.json"""
R = "C:/Users/gabri/OneDrive/PX2/"
OUT = "C:/PX2work/wt2/w2/scratch/asm_%s.json" % TAG
assert not docs(), [x.GetPathName() for x in docs()]
rep = json.load(open(OUT)) if os.path.exists(OUT) else {}


def read(d):
    return {"errors": {x.GetTitle(): [str(e) for e in whats_wrong(x)] for x in docs() if whats_wrong(x)},
            "mate_errors": [[m["name"], m["error"]] for m in mates(d) if (m["error"] or {}).get("code", 0)], "n_mates": len(mates(d)),
            "pos": snapshot_positions(d),
            "volumes": {x.GetTitle(): round(mass(x)["volume_mm3"], 3) for x in docs() if x.GetType() == 1 and ("Cam" in x.GetTitle() or "SliderBody" in x.GetTitle())},
            "outside": [x.GetPathName() for x in docs() if "OneDrive" not in x.GetPathName()]}


for a in NAMES:
    d = open_doc(R + "Assemblies/" + a + ".SLDASM", readonly=True)
    try:
        activate(d)
        r = rep[a] = {"disk": read(d)}
        r["ok"] = d.EditRebuild3()
        r["rebuilt"] = read(d)
        r["moved_by_rebuild"] = nothing_moved({"": r["disk"]["pos"]}, {"": r["rebuilt"]["pos"]})
        if "Cam" in a:
            c = [x.Name2 for x in components(d, True) if "LeftCam" in x.Name2][0]
            r["gaps"] = clearances(d, c)
    finally:
        while docs():
            swApp.CloseDoc(min(docs(), key=lambda q: q.GetType() != 2).GetTitle())
    json.dump(rep, open(OUT, "w"), indent=1, default=str)
    print(a, {k: ({q: w for q, w in v.items() if q != "pos"} if isinstance(v, dict) and "pos" in v else v) for k, v in r.items()})
