"""SolidWorks' own pictures of PX2, handle down: state["pic_root"], state["pic_tag"], state["pic_views"], state["pic_zebra"] -> scratch/cad/pic/<tag>_<view>[_zebra].bmp. Opened read-only in a window, never saved. fast=False.
Views: docs/handles/skin/look.py (camera, aim, angle), drawn without perspective. Zebra: SolidWorks' own command 365 (swCommands_ZebraStripes)."""
T = json.load(open(r"C:/PX2work/wt2/w6/scratch/cad/B_to_PX2.json"))
OUT = r"C:\PX2work\wt2\w4\scratch\cad\pic"
V = {"his": ((-420, 110, -70), (-312, 12, 3), 22), "close": ((-372, 128, -62), (-303, 15, -2), 22), "spot": ((-352, 105, -48), (-300, 16, 0), 13)}
path = state["pic_root"] + r"\Assemblies\PX2.SLDASM"
d = next((x for x in docs() if x.GetPathName().lower() == path.lower()), None) if docs() else None
if d is None:
    d, e, w = swApp.OpenDoc6(path, 2, 3, "", 0, 0)
    d = active_doc()
    print("opened", d.GetPathName(), e, w)
mv = cast(d.ActiveView, "IModelView")
mu = cast(swApp.GetMathUtility(), "IMathUtility")
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
turn = lambda v: [sum(T[i][j] * v[j] for j in range(3)) for i in range(3)]
if state.get("pic_zebra"):
    print("stripes", d.GetZebraStripeData(0.0, 0.0, 0, 0), swApp.RunCommand(365, ""), dialogs())
for n in state["pic_views"]:
    c, f, ang = V[n]
    z = unit(turn([c[i] - f[i] for i in range(3)]))
    x = unit(cross(turn([0, 0, 1]), z))
    y = cross(z, x)
    mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2], 0, 0, 0, 1, 0, 0, 0]))
    g = [(a + T[i][3]) / 1e3 for i, a in enumerate(turn(f))]
    high = 2 * math.dist(c, f) * math.tan(math.radians(ang / 2)) / 1e3          # how much of the bow the picture shows, m
    tr = lambda: [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]
    q = tr()
    mv.Scale2 = mv.Scale2 * (mv.FrameHeight / high) / q[12]
    for _ in range(3):                                                # shift the aim to the middle; TranslateBy takes metres on the screen, its scale is found by trying
        q = tr()
        at = [sum(g[i] * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j] for j in range(3)]
        mv.TranslateBy((mv.FrameWidth / 2 - at[0]) / 4373, (at[1] - mv.FrameHeight / 2) / 4373)
    d.GraphicsRedraw2()
    b = OUT + "\\%s_%s%s.bmp" % (state["pic_tag"], n, "_zebra" if state.get("pic_zebra") else "")
    print(n, "aim on the screen", [round(v) for v in at[:2]], "window", mv.FrameWidth, mv.FrameHeight, d.SaveBMP(b, 1400, round(1400 * mv.FrameHeight / mv.FrameWidth)))
