"""The cushion's stud drawn again, its sizes on the outline's lines instead of on points (sketch_quality counted three points placed by two bare
coordinates). Same shape, same names. Run with run_edit.py. The riser's mate Concentric_Stud_Holder hangs on the neck's face: riser_mate() gives it back."""
EDITS = ["Components/LimbCushion.SLDPRT"]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    activate(d)
    was = mass(d)["volume_mm3"]
    d.ClearSelection2(True)
    assert feature(d, "Boss_Stud").Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    if "Sketch_Stud" in [f.Name for f in features(d)]:
        d.ClearSelection2(True)
        assert feature(d, "Sketch_Stud").Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
    assert not whats_wrong(d), whats_wrong(d)

    # 3. the stud, one turned outline about its own line
    r = sketch_from_intent(
        d, "Sketch_Stud", plane_facing(d, "y"),
        points={"A": (-0.5, 0, 0), "B": (1.0, 0, 0), "C": (1.0, 0, -3.1), "D": (1.7, 0, -3.1), "E": (0.8, 0, -6.6), "F": (-0.5, 0, -6.6)},
        entities={"Axis": ("c-line", "A", "F"), "Base": ("line", "A", "B"), "Neck": ("line", "B", "C"), "Step": ("line", "C", "D"),
                  "Head": ("line", "D", "E"), "Tip": ("line", "E", "F"), "Core": ("line", "F", "A")},
        relations=[("same_z", "O", "A"), ("along_x", "Base"), ("along_z", "Neck"), ("along_x", "Step"), ("along_x", "Tip"), ("along_z", "Core")],
        dims={"Stud_X": ("x", "O", "A", 0.5), "Neck_R": ("dist", "Neck", "Core", 1.5), "Neck_L": ("len", "Neck", 3.1), "Head_R": ("dist", "D", "Core", 2.2),
              "Head_L": ("dist", "Step", "Tip", 3.5), "Tip_R": ("len", "Tip", 1.3)})
    print(r)
    r = revolve_named(d, "Sketch_Stud", "Boss_Stud")
    assert not r["errors"], r

    assert not whats_wrong(d), whats_wrong(d)
    assert len(body_list(d)) == 1 and abs(mass(d)["volume_mm3"] - was) < 0.002, (was, mass(d))
    q = sketch_quality(d, sketches=["Sketch_Stud"], volumes=False)
    assert q["agent_ok"], q
    return {"volume_mm3": [was, mass(d)["volume_mm3"]], "quality": sketch_quality_table(q), "edit_test": edit_test(d, [("Head_R@Sketch_Stud", 2.3, "+")])["ok"]}


def riser_mate(root):
    """A. Riser: Concentric_Stud_Holder on the redrawn neck. Nothing else may be in error, nothing may move."""
    src = open("C:/PX2work/wt2/w2/docs/cad/FRONT-SAFE/asm_edit.py", encoding="utf-8").read().replace('"Concentric14"', '"Concentric_Stud_Holder"')
    g = dict(globals())
    exec(compile(src, "riser", "exec"), g)
    a = open_doc(root + "/Assemblies/A. Riser.SLDASM")
    activate(a)
    assert {w["fonction"] for w in whats_wrong(a)} <= {"Concentric_Stud_Holder"}, whats_wrong(a)
    pos = {c.Name2: g["xf"](c) for c in components(a, True)}
    g["seat"](a)
    now = {c.Name2: g["xf"](c) for c in components(a, True)}
    far = {k: max(abs(x - y) for x, y in zip(pos[k], now[k])) for k in pos}
    assert set(pos) == set(now) and max(far.values()) < 1e-5, far
    assert not whats_wrong(a), whats_wrong(a)
    return {"parts": len(now), "largest_change": max(far.values())}
