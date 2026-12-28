"""PX2, configuration Load: the mate of the handle's second screw (Conc_MidPlateLeft_Low) was off there, so nothing held the bow's angle about the first one. On in both now. Then saved, closed, opened again and read through every switch.
Runs after px2_settle.py on the open PX2."""
T0 = time.time()
F = state["px2_root"] + r"\Assemblies\PX2.SLDASM"
B = json.load(open("C:/PX2work/wt2/w3/scratch/easy_cad/px2_before_still.json"))
own = re.compile(r"A\. Handles-1/(Handle(Bone|Wood|Link|Pin|Key|Lever|Spring|Spacer|BowPiece)|M5x20 L|M3x3 S|6x20|4x16|M4x6 F)")


def turn():
    out = []
    for n in ("Load", "Preload", "Load", "Preload"):
        d.ShowConfiguration2(n)
        d.EditRebuild3()
        assert cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name == n
        p = {c.Name2: list(cast(c.Transform2, "IMathTransform").ArrayData) for c in components(d) if c.GetSuppression2() != 0}
        f = {k: max(max(abs(x - y) for x, y in zip(v[:9], p[k][:9])) * 100, max(abs(x - y) for x, y in zip(v[9:], p[k][9:12])) * 1e3) for k, v in B[n].items() if k in p and not own.match(k)}
        out.append(max(f.values()))
        print("%3.0f s" % (time.time() - T0), n, "farthest from its old place, mm:", round(max(f.values()), 5), "handle, riser held", [c.GetConstrainedStatus() for c in components(d, top_only=True) if c.Name2 in ("A. Handles-1", "A. Riser-1")], [(w["fonction"], w["nom"]) for w in whats_wrong(d)])
    return max(out)


d = next(x for x in docs() if x.GetPathName().lower() == F.lower())
activate(d)
with quiet():
    d.ShowConfiguration2("Load")
    print("mate on:", feature(d, "Conc_MidPlateLeft_Low").SetSuppression2(1, 2, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, ["Load"])))
    ok = turn() < 3e-3                                           # the free carriage in Load comes back within 0.0014 mm (0.0027 on a 100 mm lever); the bow itself within 0.0004
    print("ok to save", ok)
    if ok:
        print(save_verified(d))
        swApp.CloseAllDocuments(True)
        d = activate(open_doc(F))
        print("opened again")
        turn()
        swApp.CloseAllDocuments(True)
