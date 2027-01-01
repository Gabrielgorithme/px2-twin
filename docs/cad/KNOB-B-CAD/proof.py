"""KNOB-B-CAD: read-only proofs on the files under ROOT (nothing saved): sketch_quality, edit_test, patch_audit, the other knob sizes in A. Handles, colours; STEP of bar and knob into STEPS."""
assert not docs(), len(docs())
R = {}
with quiet():
    for rel, sk, ch in (("Components/Tensioner.SLDPRT", ["Sketch_KnobSlot", "Sketch_KnobSeat"], [("SpigotHole_R@Sketch_KnobSeat", 6.6, "-"), ("SpigotHole_L@Sketch_KnobSeat", 5.5, "+"), ("Seat_R@Sketch_KnobSeat", 6.9, "-"), ("Hole_D@Sketch_KnobSlot", 6.5), ("Hole_X@Sketch_KnobSlot", 56.5)]),
                        ("Components/CableKnob.SLDPRT", ["Sketch_Knob", "Sketch_Bore"], [("Floor_D@Sketch_Knob", 18, "+"), ("Spigot_L@Sketch_Knob", 5.3, "-"), ("Knob_H@Sketch_Knob", 4.6, "+"), ("Tap_L@Sketch_Bore", 8.5, "+")]),
                        ("Components/Strings/LoadCableP_ext.SLDPRT", ["Path_EyeKnob"], [("Eye_R@Path_EyeKnob", 10.2, "+"), ("Throat_L@Path_EyeKnob", 24), ("Groove_Height@Plane_KnobGroove", 20.5)])):
        d = open_doc(ROOT + "/" + rel, readonly=True)
        activate(d)
        print(sketch_quality_table(sketch_quality(d, sketches=sk)))
        e = edit_test(d, ch)
        print("edit_test", e["ok"])
        for r in e["rows"]:
            print("  ", json.dumps(r, default=str))
        if "Strings" not in rel:
            print(patch_audit_table(patch_audit(d)))
            n = os.path.basename(rel)[:-7]
            print(export_step(d, STEPS + "/" + n + ".step"))
            if n == "CableKnob":
                config(d, "Floor_19.0") if "config" in globals() else d.ShowConfiguration2("Floor_19.0")
                print(export_step(d, STEPS + "/CableKnob_19.0.step"))
                d.ShowConfiguration2("Default")
        swApp.CloseDoc(d.GetTitle())
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM", readonly=True)
    activate(h)
    for cfg in ("Floor_19.0", "Floor_17.8", "Default"):
        for k in ("CableKnob-1", "CableKnob-2"):
            comp(h, k).ReferencedConfiguration = cfg
        h.EditRebuild3()
        print("size", cfg, whats_wrong(h), [[round(v * 1e3, 4) for v in cast(comp(h, k).Transform2, "IMathTransform").ArrayData[9:12]] for k in ("CableKnob-1", "CableKnob-2", "M6x10 Countersunk-1")])
