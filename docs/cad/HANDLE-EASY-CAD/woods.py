"""HANDLE-EASY-CAD: the woods of the grip (CHANGES.md 2). state["woods_do"]: ("middle", "right", "left") by default; state["bone_save"]: save each."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-EASY-CAD/lib.py").read())


def size(n, v, deg=False):
    set_dim(d, n, value_deg=v) if deg else set_dim(d, n, value_mm=v)
    print("  ", n, v, round(mass(d)["volume_mm3"], 1), len(bodies(d)), rebuild(d))


def out(names):
    for n in names:
        try:
            if feature(d, n) is None:
                continue
        except LookupError:
            continue
        drop(d, [n])
    print("out", names, round(mass(d)["volume_mm3"], 1), rebuild(d))


c6, s6 = math.cos(math.radians(6)), math.sin(math.radians(6))
K = lambda u, v: (-36.75 + u * c6 - v * s6, 0, -15.85 + u * s6 + v * c6)
for part in state.get("woods_do", ("middle", "right", "left")):
    d = begin("HandleWood" + part.capitalize())
    print(d.GetTitle(), "as it is", mass(d)["volume_mm3"])
    with quiet():
        if part == "middle":
            out(["Fillet_ToeWindow", "Cut_ToeWindow", "Sketch_ToeWindow", "Fillet_Windows", "Cut_Windows", "Sketch_Windows", "Fillet_SpringRoomEnd", "Cut_SpringRoom"])
            # the eye's room 1.5 farther towards pin B (the key's reserve), the spring's stop and the end of its room stay where they are
            size("CrankHome_U@Sketch_Places", 42.8)
            size("Travel@Sketch_Places", 6.9)
            size("SpringStop_U@Sketch_Outline", 1.75)
            size("EyeRoom_R@Sketch_Outline", 4.45)
            dim_rename(d, "CrankHome_U@Sketch_Places", "EyeRoom_U")
            dim_rename(d, "Travel@Sketch_Places", "EyeRoom_L")
            size("Half_T@Boss_Wood", 4.0)
            size("Half_T_Back@Boss_Wood", 4.2)
            size("SpacerHole_D@Sketch_Holes", 10.05)
            pt = lambda u, v: sk_point(d, "Sketch_Places", K(u, v))
            SK("Sketch_SpringRoom", plane_facing(d, "y"), dict(a=K(49.7, -2.3), b=K(64.1, -2.3), c=K(64.1, 3.1), e=K(49.7, 3.1)), {"Low": ("line", "a", "b"), "End": ("line", "b", "c"), "Top": ("line", "c", "e"), "InRoom": ("line", "e", "a")},
               [("coincident", "PE", "InRoom"), ("parallel", "Low", "PKey"), ("parallel", "Top", "PKey"), ("perpendicular", "End", "PKey"), ("perpendicular", "InRoom", "PKey")],
               {"SpringEnd_U": ("dist", "PH", "End", 21.3), "Low_V": ("dist", "PH", "Low", 2.3), "SpringRoom_H": ("dist", "Low", "Top", 5.4)}, refs={"PH": pt(42.8, 0), "PE": pt(49.7, 0), "PKey": sk_line(d, "Sketch_Places", K(0, 0), K(49.7, 0))})
            done(extrude_named(d, "Sketch_SpringRoom", "Cut_SpringRoom", 2.7, "SpringRoom_Y", cut=True, toward="+y", back_mm=5, back_name="Out_Y"))
            done(fillet_named(d, "Fillet_SpringRoomEnd", 1.1, near=[(K(64.1, v)[0], -.75, K(64.1, v)[2]) for v in (-2.3, 3.1)], radius_name="Corner_R"))
            note = "Walnut (drawn with Teak, 630 kg/m3: no walnut in the material lists), grain along the grip, planed to 8.2. Cut from the side that is glued: outline, key's room, rear spring's room 6.9 deep, four holes. Glue to the RIGHT half only (the spacers place it), 0.2 clear of the left half. Leave 0.5 on front, back and butt and take it down flush."
        else:
            out(["Fillet_FrontCorners", "Fillet_BackCorners", "Cut_FrontLedge", "Sketch_FrontLedge", "Cut_BackLedge", "Sketch_BackLedge", "Plane_Floor"])
            size("Floor_Y@Cut_Inside", 9.2)
            if part == "right":
                size("Heel_R@Fillet_Butt", 10)
            note = "Walnut (drawn with Teak, 630 kg/m3: no walnut in the material lists), grain along the grip, two pieces: finger side and back, undersides flat. Glue onto the half's plate face while the half is still clamped, 0.5 left on the outside, take down flush with the metal in the same clamping. Then 2 mm ball mill: the knurl along the middle of the drawn grooves, 0.8 deep (drawn flat-bottomed), and one pass 0.7 deep along the joint between wood and metal (not drawn)."
        print("volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)), rebuild(d), "%.0f s" % (time.time() - T0))
        if state.get("bone_save"):
            save(d, note, strict=part == "middle")
    swApp.CloseDoc(d.GetTitle())
