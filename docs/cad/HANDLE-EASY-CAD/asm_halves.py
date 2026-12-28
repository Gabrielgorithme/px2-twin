"""A. Handles after the grip halves and woods: mates whose face is new (clamp screw heads, rear spring), then asm_key.py with the first slot's new end wall."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/asm_lib.py").read())
assert all(x.GetPathName().lower().startswith(ROOT.lower()) for x in docs()), [x.GetPathName() for x in docs() if not x.GetPathName().lower().startswith(ROOT.lower())]
U_, W_ = (.99452, 0, .10453), (-.10453, 0, .99452)
SCREW = {1: "M5x20 LowHead-1", 2: "M5x20 LowHead-2", 3: "M5x20 LowHead-3"}
with quiet():
    d.EditRebuild3()
    print("broken by the new shapes", wrong(d))
    drop(d, ["M5_1_Seat", "M5_2_Seat", "M5_3_Seat", "SpringRear_End", "SpringRear_Wall"])
    for i, p in enumerate(SCR, 1):
        mate("M5_%d_Seat" % i, CO, pl(SCREW[i], O, Y), pl("boneL", (p[0], 10.2, p[2]), Y, y=(p[0] + 3.5, 10.2, p[2])), lim=1.2)
    mate("SpringRear_End", CO, pl("spR", (0, 14, 0), Y), pl("woodM", (27.24, 0, -11.44), U_), lim=1)
    mate("SpringRear_Wall", DI, (N["spR"], "z"), pl("woodM", (26.67, 0, -6.07), W_), 2.7, "Wall_L", lim=5)
    print(log, wrong(d))
state["key_gap"] = 1.4
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/asm_key.py").read())
if state.get("easy_asm_save"):
    assert not wrong(d)
    print(save_verified(d))
