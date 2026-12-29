"""CARRIAGE-TAPE-CAD step 2: gaps of the carriage in PX2 (configuration Load), old CAD or new. Runs inside SolidWorks; nothing saved.
state["gap_root"]: CAD folder, state["gap_out"]: json. Both plates, the spacer and its screw are posed by Transform2 on the carriage's own path (as sw_sweep.py
of PLATE-ROUNDS-CAD): 30 folding poses, also with the carriage pushed 0.10 to each side, and 10 cocking poses. Each: smallest distance to every nearby part."""
swApp.CloseAllDocuments(True)
A = open_doc(state["gap_root"] + r"\Assemblies\PX2.SLDASM", readonly=True); activate(A)
if A.ConfigurationManager.ActiveConfiguration.Name != "Load": A.ShowConfiguration2("Load"); A.EditRebuild3()
CS = {c.Name2: c for c in components(A) if c.GetSuppression2() in (1, 2, 3)}
RIDE = re.compile(r"PlateSlider|SliderSpacer|M2\.5x16|Oblong|5x33|3x7\.5|3x33|3x27|PlateArm|PlateMidarm|ArmSpacer|String|Cable|Bolt(?!Guide)|Load\d|Preload|A\. Arm", re.I)
S = "A. Slider-1/"
MOV = [S + n for n in ("PlateSliderV3-4", "PlateSliderV3_M-2", "SliderSpacer-1", "M2.5x16-1")]
box = lambda n: [v * 1e3 for v in CS[n].GetBox(False, False) or [9] * 6]
FIX = []
for n, c in CS.items():
    if RIDE.search(n.split("/")[-1]) or c.GetPathName().lower().endswith(".sldasm"): continue
    b = box(n)
    if b[4] > -11 and b[1] < 11 and b[2] < 31 and b[5] > -12 and b[3] > -230 and b[0] < 25: FIX.append((n, b))
# parts that move with the lever: do any lie in the layers the plate grew into?
BAND = []
for n, c in CS.items():
    if n in MOV or c.GetPathName().lower().endswith(".sldasm"): continue
    b = box(n)
    for lo, hi in ((7.75, 8.1), (10.0, 10.1)):
        for s in (1, -1):
            a, z = sorted((s * lo, s * hi))
            if b[1] < z - .01 and b[4] > a + .01 and b[2] < 35 and b[5] > -20: BAND.append((n, "%+.2f to %+.2f" % (s * lo, s * hi), [round(b[1], 2), round(b[4], 2)]))
PITCH, PHI0 = 22.8254, 104.0001
def at(fx, fz):
    rx = fx - math.sqrt(PITCH ** 2 - (fz - 6.0) ** 2); return rx, math.atan2(fz - 6.0, fx - rx)
arc = lambda p: at(-15.2097 + 17 * math.sin(math.radians(p)), 17 * math.cos(math.radians(p)))
r0, a0 = arc(PHI0); _, au = arc(0.0)
mu = cast(swApp.GetMathUtility(), "IMathUtility")
tr = lambda m: cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, m)), "IMathTransform")
home = {n: [float(v) for v in CS[n].Transform2.ArrayData] for n in MOV}
def pose(rx, a, dy=0.0):
    da = a - a0; c, s = math.cos(da), math.sin(da)
    X0, Z0 = r0 / 1e3, 6e-3
    M = tr([c, 0, s, 0, 1, 0, -s, 0, c, rx / 1e3 - X0 * c + Z0 * s, dy / 1e3, Z0 - X0 * s - Z0 * c, 1, 0, 0, 0])
    for n in MOV: CS[n].Transform2 = cast(tr(home[n]).Multiply(M), "IMathTransform")
fold = [("fold %.1f" % p, *arc(p)) for p in list(range(0, 80, 5)) + list(range(80, 104, 2)) + [PHI0, 104.1]]
up = [("upright x %.1f" % x, x, au) for x in (-39.85, -60, -80, -100, -120, -140, -160, -180.84, -183.02, -183.52)]
P = [(*p, 0.0) for p in fold + up] + [(p[0] + " dy%+.2f" % s, p[1], p[2], s) for s in (0.10, -0.10) for p in fold[14:]]
if state.get("gap_old"): P = P[:len(fold) + len(up)]
worst, touch, t0 = {}, [], time.time()
try:
    for lab, rx, a, dy in P:
        t1 = time.time(); pose(rx, a, dy)
        grp = ("cocking" if "upright" in lab else "folding") + (" pushed 0.10" if dy else "")
        for n in MOV:
            b = box(n)
            for k, q in FIX:
                if all(b[i] - 1.2 < q[i + 3] and q[i] - 1.2 < b[i + 3] for i in range(3)):
                    r = clearance(A, n, k); v = 0.0 if r["interferes"] else r["distance_mm"]
                    key = grp + " | " + n.split("/")[-1] + " | " + k.split("/")[-1]
                    if key not in worst or v < worst[key][0]: worst[key] = [round(v, 4), lab]
                    if v < 1e-4: touch.append([lab, n.split("/")[-1], k.split("/")[-1]])
        if time.time() - t1 > 60: print("slow pose", lab); break
finally:
    for n in MOV: CS[n].Transform2 = tr(home[n])
out = {"root": state["gap_root"], "label": "simulated (CAD solids, SolidWorks)", "worst_mm": worst, "touch": touch, "band": BAND, "poses": len(P), "seconds": round(time.time() - t0)}
json.dump(out, open(state["gap_out"], "w"), indent=1)
for k, v in sorted(worst.items(), key=lambda t: t[1][0]):
    if v[0] < 1.0: print(k, v)
print("touch", len(touch), touch[:6], "seconds", out["seconds"]); print("band", BAND)
swApp.CloseAllDocuments(True)
