"""SolidWorks' own pictures of PX2, limb holders and front of the body: state["pic_root"], state["pic_tag"] -> C:/PX2work/sw_jobs/SCREW-HEADS-CAD/pic/<tag>_<view>.bmp. Opened in a window, never saved. fast=False."""
OUT = r"C:\PX2work\sw_jobs\SCREW-HEADS-CAD\pic"
os.makedirs(OUT, exist_ok=True)
swApp.OpenDoc6(state["pic_root"] + r"\Assemblies\PX2.SLDASM", 2, 1, "", 0, 0)
d = active_doc()
print(d.GetPathName())
mv, mu = cast(d.ActiveView, "IModelView"), cast(swApp.GetMathUtility(), "IMathUtility")
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def at_(n, p=(0, 0, 0), vec=False):
    t = cast(comp(d, n).Transform2, "IMathTransform").ArrayData
    return [sum(p[i] * t[3 * i + k] for i in range(3)) + (0 if vec else t[9 + k]) for k in range(3)]


add = lambda *v: [sum(x) for x in zip(*v)]
mul = lambda k, v: [k * x for x in v]
V = {}
up = unit(at_("A. Riser-1/RearLimbHolder-1", (0, 0, -1), True))             # the bow's height
for tag, f, r, s in (("left", "FrontLimbHolder-1", "RearLimbHolder-1", 1), ("right", "FrontLimbHolder-2", "RearLimbHolder-3", 1)):
    o = at_("A. Riser-1/" + f, (0, 0, -1), True)
    V[tag] = (add(o, mul(0.55, up)), mul(0.5, add(at_("A. Riser-1/" + f), at_("A. Riser-1/" + r))), 0.095)
o = at_("A. Slider-1/SliderBody_OutPlateV2-1", (0, 0, -1), True)
fwd = at_("A. Slider-1/SliderBody_OutPlateV2-1", (0, 1, 0), True)
V["body"] = (add(o, mul(0.25, fwd), mul(0.35, up)), at_("A. Slider-1/SliderBody_OutPlateV2-1", (-0.018, 0.2462, 0)), 0.03)
V["whole"] = (up, at_("A. Riser-1/FrontLimbHolder-1"), 0.6)
T = lambda: [float(v) for v in cast(mv.Transform, "IMathTransform").ArrayData]
for n, (look, g, high) in V.items():
    z = unit(look)
    hint = up if n != "whole" else fwd
    x = unit(cross(hint, z))
    y = cross(z, x)
    mv.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2], 0, 0, 0, 1, 0, 0, 0]))
    mv.Scale2 = mv.Scale2 * (mv.FrameHeight / high) / T()[12]
    for _ in range(4):
        q = T()
        a = [sum(g[i] * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j] for j in range(3)]
        mv.TranslateBy((mv.FrameWidth / 2 - a[0]) / 4373, (a[1] - mv.FrameHeight / 2) / 4373)
    d.GraphicsRedraw2()
    print(n, [round(v) for v in a[:2]], mv.FrameWidth, mv.FrameHeight, d.SaveBMP(OUT + "\\%s_%s.bmp" % (state["pic_tag"], n), 1400, round(1400 * mv.FrameHeight / mv.FrameWidth)))
print("drawn", len(cast(d, "IAssemblyDoc").GetVisibleComponentsInView() or ()))
swApp.CloseDoc(d.GetTitle())
close_own(discard=True)
for x in docs():                                                            # a master opened by its derived part keeps a window of its own
    if x.Visible and not x.GetSaveFlag():
        swApp.CloseDoc(x.GetTitle())
print("left open", [x.GetTitle() for x in docs()])
