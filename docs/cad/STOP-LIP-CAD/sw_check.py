# STOP-LIP-CAD: the block with its lip in A. Slider, sear turned over its travel (sw_run_script). Turned in memory, put back, never saved.
A = open_doc(r"C:\Users\gabri\OneDrive\PX2\Assemblies\A. Slider.SLDASM")
activate(A)
B, BAR = "StopBlock98A-1", "BackerFlatHSS2x4-1"
C_ = {c.Name2: c for c in cast(A, "IAssemblyDoc").GetComponents(False) if c.GetSuppression2() == 2}
SEAR = [n for n in C_ if n.startswith(("Sear-", "SearRoller-", "SearRollerAxle-", "SearNeedle-", "M2 Washer-"))]
PS = (-327.8732, 9.5901)
mu = cast(swApp.GetMathUtility(), "IMathUtility")
home = {n: [float(v) for v in C_[n].Transform2.ArrayData] for n in SEAR}


def xf(data):
    return cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)), "IMathTransform")


def turn(n, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    px, pz = PS[0] / 1e3, PS[1] / 1e3
    m = [c, 0, s, 0, 1, 0, -s, 0, c, px - px * c + pz * s, 0, pz - px * s - pz * c, 1, 0, 0, 0]
    C_[n].Transform2 = cast(xf(home[n]).Multiply(xf(m)), "IMathTransform")


out = {"block_volume_mm3": mass(C_[B])["volume_mm3"], "whats_wrong": str(whats_wrong(A))[:300], "drawn": clearances(A, B, pad_mm=4.0, limit=40)}
try:
    out["sear_open"] = {}
    for deg in (-6, -5, -4, -3, -2, -1, 0, 2, 5, 10, 20, 30, 33):
        for n in SEAR:
            turn(n, deg)
        out["sear_open"][str(deg)] = {n: clearance(A, B, n).get("distance_mm") for n in ("Sear-1", "SearRoller-1")}
finally:
    for n in home:
        C_[n].Transform2 = xf(home[n])
out["restored_max_diff"] = max(abs(x - y) for n in home for x, y in zip(home[n], C_[n].Transform2.ArrayData))
out["overlap"] = interference(A, B)
result = out
