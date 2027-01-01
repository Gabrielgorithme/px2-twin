"""SCREW-HEADS-CAD, A. Riser after parts.py: new screws in the limb holders, pins flush, cushions as fitted. state["sh_root"], state["sh_save"].
The left pair's seeds M4x10-2 and M4x8-1 are replaced by hand; pattern and mirror copies follow or are replaced one by one. The mirrors are never edited. EditRebuild3 only."""
ROOT = state.get("sh_root") or r"C:\PX2work\sw_jobs\SCREW-HEADS-CAD\r1"
CONFIGS = ("Preload", "Load")
a = open_doc(ROOT + r"\Assemblies\A. Riser.SLDASM")
activate(a)
LIB = "C:/PX2work/wt2/w2/docs/cad/SCREW-HEADS-CAD/asm_lib.py"
exec(compile(open(LIB, encoding="utf-8").read(), LIB, "exec"), globals())
FIRST = act()
was = places()
drawn = len(cast(a, "IAssemblyDoc").GetVisibleComponentsInView() or ())
a.EditRebuild3()
assert not whats_wrong(a), whats_wrong(a)
OUT = {"L": world(comp(a, "FrontLimbHolder-1"), (0, 0, -1), True), "R": world(comp(a, "FrontLimbHolder-2"), (0, 0, -1), True)}     # outwards, both holders of a side look the same way
print("outwards", OUT)
# 1. pins: cut end flush with the new face
for n in ("HolderDowel1_OutOfFace", "HolderDowel2_OutOfFace"):
    near0 = dim(a, "D1@" + n)["value_mm"]
    assert abs(near0 - 0.5) < 1e-6, near0
    set_dim(a, "D1@" + n, value_mm=0.0, all_configs=True)
# 2. screws: seed, its old file, the new one, its two mates, holder, hole in the holder, thread, seat under the outer face
for seed, old, new, conc, flat, holder, hole_r, r, seat in (("M4x10-2", "M4x10", r"Fasteners\M3\M3x10 Countersunk.SLDPRT", "Concentric19", "Coincident25", "FrontLimbHolder-1", 1.6, 1.5, 0.0),
                                                             ("M4x8-1", "M4x8", r"Fasteners\M4\M4x10 LowHead.SLDPRT", "Concentric18", "Coincident24", "RearLimbHolder-1", 2.15, 2.0, 2.8)):
    o = world(comp(a, seed), (0, 0, 0))                                    # his screws' origin lies on their axis
    swap(seed, new)
    assert not [n for n in places() if base(n) == old], "a copy did not follow"
    stem = os.path.basename(new)[:-7]
    c = comp(a, stem + "-" + seed.rpartition("-")[2])
    h, u = comp(a, holder), OUT["L"]
    _, top, face = plane(h, u)
    k = top / 1e3 - sum(x * y for x, y in zip(o, u))
    stand(c, [x + k * y for x, y in zip(o, u)])
    (fh, dh), (fs, ds) = cyl(h, o, hole_r), cyl(c, o, r)
    point(conc, "IConcentricMateFeatureData", fh, fs, 0 if sum(x * y for x, y in zip(dh, ds)) > 0 else 1)
    if seat:
        point(flat, "ICoincidentMateFeatureData", plane(h, u, at=top - seat)[2], plane(c, [-v for v in u])[2], 1)
    else:
        point(flat, "ICoincidentMateFeatureData", face, plane(c, u)[2], 0)
    print(seed, "->", c.Name2, "messages", whats_wrong(a))
    assert not whats_wrong(a), whats_wrong(a)
# 3. cushions as fitted
for cfg in [c for c in CONFIGS if c != FIRST] + [FIRST]:
    a.ShowConfiguration2(cfg)
    for c in components(a, True):
        if base(c.Name2) == "LimbCushion":
            c.ReferencedConfiguration = "Fitted"
    a.EditRebuild3()
    assert not whats_wrong(a), (cfg, whats_wrong(a))
    now = places()
    print(cfg, {n: (now[n] and [c.ReferencedConfiguration for c in components(a, True) if c.Name2 == n][0]) for n in now if base(n) == "LimbCushion"})
    print("  parts", len(now), "moved", {n: shift(was[n], now[n]) for n in now if n in was and max(abs(x - y) for x, y in zip(was[n], now[n])) > 1e-3}, "gone", sorted(set(was) - set(now)), "new", sorted(set(now) - set(was)))
    print("  mates in error", [f.Name for f in mate_feats() if f.GetErrorCode2()[0]])
    for side, h1, h2 in (("L", "FrontLimbHolder-1", "RearLimbHolder-1"), ("R", "FrontLimbHolder-2", "RearLimbHolder-3")):
        u = OUT[side]
        tops = {n: plane(comp(a, n), u)[1] for n in (h1, h2)}
        row = {}
        for c in components(a, True):
            b = base(c.Name2)
            if b in ("M3x10 Countersunk", "M4x10 LowHead", "10x12 Dowel", "LimbCushion") and (places()[c.Name2][10] < 0) == (side == "L"):
                row[c.Name2] = round((plane(c, u, at=1e9) if b == "LimbCushion" else plane(c, u))[1] - tops[h1 if b in ("M3x10 Countersunk", "LimbCushion") else h2], 4)
        print("  over the holder's face, mm", side, row)
print("drawn", drawn, "->", len(cast(a, "IAssemblyDoc").GetVisibleComponentsInView() or ()), "active", act(), FIRST)
if state.get("sh_save"):
    print(save_verified(a))
    close_own()
