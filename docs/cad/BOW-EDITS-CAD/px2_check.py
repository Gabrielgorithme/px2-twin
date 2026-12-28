"""Whole bow, read only: errors, places and clashes of the changed parts in both configurations. ROOT, OUT set by the caller (sw_run_script). PX2 is closed without saving."""
KEYS = ("LimbClamp", "6X25", "3x10 Dowel", "LeftCam", "PlateArm", "PlateMidarm", "TriggerLeft", "TriggerRight", "3x31.4", "3x33 Dowel", "5x33 Dowel", "3x27 Dowel", "Magnet", "SafetyBolt", "MidPlateV2", "OutPlateV2", "ArmSpacer")
close_own(discard=True)
assert not docs(), [d.GetPathName() for d in docs()]
a = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
activate(a)
rep = {}
for cfg in ("Preload", "Load"):
    t = time.time()
    a.ShowConfiguration2(cfg)
    a.EditRebuild3()
    cs = [c for c in components(a) if c.GetSuppression2() != 0]
    r = rep[cfg] = {"errors": whats_wrong(a), "n": len(cs), "outside": sorted({c.GetPathName() for c in cs if not c.GetPathName().replace("\\", "/").lower().startswith(ROOT.lower() + "/")})}
    r["pos"] = {c.Name2: [round(v, 9) for v in list(cast(c.Transform2, "IMathTransform").ArrayData)[:12]] for c in cs}
    seen = r["clash_mm3"] = {}
    for c in cs:
        if any(k in c.Name2.split("/")[-1] for k in KEYS):
            try:
                for h in interference(a, c.Name2)["hits"]:
                    seen[" | ".join(sorted((h["a"], h["b"])))] = round(h["volume_mm3"], 4)
            except Exception as e:  # noqa: BLE001
                r.setdefault("not_read", []).append((c.Name2, str(e)[:200]))
    r["s"] = round(time.time() - t)
    json.dump(rep, open(OUT, "w"), indent=0, default=str)
    print(cfg, r["n"], "errors", r["errors"], "clashes", len(seen), "not read", len(r.get("not_read", [])), "outside", r["outside"][:3], r["s"], "s")
