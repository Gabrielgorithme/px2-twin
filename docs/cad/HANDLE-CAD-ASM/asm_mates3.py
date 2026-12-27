exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read())
HM = middle_faces()
with quiet():
    # the key in the right bone's slot: centred between its walls, a set way out of the slot's rear end
    U_, W_ = (.99452, 0, .10453), (-.10453, 0, .99452)
    d.ClearSelection2(True)
    m = ASM.CreateMateData(11)
    w = cast(m, "IWidthMateFeatureData")
    w.WidthSelection = D_ARR([pl("boneR", (-27.71, 0, -18.45), W_), pl("boneR", (-15.92, 0, -10.07), W_)])
    w.TabSelection = D_ARR([pl("key", (0, 0, 3.5), Z), pl("key", (0, 0, -3.5), Z)])
    w.ConstraintType = 0
    ref = places(d)
    f = ASM.CreateMate(m)
    print("width mate", f, moved(d, ref)[0])
    last_mate().Name = "Key_Slot"
    mate("Key_Middle", CO, MID("key"), MID("bow"))
    mate("Key_Travel", DI, pl("key", (9.2, 0, 0), X), pl("boneR", (-28.45, 0, -11.39), U_), 0.5, "Key_Gap", lim=1.2)
    mate("Key_Crank", DI, ("crank", "origin"), pl("key", (42.25, 0, 0), X), 2.05, "Slot_Half", lim=20)
    # springs: room only; far end on the middle wood
    for k, u in (("spF", (3.32, 0, -4.35)), ("spR", (27.24, 0, -11.44))):
        n = "Front" if k == "spF" else "Rear"
        mate("Spring%s_End" % n, CO, pl(k, (0, 10 if k == "spF" else 14, 0), Y), pl("woodM", u, U_))
        mate("Spring%s_Middle" % n, CO, (k, "x"), MID("bow"))
        mate("Spring%s_Wall" % n, DI, (k, "z"), pl("woodM", (2.81, 0, .47) if k == "spF" else (26.67, 0, -6.07), W_), 2.7, "Wall_L", lim=5)
print("%.0f s" % (time.time() - T0), log)
print("errors", wrong(d))
