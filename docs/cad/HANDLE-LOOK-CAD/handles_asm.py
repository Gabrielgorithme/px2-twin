"""A. Handles: the outer two screws of the bow piece become M6x18 and sit on their new, 0.85 deeper seats. The edited parts are taken over as they are. state["asm_save"]: save."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-LOOK-CAD/lib.py").read())
FILE = ASMS + r"\A. Handles.SLDASM"
for x in docs():
    assert x.GetPathName().lower().startswith(ROOT.lower()), x.GetPathName()
d = activate(open_doc(FILE))
A = cast(d, "IAssemblyDoc")
wrong = lambda: [(w["fonction"], w["nom"]) for w in whats_wrong(d)]
cfg0 = cast(cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name
NEW = FAST + r"\M6\M6x18.SLDPRT"
open_doc(NEW)
activate(d)
with quiet():
    d.EditRebuild3()
    print("parts taken over", cfg0, wrong())
    names = {}
    for side, old in (("L", "M6x20-1"), ("R", "M6x20-3")):
        d.ClearSelection2(True)
        assert comp(old).Select4(False, None, False), old
        was = {c.Name2 for c in components(d, top_only=True)}
        assert A.ReplaceComponents2(NEW, "Default", False, 0, True), old
        names[side] = (sorted({c.Name2 for c in components(d, top_only=True)} - was) or [old])[0]
        print(old, "->", names[side], wrong())
    # the seats: from the plate's rear face (x 10) to the sunk one (x 9.15)
    for side, y in (("L", 15), ("R", -15)):
        n = "M6_%s_Seat" % side
        f = feature(d, n)
        q = cast(f.GetDefinition(), "ICoincidentMateFeatureData")
        ents = [cast(e, "IEntity") for e in q.EntitiesToMate]
        k = next(i for i, e in enumerate(ents) if cast(e.GetComponent(), "IComponent2").Name2 == "HandleBowPiece-1")
        bow = comp("HandleBowPiece-1")
        # which outer seat belongs to this screw: the nearer to its place
        T = [float(v) for v in cast(comp(names[side]).Transform2, "IMathTransform").ArrayData]
        B = [float(v) for v in cast(bow.Transform2, "IMathTransform").ArrayData]
        ys = sum((T[9 + j] - B[9 + j]) * B[3 + j] for j in range(3)) * 1e3
        seat = None
        for b in bow.GetBodies3(0)[0]:
            for g in cast(b, "IBody2").GetFaces():
                g = cast(g, "IFace2")
                s = cast(g.GetSurface(), "ISurface")
                if s.IsPlane():
                    p = [v * 1e3 for v in g.GetClosestPointOn(.00915, math.copysign(.0185, ys), 0)[:3]]
                    nrm = s.PlaneParams[:3]
                    if abs(abs(nrm[0]) - 1) < 1e-9 and abs(p[0] - 9.15) < 1e-4 and math.dist(p, (9.15, math.copysign(18.5, ys), 0)) < .1:
                        seat = g
        assert seat is not None, (side, ys)
        ents[k] = seat
        q.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, ents)
        print(n, "screw at y", round(ys, 2), "changed", cast(f, "IFeature").ModifyDefinition(q, d, None), d.EditRebuild3(), wrong())
    out = {}
    for c in ("Folded", "Down"):
        d.ShowConfiguration2(c)
        d.EditRebuild3()
        out[c] = {x.Name2: [round(v, 9) for v in list(cast(x.Transform2, "IMathTransform").ArrayData)[:12]] for x in components(d) if x.GetSuppression2() != 0}
        o = json.load(open(STEP + "/places_his.json"))["A. Handles|" + c]
        print(c, wrong(), len(out[c]), "moved", {k: round(max(abs(p - q) for p, q in zip(v[9:], out[c][k][9:])) * 1e3, 4) for k, v in o.items() if k in out[c] and max(abs(p - q) for p, q in zip(v, out[c][k])) > 1e-6},
              "gone", sorted(set(o) - set(out[c])), "new", {k: [round(v * 1e3, 3) for v in out[c][k][9:]] for k in set(out[c]) - set(o)}, {k: [round(v * 1e3, 3) for v in o[k][9:]] for k in set(o) - set(out[c])})
    d.ShowConfiguration2(cfg0)
    if state.get("asm_save"):
        assert not wrong()
        print(save_verified(d))
json.dump(out, open(STEP + "/places_new.json", "w"))
print("changed in memory", [os.path.basename(x.GetPathName()) for x in docs() if x.GetSaveFlag()])
