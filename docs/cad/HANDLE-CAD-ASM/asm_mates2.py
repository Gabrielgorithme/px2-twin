exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read())
HM = middle_faces()
with quiet():
    for k in ("boneR", "boneL"):
        s = k[-1]
        mate("Bone%s_A" % s, CC, cyl(k, GA), cyl("pinA"))
        mate("Bone%s_B" % s, CC, cyl(k, GB), cyl("pinB"))
        mate("Bone%s_Middle" % s, CO, MID(k), MID("bow"))
    for i, p in enumerate(SCR):
        t = str(i + 1)
        mate("Spacer%s_Hole" % t, CC, cyl("sp%d" % i, O, 2.6), cyl("boneR", p, 2.1))
        mate("Spacer%s_Seat" % t, CO, pl("sp%d" % i, (0, -4.2, 0), Y), pl("boneR", (0, -4.2, 0), Y))
        mate("M5_%s_Hole" % t, CC, cyl("m5_%d" % i, O, 2.5), cyl("boneL", p, 2.5))
        mate("M5_%s_Seat" % t, CO, pl("m5_%d" % i, O, Y), pl("boneL", (p[0], 9.2, p[2]), Y, y=(p[0] + 3.5, 9.2, p[2])))
    # middle wood on two of the spacers; the side woods are glued into their bones: same frame, plane on plane
    mate("WoodMiddle_Spacer1", CC, cyl("woodM", SCR[0], 5.15), cyl("sp0", O, 5.0))
    mate("WoodMiddle_Spacer3", CC, cyl("woodM", SCR[2], 5.15), cyl("sp2", O, 5.0))
    mate("WoodMiddle_Middle", CO, MID("woodM"), MID("bow"))
    for s in "RL":
        for ax, w in (("x", "Front"), ("y", "Middle"), ("z", "Up")):
            mate("Wood%s_Glued_%s" % (s, w), CO, ("wood" + s, ax), ("bone" + s, ax))
    # cheeks in the bow body's pockets: floor, joint, front arc
    for k, half, sg in (("chR", "HandleRight-1", -1), ("chL", "HandleLeft-1", 1)):
        c = comp(half)
        T = cast(c.Transform2, "IMathTransform").ArrayData
        F, best = {}, {}
        for b in c.GetBodies3(0)[0]:
            for f in cast(b, "IBody2").GetFaces():
                f = cast(f, "IFace2")
                su = cast(f.GetSurface(), "ISurface")
                w = lambda v: [sum(v[i] * T[3 * i + j] for i in range(3)) for j in range(3)]
                if su.IsCylinder() and abs(su.CylinderParams[6] * 1e3 - 51.2) < .01:
                    F["front"] = f
                elif su.IsPlane():
                    p = su.PlaneParams
                    n, q = w(p[:3]), [(v + T[9 + j]) * 1e3 for j, v in enumerate(w(p[3:6]))]
                    if abs(abs(n[1]) - 1) < 1e-6 and abs(abs(q[1]) - 17.15) < .02 and f.GetArea() * 1e6 > 150:
                        F["floor"] = f
                    if abs(abs(n[2]) - 1) < 1e-6 and abs(q[2] + 26) < .02 and f.GetArea() * 1e6 > 200:
                        F["joint"] = f
        mate("Cheek%s_Floor" % k[-1], CO, pl(k, (0, 17.2 * sg, 0), Y), F["floor"])
        mate("Cheek%s_Joint" % k[-1], CO, pl(k, O, Z), F["joint"])
        mate("Cheek%s_Front" % k[-1], CC, cyl(k, (-31.05, 0, -6.05), 51.2), F["front"])
    # lever on its pin, held by the flange screw
    mate("LeverPin_Hole", CC, cyl("lpin", O, 3.0), cyl("boneL", (9.2, 0, -3.05), 3.0))
    mate("Lever_Pin", CC, cyl("lever", O, 3.0), cyl("lpin", O, 3.0))
    mate("Lever_Free", DI, pl("lever", O, Y), pl("boneL", (0, 9.2, 0), Y), 0.3, "Lever_Free")
    mate("LeverPin_End", CO, pl("lpin", (0, 10, 0), Y), pl("lever", (0, 3, 0), Y))
    mate("LeverScrew_Hole", CC, cyl("lscrew", O, 2.0), cyl("lpin", O, 1.65))
    mate("LeverScrew_Seat", CO, pl("lscrew", O, Y), pl("lever", (0, 3, 0), Y))
    mate("CrankPin_Lever", CC, cyl("crank", O, 2.0), cyl("lever", (-2.4, 0, -8.1), 2.0))
    mate("CrankPin_End", CO, pl("crank", (0, 8, 0), Y), pl("lever", (0, 3, 0), Y))
print("%.0f s" % (time.time() - T0), log)
print("errors", wrong(d))
