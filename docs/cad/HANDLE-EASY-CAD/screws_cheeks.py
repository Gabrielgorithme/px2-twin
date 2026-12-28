"""HANDLE-EASY-CAD: three new bought set screws (new files, made from M3x3 SetScrew) and the two walnut cheeks' sizes (CHANGES.md 2)."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-EASY-CAD/lib.py").read())
SRC = FAST + r"\M3\M3x3 SetScrew.SLDPRT"
NEW = [("M2.5", 2.5, 3, .65), ("M2.5", 2.5, 4, .65), ("M3", 3, 4, .75)]
with quiet():
    for folder, dia, L, soc in NEW:
        name = "%sx%d SetScrew" % (folder, L)
        path = FAST + "\\" + folder + "\\" + name + ".SLDPRT"
        if not os.path.exists(path):
            s = open_doc(SRC)
            r = cast(s.Extension, "IModelDocExtension").SaveAs3(path, 0, 1 | 2, None, None, 0, 0)       # a copy; the source stays as it is
            assert r[0] and os.path.exists(path), r
            close_doc(s)
        d = activate(open_doc(path))
        for k, v in (("Thread_R", dia / 2), ("Socket_R", soc), ("Screw_L", L)):
            set_dim(d, k + "@Sketch_Profile", value_mm=v)
        prop("Description", "Set screw %s. Folding handle: holds a hinge pin on its flat" % name.split()[0])
        prop("Note", "Bought, flat point. Medium thread lock.")
        assert not rebuild(d)
        print(name, mass(d)["volume_mm3"], mass(d)["material"], save_verified(d))
    for n in ("HandleCheekRight", "HandleCheekLeft"):
        d = begin(n)
        for k, v in (("RearTop_X@Sketch_Outline", 9.4), ("StepCorner_R@Sketch_Step", 2.2)):
            set_dim(d, k, value_mm=v)
        save(d)
close_own()
