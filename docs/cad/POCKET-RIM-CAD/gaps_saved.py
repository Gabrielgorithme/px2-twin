"""POCKET-RIM-CAD: carriage plate to inner plate on his saved files, PX2 opened read-only in Load, every 0.5 degrees over the last 9 and at the tooth's own
tight places, centred and pushed 0.10 each way; plus the sideways room of what else stands near the notch. Nothing saved. Runs inside SolidWorks."""
swApp.CloseAllDocuments(True)
A = open_doc(r"C:\Users\gabri\OneDrive\PX2\Assemblies\PX2.SLDASM", readonly=True); activate(A)
if A.ConfigurationManager.ActiveConfiguration.Name != "Load": A.ShowConfiguration2("Load"); A.EditRebuild3()
S = "A. Slider-1/"; CS = {c.Name2: c for c in components(A)}
PAIR = [(S + "PlateSliderV3-4", S + "SliderBody_MidPlateV2-1"), (S + "PlateSliderV3_M-2", S + "MirrorSliderBody_MidPlateV2-2")]
mu = cast(swApp.GetMathUtility(), "IMathUtility"); tr = lambda m: cast(mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, m)), "IMathTransform")
def at(fx, fz): rx = fx - math.sqrt(22.8254 ** 2 - (fz - 6) ** 2); return rx, math.atan2(fz - 6, fx - rx)
arc = lambda p: at(-15.2097 + 17 * math.sin(math.radians(p)), 17 * math.cos(math.radians(p)))
r0, a0 = arc(104.0001); home = {n: [float(v) for v in CS[n].Transform2.ArrayData] for n, _ in PAIR}; rows = []
def pm(p, dy):
    rx, a = arc(p); c, s = math.cos(a - a0), math.sin(a - a0); X0, Z0 = r0 / 1e3, 6e-3
    return tr([c, 0, s, 0, 1, 0, -s, 0, c, rx / 1e3 - X0 * c + Z0 * s, dy / 1e3, Z0 - X0 * s - Z0 * c, 1, 0, 0, 0])
try:
    for p in [35, 55, 62, 72, 86] + [95 + .5 * i for i in range(18)] + [104.0001, 104.1]:
        for dy in (0, .1, -.1):
            for n, k in PAIR:
                CS[n].Transform2 = cast(tr(home[n]).Multiply(pm(p, dy)), "IMathTransform"); r = clearance(A, n, k)
                rows.append(dict(fold=p, push=dy, plate=n.split("/")[-1], mm=0.0 if r["interferes"] else r["distance_mm"], on_inner_plate=[round(v, 2) for v in r["point_b_mm"]]))
finally:
    for n in home: CS[n].Transform2 = tr(home[n])
# what stands within 1 mm of the moved wall (frame B x 5.0-7.7, z 11-17), read as distance to the right inner plate
near = {}
for n, c in CS.items():
    if c.GetSuppression2() == 0 or c.GetPathName().lower().endswith(".sldasm") or n in home or "MidPlateV2" in n: continue
    b = [v * 1e3 for v in (c.GetBox(False, False) or [9] * 6)]
    if b[0] < 8.5 and b[3] > 4 and b[2] < 18 and b[5] > 10.5 and b[1] < 7.6 and b[4] > -7.6:
        near[n] = [round(v, 2) for v in b]
json.dump(dict(label="simulated (CAD solids, SolidWorks), his saved files, mm", rows=rows, boxes_near_the_moved_wall=near), open(r"C:\PX2work\wt2\w5\docs\cad\POCKET-RIM-CAD\gaps_saved.json", "w", newline="\n"), indent=1)
for r in sorted(rows, key=lambda r: r["mm"])[:14]: print(r)
for dy in (0, .1, -.1): print("right, end of the fold, push", dy, [(r["fold"], r["mm"], r["on_inner_plate"]) for r in rows if r["push"] == dy and "_M" in r["plate"]][-3:])
print("near", near)
swApp.CloseAllDocuments(True)
