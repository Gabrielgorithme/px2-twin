"""A. Handles, fourth step: the one angle that folds the handle, its limits, the key that follows it, and the positions Down and Folded."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read())
# The handle's own lean is no use as the driver: it overshoots by 0.5 degrees near the end and comes back (motion.json). The angle at pin B between grip and long links only grows.
DOWN, FOLDED = 6.0, 118.75                                            # 6 = the key's line in the grip (Key_A); + 112.75 between the links' two notches (Fold_A in HandleLinkLong)
HM = middle_faces()
R_ = lambda n: comp(N[n]).Transform2.ArrayData
ang = lambda: math.degrees(math.acos(sum(a * b for a, b in zip(R_("boneR")[:3], R_("longL")[:3]))))
lean = lambda: math.degrees(math.acos(-R_("boneR")[0]))
q = lambda n: [round(o + s * v * 1e3, 2) for o, s, v in zip((-250.646, 0, 23), (-1, -1, 1), R_(n)[9:12])]
print("angle now", ang(), "lean", lean())
with quiet():
    if "Handle_Angle" in [m["nom"] for m in mates(d)]:
        drop(d, ["Handle_Angle"])
    f = mate("Handle_Fold", AN, ("boneR", "x"), ("longL", "x"), ang=DOWN, dim="Fold_A", lim=12)
    print(log[-1], ang())
    for a in (10, 20, 40, 60, 80, 90, 100, 110, 115, FOLDED, 90, 30, DOWN):
        t = time.time()
        r = cast(d.Parameter("Fold_A@Handle_Fold"), "IDimension").SetSystemValue3(math.radians(a), 1, None)
        d.EditRebuild3()
        print(a, r, round(ang(), 3), "lean", round(lean(), 2), "pin A", q("pinA"), "pin B", q("pinB"), wrong(d), round(time.time() - t, 1), "s")
