"""HandleLinkLong: arm between pin B (handle, origin) and pin B0 (bow), with the two notches the key's wedge drops into. One file, used on both sides:
the outline is the same, only the rounded edges change sides (configurations Left and Right). Part x = the key's line, y = 0 the link's middle layer."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE = plane_facing(d, "y")
f = math.radians(-112.75)
r2 = lambda u, t: (u * math.cos(f) + t * math.sin(f) * -1 * -1 * -1, u * math.sin(f) + t * math.cos(f))
with quiet():
    link = SK("Sketch_Link", SIDE, XZ(
        B0=(-23.07, 22.9), T1=(-28.67, 17.92), T2=(-18.12, 28.54), F1=(6.29, 7.12), Fc=(5.3, 6), F2=(6.8, 6), G1=(6.8, -1.5), Gc=(8.8, -1.5), G2=(8.66, -3.49),
        H1=(12.13, -3.73), Hc=(12.08, -4.53), H2=(12.83, -4.81), K1=(-1.07, -13.66), Kc=(-1.01, -12.86), K2=(-1.77, -12.6), M1=(-0.59, -9.14), Mc=(-2.49, -8.5), M2=(-1.71, -6.66),
        N1=(-9.51, -3.38), Nc=(-8.93, -2.0), N2=(-10.05, -3.0), E1=(13.8, 0), W1=(13.8, -3.85), E2=r2(13.8, 0), W2=r2(13.8, 3.35), X0=(9.5, 0)),
        {"BowEnd": cw("B0", "T1", "T2"), "ArmFront": ("line", "T2", "F1"), "CornerFront": cw("Fc", "F1", "F2"), "DownWall": ("line", "F2", "G1"), "DownRoot": ccw("Gc", "G1", "G2"),
         "DownFlank": ("line", "G2", "H1"), "DownTip": cw("Hc", "H1", "H2"), "Back": cw("O", "H2", "K1"), "FoldTip": cw("Kc", "K1", "K2"), "FoldFlank": ("line", "K2", "M1"),
         "FoldRoot": ccw("Mc", "M1", "M2"), "FoldWall": ("line", "M2", "N1"), "CornerBack": cw("Nc", "N1", "N2"), "ArmBack": ("line", "N2", "T1"),
         "HandlePin": ("circle", "O", 8), "BowPin": ("circle", "B0", 8), "ArmWidth": ("c-circle", "O", 19),
         "KeyDown": ("c-line", "O", "E1"), "DownEnd": ("c-line", "E1", "W1"), "KeyFold": ("c-line", "O", "E2"), "FoldEnd": ("c-line", "E2", "W2"), "ArmLine": ("c-line", "O", "B0")},
        [("along_x", "KeyDown"), ("along_z", "DownEnd"), ("along_z", "DownWall"), ("perpendicular", "FoldEnd", "KeyFold"), ("perpendicular", "FoldWall", "KeyFold"),
         ("coincident", "W1", "DownFlank"), ("coincident", "W2", "FoldFlank"), ("equal", "KeyDown", "KeyFold"), ("equal", "CornerFront", "CornerBack"), ("equal", "DownRoot", "FoldRoot"), ("equal", "DownTip", "FoldTip"),
         ("tangent", "ArmFront", "ArmWidth"), ("tangent", "ArmBack", "ArmWidth")]
        + [("tangent", a, b) for a, b in (("BowEnd", "ArmFront"), ("ArmFront", "CornerFront"), ("CornerFront", "DownWall"), ("DownWall", "DownRoot"), ("DownRoot", "DownFlank"), ("DownFlank", "DownTip"),
           ("DownTip", "Back"), ("Back", "FoldTip"), ("FoldTip", "FoldFlank"), ("FoldFlank", "FoldRoot"), ("FoldRoot", "FoldWall"), ("FoldWall", "CornerBack"), ("CornerBack", "ArmBack"), ("ArmBack", "BowEnd"))],
        {"Pins_L": ("len", "ArmLine", 32.5), "Arm_A": ("angle", "KeyDown", "ArmLine", 135.2), "Fold_A": ("angle", "KeyDown", "KeyFold", 112.75), "Pins_D": ("dia", "HandlePin", 8), "BowPin_D": ("dia", "BowPin", 8),
         "BowEnd_R": ("rad", "BowEnd", 7.5), "ArmWidth_D": ("dia", "ArmWidth", 19), "Back_R": ("rad", "Back", 13.7), "DownWall_X": ("x", "O", "F2", 6.8), "FoldWall_X": ("dist", "FoldWall", "O", 6.8),
         "Corner_R": ("rad", "CornerFront", 1.5), "Root_R": ("rad", "DownRoot", 2), "Tip_R": ("rad", "DownTip", 0.8), "WedgeEnd_L": ("len", "KeyDown", 13.8),
         "DownFlank_H": ("len", "DownEnd", 3.85), "FoldFlank_H": ("len", "FoldEnd", 3.35), "DownWedge_A": ("angle", "KeyDown", "DownFlank", 4), "FoldWedge_A": ("angle", "KeyFold", "FoldFlank", 4)},
        why={"Arm_A": "place of pin B0 seen from the key's line, from the four pivots (HandleLayout)", "Fold_A": "how far the link turns on the handle from down to folded, from the four pivots"})
    done(extrude_named(d, "Sketch_Link", "Boss_Link", 2.5, "Half_T", toward="+y", back_mm=2.5, back_name="Half_T_Back"))
    ang = math.radians(135.2)
    top = (32.5 * math.cos(ang) + 7.5 * math.cos(ang), 32.5 * math.sin(ang) + 7.5 * math.sin(ang))
    done(fillet_named(d, "Fillet_EdgeInner", 0.8, near=[(top[0], -2.5, top[1])], radius_name="Inner_R"))
    done(fillet_named(d, "Fillet_EdgeOuter", 2, near=[(top[0], 2.5, top[1])], radius_name="Outer_R"))
    p = lambda c, s, a, h: (c[0] + s * math.cos(a) - h * math.sin(a), c[1] + s * math.sin(a) + h * math.cos(a))
    b0, q = (-23.06, 22.9), math.radians(45)
    SK("Sketch_SetScrewBow", SIDE, XZ(B0=b0, a=p(b0, 9, ang, 0), a1=p(b0, 9, ang, 1.25), b1=p(b0, 0, ang, 1.25)),
       {"Axis": ("line", "B0", "a"), "End": ("line", "a", "a1"), "Wall": ("line", "a1", "b1"), "Start": ("line", "b1", "B0"), "Arm": ("c-line", "O", "B0")},
       [("coincident", "B0", "BP"), ("parallel", "Axis", "Arm"), ("perpendicular", "End", "Axis"), ("parallel", "Wall", "Axis"), ("perpendicular", "Start", "Axis")],
       {"TapDrill_R": ("len", "Start", 1.25), "Out_L": ("len", "Axis", 9)}, refs={"BP": sketch_ref(d, link, "B0")})
    done(revolve_named(d, "Sketch_SetScrewBow", "Cut_TapDrillBow_M3", cut=True))
    SK("Sketch_SetScrewHandle", SIDE, XZ(a=p((0, 0), 14, q, 0), a1=p((0, 0), 14, q, 1.25), b1=p((0, 0), 0, q, 1.25)),
       {"Axis": ("line", "O", "a"), "Turn": ("c-line", "O", "a"), "End": ("line", "a", "a1"), "Wall": ("line", "a1", "b1"), "Start": ("line", "b1", "O")},
       [("perpendicular", "End", "Axis"), ("parallel", "Wall", "Axis"), ("perpendicular", "Start", "Axis")],
       {"TapDrill_R": ("len", "Start", 1.25), "Out_X": ("x", "O", "a", 9.9), "Out_Z": ("z", "O", "a", 9.9)})      # 45 degrees
    done(revolve_named(d, "Sketch_SetScrewHandle", "Cut_TapDrillHandle_M3", cut=True))
    state["part"] = "HandleLinkLong"
    two_configs(("Left", "Right"), {"Inner_R@Fillet_EdgeInner": (0.8, 2), "Outer_R@Fillet_EdgeOuter": (2, 0.8)})
finish("HandleLinkLong", (SMDB, "7075-T6 (SN)"), "Two needed, cut clamped as a pair. Left and Right differ only in which side gets the R2 edge (hand side) and the R0.8 edge (bone side). Tap both edge holes M3 (drill 2.5). Lock faces dry, no grease.",
       "Folding handle: long link, pin B0 (bow) to pin B (handle), with the lock's two notches")
