"""A. Handles: takes over the edited parts and gets the soft strip HandleSeal (shape InBow): peg in the left grip half's hole (sets front and side), its level on the half's level top, its middle plane parallel to the half's.
state["rear_root"]; state["asm_save"]: save."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
FILE, SEAL = ASMS + r"\A. Handles.SLDASM", PARTS + r"\HandleSeal.SLDPRT"
for x in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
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
    s = comp(new)
    bone = comp("HandleBoneLeft-1")
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    X_, Y_, Z_ = T[0:3], T[3:6], T[6:9]                              # the half's own axes in the assembly
    holes = [q for q in cylinders(bone) if abs(q["rayon"] - 1e-3) < 1e-6]
    print("holes r 1.0 on the half", [([round(v * 1e3, 2) for v in q["origine"]], [round(v, 4) for v in q["axe"]]) for q in holes])
    hole = [q for q in holes if abs(dot([q["origine"][i] - T[9 + i] for i in range(3)], Y_) - .00665) < 2e-5]     # the drilled one, 6.65 off the middle
    assert len(hole) == 1, hole
    hole = hole[0]
    up = [v if dot(hole["axe"], Z_) > 0 else -v for v in hole["axe"]]
    # the level top round the hole's mouth
    tops = []
    for g in cast(hole["face"], "IFace2").GetEdges():
        for h in cast(g, "IEdge").GetTwoAdjacentFaces2():
            h = cast(h, "IFace2")
            q = cast(h.GetSurface(), "ISurface")
            if q.IsPlane():
                n, p = world_vector(bone, q.PlaneParams[:3]), world_point(bone, q.PlaneParams[3:6])
                if abs(abs(dot(n, up)) - 1) < 1e-6:
                    tops.append((dot(p, up), h))
    level = max(tops, key=lambda t: t[0])
    m = [hole["origine"][i] + up[i] * (level[0] - dot(hole["origine"], up)) for i in range(3)]
    ys = list(Y_)
    xs = [ys[1] * up[2] - ys[2] * up[1], ys[2] * up[0] - ys[0] * up[2], ys[0] * up[1] - ys[1] * up[0]]
    O_ = [m[i] - xs[i] * .0415 - ys[i] * .00665 for i in range(3)]
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    s.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*xs, *ys, *up, *O_, 1, 0, 0, 0]))
    want = [*xs, *ys, *up, *O_]
    if s.IsFixed():
        d.ClearSelection2(True)
        s.Select4(False, None, False)
        A.UnfixComponent()
    sd = open_doc(SEAL)
    top_, side_ = plane_facing(sd, "z"), plane_facing(sd, "y")
    bd = open_doc(PARTS + r"\HandleBoneLeft.SLDPRT")
    bside = plane_facing(bd, "y")
    activate(d)

    def mate(name, kind, a, b, al):
        d.ClearSelection2(True)
        for k, e in enumerate((a, b)):
            assert (e.Select2(k > 0, 1) if hasattr(e, "GetTypeName2") else cast(e, "IEntity").Select4(k > 0, None)), (name, k)
        had = {q["nom"] for q in mates(d)}
        m_, st = A.AddMate5(kind, al, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0, 0)
        n = [q for q in mates(d) if q["nom"] not in had]
        assert st == 1 and len(n) == 1, (name, st, n)
        cast(n[0]["feature"], "IFeature").Name = name
        print("mate", name, st)

    peg = next(q for q in cylinders(s) if abs(q["rayon"] - 1.05e-3) < 1e-6 and math.dist(q["origine"], [m[i] + up[i] * dot([q["origine"][j] - m[j] for j in range(3)], up) for i in range(3)]) < 1e-5)
    f_ = lambda c, n: cast(c.FeatureByName(n), "IFeature")
    mate("Strip_PegInHole", 1, peg["face"], hole["face"], 2)
    mate("Strip_OnLevelTop", 0, f_(s, top_), level[1], 2)
    mate("Strip_Straight", 3, f_(s, side_), f_(bone, bside), 2)
    d.EditRebuild3()
    after = {}
    for c in cfgs:
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        s = comp(new)
        s.ReferencedConfiguration = "InBow"
        after[c] = places()
        mv = {k: round(max(abs(p - q) for p, q in zip(v[9:], after[c][k][9:])) * 1e3, 5) for k, v in before[c].items() if max(abs(p - q) for p, q in zip(v, after[c][k])) > 1e-6}
        q = cylinders(comp("HandleBoneRight-1"))
        B_ = after[c]["HandleBoneRight-1"]
        r = next(x for x in q if abs(x["rayon"] - 1e-3) < 1e-6 and abs(dot([x["origine"][i] - B_[9 + i] for i in range(3)], B_[3:6]) + .00735) < 2e-5)
        pr = [x for x in cylinders(comp(new)) if abs(x["rayon"] - 1.05e-3) < 1e-6]
        off = min(math.dist(x["origine"], [r["origine"][i] + x["axe"][i] * dot([x["origine"][j] - r["origine"][j] for j in range(3)], x["axe"]) for i in range(3)]) for x in pr) * 1e3
        print("after", c, wrong(), "moved", mv, "strip constrained", comp(new).GetConstrainedStatus(), "config", comp(new).ReferencedConfiguration, "right peg off its hole by mm", round(off, 4))
    print("strip off the place computed for Down, mm", round(math.dist(after["Down"][new][9:], want[9:]) * 1e3, 5))
    d.ShowConfiguration2(cfg0)
    print("display states", [(c, cast(d.GetConfigurationByName(c), "IConfiguration").GetDisplayStates()) for c in cfgs])
    print("other configurations in use", sorted({(x.Name2, x.ReferencedConfiguration) for x in components(d) if x.ReferencedConfiguration not in ("Default", "", "D\u00e9faut")})[:30])
    if state.get("asm_save"):
        assert not wrong()
        print(save_verified(d))
json.dump(after, open(STEP + "/places_handles_new.json", "w"))
print("changed in memory", [os.path.basename(x.GetPathName()) for x in docs() if x.GetSaveFlag()])
