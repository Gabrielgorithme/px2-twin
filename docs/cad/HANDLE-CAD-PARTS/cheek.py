"""HandleCheekRight and HandleCheekLeft: the walnut let into the bow body's sides, above the side woods. state["bone_side"]: -1 right (-y), 1 left (+y).
Part origin: frame B (-300, 0, -3), on the joint plane between bow body and grip; x to the front, z up, y = frame B's y (0 = the bow's mid-plane), nothing turned.
The lower outside is the bow body's own flow into the grip: a cut lofted through level sections of two tangent arcs. FLOW rows, solved shape held within 0.22 mm:
level above the joint, front radius, corner radius, |y| of the front arc at x 24, x where the corner reaches |y| 17, x of the corner's middle. HANDLE-CAD-BODY needs the same surface on HandleLeft and HandleRight."""
exec(open(r"C:/PX2work/wt2/w3/docs/cad/HANDLE-CAD-PARTS/common.py").read())
FLOW = [(0, 23, 11.5, 21.6, 7.05, 16.15), (1, 31, 12, 22.05, 5.55, 15.1), (2, 60, 12.5, 22.85, 3.85, 13.85), (3, 101, 12.5, 23.35, 1.9, 12.1), (4, 155, 13.5, 23.8, -0.45, 10.4), (5, 244, 18, 23.9, -2.1, 11.1), (6, 341, 26, 24, -5.1, 11.55),
        (6.6, 47.5, 2.5, 22.35, -8.25, -5.85), (7.2, 114, 3.5, 24.1, -13.45, -10.0), (7.8, 1000, 5, 25.35, -18.1, -13.2), (8.4, 1000, 6, 26.75, -18.9, -13.0), (9, 1000, 8, 28.5, -21.9, -14.0)]
LOW, FRONT, REAR, OVER = 17.0, 24.0, 30.0, 32.0                    # the cut's own box, outside the wood
SD = state.get("bone_side", -1)
OUT_, IN_ = ("+y", "-y") if SD > 0 else ("-y", "+y")
state["loft"] = True


def AT(y, **k):
    return {n: (v[0], abs(y) * SD, v[1]) for n, v in k.items()}


def level(R, r, yF, xE, cx):
    """middles of front arc and corner, and where the two meet"""
    cy = LOW - math.sqrt(max(r * r - (cx - xE) ** 2, 0))
    dx, dy = FRONT - cx, yF - cy
    D = math.hypot(dx, dy)
    a = (D * D + (R - r) ** 2 - R * R) / (2 * D)
    h = math.sqrt((R - r) ** 2 - a * a)
    C = min(((cx + (a * dx - k * h * dy) / D, cy + (a * dy + k * h * dx) / D) for k in (1, -1)), key=lambda p: p[1])
    L = math.hypot(cx - C[0], cy - C[1])
    return C, (cx, cy), (C[0] + R * (cx - C[0]) / L, C[1] + R * (cy - C[1]) / L)


