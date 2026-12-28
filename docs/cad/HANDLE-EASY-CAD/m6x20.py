"""Fasteners/M6/M6x20.SLDPRT: the length the new bow piece was designed with (plate 10 + 10 in the body's 13 deep hole; HANDLE-MILL-REST change 2). A copy of M6x16, one size changed."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-EASY-CAD/lib.py").read())
SRC, NEW = FAST + r"\M6\M6x16.SLDPRT", FAST + r"\M6\M6x20.SLDPRT"
with quiet():
    if not os.path.exists(NEW):
        s = open_doc(SRC)
        r = cast(s.Extension, "IModelDocExtension").SaveAs3(NEW, 0, 1 | 2, None, None, 0, 0)
        assert r[0] and os.path.exists(NEW), r
        close_doc(s)
    d = activate(open_doc(NEW))
    set_dim(d, "D2@Sketch1", value_mm=20)
    assert not rebuild(d)
    print([[round(c * 1e3, 2) for c in b.GetBodyBox()] for b in bodies(d)], mass(d)["mass_g"], save_verified(d))
close_own()
