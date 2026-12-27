"""PX2: the shape of every part of the bow near the handle's way, as SolidWorks draws it (triangles, part's own frame, mm), and its place, in Preload and in Load -> scratch/clr. Saves nothing."""
import numpy as np
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
OUT = r"C:/PX2work/wt2/w2/scratch/clr/"
LO, HI = (-480, -50, -190), (-190, 50, 90)
t0, done, res = time.time(), {}, {}
d = activate(open_doc(ASMS + r"\PX2.SLDASM"))
cm = cast(d.ConfigurationManager, "IConfigurationManager")
with quiet():
    for n in ("Load", "Preload"):
        if cast(cm.ActiveConfiguration, "IConfiguration").Name != n:
            d.ShowConfiguration2(n)
        res[n] = {"handles": [round(v, 9) for v in cast(comp("A. Handles-1").Transform2, "IMathTransform").ArrayData[:12]], "parts": {}}
        for c in components(d):
            if c.GetSuppression2() == 0 or c.Name2.endswith("/HandleStock-1") or not c.GetPathName().lower().endswith(".sldprt"):
                continue
            b = c.GetBox(False, False)
            if not c.Name2.startswith("A. Arm-1/") and (not b or any(b[k] * 1e3 > HI[k] or b[k + 3] * 1e3 < LO[k] for k in range(3))):
                continue
            f = os.path.splitext(os.path.basename(c.GetPathName()))[0] + "@" + c.ReferencedConfiguration
            res[n]["parts"][c.Name2] = {"mesh": f, "place": [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]]}
            if f in done:
                continue
            tri = []
            for q in c.GetBodies3(0)[0] or []:                       # the component's own bodies: its configuration, not the one the file shows
                for s in cast(q, "IBody2").GetFaces():
                    tri.append(np.array(cast(s, "IFace2").GetTessTriangles(True) or [], float).reshape(-1, 3, 3) * 1e3)
            done[f] = np.concatenate(tri)
            np.save(OUT + "m_" + re.sub(r"[^\w.@-]", "_", f) + ".npy", done[f])
        print("%.0f s" % (time.time() - t0), n, len(res[n]["parts"]), "parts,", len(done), "shapes")
json.dump(res, open(OUT + "bow.json", "w"))
swApp.CloseDoc(d.GetTitle())
print("open:", [x.GetTitle() for x in docs()])