d = new_part()
SIDE, TOPP = plane_facing(d, "y"), plane_facing(d, "z")
with quiet():
    plane_named(d, "Plane_Floor", SIDE, offset_mm=17.2, flip=SD < 0, offset_name="Floor_Y")
    SK("Sketch_Outline", "Plane_Floor", AT(17.2, a=(-17.05, 0), b=(19.75, 0), F=(-31.05, -6.05), c=(14.2, 17.95), K=(11.95, 17.4), e=(12.2, 19.65), f=(-9.5, 17.55)),
       {"Joint": ("line", "a", "b"), "Front": ccw("F", "b", "c"), "Corner": ccw("K", "c", "e"), "Top": ("line", "e", "f"), "Rear": ("line", "f", "a")},
       [("along_x", "Joint"), ("coincident", "O", "Joint"), ("tangent", "Front", "Corner"), ("tangent", "Corner", "Top")],
       {"Front_R": ("rad", "Front", 51.2), "Front_X": ("x", "O", "F", 31.05), "Front_Z": ("z", "O", "F", 6.05), "Corner_R": ("rad", "Corner", 2.3), "Top_A": ("angle", "Joint", "Top", 5.5), "RearTop_X": ("x", "O", "f", 9.5), "RearTop_Z": ("z", "O", "f", 17.55), "Rear_A": ("angle", "Joint", "Rear", 66.8)}, why={"Rear_A": "the bow body's rear face in the side view"})
    done(extrude_named(d, "Sketch_Outline", "Boss_Cheek", 6.3 if SD > 0 else 6.4, "Cheek_T", toward=OUT_))
    # the upper part lies 2.9 higher in the body
    SK("Sketch_Step", "Plane_Floor", AT(17.2, a=(-20, 8.7), b=(25, 8.7), c=(25, 25), e=(-20, 25)), {"Step": ("line", "a", "b"), "Fr": ("line", "b", "c"), "Over": ("line", "c", "e"), "Rear": ("line", "e", "a")}, [("along_x", "Step"), ("along_x", "Over"), ("along_z", "Fr"), ("along_z", "Rear")],
       {"Step_Z": ("z", "O", "a", 8.7), "Over_Z": ("z", "O", "c", 25), "Front_X": ("x", "O", "b", 25), "Rear_X": ("x", "O", "a", 20)})
    done(extrude_named(d, "Sketch_Step", "Cut_Step", 2.9, "Step_T", cut=True, toward=OUT_))
    names, tips = [], []
    for z, R, r, yF, xE, cx in FLOW:
        n = ("Level%g" % z).replace(".", "_")
        C, c, J = level(R, r, yF, xE, cx)
        P = lambda x, y: (x, y * SD, z)
        pl = TOPP if z == 0 else ("Plane_" + n if plane_named(d, "Plane_" + n, TOPP, offset_mm=z, flip=False, offset_name="Joint_" + n) else None)
        go = "cw" if SD > 0 else "ccw"
        s = SK("Sketch_" + n, pl, {"E": P(xE, LOW), "J": P(*J), "F": P(FRONT, yF), "C": P(*C), "c": P(*c), "a": P(-REAR, LOW), "b": P(-REAR, OVER), "g": P(FRONT, OVER)},
               {"Corner": ("arc", "c", "E", "J", go), "Front": ("arc", "C", "J", "F", go), "Fr": ("line", "F", "g"), "Over": ("line", "g", "b"), "Rear": ("line", "b", "a"), "Low": ("line", "a", "E")},
               [("along_x", "Over"), ("along_x", "Low"), ("along_y", "Fr"), ("along_y", "Rear"), ("tangent", "Corner", "Front")],
               {"Front_R": ("rad", "Front", R), "Corner_R": ("rad", "Corner", r), "FrontEnd_Y": ("y", "O", "F", yF), "Corner_X": ("x", "O", "c", abs(cx)), "CornerEnd_X": ("x", "O", "E", abs(xE)), "Low_Y": ("y", "O", "E", LOW), "Front_X": ("x", "O", "F", FRONT), "Rear_X": ("x", "O", "a", REAR), "Over_Y": ("y", "O", "g", OVER)})
        names.append(s["sketch"])
        tips.append(P(xE, LOW))
    d.ClearSelection2(True)
    for n, t in zip(names, tips):
        assert d.Extension.SelectByID2(n, "SKETCH", t[0] / 1e3, t[1] / 1e3, t[2] / 1e3, True, 1, None, 0), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertCutBlend(False, True, False, 1.0, 0, 0, False, 0, 0, 0, True, True)
    assert f is not None, "loft refused"
    cast(f, "IFeature").Name = "Cut_Flow"
    d.ClearSelection2(True)
    print("%5.1f s Cut_Flow" % (time.time() - T0), mass(d)["volume_mm3"], "bodies", len(bodies(d)), rebuild(d))
WHERE = "left" if SD > 0 else "right"
finish("HandleCheek" + WHERE.capitalize(), (SMDB, "Teak"), "Walnut (drawn with Teak, 630 kg/m3: no walnut in the material lists), grain front to back. Leave 0.5 on the outside, glue into the bow body, take down flush with the metal and with the grip below. One pass 0.7 deep with the 2 mm ball along the joint between wood and metal (not drawn).",
       f"Folding handle: walnut cheek in the {WHERE} side of the bow body")
