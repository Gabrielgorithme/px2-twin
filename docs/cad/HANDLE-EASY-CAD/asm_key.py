"""A. Handles: the key's travel (gap to the first slot's end wall in both locks: 1.4 with the final halves, wall at u 7.8; state["key_gap"] = 0.5 with the old ones, wall at 8.7) and its crank, the equation, then Down, Folded, half-way: errors, what moves."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/asm_lib.py").read())
GAP = state.get("key_gap", 1.4)
WALL = (-28.45, 0, -11.39) if GAP < 1 else (-28.97, 0, -15.01)
U_ = (.99452, 0, .10453)
eq = cast(d.GetEquationMgr(), "IEquationMgr")
with quiet():
    have = [m["nom"] for m in mates(d)]
    drop(d, [n for n in ("Key_Travel", "Key_Crank") if n in have])
    for i in range(eq.GetCount() - 1, -1, -1):
        assert "Key_Gap" in eq.Equation(i)
        eq.Delete(i)
    mate("Key_Travel", DI, pl("key", (9.2, 0, 0), X), pl("boneR", WALL, U_), GAP, "Key_Gap", lim=2.5)
    mate("Key_Crank", DI, ("crank", "origin"), pl("key", (42.25, 0, 0), X), 2.05, "Slot_Half", lim=20)
    txt = '"Key_Gap@Key_Travel" = IIF ( "Fold_A@Handle_Fold" < 6.05 , %.2f , IIF ( "Fold_A@Handle_Fold" > 118.70 , %.2f , %.1f ) )' % (GAP, GAP, GAP + 5.4)
    print("equation", eq.Add2(-1, txt, True), eq.GetCount(), eq.Status)
    d.EditRebuild3()
    print("lock", log, wrong(d))
    SPIN = re.compile(r"^(M6_\w_Bore|SetScrew_\w+_Hole)$")
    for m in [m["nom"] for m in mates(d) if SPIN.match(m["nom"])]:
        f = feature(d, m)
        q = cast(f.GetDefinition(), "IConcentricMateFeatureData")
        if not q.LockRotation:
            q.LockRotation = True
            assert f.ModifyDefinition(q, d, None), m
    d.EditRebuild3()
    print("%.0f s rotation locked" % (time.time() - T0), wrong(d))
    cm = cast(d.ConfigurationManager, "IConfigurationManager")
    ref = places(d)
    R_ = lambda n: comp(N[n]).Transform2.ArrayData
    ang = lambda: math.degrees(math.acos(sum(a * b for a, b in zip(R_("boneR")[:3], R_("longL")[:3]))))
    fold = lambda a: (cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(a), 1, None), d.EditRebuild3())
    OWN = set(state["hn"].values())
    for n in ("Folded", "Down"):
        d.ShowConfiguration2(n)
        assert cast(cm.ActiveConfiguration, "IConfiguration").Name == n
        d.EditRebuild3()
        m = moved(d, ref)[0]
        print(n, "angle", round(ang(), 3), "gap", round(d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3, 3), wrong(d), "moved", len(m), "others", {k: v for k, v in m.items() if not re.match("Handle(Bone|Wood|Link|Pin|Key|Lever|Spring|Spacer)|M5x20|M2.5|M3x[34] S|6x20|4x16|M4x6", k)})
    for a in (60, 30, 90, 6):
        fold(a)
        print(a, "angle", round(ang(), 3), "gap", round(d.Parameter("Key_Gap@Key_Travel").SystemValue * 1e3, 3), wrong(d))
    print("back", moved(d, ref)[0], wrong(d))
    P = json.load(open("C:/PX2work/wt2/w3/scratch/easy_cad/places_r1_before.json"))
    now = places(d)
    print("others moved from before", {k: 1 for k, v in P.items() if k in now and max(abs(a - b) for a, b in zip(v, now[k])) > 1e-6 and not k.startswith(("Handle", "M5x20 L", "M3x3 S", "6x20", "4x16", "M4x6 F"))}, "gone", sorted(set(P) - set(now)), "new", sorted(set(now) - set(P)))
