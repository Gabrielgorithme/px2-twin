"""SolidWorks' zebra stripes on the skin, before and after, same views: opens stripes/skin_<old|new>.step (together.py), command 365, saves pictures, closes without saving. Run twice per set: first state["st"]="old", state["go"]="open", then "shoot" (the stripes show after the script has returned). fast=False."""
V = {"close": ((-372, 128, -62), (-303, 15, -2), 22), "spot": ((-352, 105, -48), (-300, 16, 0), 13)}
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
if state["go"] == "open":
    r = swApp.LoadFile4(r"C:\PX2work\sw_jobs\HANDLE-SKIN-CAD\stripes\skin_%s.step" % state["st"], "r", None, 0)
    d = active_doc()
    print("display triangles, quality", d.GetTessellationQuality(), d.SetTessellationQuality(100), d.GetTessellationQuality())      # the import's coarse triangles make jagged stripes of their own; 100 is the finest SolidWorks takes (0.044 mm), a few jags stay
    d.ForceRebuild3(False)
    print(d.GetTitle(), d.GetType(), len(bodies(d)), swApp.IsCommandEnabled(365), swApp.RunCommand(365, ""), dialogs())
else:
    d = active_doc()
    mv, mu = cast(d.ActiveView, "IModelView"), cast(swApp.GetMathUtility(), "IMathUtility")
    for n, (c, f, ang) in V.items():
        z = unit([c[i] - f[i] for i in range(3)])
        x = unit(cross([0, 0, 1], z))
        y = cross(z, x)
        mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2], 0, 0, 0, 1, 0, 0, 0]))
        tr = lambda: [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]
        mv.Scale2 = mv.Scale2 * mv.FrameHeight / (2 * math.dist(c, f) * math.tan(math.radians(ang / 2)) / 1e3) / tr()[12]
        for _ in range(3):
            q = tr()
            at = [sum(f[i] / 1e3 * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j] for j in range(3)]
            mv.TranslateBy((mv.FrameWidth / 2 - at[0]) / 4373, (at[1] - mv.FrameHeight / 2) / 4373)
        d.GraphicsRedraw2()
        print(n, [round(v) for v in at], d.SaveBMP(r"C:\PX2work\wt2\w4\scratch\cad\pic\%s_%s_zebra.bmp" % (state["st"], n), 1400, round(1400 * mv.FrameHeight / mv.FrameWidth)))
    swApp.CloseAllDocuments(True)
