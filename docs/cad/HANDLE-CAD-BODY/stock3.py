"""Third part of stock.py: the hole sketches of HandleStock measured from its origin, at the places they had."""
exec(open(r"C:/PX2work/wt2/w2/docs/cad/HANDLE-CAD-BODY/lib.py").read())
d = active_doc()
assert d.GetTitle().startswith("HandleStock")
activate(d)
WHY = "the place it had: "
with quiet():
    loosen(d, "Sketch8", ["Arc1", "Arc3"])
    print(sketch_edit(d, "Sketch8", relations=[("equal", "Arc1", "Arc3"), ("same_x", "Arc1.center", "Arc3.center")],
                      dims={"Riser_D": ("dia", "Arc3", 3.3), "Riser_X": ("x", "O", "Arc3.center", 3), "Riser_Y": ("y", "O", "Arc3.center", 6.7978), "Riser_Pitch": ("y", "Arc3.center", "Arc1.center", 30)}, why={"Riser_Y": WHY + "riser holes"})["status"])
    loosen(d, "Sketch12", ["Arc1", "Arc2"])
    print(sketch_edit(d, "Sketch12", relations=[("concentric", "Arc1", "Arc2")],
                      dims={"Front_D": ("dia", "Arc1", 4.1), "Front_Head_D": ("dia", "Arc2", 7.1), "Front_Y": ("y", "O", "Arc1.center", 29.5), "Front_Z": ("z", "O", "Arc1.center", 5.3317)}, why={"Front_Z": WHY + "the Tensioner's hole"})["status"])
    loosen(d, "Sketch13", ["Arc2", "Arc6"])
    print(sketch_edit(d, "Sketch13", relations=[("equal", "Arc2", "Arc6")],
                      dims={"Cross_D": ("dia", "Arc2", 4.1), "Low_Y": ("y", "O", "Arc2.center", 16.7406), "Low_Z": ("z", "O", "Arc2.center", 18.5985), "High_Y": ("y", "O", "Arc6.center", 23.4092), "High_Z": ("z", "O", "Arc6.center", 10)},
                      why={k: WHY + "holes of the side plates" for k in ("Low_Y", "Low_Z", "High_Y")})["status"])
    print(rebuild(d), mass(d)["volume_mm3"])
    for n in ("Sketch8", "Sketch12", "Sketch13", "Sketch18"):
        sk = cast(cast(feature(d, n), "IFeature").GetSpecificFeature2(), "ISketch")
        X = cast(cast(sk.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
        for g in sk.GetSketchSegments():
            c = cast(cast(g, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
            q = (c.X * 1e3, c.Y * 1e3, c.Z * 1e3)
            print(n, cast(g, "ISketchSegment").GetName(), [round(sum(q[i] * X[3 * i + j] for i in range(3)) + X[9 + j] * 1e3, 4) for j in range(3)])
