"""Run by sw_run_script: where the long end of every carriage pad points, in both configurations of an assembly file, and after a rebuild.

state["pt"] = {"files": {label: path of a PX2.SLDASM or A. Slider.SLDASM}, "out": json, "rebuild": bool}. Opens each read-only, saves nothing,
closes it. long_x: x part of the direction from the pin to the pad's long end, assembly axes; +1 = to the front (right for the four rear-pin
pads, CAD-GAB2), -1 = turned end for end. The long end is part -y on the 2x2, +y on the 4.3x0, 2x1 (their sketches)."""
LONG = {"2x2 Oblong Slider": -1, "4.3x0 Oblong Slider": 1}
REAR = ("2x2 Oblong Slider-2", "2x2 Oblong Slider-4", "4.3x0 Oblong Slider-2", "4.3x0 Oblong Slider-3")


def pads(d):
    r = {}
    for c in components(d):
        n = c.Name2.split("/")[-1]
        if n in REAR:
            a = c.Transform2.ArrayData
            r[n] = {"long_x": round(a[3] * LONG[n.rsplit("-", 1)[0]], 4), "pin_mm": [round(v * 1e3, 4) for v in a[9:12]]}
    return r


def places(d):
    return {c.Name2: [round(v, 9) for v in c.Transform2.ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0 and c.Transform2 is not None}


def moved(a, b, tol=1e-6):
    return {k: round(1e3 * max(abs(x - y) for x, y in zip(a[k][9:], b[k][9:])), 4) for k in a if k in b and max(abs(x - y) for x, y in zip(a[k], b[k])) > tol}


def active_cfg(d):
    return cast(d.ConfigurationManager.ActiveConfiguration, "IConfiguration").Name


res = {}
for label, path in state["pt"]["files"].items():
    assert not docs(), [x.GetTitle() for x in docs()]
    with quiet():
        d = open_doc(path, readonly=True)
        activate(d)
        root = path.replace("\\", "/").rsplit("/", 2)[0].lower()
        foreign = [x.GetPathName() for x in docs() if not x.GetPathName().replace("\\", "/").lower().startswith(root)]
        rec = {"foreign": foreign[:5], "steps": []}
        first = active_cfg(d)
        cfgs = [first] + [c for c in d.GetConfigurationNames() if c != first and c in ("Load", "Preload")]
        for cfg in cfgs + ([first] if len(cfgs) > 1 and state["pt"].get("rebuild") else []):
            if active_cfg(d) != cfg:
                d.ShowConfiguration2(cfg)
            rec["steps"].append({"config": cfg, "step": "shown", "pads": pads(d)})
            if state["pt"].get("rebuild"):
                p = places(d)
                t = time.time()
                d.EditRebuild3()
                m = moved(p, places(d))
                rec["steps"].append({"config": cfg, "step": "rebuilt", "s": round(time.time() - t, 1), "pads": pads(d), "moved_mm": dict(sorted(m.items(), key=lambda x: -x[1])[:12]), "n_moved": len(m)})
        rec["wrong"] = [str(w)[:200] for w in whats_wrong(d)][:5]
    res[label] = rec
    print(label, "foreign", len(foreign), rec["wrong"])
    for s in rec["steps"]:
        print("  ", s["config"], s["step"], {k: v["long_x"] for k, v in s["pads"].items()}, s["pads"][REAR[0]]["pin_mm"], s.get("s"), s.get("n_moved"), list(s.get("moved_mm", {}).items())[:4])
    # close_own leaves a file it did not open itself; everything open here was opened here (asserted empty above)
    swApp.CloseAllDocuments(True)
if state["pt"].get("out"):
    with open(state["pt"]["out"], "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
