"""HandleLayout: the numbers every handle part shares, in one sketch-only part. Origin and axes = frame B of the bow (x to the front, z up, y left), handle down.
The parts carry the same named values and do not refer to this file: a change here is typed into the parts named in the note (no in-context chain)."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE = plane_facing(d, "y")
k, l = math.radians(-12), math.radians(-108)
W, A0, B0, A, B = (-288.6, -9), (-334.2, 6.7), (-346.2, 14.5), (-344.8, -10.5), (-328.4, -12.7)
at = lambda p, a, r: (p[0] + r * math.cos(a), p[1] + r * math.sin(a))
why = "solved place of the hinge (HANDLE-GRIP)"
with quiet():
    SK("Sketch_Pivots", SIDE, XZ(A0=A0, B0=B0, A=A, B=B),
       {"ShortLink": ("c-line", "A0", "A"), "LongLink": ("c-line", "B0", "B"), "PinA0": ("circle", "A0", 8), "PinB0": ("circle", "B0", 8), "PinA": ("circle", "A", 8), "PinB": ("circle", "B", 8)},
       [("equal", "PinA0", x) for x in ("PinB0", "PinA", "PinB")],
       {"Pin_D": ("dia", "PinA0", 8), "PinA0_X": ("x", "O", "A0", 334.2), "PinA0_Z": ("z", "O", "A0", 6.7), "PinB0_X": ("x", "O", "B0", 346.2), "PinB0_Z": ("z", "O", "B0", 14.5),
        "PinA_X": ("x", "O", "A", 344.8), "PinA_Z": ("z", "O", "A", 10.5), "PinB_X": ("x", "O", "B", 328.4), "PinB_Z": ("z", "O", "B", 12.7)},
       why={n: why for n in ("PinA0_X", "PinA0_Z", "PinB0_X", "PinA_X", "PinB_X", "PinB_Z")})
    piv = None
    SK("Sketch_Grip", SIDE, XZ(W=W, WL=(W[0] - 20, W[1]), T=at(W, l, 120), U=(W[0], W[1] - 60), B=B, K=at(B, k, 47), H=(B[0] + 47, B[1])),
       {"GripLine": ("line", "W", "T"), "Upright": ("c-line", "W", "U"), "Level": ("c-line", "WL", "W"), "KeyLine": ("line", "B", "K"), "KeyLevel": ("c-line", "B", "H")},
       [("along_z", "Upright"), ("along_x", "Level"), ("along_x", "KeyLevel")],
       {"Grip_X": ("x", "O", "W", 288.6), "HandHeight_Z": ("z", "O", "W", 9), "GripLean_A": ("angle", "Upright", "GripLine", 18), "Grip_L": ("len", "GripLine", 120), "Upright_L": ("len", "Upright", 60), "Level_L": ("len", "Level", 20),
        "Key_A": ("angle", "KeyLevel", "KeyLine", 12), "LeverPin_U": ("len", "KeyLine", 47), "KeyLevel_L": ("len", "KeyLevel", 47), "PinB_X": ("x", "O", "B", 328.4), "PinB_Z": ("z", "O", "B", 12.7)},
       why={"Grip_X": "top of the grip line, solved 288.575", "PinB_X": why, "PinB_Z": why})
    set_prop("Description", "Folding handle: the shared numbers (four pivots, grip lean, hand height, key line), bow's own axes, handle down")
    set_prop("Note", "Parts do not refer to this file. Pivots A0, B0 are typed in HandleBowPiece; the distance A0-A (32.5 x-link 20.2) in HandleLinkShort; B0-B and the key's 12 degrees in HandleLinkLong; the grip line, A and B in the bones. Change a number here first, then there.")
q = sketch_quality(d)
print(sketch_quality_table(q))
assert q["editable"] and q["agent_ok"], (q["why"], q["agent_why"])
print(part_check(d))
p = os.path.join(OUTDIR, "HandleLayout.SLDPRT")
assert not os.path.exists(p)
e = d.SaveAs3(p.replace("/", "\\"), 0, 0)
print("saved", e, os.path.exists(p))
closeup()
