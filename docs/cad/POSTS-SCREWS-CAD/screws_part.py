"""New file Fasteners/M3/M3x6 Countersunk.SLDPRT, the bracket's front screw as it is bought (coordinator 28 December): a copy of his M3x8 Countersunk, one length changed.
Send with sw_run_script and add  result = make(ROOT)  (the copy's folder first)."""
import os
import shutil

OLD, NEW = "Fasteners/M3/M3x8 Countersunk.SLDPRT", "Fasteners/M3/M3x6 Countersunk.SLDPRT"


def sizes(d):
    out = {}
    for f in features(d):
        dd = f.GetFirstDisplayDimension()
        while dd is not None:
            m = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
            out[m.FullName] = round(m.SystemValue * 1e3, 4)
            dd = f.GetNextDisplayDimension(dd)
    return out


def props(d):
    pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
    return pm, {n: pm.Get(n) for n in (pm.GetNames() or ())}


def make(root):
    a, b = root + "/" + OLD, root + "/" + NEW
    assert not os.path.exists(b), "already there"
    shutil.copy2(a, b)
    d = open_doc(b)
    v0, s0 = mass(d)["volume_mm3"], sizes(d)
    with quiet(check_dialogs=False):
        set_dim(d, "D5@Sketch1", value_mm=6.0)
        assert not rebuild(d), whats_wrong(d)
    v1, s1 = mass(d)["volume_mm3"], sizes(d)
    ch = {k.split("@M3")[0]: (s0[k0], s1[k]) for k0, k in zip(s0, s1) if s0[k0] != s1[k]}
    assert ch == {"D5@Sketch1": (8.0, 6.0)}, ch
    assert abs(v0 - v1 - math.pi / 4 * 9 * 2) < 0.02, (v0, v1)
    print(save_verified(d))
    swApp.CloseAllDocuments(True)
    return {"volume_mm3": (v0, v1), "changed": ch}
