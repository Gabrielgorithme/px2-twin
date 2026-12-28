exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-ASM/asm_mates.py").read())
HM = middle_faces()
with quiet():
    # on the bow
    mate("BowPiece_Face", CO, pl("bow", O, X), HM["rear"])
    mate("BowPiece_M6", CC, cyl("bow", O, 3.3, X), HM["m6"])
    mate("BowPiece_Level", PA, pl("bow", (33.69, 9.2, -15.57), Y), HM["side"])
    for k, y in (("l", -15), ("m", 0), ("r", 15)):                    # the bow piece's own y runs to the right
        mate("M6_%s_Bore" % k.upper(), CC, cyl("m6_" + k, O, 3.0, Z), cyl("bow", (0, y, 0), 3.3, X))
        mate("M6_%s_Seat" % k.upper(), CO, pl("m6_" + k, (0, 0, -6), Z), pl("bow", (8, y, 0), X, y=(8, y + 4, 0)))
    # hinge: short link (A0, A), long links (B0, B)
    mate("A0_Pin", CC, cyl("pinA0"), cyl("bow", BA0))
    mate("A0_Pin_Middle", CO, MID("pinA0"), MID("bow"))
    mate("ShortLink_A0", CC, cyl("short"), cyl("pinA0"))
    mate("ShortLink_Middle", CO, MID("short"), MID("bow"))
    mate("A_Pin", CC, cyl("pinA"), cyl("short", (20.2, 0, 0)))
    mate("A_Pin_Middle", CO, MID("pinA"), MID("bow"))
    mate("B0_Pin", CC, cyl("pinB0"), cyl("bow", BB0))
    mate("B0_Pin_Middle", CO, MID("pinB0"), MID("bow"))
    for k, s in (("longL", 1), ("longR", -1)):
        mate("LongLink%s_B0" % k[-1], CC, cyl(k, (-23.06, 0, 22.9)), cyl("pinB0"))
        mate("LongLink%s_Side" % k[-1], DI, MID(k), MID("bow"), 11.9, "Link_Y")
    mate("B_Pin", CC, cyl("pinB"), cyl("longL"))
    mate("B_Pin_Middle", CO, MID("pinB"), MID("bow"))
    mate("LongLinkR_B", CC, cyl("longR"), cyl("pinB"))
    print("%.0f s" % (time.time() - T0), log)
    # set screws: in the links' tapped holes, tip on the pin's flat (that also keeps the pin from turning in its link)
    for k, link, ax, at, pin, y in (("sA0", "short", X, (0, 0, 0), "pinA0", 0), ("sA", "short", X, (20.2, 0, 0), "pinA", 0),
                                    ("sB0L", "longL", (math.cos(math.radians(135.2)), 0, math.sin(math.radians(135.2))), O, "pinB0", 11.9), ("sB0R", "longR", (math.cos(math.radians(135.2)), 0, math.sin(math.radians(135.2))), O, "pinB0", -11.9),
                                    ("sBL", "longL", (.70711, 0, .70711), O, "pinB", 11.9), ("sBR", "longR", (.70711, 0, .70711), O, "pinB", -11.9)):
        w = tuple(math.copysign(9, ax[0]) * 1 * 0 + at[i] + (0 if i == 1 else 0) for i in range(3))
        hole = {"sA0": (-6, 0, 0), "sA": (26, 0, 0)}.get(k) or ((-23.06 - 4.5, 0, 22.9 + 4.5) if k.startswith("sB0") else (7, 0, 7))
        mate("SetScrew_%s_Hole" % k[1:], CC, cyl(k, O, 1.5), face(link, "cyl", at, ax, 1.25, y=hole))
        mate("SetScrew_%s_Tip" % k[1:], CO, pl(k, O, Y), pl(pin, (3.5, 0, 0), X, y=(3.5, y, 0)))
print("%.0f s" % (time.time() - T0), log)
print("errors", wrong(d))
