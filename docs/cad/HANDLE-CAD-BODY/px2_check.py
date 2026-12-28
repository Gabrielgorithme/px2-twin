"""Reads the saved PX2 in Preload and Load: errors, and every component's place against the untouched file. Saves nothing."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
R = json.load(open(r"C:/PX2work/wt2/w2/scratch/px2_ref_places.json"))
close_own(discard=True)
d = open_doc(ROOT + r"\Assemblies\PX2.SLDASM")
activate(d)
out = {}
with quiet():
    for n in ("Preload", "Load"):
        if n == "Load":
            assert d.ShowConfiguration2(n)
        now = {c.Name2: [round(v, 8) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(d) if c.GetSuppression2() != 0}
        far = {k: round(max(abs(x - y) for x, y in zip(v, now[k])) * 1e3, 4) for k, v in R[n].items() if k in now}
        out[n] = {"moved over 0.001": {k: v for k, v in sorted(far.items(), key=lambda x: -x[1]) if v > 1e-3}, "gone": sorted(set(R[n]) - set(now)), "new": sorted(set(now) - set(R[n])), "errors": [(w["fonction"], w["nom"]) for w in whats_wrong(d)]}
        print(n, out[n])
state["px2_check"] = out
close_own(discard=True)
