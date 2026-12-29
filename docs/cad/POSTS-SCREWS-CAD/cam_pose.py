"""PX2 saved once more, from his file as it was before this task. Why: Angle1 and AngleRightCam (configuration Load) each have two solutions 85.5 deg apart. settle.py's first save kept the cams where he had them;
its second save (after neck_edge.py) left the left cam at the other solution, and neither turning it back nor the mate's flip held after a change of configuration. So: PX2.SLDASM from the backup, opened on the edited
parts, rebuilt, saved ONCE. Saved only if no cam moves over four changes of configuration; read again after the save. ROOT, OLD_JSON (px2_check.py's file of the CAD before the task), SAVE set by the caller."""
import numpy as np
O = json.load(open(OLD_JSON))
assert not docs()


def far(a):
    cfg = cast(a.GetActiveConfiguration(), "IConfiguration").Name
    out, o = {}, O[cfg]["pos"]
    for c in components(a):
        if c.GetSuppression2() != 0 and c.Name2 in o:
            p, q = np.array(c.Transform2.ArrayData[:12]), np.array(o[c.Name2])
            if np.abs(p[9:] - q[9:]).max() > 2e-6 or np.abs(p[:9] - q[:9]).max() > 5e-5:
                out[c.Name2] = (round(float(np.linalg.norm(p[9:] - q[9:]) * 1e3), 3), round(float(np.abs(p[:9] - q[:9]).max()), 4))
    return {k: v for k, v in out.items() if not k.startswith(("A. Riser-1/FrontLimbHolder", "A. Riser-1/LimbCushion"))}


def tour(a, tag, rebuild_=True):
    ok = True
    for cfg in ("Load", "Preload", "Load", "Preload"):
        a.ShowConfiguration2(cfg)
        if rebuild_:
            a.EditRebuild3()
        r, w = far(a), [x for x in whats_wrong(a) if x["fonction"] != "A. Slider-1"]
        print(tag, cfg, "moved besides holders and cushions:", r, "errors", w)
        ok = ok and not r and not w
    return ok


a = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
activate(a)
good = tour(a, "before the save")
if SAVE and good:
    print(save_verified(a))
    swApp.CloseAllDocuments(True)
    a = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
    activate(a)
    print("good after:", tour(a, "opened again", False))
swApp.CloseAllDocuments(True)
