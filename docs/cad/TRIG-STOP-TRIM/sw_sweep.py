# TRIG-STOP-TRIM: SolidWorks interference over the trigger swing (run with sw_run_script(path=...); A. Slider open and active).
# Turns components by Transform2, no re-solve, puts them back and never saves. phi = trigger angle from rest (deg, pull +).
A = cast(swApp.ActiveDoc, "IModelDoc2")
assert A.GetTitle().startswith("A. Slider"), A.GetTitle()
C_ = {c.Name2: c for c in cast(A, "IAssemblyDoc").GetComponents(False) if c.GetSuppression2() == 2}
TRIG = ["TriggerLeft-1", "TriggerRight-1", "TriggerReleaseBlock-1", "TriggerBlockDowel-1", "M3x4-1", "M3x6-1"]
SLIDES = ["TriggerPlunger-1", "TriggerSpring-1"]        # slide back in the channel on the bench
SEAR = [n for n in C_ if n.startswith(("Sear-", "SearRoller-", "SearRollerAxle-", "SearNeedle-", "M2 Washer-"))]
SPRING = ["SearSpring-1"]                               # its leg follows the sear; not modelled as moving
FIXED = [n for n in C_ if n not in TRIG + SLIDES + SEAR + SPRING]
PT, PS = (-348.3272, 6.0), (-327.8732, 9.5901)          # trigger and sear pivots, A. Slider frame (mm)
mu = cast(swApp.GetMathUtility(), "IMathUtility")
home = {n: [float(v) for v in C_[n].Transform2.ArrayData] for n in TRIG + SEAR}


def turn(n, piv, deg):                                  # deg > 0: counter-clockwise seen in (x, z)
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    px, pz = piv[0] / 1e3, piv[1] / 1e3
    # row vectors: x' = x c - z s, z' = x s + z c
    m = [c, 0, s, 0, 1, 0, -s, 0, c, px - px * c + pz * s, 0, pz - px * s - pz * c, 1, 0, 0, 0]
    T = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, home[n]))
    M = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, m))
    C_[n].Transform2 = cast(cast(T, "IMathTransform").Multiply(M), "IMathTransform")


def hits(movers, others):
    out = []
    for a in movers:
        for h in interference(A, a, others=others, pad_mm=0.5)["hits"]:
            if a in (h["a"], h["b"]):               # the call also lists pairs of `others` between themselves
                out.append([h["a"], h["b"], round(h["volume_mm3"], 5)])
    return out


rows, t0 = [], time.time()
try:
    for phi in PHIS if "PHIS" in globals() else (0.0, 4.0, 8.0, 12.0, 16.0, 19.0, 20.7, 21.2, 21.7, 21.9):
        for n in TRIG:
            turn(n, PT, -phi)
        rows.append({"phi": phi, "sear_open": None, "hits": hits(TRIG, FIXED)})
        print(rows[-1], round(time.time() - t0))
    for n in TRIG:
        turn(n, PT, -21.7)
    for a in (5, 10, 15, 20, 25, 30, 35, 40, 45):
        for n in SEAR:
            turn(n, PS, a)
        rows.append({"phi": 21.7, "sear_open": a, "hits": hits(TRIG, SEAR),
                     "roller_at": [round(v * 1000, 3) for v in list(C_["SearRoller-1"].Transform2.ArrayData)[9:12]]})
        print(rows[-1], round(time.time() - t0))
finally:
    for n in home:
        C_[n].Transform2 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, home[n])), "IMathTransform")
back = max(abs(x - y) for n in home for x, y in zip(home[n], C_[n].Transform2.ArrayData))
result = {"rows": rows, "restored_max_diff": back, "fixed": len(FIXED), "sear_group": SEAR}
