"""Sixth part of stock.py: how the metal flows into the grip at the joint. Two lofted cuts through level sections, each one arc: the rear corner inside the cheek, and the soft roll of the outside in front of the cheek.
Fitted to the solved shape. REAR: height above the joint, radius, y of the arc where it leaves the metal inside (x -0.5) and in the cheek's pocket (x 7). ROLL: height, x of the arc's crest, radius."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
REAR = [(0, 18, 40.25, 36.6), (1, 17.5, 41.6, 38.2), (2, 15, 43.15, 39.9), (3, 12.5, 45, 41.85), (4, 11.5, 47.05, 44.3), (5, 11, 48.45, 46.15), (6, 15.5, 50.8, 49.3), (6.6, 31.5, 53.3, 52.35), (7.2, 105, 56.1, 55.55), (7.8, 600, 59.2, 59)]
ROLL = [(0, 12.7, 87), (1, 12.95, 106), (2, 13.05, 153), (3, 13.1, 268), (4, 13.1, 564), (5, 13.1, 840)]
CREST = 10.6
WHAT = state.get("flow_do", ("rear", "roll"))
d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)
UP = plane_facing(d, "z")


def level(z):
    if z == 0:
        return "Plane_Joint"
    n = ("Plane_Joint_%g" % z).replace(".", "_")
    if not any(x == n for x, t, e in all_names(d)):
        plane_named(d, n, "Plane_Joint", offset_mm=z, flip=False, offset_name="Above_Joint")
    return n


def all_names(d):
    return [(f.Name, f.GetTypeName2(), 0) for f in features(d)]


def loft(sketches, starts, name):
    d.ClearSelection2(True)
    for n, t in zip(sketches, starts):
        assert d.Extension.SelectByID2(n, "SKETCH", t[0] / 1e3, t[1] / 1e3, t[2] / 1e3, True, 1, None, 0), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertCutBlend(False, True, False, 1.0, 0, 0, False, 0, 0, 0, True, True)
    assert f is not None, "loft refused"
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    report_state(d, name)


def arc_c(R, p, q):
    """centre of the arc through p and q, on the side of smaller y and x"""
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    L = math.dist(p, q)
    h = math.sqrt(R * R - L * L / 4)
    n = ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
    return min(((m[0] + s * h * n[0], m[1] + s * h * n[1]) for s in (1, -1)), key=lambda c: c[1])


with quiet():
    if "rear" in WHAT:
        S1, T1 = [], []
        for z, R, a, b in REAR:
            Z = z - 26
            c = arc_c(R, (-0.5, a), (7, b))
            s = sketch_from_intent(d, ("Sketch_Rear%g" % z).replace(".", "_"), level(z), points={"A": (-0.5, a, Z), "B": (7, b, Z), "c": (c[0], c[1], Z), "u": (7, 70, Z), "v": (-0.5, 70, Z)},
                entities={"Corner": ("arc", "c", "B", "A", "ccw"), "Out": ("line", "B", "u"), "Back": ("line", "u", "v"), "In": ("line", "v", "A")},
                relations=[("along_y", "Out"), ("along_x", "Back"), ("along_y", "In")],
                dims={"Corner_R": ("rad", "Corner", R), "In_Y": ("y", "O", "A", a), "Out_Y": ("y", "O", "B", b), "In_X": ("x", "O", "A", 0.5), "Out_X": ("x", "O", "B", 7), "Back_Y": ("y", "O", "u", 70)})
            assert s["status"] == 3 and not s["relations_not_added"], s
            S1.append(s["sketch"])
            T1.append((-0.5, 70, Z))
        loft(S1, T1, "Cut_RearFlow")
    if "roll" in WHAT:
        S2, T2 = [], []
        for z, x, R in ROLL:
            Z = z - 26
            xb = x - R + math.sqrt(R * R - (26 - CREST) ** 2)
            s = sketch_from_intent(d, "Sketch_Roll%g" % z, level(z), points={"A": (x, CREST, Z), "B": (xb, 26, Z), "c": (x - R, CREST, Z), "u": (16, 26, Z), "v": (16, -1, Z), "w": (x, -1, Z)},
                entities={"Roll": ("arc", "c", "A", "B", "ccw"), "Back": ("line", "B", "u"), "Out": ("line", "u", "v"), "Fr": ("line", "v", "w"), "Flat": ("line", "w", "A")},
                relations=[("along_x", "Back"), ("along_y", "Out"), ("along_x", "Fr"), ("along_y", "Flat"), ("tangent", "Flat", "Roll")],
                dims={"Roll_R": ("rad", "Roll", R), "Crest_X": ("x", "O", "A", x), "Crest_Y": ("y", "O", "A", CREST), "Back_Y": ("y", "O", "u", 26), "Out_X": ("x", "O", "u", 16), "Front_Y": ("y", "O", "w", 1)})
            assert s["status"] == 3 and not s["relations_not_added"], s
            S2.append(s["sketch"])
            T2.append((16, 26, Z))
        loft(S2, T2, "Cut_Roll")
