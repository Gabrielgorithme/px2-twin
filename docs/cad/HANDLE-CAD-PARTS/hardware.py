"""Small parts of the folding handle: the clamp spacer and the bought pins, screws and springs as simple solids. Every part: axis = y, origin on the axis."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/common.py").read())
COMP = OUTDIR
FAST = (lambda s: os.path.join(os.path.dirname(OUTDIR.replace("\\", "/")), "Fasteners", s)) if state.get("handle_out") else (lambda s: OUTDIR)
STEEL = (SMDB, "Alloy Steel")


def SIDE():
    return plane_facing(d, "y")


def rod(name, dia, half, dim="Pin_D"):
    s = SK("Sketch_" + name, SIDE(), XZ(), {"Round": ("circle", "O", dia)}, [], {dim: ("dia", "Round", dia)})
    done(extrude_named(d, "Sketch_" + name, "Boss_" + name, half, "Half_L", toward="+y", back_mm=half, back_name="Half_L_Back"))
    return s


def flat_pin(name, half, ys, note, desc):
    """8 mm dowel with a small ground flat for each set screw, 0.5 deep, 3.6 long, all on +x"""
    global d
    d = new_part()
    with quiet():
        rod("Pin", 8, half)
        for i, y in enumerate(ys):
            plane = SIDE()
            if y:
                print(plane_named(d, "Plane_Flat", SIDE(), offset_mm=y, offset_name="Flat_Y"))
                plane = "Plane_Flat"
            SK("Sketch_Flat", plane, {n: (v[0], y, v[1]) for n, v in dict(a=(3.5, 3), b=(5, 3), c=(5, -3), e=(3.5, -3)).items()},
               {"Top": ("line", "a", "b"), "Out": ("line", "b", "c"), "Low": ("line", "c", "e"), "Flat": ("line", "e", "a")},
               [("along_x", "Top"), ("along_x", "Low"), ("along_z", "Out"), ("along_z", "Flat")],
               {"FlatToAxis": ("x", "O", "a", 3.5), "Out_X": ("x", "O", "b", 5), "Half_H": ("z", "O", "a", 3), "Half_H_Low": ("z", "O", "e", 3)})
            done(extrude_named(d, "Sketch_Flat", "Cut_Flat", 1.8, "FlatHalf_L", cut=True, toward="+y", back_mm=1.8, back_name="FlatHalf_L_Back"))
            if y:
                mirror_features("Mirror_Flat", SIDE(), ["Cut_Flat"])
    finish(name, STEEL, note, desc)


def turned(name, folder, prof, zero, dims, note, desc, material=STEEL, configs=None):
    """a bought part as one revolve about y: prof = [(radius, y)] round the open outline, from the axis back to the axis; zero = the corner at y 0 (None: dims hold it)"""
    global d, OUTDIR
    d = new_part()
    n = len(prof)
    ent = {"E%d" % i: ("line", "p%d" % i, "p%d" % (i + 1)) for i in range(n - 1)}
    ent["Axis"], ent["Turn"] = ("line", "p%d" % (n - 1), "p0"), ("c-line", "p%d" % (n - 1), "p0")
    rel = [("along_x" if abs(prof[i][1] - prof[i + 1][1]) < 1e-9 else "along_y", "E%d" % i) for i in range(n - 1)] + [("along_y", "Axis"), ("same_x", "O", "p0")]
    if zero is not None:
        rel.append(("same_y", "O", "p%d" % zero))
    keep = OUTDIR
    with quiet():
        SK("Sketch_Profile", plane_facing(d, "z"), {"p%d" % i: (r, y, 0) for i, (r, y) in enumerate(prof)}, ent, rel, dims)
        done(revolve_named(d, "Sketch_Profile", "Revolve_Body", cut=False))
        if configs:
            state["part"] = name
            two_configs(*configs)
    try:
        if folder:
            OUTDIR = FAST(folder)
            os.makedirs(OUTDIR, exist_ok=True)
        finish(name, material, note, desc)
    finally:
        OUTDIR = keep


which = state.get("hardware") or ["spacer", "pins", "stock"]
if "spacer" in which:
    d = new_part()
    with quiet():
        SK("Sketch_Spacer", SIDE(), XZ(), {"Outside": ("circle", "O", 10), "Bore": ("circle", "O", 5.2)}, [], {"Outside_D": ("dia", "Outside", 10), "Bore_D": ("dia", "Bore", 5.2)})
        done(extrude_named(d, "Sketch_Spacer", "Boss_Spacer", 4.2, "Half_L", toward="+y", back_mm=4.2, back_name="Half_L_Back"))
    finish("HandleSpacer", (SMDB, "7075-T6 (SN)"), "Three needed. All three the same length within 0.05: they set the gap the short link and the key run in. File or mill them together.", "Folding handle: spacer between the two bones on each M5 clamp screw")
if "pins" in which:
    flat_pin("HandlePinShort", 9, (0,), "Two needed (A0, A). Bought dowel 8 m6 x 18, hardened. Grind the flat by hand, 0.5 deep, for the M3 set screw in the short link.", "Folding handle: short hinge pin, dowel 8x18 with one flat")
    flat_pin("HandlePinLong", 14, (11.9,), "Two needed (B0, B). Bought dowel 8 m6 x 28, hardened. Grind both flats by hand in line, 0.5 deep, for the M3 set screws in the long links.", "Folding handle: long hinge pin, dowel 8x28 with two flats")
if "stock" in which:
    turned("4x16 Dowel", "4mm", [(0, -8), (2, -8), (2, 8), (0, 8)], None, {"Pin_D": ("x", "O", "p1", 2), "Half_L": ("y", "O", "p1", 8), "Half_L2": ("y", "O", "p2", 8)},
           "Bought, 4 m6 x 16.", "Dowel 4x16. Folding handle: crank pin of the lever")
    turned("6x20 Dowel M4 Tapped", "6mm", [(0, -10), (3, -10), (3, 10), (1.65, 10), (1.65, 1), (0, 1)], None,
           {"Pin_R": ("x", "O", "p1", 3), "Tap_R": ("x", "O", "p3", 1.65), "Half_L": ("y", "O", "p1", 10), "Half_L2": ("y", "O", "p2", 10), "Tap_L": ("y", "p3", "p4", 9)},
           "Bought with the M4 thread in one end (DIN 7979): a hardened pin can't be tapped here.", "Dowel 6x20, M4 inside. Folding handle: pivot of the lever")
    for L_ in (3, 5):
        turned("M3x%d SetScrew" % L_, "M3", [(0, 0), (1.5, 0), (1.5, L_), (.75, L_), (.75, L_ - 1.2), (0, L_ - 1.2)], 0,
               {"Thread_R": ("x", "O", "p1", 1.5), "Socket_R": ("x", "O", "p3", .75), "Screw_L": ("y", "O", "p2", L_), "Socket_L": ("y", "p3", "p4", 1.2)},
               "Bought, flat point. Medium thread lock.", "Set screw M3x%d. Folding handle: holds a hinge pin on its flat" % L_)
    turned("M5x20 LowHead", "M5", [(0, -20), (2.5, -20), (2.5, 0), (4.25, 0), (4.25, 3.5), (1.5, 3.5), (1.5, 1.2), (0, 1.2)], 2,
           {"Thread_R": ("x", "O", "p1", 2.5), "Head_R": ("x", "O", "p3", 4.25), "Socket_R": ("x", "O", "p5", 1.5), "Screw_L": ("y", "O", "p0", 20), "Head_H": ("y", "O", "p4", 3.5), "Socket_L": ("y", "p5", "p6", 2.3)},
           "Bought, DIN 7984.", "Screw M5x20, low head. Folding handle: clamps the two bones on a spacer (three)")
    turned("M4x6 FlangeButton", "M4", [(0, -6), (2, -6), (2, 0), (4.7, 0), (4.7, .6), (3.5, .6), (3.5, 2.2), (1.25, 2.2), (1.25, .9), (0, .9)], 2,
           {"Thread_R": ("x", "O", "p1", 2), "Flange_R": ("x", "O", "p3", 4.7), "Head_R": ("x", "O", "p5", 3.5), "Socket_R": ("x", "O", "p7", 1.25), "Screw_L": ("y", "O", "p0", 6), "Flange_H": ("y", "O", "p4", .6), "Head_H": ("y", "O", "p6", 2.2), "Socket_L": ("y", "p7", "p8", 1.3)},
           "Bought, ISO 7380-2.", "Screw M4x6, button head with flange. Folding handle: keeps the lever on its pin")
    turned("HandleSpring", "", [(0, 0), (2.5, 0), (2.5, 10), (0, 10)], 0,
           {"Outside_R": ("x", "O", "p1", 2.5), "Room_L": ("y", "O", "p2", 10)},
           "ROOM of the spring, not the spring: 5 mm outside, 10 long in front (between key and wood), 14 behind, key home. Spring still to be chosen: together about 20 N with the key home, 30 N pulled 5.4 mm out (assumed).",
           "Folding handle: room of the two key springs", material=None, configs=(("Front", "Rear"), {"Room_L@Sketch_Profile": (10, 14)}))
