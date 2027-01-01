"""A. Handles: takes over the edited parts and gets the soft strip HandleSeal (shape InBow): peg in the left grip half's hole (sets front and side), its level on the half's level top, its middle plane parallel to the half's.
state["rear_root"]; state["asm_save"]: save."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
FILE, SEAL = ASMS + r"\A. Handles.SLDASM", PARTS + r"\HandleSeal.SLDPRT"
for x in docs():
    assert x.GetPathName().lower().startswith(ROOT.lower()), x.GetPathName()
open_doc(SEAL)
d = activate(open_doc(FILE))
A = cast(d, "IAssemblyDoc")
wrong = lambda: [(w["fonction"], w["nom"], w["avertissement"]) for w in whats_wrong(d)]
places = lambda: {c.Name2: [float(v) for v in cast(c.Transform2, "IMathTransform").ArrayData][:12] for c in components(d) if c.GetSuppression2() != 0}
cfgs = list(d.GetConfigurationNames())
now = lambda: cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
cfg0 = now()
print("configurations", cfgs, "active", cfg0, wrong())
with quiet():
    d.EditRebuild3()
    before = {}
    for c in cfgs:
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        before[c] = places()
        print("before", c, len(before[c]), wrong())
    d.ShowConfiguration2("Down")
    d.EditRebuild3()
    was = {c.Name2 for c in components(d, top_only=True)}
    assert not [n for n in was if n.startswith("HandleSeal")]
    bone = comp("HandleBoneLeft-1")
    T = before["Down"]["HandleBoneLeft-1"]
    c = A.AddComponent5(SEAL, 0, "", False, "InBow", T[9], T[10], T[11])
    assert c is not None
    new = ({c.Name2 for c in components(d, top_only=True)} - was).pop()
    s = comp(new)
    s.ReferencedConfiguration = "InBow"
    A.EditRebuild3() if hasattr(A, "EditRebuild3") else d.EditRebuild3()
    # the same place as the grip half first (its rough mates then only trim): seal axes = frame B with the handle down, origin 41.5 behind and under the hole
    hole = [q for q in cylinders(bone) if abs(q["r_mm"] - 1) < 1e-3] if isinstance(cylinders(bone), list) else None
    print("holes r 1.0 on the half:", hole)
state["new_seal"] = new
