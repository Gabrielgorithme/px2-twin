"""TENS-TIP-CONFIG: SolidWorks pictures of the bow with each of the three bars, same view. PX2 read-only, never saved. Needs OUT (folder); nothing else open."""
A = [x for x in docs() if x.GetTitle().startswith("PX2")]
A = A[0] if A else open_doc(r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM", readonly=True)
activate(A)
if A.ConfigurationManager.ActiveConfiguration.Name != "Load":
    A.ShowConfiguration2("Load")
h = comp("A. Handles-1")
if h.ReferencedConfiguration != "Down":
    h.ReferencedConfiguration = "Down"
v = cast(A.ActiveView, "IModelView")
v.EnableGraphicsUpdate = True
unit = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]  # noqa: E731
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]  # noqa: E731
back = unit(CAM)
right = unit(cross([0, 0, 1], back))
up = cross(back, right)
R = [c for i in range(3) for c in (right[i], up[i], back[i])]
mu = cast(swApp.GetMathUtility(), "IMathUtility")
if not globals().get("DARK"):                                     # light background, put back at the end
    keep = [swApp.GetUserPreferenceIntegerValue(k) for k in (C.swColorsBackgroundAppearance, C.swSystemColorsViewportBackground)]
    swApp.SetUserPreferenceIntegerValue(C.swColorsBackgroundAppearance, 1)
    swApp.SetUserPreferenceIntegerValue(C.swSystemColorsViewportBackground, 0xF2EEEC)
for tip, n in (("Default", "today"), ("Tip B clean", "clean"), ("Tip B Fusion", "fusion")):
    comp("A. Handles-1/Tensioner-1").ReferencedConfiguration = tip
    A.EditRebuild3()
    A.ClearSelection2(True)
    v.Orientation3 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, R + [0, 0, 0, 1, 0, 0, 0])), "IMathTransform")
    v.Scale2 = SCALE
    c = [q / 1e3 for q in AT]
    v.Translation3 = cast(mu.CreateVector(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [-SCALE * sum(x * y for x, y in zip(c, e)) for e in (right, up)] + [0])), "IMathVector")
    print(tip, A.SaveBMP(OUT + "/" + n + ".bmp", 1400, 1000))
comp("A. Handles-1/Tensioner-1").ReferencedConfiguration = "Default"
if not globals().get("DARK"):
    for k, q in zip((C.swColorsBackgroundAppearance, C.swSystemColorsViewportBackground), keep):
        swApp.SetUserPreferenceIntegerValue(k, q)
    print("background back", keep, [swApp.GetUserPreferenceIntegerValue(k) for k in (C.swColorsBackgroundAppearance, C.swSystemColorsViewportBackground)])
