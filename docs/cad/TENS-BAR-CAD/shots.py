"""TENS-BAR-CAD: SolidWorks pictures of the bar on the bow and alone from below. fast=False, nothing else open. state["tb_root"], state["tag"]; read-only, never saved. Colour settings put back."""
assert not docs()
OUT = r"C:\PX2work\sw_jobs\TENS-BAR-CAD\out\shot_%s_%s.bmp"
unit = lambda a: [x / math.sqrt(sum(q * q for q in a)) for x in a]  # noqa: E731
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]  # noqa: E731
KEYS = (C.swColorsBackgroundAppearance, C.swSystemColorsViewportBackground)
KEEP = [swApp.GetUserPreferenceIntegerValue(k) for k in KEYS]


def shoot(d, n, back, upish, at, high):
    """back: from the model to the eye; at (mm) goes to the middle; high: picture height, mm."""
    v, mu = cast(d.ActiveView, "IModelView"), cast(swApp.GetMathUtility(), "IMathUtility")
    v.EnableGraphicsUpdate = True
    d.SetUserPreferenceToggle(C.swViewDisplayHideAllTypes, True)
    z = unit(back)
    x = unit(cross(upish, z))
    y = cross(z, x)
    v.Orientation3 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [c for i in range(3) for c in (x[i], y[i], z[i])] + [0, 0, 0, 1, 0, 0, 0]))
    tr = lambda: [float(q) for q in cast(v.Transform, "IMathTransform").ArrayData]  # noqa: E731
    v.Scale2 = v.Scale2 * (v.FrameHeight / (high / 1e3)) / tr()[12]
    for _ in range(3):
        q = tr()
        p = [sum(at[i] / 1e3 * q[3 * i + j] for i in range(3)) * q[12] + q[9 + j] for j in range(3)]
        v.TranslateBy((v.FrameWidth / 2 - p[0]) / 4373, (p[1] - v.FrameHeight / 2) / 4373)
    d.ClearSelection2(True)
    d.GraphicsRedraw2()
    print(n, d.SaveBMP(OUT % (state["tag"], n), 1400, round(1400 * v.FrameHeight / v.FrameWidth)), v.FrameWidth, v.FrameHeight)


try:
    for k, q in zip(KEYS, (1, 0xF7F4F2)):
        swApp.SetUserPreferenceIntegerValue(k, q)
    A = open_doc(state["tb_root"] + r"\Assemblies\PX2.SLDASM", readonly=True)
    activate(A)
    if A.ConfigurationManager.ActiveConfiguration.Name != "Load":
        A.ShowConfiguration2("Load")
    c = comp("A. Handles-1/Tensioner-1")
    w = lambda p: [q * 1e3 for q in world_point(c, [x / 1e3 for x in p])]  # noqa: E731
    o = w((0, 0, 0))
    dirn = lambda a: [q - r for q, r in zip(w(a), o)]  # noqa: E731
    print(o, c.GetPathName())
    shoot(A, "bow", dirn((.75, .95, .55)), dirn((0, 1, 0)), w((36, -4, 0)), 125)
    P = comp_doc(c)
    activate(P)
    shoot(P, "under", (.35, -1, .3), (-1, 0, 0), (36, -6, 0), 84)
    shoot(P, "top", (.55, 1, .5), (0, 1, 0), (36, -6, 0), 84)
finally:
    for k, q in zip(KEYS, KEEP):
        swApp.SetUserPreferenceIntegerValue(k, q)
    print("colours back", KEEP == [swApp.GetUserPreferenceIntegerValue(k) for k in KEYS])
    swApp.CloseAllDocuments(True)
