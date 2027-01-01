"""SolidWorks pictures of the handle's rear from the approved views and the front -> scratch/cad/pic/<tag>_<view>.bmp. state["pic_root"], state["pic_tag"]. Opens PX2 (state["pic_cfg"]), sets the view, saves the picture, saves no CAD."""
T = json.load(open(r"C:/PX2work/wt2/w6/scratch/cad/B_to_PX2.json"))
OUT_P = r"C:\PX2work\wt2\w6\scratch\cad\pic"
os.makedirs(OUT_P, exist_ok=True)
d = open_doc(state["pic_root"] + r"\Assemblies\PX2.SLDASM", readonly=True)
show(d)
# camera place and target in frame B (docs/handles/rear/view.py), then how much of the bow the picture shows, mm high
V = {"his": ((-420, 110, -70), (-312, 12, 3), 60), "close": ((-372, 128, -62), (-303, 15, -2), 44), "front": ((-130, 45, -30), (-262, 0, -3), 40), "corner": ((-330, 25, -130), (-312, 9, -5), 34)}
mv = cast(d.ActiveView, "IModelView")
mu = cast(swApp.GetMathUtility(), "IMathUtility")
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
turn = lambda v: [sum(T[i][j] * v[j] for j in range(3)) for i in range(3)]
put = lambda p: [(a + T[i][3]) / 1e3 for i, a in enumerate(turn(p))]
n = state["pic_view"]
c, f, h = V[n]
z = unit(turn([c[i] - f[i] for i in range(3)]))
x = unit(cross(turn([0, 0, 1]), z))
y = cross(z, x)
R = [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]]
mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [*R, 0, 0, 0, 1, 0, 0, 0]))
g = put(f)
rx = (x, y, z)
w = [sum(a[i] * g[i] for i in range(3)) for a in rx]
r = h / 2e3
# fit one part, then scale and shift so the target stands in the middle
d.ClearSelection2(True)
part = next(c for c in components(d) if c.Name2.split("/")[-1].startswith("HandleBowPiece-"))
part.Select4(False, None, False)
d.ViewZoomToSelection()
d.ClearSelection2(True)
q = [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]   # model -> screen pixels
mv.Scale2 = mv.Scale2 * state.get("pic_zoom", {}).get(n, .6)
q = [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]
at = [(sum(g[i] * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j]) for j in range(3)]
if not state.get("pic_noshift"):
    mv.TranslateBy((mv.FrameWidth / 2 - at[0]) * state.get("pic_px", 1 / 3779.5), (at[1] - mv.FrameHeight / 2) * state.get("pic_px", 1 / 3779.5))
    q = [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]
    at = [(sum(g[i] * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j]) for j in range(3)]
print([round(v, 3) for v in cast(mv.Orientation3, "IMathTransform").ArrayData][:9], [round(v, 3) for v in R], "scale", mv.Scale2, "target on the screen", at, "window", mv.FrameWidth, mv.FrameHeight)
d.GraphicsRedraw2()
print(n, "saved", d.SaveBMP(OUT_P + "\\%s_%s.bmp" % (state["pic_tag"], n), 1000, 780))
