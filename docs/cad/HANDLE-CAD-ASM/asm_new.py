"""A. Handles, second step: the folding handle's 37 parts set in their solved place (frame B, as in HANDLE-CAD-PARTS/compare.py), then mated: hinge pins, bores and seats first."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/lib.py").read())
d = activate(open_doc(ASMS + r"\A. Handles.SLDASM"))
ASM = cast(d, "IAssemblyDoc")
MU = cast(swApp.GetMathUtility(), "IMathUtility")
T0 = time.time()
add_ = lambda a, b: [x + y for x, y in zip(a, b)]
mul = lambda a, k: [x * k for x in a]
def unit(a):
    n = math.sqrt(sum(x * x for x in a))
    return [x / n for x in a]
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
turned = lambda deg: [math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))]


def frame(o, x, y=(0, 1, 0)):
    x, y = unit(x), list(y)
    return [x, y, cross(x, y), list(o)]


def in_asm(f):
    """frame B -> A. Handles: x and y turned round, origin (-250.646, 0, 23); frame B's y 0 is taken as the bow body's own middle"""
    r = [v for a in f[:3] for v in (-a[0], -a[1], a[2])]
    o = f[3]
    return r + [(-250.646 - o[0]) / 1e3, -o[1] / 1e3, (o[2] - 23.0) / 1e3, 1.0, 0, 0, 0]


A0, B0, A, B = ([x, 0, z] for x, z in ((-334.2, 6.7), (-346.2, 14.5), (-344.8, -10.5), (-328.4, -12.7)))
KEY = turned(-12)
ZK = [-KEY[2], 0, KEY[0]]
FN, FS = [-0.92051531, 0, 0.3907065], [0.3907065, 0, 0.92051531]
M6 = add_([-306.83900054, 0, 21.0], mul(FS, -5.790235))
G = frame((-288.5754, 0, -9.0), (0.95106, 0, -0.30902))                 # the grip's own frame: bones and woods


def g(x, y, z):
    return [G[3][i] + x * G[0][i] + y * G[1][i] + z * G[2][i] for i in range(3)]


key_at = lambda u, t, y=0: add_(add_(B, mul(KEY, u)), add_(mul(ZK, t), [0, y, 0]))
PV = key_at(47.0, 7.9)
PAD = turned(-14)
up, arm, low = unit(add_(A0, mul(A, -1))), unit(add_(B0, mul(B, -1))), turned(33)
YD = [0, 1, 0]
screw = lambda p, dr, y=0: frame(add_(add_(p, mul(dr, 3.5)), [0, y, 0]), YD, dr)       # set screw: its own y runs outwards from the pin's flat
C_, F_ = PARTS, FAST
NEW = [  # key, file, configuration, place
    ("bow", C_ + r"\HandleBowPiece.SLDPRT", "", frame(M6, FN, (0, -1, 0))),
    *[("m6_" + n, F_ + r"\M6\M6x16.SLDPRT", "", frame(add_(add_(M6, mul(FN, 14.0)), [0, y, 0]), YD, cross(FN, YD))) for n, y in (("l", 15), ("m", 0), ("r", -15))],
    ("pinA0", C_ + r"\HandlePinShort.SLDPRT", "", frame(A0, up)), ("short", C_ + r"\HandleLinkShort.SLDPRT", "", frame(A0, mul(up, -1))), ("pinA", C_ + r"\HandlePinShort.SLDPRT", "", frame(A, mul(up, -1))),
    ("pinB0", C_ + r"\HandlePinLong.SLDPRT", "", frame(B0, arm)), ("longL", C_ + r"\HandleLinkLong.SLDPRT", "Left", frame(add_(B, [0, 11.9, 0]), KEY)), ("longR", C_ + r"\HandleLinkLong.SLDPRT", "Right", frame(add_(B, [0, -11.9, 0]), KEY)),
    ("pinB", C_ + r"\HandlePinLong.SLDPRT", "", frame(B, low)),
    ("sA0", F_ + r"\M3\M3x3 SetScrew.SLDPRT", "", screw(A0, up)), ("sA", F_ + r"\M3\M3x3 SetScrew.SLDPRT", "", screw(A, mul(up, -1))),
    ("sB0L", F_ + r"\M3\M3x3 SetScrew.SLDPRT", "", screw(B0, arm, 11.9)), ("sB0R", F_ + r"\M3\M3x3 SetScrew.SLDPRT", "", screw(B0, arm, -11.9)),
    ("sBL", F_ + r"\M3\M3x5 SetScrew.SLDPRT", "", screw(B, low, 11.9)), ("sBR", F_ + r"\M3\M3x5 SetScrew.SLDPRT", "", screw(B, low, -11.9)),
    ("boneR", C_ + r"\HandleBoneRight.SLDPRT", "", G), ("boneL", C_ + r"\HandleBoneLeft.SLDPRT", "", G), ("woodM", C_ + r"\HandleWoodMiddle.SLDPRT", "", G), ("woodR", C_ + r"\HandleWoodRight.SLDPRT", "", G), ("woodL", C_ + r"\HandleWoodLeft.SLDPRT", "", G),
    *[(f"sp{i}", C_ + r"\HandleSpacer.SLDPRT", "", frame(g(x, 0, z), G[0])) for i, (x, z) in enumerate(((19, -30), (18, -56), (18, -90)))],
    *[(f"m5_{i}", F_ + r"\M5\M5x20 LowHead.SLDPRT", "", frame(g(x, 9.2, z), G[0])) for i, (x, z) in enumerate(((19, -30), (18, -56), (18, -90)))],
    ("key", C_ + r"\HandleKey.SLDPRT", "", frame(B, KEY)),
    ("spF", C_ + r"\HandleSpring.SLDPRT", "Front", frame(key_at(31, 9.4), YD, KEY)), ("spR", C_ + r"\HandleSpring.SLDPRT", "Rear", frame(key_at(50, 0.4), YD, KEY)),
    ("lpin", F_ + r"\6mm\6x20 Dowel M4 Tapped.SLDPRT", "", frame(add_(PV, [0, 2.5, 0]), KEY)), ("lever", C_ + r"\HandleLever.SLDPRT", "", frame(add_(PV, [0, 9.5, 0]), PAD)),
    ("crank", F_ + r"\4mm\4x16 Dowel.SLDPRT", "", frame(key_at(44.3, -0.1, 4.5), KEY)), ("lscrew", F_ + r"\M4\M4x6 FlangeButton.SLDPRT", "", frame(add_(PV, [0, 12.5, 0]), KEY)),
    ("chR", C_ + r"\HandleCheekRight.SLDPRT", "", frame((-300, 0, -3), (1, 0, 0))), ("chL", C_ + r"\HandleCheekLeft.SLDPRT", "", frame((-300, 0, -3), (1, 0, 0))),
]
P0 = places(d)
names = {}
with quiet():
    for k, path, cfg, f in NEW:
        assert os.path.exists(path), path
        if path not in {x.GetPathName() for x in docs()}:
            open_doc(path)
            activate(d)
        t = in_asm(f)
        c = ASM.AddComponent5(path, 0, "", bool(cfg), cfg, *t[9:12])
        assert c is not None, k
        c = cast(c, "IComponent2")
        if cfg:
            c.ReferencedConfiguration = cfg
        if c.IsFixed():
            c.Select4(False, None, False)
            ASM.UnfixComponent()
        c.Transform2 = MU.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(x) for x in t]))
        names[k] = c.Name2
    d.ClearSelection2(True)
state["hn"] = names
print("%.0f s" % (time.time() - T0), names)
off = {}
for k, path, cfg, f in NEW:
    a, t = cast(comp(names[k]).Transform2, "IMathTransform").ArrayData, in_asm(f)
    e = max(abs(x - y) for x, y in zip(a[:12], t[:12]))
    if e > 1e-6:
        off[k] = e
print("not where put:", off, "| old ones moved:", moved(d, P0)[:2], "| errors", wrong(d))
