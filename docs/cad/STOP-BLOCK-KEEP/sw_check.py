# STOP-BLOCK-KEEP: gaps of the block with its clip in A. Slider, over the trigger's and the sear's travel (sw_run_script).
# The parts are turned in memory (Transform2), put back, never saved. pull and open in degrees, + as on the bow.
A = cast(swApp.ActiveDoc, "IModelDoc2")
assert A.GetTitle().startswith("A. Slider"), A.GetTitle()
C_ = {c.Name2: c for c in cast(A, "IAssemblyDoc").GetComponents(False) if c.GetSuppression2() == 2}
B = "StopBlock98A-1"
TRIG = ["TriggerLeft-1", "TriggerRight-1", "TriggerReleaseBlock-1", "TriggerBlockDowel-1"]
SEAR = [n for n in C_ if n.startswith(("Sear-", "SearRoller-", "SearRollerAxle-", "SearNeedle-", "M2 Washer-"))]
PT, PS = (-348.3272, 6.0), (-327.8732, 9.5901)
mu = cast(swApp.GetMathUtility(), "IMathUtility")
home = {n: [float(v) for v in C_[n].Transform2.ArrayData] for n in TRIG + SEAR}


def place(n, data):
    C_[n].Transform2 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)), "IMathTransform")


def turn(n, piv, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    px, pz = piv[0] / 1e3, piv[1] / 1e3
    m = [c, 0, s, 0, 1, 0, -s, 0, c, px - px * c + pz * s, 0, pz - px * s - pz * c, 1, 0, 0, 0]
    T = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, home[n]))
    M = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, m))
    C_[n].Transform2 = cast(cast(T, "IMathTransform").Multiply(M), "IMathTransform")


out = {"block_file": C_[B].GetPathName(), "whats_wrong": str(whats_wrong(A))[:300], "drawn": clearances(A, B, pad_mm=4.0, limit=40)}
try:
    out["trigger_pull"] = {}
    for deg in (-1.1, 0, 5, 10, 15, 21.75):
        for n in TRIG:
            turn(n, PT, -deg)
        out["trigger_pull"][str(deg)] = {n: clearance(A, B, n) for n in TRIG[:2]}
    for n in TRIG:
        place(n, home[n])
    out["sear_open"] = {}
    for deg in (-5, 0, 10, 20, 30, 33):
        for n in SEAR:
            turn(n, PS, deg)
        out["sear_open"][str(deg)] = {n: clearance(A, B, n) for n in ("Sear-1", "SearRoller-1")}
finally:
    for n in home:
        place(n, home[n])
out["restored_max_diff"] = max(abs(x - y) for n in home for x, y in zip(home[n], C_[n].Transform2.ArrayData))
result = out
