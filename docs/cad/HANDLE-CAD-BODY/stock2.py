"""Second half of stock.py: HandleStock, the shared blank of HandleLeft and HandleRight, 21 mm shorter. Part axes: x = thickness from the inside face, y = frame B's -x, z = frame B's z.
Old grip features go; the outline and the lever's room are corrected in their own sketches."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
T0 = time.time()


def ok(what):
    bad = [(w["fonction"], w["nom"]) for w in rebuild(d)]
    print("%5.1f s" % (time.time() - T0), what, "volume", mass(d)["volume_mm3"], "bodies", len(bodies(d)), "errors", bad)
    return bad


def show_sketch(n):
    sk = cast(cast(feature(d, n), "IFeature").GetSpecificFeature2(), "ISketch")
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        o = cast(g, "ISketchLine" if g.GetType() == 0 else "ISketchArc")
        a, b = (cast(x, "ISketchPoint") for x in (o.GetStartPoint2(), o.GetEndPoint2()))
        print("   ", g.GetName(), "c" if g.ConstructionGeometry else "", [round(v * 1e3, 3) for v in (a.X, a.Y, b.X, b.Y)], "" if g.GetType() == 0 else round(o.GetRadius() * 1e3, 3))


d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)
with quiet():
    # 4. the arm's taper with its R40, seen from above
    r = sketch_from_intent(d, "Sketch_Taper", plane_facing(d, "z"),
        points={"a": (13, 6.8, 0), "b": (10.754, -6.416, 0), "t": (0.75, -35, 0), "u": (20, -35, 0), "v": (20, 6.8, 0), "c": (-27, 6.8, 0), "Z": (13, 0, 0)},
        entities={"Bend": ("arc", "c", "a", "b", "cw"), "Taper": ("line", "b", "t"), "End": ("line", "t", "u"), "Out": ("line", "u", "v"), "Back": ("line", "v", "a"), "Bend_At": ("point", "Z")},
        relations=[("along_x", "End"), ("along_y", "Out"), ("along_x", "Back"), ("same_x", "a", "Z"), ("same_y", "c", "a"), ("tangent", "Bend", "Taper"), ("coincident", "Z", "Taper"), ("same_y", "O", "Z")],
        dims={"Flat_T": ("x", "O", "Z", 13), "Tip_T": ("x", "O", "t", 0.75), "Tip_Y": ("y", "O", "t", 35), "Bend_R": ("rad", "Bend", 40), "Out_X": ("x", "O", "u", 20)})
    print(extrude_named(d, r, "Cut_Taper", cut=True, through=True))
    # 5. the lever's room, straight to its floor, its corner in the sketch
    r = sketch_from_intent(d, "Sketch_LeverRoom", plane_facing(d, "x"),
        points={"P0": (0, -24, -9.96), "P1": (0, -10.76, -8.34), "c": (0, -9.8, -16.3), "P2": (0, -4.15, -10.65), "P3": (0, 12, -28), "P4": (0, -24, -28), "K": (0, -8, -8)},
        entities={"Roof": ("line", "P0", "P1"), "Corner": ("arc", "c", "P1", "P2", "cw"), "Slope": ("line", "P2", "P3"), "Low": ("line", "P3", "P4"), "Front": ("line", "P4", "P0"), "Room_At": ("point", "K")},
        relations=[("collinear", "Roof", "UnderEdge"), ("tangent", "Roof", "Corner"), ("tangent", "Corner", "Slope"), ("along_y", "Low"), ("along_z", "Front"), ("coincident", "K", "Slope"), ("coincident", "K", "Roof")],
        dims={"Room_R": ("rad", "Corner", 8), "Slope_A": ("angle", "Slope", "Low", 45), "Room_Y": ("y", "O", "K", 8), "Front_Y": ("y", "O", "P4", 24), "Low_Z": ("z", "O", "P4", 28)},
        refs={"UnderEdge": (0, -25, -10.087)})
    print(extrude_named(d, r, "Cut_LeverRoom", 8.2, "Room_T", cut=True, toward="+x"))
    print(fillet_named(d, "Fillet_RoomFloor", 2, near=[(8.2, 2, -18)], radius_name="Floor_R"))
    ok("room")
