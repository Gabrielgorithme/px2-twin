"""PX2 opened again: ten changes of configuration, each with a rebuild; both cams and every part read against their places before the task (px2_cams.py's off()). Then the lever's arm and the carriage moved by hand (places set, as a drag does), rebuilt: they stay where they are put and no cam moves. Nothing saved."""
swApp.CloseAllDocuments(True)
_s = open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-LOOK-CAD/px2_cams.py", encoding="utf-8").read()
exec(_s[:_s.index("def flat(")])
with quiet():
    for k in range(10):
        d.ShowConfiguration2("Load" if now() == "Preload" else "Preload")
        d.EditRebuild3()
        print(k + 1, now(), *off(), wrong())
    print({n: comp(n).GetConstrainedStatus() for n in [*CAMS, "A. Cam-1", "MirrorA. Cam-3"]})
    print([m["nom"] for m in mates(d) if "Cam" in m["nom"] or "Angle" in m["nom"]], "Cam_A", [round(math.degrees(cast(d.Parameter("Cam_A@Plane_CamLoad" + s), "IDimension").SystemValue), 4) for s in ("Left", "Right")])
    # pushed far off on purpose: does the solver bring each cam back to the one place?
    MU = cast(swApp.GetMathUtility(), "IMathUtility")
    put = lambda n, v: setattr(comp(n), "Transform2", MU.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(q) for q in v])))
    where = lambda n: [float(q) for q in cast(comp(n).Transform2, "IMathTransform").ArrayData]
    for cfg in ("Load", "Preload"):
        d.ShowConfiguration2(cfg)
        for n in CAMS:
            for a in (60, 85.502, 175, -110):
                v = where(n)
                put(n, rotate_about(v, v[9:12], (0, 0, 1), math.radians(a)))
                d.EditRebuild3()
                print(cfg, n.split("/")[1], "pushed", a, "deg ->", off(), wrong())
    # what he moves by hand
    d.ShowConfiguration2("Load")
    d.EditRebuild3()
    print("top parts", [(c.Name2, c.GetConstrainedStatus(), c.Solving) for c in components(d, top_only=True)][:14])
