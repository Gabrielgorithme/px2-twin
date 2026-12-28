"""PX2 after the new handle: opened and solved once, SolidWorks leaves the free mechanism (carriage, arm) and, in Load, the whole bow by 0.22 degrees somewhere else than before. The parts that are not the folding handle go back to their places of before (px2_before.json, read from the backup), in both configurations, and must stay there after a rebuild.
Runs on the open PX2 of state["px2_root"]; saves only with state["px2_save"]."""
T0 = time.time()
R = state["px2_root"]
B = json.load(open("C:/PX2work/wt2/w1/scratch/easy_cad/px2_before_still.json"))
d = next(x for x in docs() if x.GetPathName().lower() == (R + r"\Assemblies\PX2.SLDASM").lower())
activate(d)
MU = cast(swApp.GetMathUtility(), "IMathUtility")
wrong = lambda d: [(w["fonction"], w["nom"]) for w in whats_wrong(d)]
cm = cast(d.ConfigurationManager, "IConfigurationManager")
now = lambda: cast(cm.ActiveConfiguration, "IConfiguration").Name
own = re.compile(r"A\. Handles-1/(Handle(Bone|Wood|Link|Pin|Key|Lever|Spring|Spacer|BowPiece)|M5x20 L|M3x3 S|6x20|4x16|M4x6 F)")
places = lambda: {c.Name2: list(cast(c.Transform2, "IMathTransform").ArrayData) for c in components(d) if c.GetSuppression2() != 0}


def off(n):
    P = places()
    f = {k: max(max(abs(p - q) for p, q in zip(v[:9], P[k][:9])) * 100, max(abs(p - q) for p, q in zip(v[9:12], P[k][9:12])) * 1e3) for k, v in B[n].items() if k in P and not own.match(k)}
    return {k: round(v, 4) for k, v in f.items() if v > 1e-3}


def short(f):
    return len(f), dict(sorted(f.items(), key=lambda t: -t[1])[:4])


with quiet():
    for n in ("Load", "Preload"):
        if now() != n:
            d.ShowConfiguration2(n)
        assert now() == n
        d.EditRebuild3()
        print("%3.0f s" % (time.time() - T0), n, "after a rebuild, off", short(off(n)), wrong(d))
        for turn in range(3):
            f = off(n)
            if not f:
                break
            for top in (True, False):                              # the subassemblies first, then what is inside
                for c in components(d):
                    if c.Name2 in f and ("/" not in c.Name2) == top and not c.IsFixed():
                        c.Transform2 = MU.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*map(float, B[n][c.Name2]), 1, 0, 0, 0]))
            a = off(n)
            d.EditRebuild3()
            print("%3.0f s" % (time.time() - T0), n, "put back, off", short(a), "then a rebuild", short(off(n)), wrong(d))
    for n in ("Load", "Preload"):
        d.ShowConfiguration2(n)
        d.EditRebuild3()
        print("%3.0f s" % (time.time() - T0), n, "again, off", short(off(n)), wrong(d))
