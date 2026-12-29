"""HANDLE-EASY-CAD: HandleBoneRight / HandleBoneLeft (CHANGES.md 1). The existing tree stays; what changes a lot (side plates' room, its opening, slot edges, hollows' round, head seats) is taken out and drawn again, the rest gets its new value where it is drawn.
state["bone_side"]: -1 right, 1 left. state["stop_r"]: round on the stop face's outer edge. state["bone_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())
SD = state.get("bone_side", -1)
OUT_ = "+y" if SD > 0 else "-y"
NAME = "HandleBoneLeft" if SD > 0 else "HandleBoneRight"
STOP_R = state.get("stop_r", 0.5)


def AT(y, **k):
    return {n: (v[0], abs(y) * SD, v[1]) for n, v in k.items()}


def out(names):
    for n in names:
        try:
            if feature(d, n) is None:                                  # went with the one before
                continue
        except LookupError:
            continue
        drop(d, [n])


def size(n, v, deg=False):
    r = set_dim(d, n, value_deg=v) if deg else set_dim(d, n, value_mm=v)
    print("  ", n, v, round(mass(d)["volume_mm3"], 1), rebuild(d))


def place(p, y):
    return (p[0], y * SD, p[1])


c6, s6 = math.cos(math.radians(6)), math.sin(math.radians(6))
PB = (-36.73, -15.83)
K = lambda u, v: (PB[0] + u * c6 - v * s6, PB[1] + u * s6 + v * c6)      # the key's own line, u from pin B
ez = lambda x: 2.1 / math.cos(math.radians(24.8)) + x * math.tan(math.radians(24.8))      # lower edge of the side plates' room
d = begin(NAME)
SIDE = plane_facing(d, "y")
v0 = mass(d)["volume_mm3"]
print(NAME, "as it is", v0)
with quiet():
    out(["Fillet_Hollows", "Fillet_SlotEdges", "Cut_PlateCorner", "Sketch_PlateCorner", "Fillet_PocketFloor", "Cut_PlatePocket", "Sketch_PlatePocket", "Fillet_DeepCorners", "Cut_FrontDeep", "Sketch_FrontDeep", "Cut_BackDeep", "Sketch_BackDeep"] + ["Cut_HeadSeats", "Sketch_HeadSeats"] * (SD > 0))
    print("taken out", mass(d)["volume_mm3"], rebuild(d))
    if SD < 0:
        size("Heel_R@Fillet_Butt", 10)
        size("Tap_L@Cut_ScrewTaps", 7.8)
    else:
        size("Screw_D@Sketch_Screws", 5.3)
        size("Plate_T@Cut_ScrewHoles", 6.5)                          # up into the head seats, whose floor is 1 mm farther out now
        size("Home_A@Sketch_CrankWindow", 24, deg=True)
    for n, v in (("Slot1_L", 13.5), ("Slot1Rear_U", 7.8), ("Slot2_L", 18.1), ("Slot2Rear_U", 19.0)):
        size(n + "@Sketch_KeySlots", v)
    size("Pin_D@Sketch_Pins", 8.02)
    dim_rename(d, "Pin_D@Sketch_Pins", why="the 8 mm pins turn here: 8.02 to 8.03, milled round with the real dowel as gauge")
    size("Hollow_T@Cut_Hollows", 5.0)
    size("Pocket_Y@Plane_PlatePocket", 6.9)
    # room of the bow's side plates: a 4 mm cutter everywhere, its run-out for the plates' sharp corner straight up the grip
    pp = SK("Sketch_PlatePocket", "Plane_PlatePocket", AT(6.9, a=(-31.9, 35), b=(-31.9, -4.05), c1=(-29.9, -4.05), c=(-31.55, -5.3), H=(-32.85, -6.35), e=(-31.2, -6.8), f=(-31.55, -8.7), c2=(-29.6, -9.1), g=(-28.36, -10.66), M=(-27.61, -11.6), h=(-27.76, -10.41), E=(-28.0, -8.43), k=(-27.17, -10.24), i=(62, ez(62)), j=(62, 35)),
            {"Rear": ("line", "a", "b"), "Turn1": ccw("c1", "b", "c"), "Hump": cw("H", "c", "e"), "Wall": ("line", "e", "f"), "Corner": ccw("c2", "f", "g"), "Lip": cw("M", "g", "h"), "EdgeEnd": ccw("E", "h", "k"), "PlateEdge": ("line", "k", "i"), "Fr": ("line", "i", "j"), "Over": ("line", "j", "a")},
            [("along_z", "Rear"), ("along_z", "Fr"), ("along_x", "Over"), ("equal", "Corner", "Turn1"), ("equal", "Corner", "EdgeEnd")] + [("tangent", *x) for x in (("Rear", "Turn1"), ("Turn1", "Hump"), ("Hump", "Wall"), ("Wall", "Corner"), ("Corner", "Lip"), ("Lip", "EdgeEnd"), ("EdgeEnd", "PlateEdge"))],
            {"Rear_X": ("x", "O", "b", 31.9), "Cutter_R": ("rad", "Corner", 2), "Turn1_Z": ("z", "O", "c1", 4.05), "Hump_R": ("rad", "Hump", 1.7), "Hump_Z": ("z", "O", "H", 6.35), "Corner_X": ("x", "O", "c2", 29.6), "Corner_Z": ("z", "O", "c2", 9.1), "Lip_R": ("rad", "Lip", 1.2), "EdgeEnd_X": ("x", "O", "E", 28), "PlateEdge_A": ("angle", "Fr", "PlateEdge", 114.8), "PlateEdge_D": ("dist", "PlateEdge", "O", 2.1), "Front_X": ("x", "O", "i", 62), "Over_Z": ("z", "O", "j", 35)},
            why={"PlateEdge_A": "lower edge of the frame's side plates at the down stop"})
    done(extrude_named(d, "Sketch_PlatePocket", "Cut_PlatePocket", 4.1, "Pocket_T", cut=True, toward=OUT_))
    done(fillet_named(d, "Fillet_PocketFloor", 1.0, near=[place((x, ez(x)), 6.9) for x in (3.5, -22)], radius_name="Floor_R"))
    # opened to the inside face under the band, so nothing of it lies under metal from both sides
    cx = 4.8 + 2.1
    cz = ez(cx) + 2.1 / math.cos(math.radians(24.8))
    SK("Sketch_PlateCorner", SIDE, XZ(h=(4.8, 30), b=(4.8, cz), c1=(cx, cz), c=(cx + .88, cz - 1.91), f=(45, ez(45)), g=(45, 30)),
       {"Rear": ("line", "h", "b"), "Corner": ccw("c1", "b", "c"), "PlateEdge": ("line", "c", "f"), "Fr": ("line", "f", "g"), "Over": ("line", "g", "h")},
       [("along_z", "Rear"), ("along_z", "Fr"), ("along_x", "Over"), ("collinear", "PlateEdge", "PEdge"), ("tangent", "Rear", "Corner"), ("tangent", "Corner", "PlateEdge")],
       {"Rear_X": ("x", "O", "b", 4.8), "Corner_R": ("rad", "Corner", 2.1), "Front_X": ("x", "O", "g", 45), "Over_Z": ("z", "O", "g", 30)}, refs={"PEdge": sketch_ref(d, pp, "PlateEdge")})
    done(extrude_named(d, "Sketch_PlateCorner", "Cut_PlateCorner", 11, "Corner_Y", cut=True, toward=OUT_))
    # slots' edges the key leans on: all round inside; outside only the first slot's low flank with its two corners (with the wall away from pin B too SolidWorks refuses it: the round of the thumb's web ends in that edge)
    done(fillet_named(d, "Fillet_SlotEdges", 1, near=[place(K(*p), 4.2) for p in ((15, -3.55), (28, 7.55))], radius_name="Edge_R"))
    if state.get("outer", True):
        q = 2 - 2 / math.sqrt(2)
        done(fillet_named(d, "Fillet_Slot1Outer", 1, near=[place(K(*p), 9.2) for p in ((14.5, -3.55), (7.8 + q, -3.55 + q), (21.3 - q, -3.55 + q))], radius_name="Outer_R", tangent=False))
    # hollows: the upper one goes
    ds = sketch_describe(d, "Sketch_Hollows")
    sketch_edit(d, "Sketch_Hollows", remove=["Line1", "Line2", "Line3", "Line4"])
    print("hollows", {k: v for k, v in sketch_describe(d, "Sketch_Hollows").items() if k in ("statut", "segments")}, mass(d)["volume_mm3"], rebuild(d))
    ed = [x for _, x in find_edges(d) if x["curve"] == "line" and abs(abs(x.get("dir", (0, 0, 0))[1]) - 1) < 1e-6 and abs(abs(x["mid"][1]) * 1e3 - 6.7) < .01 and x["mid"][2] < -.055]
    assert len(ed) == 8, len(ed)
    done(fillet_named(d, "Fillet_Hollows", 3, near=[[v * 1e3 for v in x["mid"]] for x in ed], radius_name="Hollow_R", tangent=False))
    if SD > 0:
        plane_named(d, "Plane_HeadSeats", SIDE, offset_mm=10.2, flip=False, offset_name="Seat_Y")
        SK("Sketch_HeadSeats", "Plane_HeadSeats", AT(10.2, P1=(19, -30), P2=(18, -56), P3=(18, -90)), {"Seat1": ("circle", "P1", 9.1), "Seat2": ("circle", "P2", 9.1), "Seat3": ("circle", "P3", 9.1)}, [("equal", "Seat1", "Seat2"), ("equal", "Seat1", "Seat3")] + [("coincident", "P%d" % k, "Q%d" % k) for k in (1, 2, 3)],
           {"Seat_D": ("dia", "Seat1", 9.1)}, refs={"Q%d" % k: sk_point(d, "Sketch_Screws", (x, 4.2, z)) for k, x, z in ((1, 19, -30), (2, 18, -56), (3, 18, -90))})
        done(extrude_named(d, "Sketch_HeadSeats", "Cut_HeadSeats", 25, "Out_L", cut=True, toward=OUT_))
        done(fillet_named(d, "Fillet_StubFoot", .5, near=[(8.45 + 4 * math.sin(math.radians(45)), 9.2, 8.1 - 4 * math.cos(math.radians(45)))], radius_name="Foot_R"))
    if STOP_R:
        done(fillet_named(d, "Fillet_StopEdge", STOP_R, near=[place((-20, 9 / math.cos(math.radians(18)) - 20 * math.tan(math.radians(18))), 6.9)], radius_name="Stop_R"))
    print("volume", v0, "->", mass(d)["volume_mm3"], "bodies", len(bodies(d)), rebuild(d), "seconds %.0f" % (time.time() - T0))
    if state.get("bone_save"):
        save(d, ("7075-T6. The three screw holes and the pin holes on the inside face locate the outside set-up. Pin bores 8.02 to 8.03, milled round with the real dowel as gauge: the pins turn here. " +
                 ("Three 4.2 holes 7.8 deep, flat floor, bottoming tap M5. " if SD < 0 else "Screw holes 5.3 clear, heads in 9.1 seats, floor at 10.2 from the middle. ") + "The butt, front and back are taken flush with the walnut glued in. Break sharp edges 0.3, not the slot edges and the stop edge (rounds as drawn)."))
