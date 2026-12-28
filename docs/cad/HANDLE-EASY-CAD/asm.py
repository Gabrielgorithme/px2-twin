"""A. Handles: the redrawn parts taken over. Mates that lost their faces are made again on the new ones, the set screws and the M6 change to the new lengths, key gap back to 0.5. state["asm_do"]: steps; nothing is saved here (asm_check.py does)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/asm_lib.py").read())
MU = cast(swApp.GetMathUtility(), "IMathUtility")
BA0, BB0 = (19.59, 0, -18.14), (33.70, 0, -15.71)
rad = math.radians
WAY = {"short": (math.cos(rad(-30)), 0, math.sin(rad(-30))), "long": (math.cos(rad(171.2)), 0, math.sin(rad(171.2)))}
LB0 = (32.5 * math.cos(rad(135.2)), 0, 32.5 * math.sin(rad(135.2)))
P0 = places(d)
GONE = ["M6x16-4", "M6x16-5", "M6x16-6", "M3x3 SetScrew-1", "M3x3 SetScrew-3", "M3x3 SetScrew-4", "M3x5 SetScrew-1", "M3x5 SetScrew-2"]
BAD = ["BowPiece_Face", "BowPiece_M6", "BowPiece_Level", "A0_Pin", "B0_Pin", "Key_Slot", "Key_Travel", "Key_Crank", "SetScrew_A_Hole", "SetScrew_A_Tip"]
F_ = FAST


def tr(k):
    return [float(v) for v in cast(comp(state["hn"].get(k, k)).Transform2, "IMathTransform").ArrayData]


def world(k, p, vec=False):
    T = tr(k)
    return [sum(p[i] * T[3 * i + j] for i in range(3)) + (0 if vec else T[9 + j] * 1e3) for j in range(3)]


def put(name, x, y, o):
    """place a component: its x and y in the assembly, its origin (mm)"""
    z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
    comp(name).Transform2 = MU.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(v) for v in [*x, *y, *z, *[q / 1e3 for q in o], 1, 0, 0, 0]]))


def add(k, path, x, y, o):
    if path not in {q.GetPathName() for q in docs()}:
        open_doc(path)
        activate(d)
    c = ASM.AddComponent5(path, 0, "", False, "", *[v / 1e3 for v in o])
    assert c is not None, k
    c = cast(c, "IComponent2")
    if c.IsFixed():
        c.Select4(False, None, False)
        ASM.UnfixComponent()
    put(c.Name2, x, y, o)
    N[k] = c.Name2


# hinge pin's set screws: name, link, its pin, hole's middle in the link, hole radius, tip's y along the pin, screw below, screw on top
M25, M3 = F_ + r"\M2.5\M2.5x%d SetScrew.SLDPRT", F_ + r"\M3\M3x%d SetScrew.SLDPRT"
JOBS = [("A0", "short", "pinA0", O, 1.25, 1.5, 0, M3 % 4, 4, M3 % 3), ("A", "short", "pinA", (20.2, 0, 0), 1.25, 1.5, 0, None, 3, None),
        ("B0L", "longL", "pinB0", LB0, 1.025, 1.25, 11.9, M25 % 3, 3, None), ("B0R", "longR", "pinB0", LB0, 1.025, 1.25, -11.9, M25 % 3, 3, None),
        ("BL", "longL", "pinB", O, 1.025, 1.25, 11.9, M25 % 4, 4, M25 % 3), ("BR", "longR", "pinB", O, 1.025, 1.25, -11.9, M25 % 4, 4, M25 % 3)]
with quiet():
    drop(d, BAD)
    for c in GONE:
        d.ClearSelection2(True)
        assert comp(c).Select4(False, None, False), c
        assert cast(d.Extension, "IModelDocExtension").DeleteSelection2(0), c
    print("%.0f s old mates and screws out" % (time.time() - T0), len(mates(d)), "mates left")
    HM = middle_faces()
    mate("BowPiece_Face", CO, pl("bow", O, X), HM["rear"], lim=2)
    mate("BowPiece_M6", CC, cyl("bow", O, 3.3, X), HM["m6"], lim=2)
    mate("BowPiece_Level", PA, pl("bow", (33.7, 9.2, -15.57), Y), HM["side"], lim=2)
    for k, y in (("l", -15), ("m", 0), ("r", 15)):
        x_, z_ = world("bow", (0, 1, 0), True), world("bow", (1, 0, 0), True)
        yy = [z_[1] * x_[2] - z_[2] * x_[1], z_[2] * x_[0] - z_[0] * x_[2], z_[0] * x_[1] - z_[1] * x_[0]]
        add("m6_" + k, F_ + r"\M6\M6x20.SLDPRT", x_, yy, world("bow", (16, y, 0)))
        mate("M6_%s_Bore" % k.upper(), CC, cyl("m6_" + k, O, 3.0, Z), cyl("bow", (0, y, 0), 3.3, X))
        mate("M6_%s_Seat" % k.upper(), CO, pl("m6_" + k, (0, 0, -6), Z), pl("bow", (10, y, 0), X, y=(10, y + 4, 0)))
    mate("A0_Pin", CC, cyl("pinA0"), cyl("bow", BA0, 4.01), lim=3)
    mate("B0_Pin", CC, cyl("pinB0"), cyl("bow", BB0, 4.01), lim=3)
    print("%.0f s bow piece" % (time.time() - T0), log)
    # each pin turned so that its flat looks up its screw's hole
    for t, link, pin, at, r, R, y, path, L, top in JOBS:
        w = world(link, WAY["short" if link == "short" else "long"], True)
        if y >= 0:
            put(N[pin], w, tr(pin)[3:6], world(pin, O))
    for t, link, pin, at, r, R, y, path, L, top in JOBS:
        way = WAY["short" if link == "short" else "long"]
        w, yy = world(link, way, True), world(link, Y, True)
        tip = [q + 3.5 * v for q, v in zip(world(link, at), w)]
        k = "s" + t
        if path is None:
            N[k] = "M3x3 SetScrew-2"
            put(N[k], yy, w, tip)
        else:
            add(k, path, yy, w, tip)
        mate("SetScrew_%s_Hole" % t, CC, cyl(k, O, R), face(link, "cyl", at, way, r), lim=1)
        mate("SetScrew_%s_Tip" % t, CO, pl(k, O, Y), pl(pin, (3.5, 0, 0), X, y=(3.5, y if pin != "pinB0" or True else y, 0)), lim=1)
        if top:
            add(k + "2", top, yy, w, [q + (L + .001) * v for q, v in zip(tip, w)])
            mate("SetScrew_%s_Top_Hole" % t, CC, cyl(k + "2", O, R), face(link, "cyl", at, way, r), lim=1)
            mate("SetScrew_%s_Top_On" % t, CO, pl(k + "2", O, Y), pl(k, (0, L, 0), Y), lim=1)
    print("%.0f s set screws" % (time.time() - T0), log[8:])
    # the key in the right bone's slot, as before
    U_, W_ = (.99452, 0, .10453), (-.10453, 0, .99452)
    d.ClearSelection2(True)
    m = ASM.CreateMateData(11)
    w = cast(m, "IWidthMateFeatureData")
    w.WidthSelection = D_ARR([pl("boneR", (-27.71, 0, -18.45), W_), pl("boneR", (-15.92, 0, -10.07), W_)])
    w.TabSelection = D_ARR([pl("key", (0, 0, 3.5), Z), pl("key", (0, 0, -3.5), Z)])
    w.ConstraintType = 0
    ref = places(d)
    assert ASM.CreateMate(m) is not None
    print("width mate moved", moved(d, ref)[0])
    last_mate().Name = "Key_Slot"
    d.EditRebuild3()
state["easy_hn"] = {k: v for k, v in N.items()}
print("%.0f s" % (time.time() - T0), "errors", wrong(d))
print("moved from before", {k: round(v, 3) for k, v in moved(d, P0)[0].items()})
json.dump(state["easy_hn"], open("C:/PX2work/wt2/w3/scratch/easy_cad/hn.json", "w"))
