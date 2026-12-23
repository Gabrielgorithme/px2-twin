# PLATE-ROUNDS-CAD: stow arc and cocking travel in SolidWorks (sw_run_script(path=...); PX2 open, Load, both edited parts loaded).
# The right plate and its screw are posed by Transform2 (no re-solve, never saved here) along the carriage's CAD path (as CAD-STOW /
# room.py): front pin on the R17 arc about B(-15.2097, 0), rear pin on z 6.0. At each pose: every nearby part not riding
# on the carriage, by the smallest distance (IModelDoc2.ClosestDistance, 0 = touching or overlapping; no interference session, which
# has crashed SolidWorks). The lane passes 0.10 mm beside the liner's face, so the in-plane gaps at the round are in room_saved.py.
A = open_doc("C:/Users/gabri/OneDrive/PX2/Assemblies/PX2.SLDASM"); activate(A)
assert A.ConfigurationManager.ActiveConfiguration.Name == "Load"
CS = {c.Name2: c for c in components(A) if c.GetSuppression2() in (1, 2, 3)}
RIDE = re.compile(r"PlateSlider|SliderSpacer|M2\.5x16|Oblong|5x33|3x7\.5|3x33|3x27|PlateArm|PlateMidarm|String|Cable|Bolt|Spacer-|M3 4mm|Load\d|Preload", re.I)
MOV = ["A. Slider-1/PlateSliderV3_M-2", "A. Slider-1/M2.5x16-1"]
def boxes(n): 
    b = CS[n].GetBox(False, False); return [v * 1e3 for v in b] if b else None
FIX = []
for n, c in CS.items():
    if RIDE.search(n.split("/")[-1]) and "FrontSpacer" not in n: continue
    if c.GetPathName().lower().endswith(".sldasm"): continue
    b = boxes(n)
    if b and b[1] < -3.0 and b[2] < 31 and b[5] > -12: FIX.append((n, b))
PITCH, PHI0 = 22.8254, 104.0001
def at(fx, fz):
    rx = fx - math.sqrt(PITCH ** 2 - (fz - 6.0) ** 2); return rx, math.atan2(fz - 6.0, fx - rx)
arc = lambda p: at(-15.2097 + 17 * math.sin(math.radians(p)), 17 * math.cos(math.radians(p)))
r0, a0 = arc(PHI0); _, au = arc(0.0)
mu = cast(swApp.GetMathUtility(), "IMathUtility")
home = {n: [float(v) for v in CS[n].Transform2.ArrayData] for n in MOV}
def pose(rx, a):
    da = a - a0; c, s = math.cos(da), math.sin(da)            # turn in (x, z) about the rear pin (row vectors)
    X0, Z0 = r0 / 1e3, 6e-3
    m = [c, 0, s, 0, 1, 0, -s, 0, c, rx / 1e3 - X0 * c + Z0 * s, 0, Z0 - X0 * s - Z0 * c, 1, 0, 0, 0]
    M = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, m))
    for n in MOV:
        T = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, home[n]))
        CS[n].Transform2 = cast(cast(T, "IMathTransform").Multiply(M), "IMathTransform")
P = state.get("poses") or ([("stow %.1f" % p, *arc(p)) for p in list(range(0, 80, 5)) + list(range(80, 104, 2)) + [PHI0, 104.1]] +
     [("upright x %.1f" % x, x, au) for x in (-39.85, -60, -80, -100, -120, -140, -160, -180.84, -183.02, -183.52)])
rows, t0 = [], time.time()
try:
    for lab, rx, a in P:
        pose(rx, a); hit, gaps = [], {}
        for n in MOV:
            b = boxes(n); near = [k for k, q in FIX if all(b[i] - .5 < q[i + 3] and q[i] - .5 < b[i + 3] for i in range(3))]
            for k in near:
                q = clearance(A, n, k)
                if q["interferes"] or q["distance_mm"] < 1e-4: hit.append([n, k, q["distance_mm"]])
                gaps[k.split("/")[-1]] = min(gaps.get(k.split("/")[-1], 9e9), round(q["distance_mm"], 4))
        rows.append({"pose": lab, "touch_or_overlap": hit, "gap_mm": gaps})
finally:
    for n in MOV: CS[n].Transform2 = cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, home[n])), "IMathTransform")
back = max(abs(x - y) for n in MOV for x, y in zip(home[n], CS[n].Transform2.ArrayData))
result = {"rows": rows, "restored_max_diff": back, "fixed_checked": [n for n, _ in FIX], "seconds": round(time.time() - t0)}
json.dump(result, open(state["sweep_out"], "w"), indent=1, default=str)
