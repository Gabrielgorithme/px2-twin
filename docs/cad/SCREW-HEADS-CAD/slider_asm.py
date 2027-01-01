"""SCREW-HEADS-CAD, A. Slider after parts.py: M3x25 countersunk from the left into the right plate's thread, the nut out. state["sh_root"], state["sh_save"]. EditRebuild3 only."""
ROOT = state.get("sh_root") or r"C:\PX2work\sw_jobs\SCREW-HEADS-CAD\r1"
CONFIGS = ("Default",)
a = open_doc(ROOT + r"\Assemblies\A. Slider.SLDASM")
activate(a)
LIB = "C:/PX2work/wt2/w2/docs/cad/SCREW-HEADS-CAD/asm_lib.py"
exec(compile(open(LIB, encoding="utf-8").read(), LIB, "exec"), globals())
OUT = {"L": [0.0, 1.0, 0.0]}
was = places()
ref = {c.Name2: c.ReferencedConfiguration for c in components(a, True)}
print("configurations", a.GetConfigurationNames(), "opened", whats_wrong(a))
t0 = time.time()
a.EditRebuild3()
print("rebuilt in", round(time.time() - t0, 1), "s", whats_wrong(a))
print("moved by the rebuild", {n: shift(was[n], p) for n, p in places().items() if shift(was[n], p) > 1e-3})
# 1. the nut goes with its two mates
assert {f.Name for f in mate_feats()} >= {"Concentric20", "Coincident24", "Concentric51", "Coincident22"}
for n in ("Concentric20", "Coincident24"):
    f, = [x for x in mate_feats() if x.Name == n]
    a.ClearSelection2(True)
    assert f.Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
a.ClearSelection2(True)
assert comp(a, "M3 Nut-1").Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), "nut"
a.EditRebuild3()
# 2. the screw
o = world(comp(a, "M3x25-1"), (0, 0, 0))
n0 = {c.Name2 for c in components(a, True)}
swap("M3x25-1", r"Fasteners\M3\M3x25 Countersunk.SLDPRT")
new, = {c.Name2 for c in components(a, True)} - n0
c, h, u = comp(a, new), comp(a, "SliderBody_OutPlateV2-1"), OUT["L"]
_, top, face = plane(h, u)
stand(c, [x + (top / 1e3 - o[1]) * y for x, y in zip(o, u)])
(fh, dh), (fs, ds) = cyl(h, o, 1.6), cyl(c, o, 1.5)
point("Concentric51", "IConcentricMateFeatureData", fh, fs, 0 if sum(x * y for x, y in zip(dh, ds)) > 0 else 1)
point("Coincident22", "ICoincidentMateFeatureData", face, plane(c, u)[2], 0)
# Concentric53 (middle plate to left plate) used the same hole, which is now cut by its own feature
fm, dm = cyl(comp(a, "SliderBody_MidPlateV2-1"), o, 1.6)
point("Concentric53", "IConcentricMateFeatureData", fm, fh, 0 if sum(x * y for x, y in zip(dh, dm)) > 0 else 1)
t0 = time.time()
a.EditRebuild3()
print("last rebuild", round(time.time() - t0, 1), "s, messages", whats_wrong(a))
assert not whats_wrong(a)
now = places()
print("parts", len(now), "moved", {n: shift(was[n], now[n]) for n in now if n in was and max(abs(x - y) for x, y in zip(was[n], now[n])) > 1e-3}, "gone", sorted(set(was) - set(now)), "new", sorted(set(now) - set(was)))
assert {n: r for n, r in ref.items() if n in now} == {c.Name2: c.ReferencedConfiguration for c in components(a, True) if c.Name2 in ref and c.Name2 in now}
print("mates in error", [f.Name for f in mate_feats() if f.GetErrorCode2()[0]])
c, h, r = comp(a, new), comp(a, "SliderBody_OutPlateV2-1"), comp(a, "MirrorSliderBody_OutPlateV2-2")
down = [-v for v in u]
print("head over the left face", round(plane(c, u)[1] - plane(h, u)[1], 4), "tip over the right face", round(plane(c, down)[1] - plane(r, down)[1], 4), "stack", round(plane(h, u)[1] + plane(r, down)[1], 4))
if state.get("sh_save"):
    print(save_verified(a))
    close_own()
