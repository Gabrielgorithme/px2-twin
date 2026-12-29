"""PX2, configuration Load: after the last settle.py the two cams had jumped to the other solution of their angle mates (Angle1, AngleRightCam), 85.5 deg away; nothing else moved.
Mates off, cams put back where they stood before this task, mates on: they solve at the near solution. Saved only if every part stands within 0.002 mm of the old place in both configurations.
ROOT, OLD_JSON (px2_check.py's file of the CAD before the task), SAVE set by the caller."""
import numpy as np
O = json.load(open(OLD_JSON))
CAMS = ("A. Cam-1/LeftCam-1", "A. Cam-1/HK0608-1", "MirrorA. Cam-3/MirrorLeftCam-1", "MirrorA. Cam-3/HK0608-1")
MATES = ("Angle1", "AngleRightCam")
assert not docs()


def far(a, cfg):
    out, o = {}, O[cfg]["pos"]
    for c in components(a):
        if c.GetSuppression2() != 0 and c.Name2 in o:
            p, q = np.array(c.Transform2.ArrayData[:12]), np.array(o[c.Name2])
            if np.abs(p[9:] - q[9:]).max() > 2e-6 or np.abs(p[:9] - q[:9]).max() > 5e-5:
                out[c.Name2] = (round(float(np.abs(p[9:] - q[9:]).max() * 1e3), 3), round(float(np.abs(p[:9] - q[:9]).max()), 4))
    return out


a = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
activate(a)
a.ShowConfiguration2("Load")
print("before", {k: v for k, v in far(a, "Load").items() if "Cam" in k})
ms = {m["name"]: m["feature"] for m in mates(a) if m["name"] in MATES}
assert len(ms) == 2
for m in ms.values():
    assert m.SetSuppression2(0, 1, None)                                 # this configuration only
mu = cast(swApp.GetMathUtility(), "IMathUtility")
for n in CAMS:
    c = comp(a, n)
    t = list(c.Transform2.ArrayData)
    t[:12] = O["Load"]["pos"][n]
    ok = c.SetTransformAndSolve2(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, t)))
    print(n, ok)
for n, m in ms.items():                                                   # the jump had turned "flip dimension" on in Angle1: back off, or it jumps again at the next change of configuration
    g = cast(m.GetDefinition(), "IAngleMateFeatureData")
    if g.FlipDimension:
        g.FlipDimension = False
        print(n, "flip off:", m.ModifyDefinition(g, a, None))
print("placed", {k: v for k, v in far(a, "Load").items() if "Cam" in k})
for m in ms.values():
    assert m.SetSuppression2(1, 1, None)
a.EditRebuild3()
r1 = far(a, "Load")
print("mates on", r1, whats_wrong(a))
a.ShowConfiguration2("Preload")
a.EditRebuild3()
r2 = far(a, "Preload")
print("Preload", r2, whats_wrong(a))
for m in mates(a):
    if m["name"] in MATES:
        print(m["name"], "flipped", m["mate"].Flipped)
if SAVE and not any("Cam" in k for k in [*r1, *r2]):
    print(save_verified(a))
    swApp.CloseAllDocuments(True)
    a = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
    activate(a)
    for cfg in ("Preload", "Load", "Preload", "Load"):
        a.ShowConfiguration2(cfg)
        print("opened again", cfg, far(a, cfg), whats_wrong(a))
swApp.CloseAllDocuments(True)
