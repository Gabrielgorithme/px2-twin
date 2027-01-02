"""TENS-BAR-CAD: SolidWorks' own zebra stripes (command 365) on the saved bar. fast=False. Run twice: state["go"] = "open", then "shoot" (the stripes show only after the script has returned). state["tb_root"]; pictures to sw_jobs. Never saved."""
V = {"top": ((-.35, 1, .55), (48, 0, 22), 62), "tip": ((.55, .8, .6), (55, -5, 38), 30), "under": ((.35, -1, .45), (45, -8, 22), 66), "bridge": ((.25, 1, .25), (38, 0, 0), 32), "whole": ((.6, .75, .5), (32, -5, 0), 112)}
OUT = r"C:\PX2work\sw_jobs\TENS-BAR-CAD\out\%s_%s.bmp"
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]  # noqa: E731
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]  # noqa: E731
if state["go"] == "open":
    d = swApp.OpenDoc6(state["tb_root"] + r"\Components\Tensioner.SLDPRT", 1, 2, "", 0, 0)[0]
    d = active_doc()
    print(d.GetTitle(), d.Visible, d.GetTessellationQuality(), d.SetTessellationQuality(100))
    if state.get("zebra", True):
        print(swApp.IsCommandEnabled(365), swApp.RunCommand(365, ""), dialogs())
else:
    d = active_doc()
    mv, mu = cast(d.ActiveView, "IModelView"), cast(swApp.GetMathUtility(), "IMathUtility")
    for n, (z, f, high) in V.items():
        z = unit(z)
        x = unit(cross([0, 1, 0], z))
        y = cross(z, x)
        mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2], 0, 0, 0, 1, 0, 0, 0]))
        tr = lambda: [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]  # noqa: E731
        mv.Scale2 = mv.Scale2 * (mv.FrameHeight / (high / 1e3)) / tr()[12]
        for _ in range(3):
            q = tr()
            at = [sum(f[i] / 1e3 * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j] for j in range(3)]
            mv.TranslateBy((mv.FrameWidth / 2 - at[0]) / 4373, (at[1] - mv.FrameHeight / 2) / 4373)
        d.GraphicsRedraw2()
        print(n, [round(v) for v in at[:2]], d.SaveBMP(OUT % (state["tag"], n), 1400, round(1400 * mv.FrameHeight / mv.FrameWidth)))
