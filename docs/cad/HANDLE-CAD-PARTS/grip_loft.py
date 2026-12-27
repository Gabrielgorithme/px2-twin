"""The outside of one half of the grip, lofted through sections in plain tangent arcs: the shape the bones and side woods share (used by exec after common.py).
Frame of HandleWoodMiddle: origin at the top of the grip line, x to the front, z up along it, y sideways. half_grip(side) draws it on the +y (left) or -y (right) side.
GRIP rows: down the grip, back, front, half width, radius of side / ends / corners; rounded fits of the solved squared ovals (grip_a.py), 0.28 mm off at the worst."""
GRIP = [(-20, -47.45, 32.3, 25.4, 571.5, 400.0, 11.4), (-15, -42.95, 34.45, 24.1, 429.5, 400.0, 12.3), (-10, -33.05, 36.8, 22.45, 229.0, 264.5, 14.0), (-5, -14.15, 38.5, 20.45, 83.5, 82.0, 15.3),
        (0, -5.15, 39.5, 18.15, 54.0, 53.5, 14.6), (5, -2.15, 39.7, 16.4, 56.5, 58.0, 12.9), (12, -0.5, 39.55, 14.9, 98.5, 94.0, 9.7), (25, -0.9, 37.3, 14.2, 94.0, 89.5, 9.2), (40, -1.95, 35.25, 14.35, 61.0, 60.0, 10.6),
        (55, -3.7, 34.45, 14.75, 54.5, 56.5, 11.4), (70, -4.4, 34.8, 14.75, 52.5, 65.0, 11.8), (85, -3.85, 36.55, 14.3, 51.5, 400.0, 11.9), (100, -2.25, 40.4, 13.9, 54.5, 400.0, 11.7), (113, -0.35, 46.25, 14.05, 69.5, 400.0, 11.5),
        (124, 1.5, 53.2, 14.45, 91.0, 400.0, 11.5), (132, 2.95, 59.1, 14.8, 105.5, 400.0, 11.7)]


def corner_centre(a, b, Rs, Re, Rc):
    dx, dy, r1, r2 = a - Re, -(b - Rs), Rs - Rc, Re - Rc
    D = math.hypot(dx, dy)
    x = (D * D + r1 * r1 - r2 * r2) / (2 * D)
    h = math.sqrt(r1 * r1 - x * x)
    t = (dx / D, dy / D)
    return max(((t[0] * x - k * t[1] * h, b - Rs + t[1] * x + k * t[0] * h) for k in (1, -1)), key=sum)


def half_grip(side=1, rows=GRIP):
    """-> names of the section sketches, first to last; the loft feature is Boss_Grip"""
    S, names, tips = side, [], []
    top = plane_facing(d, "z")
    for u, v0, v1, b, Rs, Re, Rc in rows:
        n = ("Up%d" % -u) if u < 0 else ("Down%d" % u)
        a, c = (v1 - v0) / 2, (v1 + v0) / 2
        X, Y = corner_centre(a, b, Rs, Re, Rc)
        k1, k2 = Rs / (Rs - Rc), Re / (Re - Rc)
        j1, j2 = (X * k1, (b - Rs) + (Y - (b - Rs)) * k1), ((a - Re) + (X - (a - Re)) * k2, Y * k2)       # joints side/corner and corner/end
        P = lambda x, y: (c + x, S * y, -u)
        pl = top if u == 0 else ("Plane_" + n if plane_named(d, "Plane_" + n, top, abs(u), flip=u > 0, offset_name="Grip_" + n) else None)
        go = "cw" if S > 0 else "ccw"
        r = SK("Sketch_" + n, pl, {"b0": P(-a, 0), "e0": P(Re - a, 0), "k0": P(-j2[0], j2[1]), "q0": P(-X, Y), "s0": P(-j1[0], j1[1]), "cs": P(0, b - Rs), "s1": P(*j1), "q1": P(X, Y), "k1": P(*j2), "e1": P(a - Re, 0), "b1": P(a, 0), "m": P(0, 0)},
               {"Back": ("arc", "e0", "b0", "k0", go), "CornerBack": ("arc", "q0", "k0", "s0", go), "Side": ("arc", "cs", "s0", "s1", go), "CornerFront": ("arc", "q1", "s1", "k1", go), "Front": ("arc", "e1", "k1", "b1", go), "Middle": ("line", "b1", "b0"), "Mid": ("point", "m")},
               [("along_x", "Middle"), ("midpoint", "m", "Middle"), ("same_x", "m", "cs"), ("coincident", "O", "Middle"), ("coincident", "e0", "Middle"), ("coincident", "e1", "Middle"), ("equal", "Back", "Front"), ("equal", "CornerBack", "CornerFront"),
                ("tangent", "Back", "CornerBack"), ("tangent", "CornerBack", "Side"), ("tangent", "Side", "CornerFront"), ("tangent", "CornerFront", "Front")],
               {"Back_X": ("x", "O", "b0", abs(v0)), "Front_X": ("x", "O", "b1", v1), "End_R": ("rad", "Back", Re), "Corner_R": ("rad", "CornerBack", Rc), "Side_R": ("rad", "Side", Rs), "SideCentre_Y": ("y", "O", "cs", round(Rs - b, 3))})
        names.append(r["sketch"])
        tips.append(P(-j1[0], j1[1]))
    d.ClearSelection2(True)
    for n, t in zip(names, tips):
        assert d.Extension.SelectByID2(n, "SKETCH", t[0] / 1e3, t[1] / 1e3, t[2] / 1e3, True, 1, None, 0), n
    f = cast(d.FeatureManager, "IFeatureManager").InsertProtrusionBlend2(False, True, False, 1.0, 0, 0, 1.0, 1.0, True, True, False, 0, 0, 0, True, True, True, 0)
    assert f is not None, "loft refused"
    f = cast(f, "IFeature")
    f.Name = "Boss_Grip"
    d.ClearSelection2(True)
    print("%5.1f s Boss_Grip" % (time.time() - T0), mass(d)["volume_mm3"], "bodies", len(bodies(d)), rebuild(d))
    return names


def butt_round(toe=2.7, side=7.6, heel=10.0):
    """The round where the loft meets the butt: its radius runs from the toe's tip over the side to the heel, one named radius at each of the three corners of the rim.
    Heel 11 on the right bone; 10 on the left, where SolidWorks refuses 10.9 and 11.0 (12-27). SolidWorks numbers the corners its own way on each side, so the tip of the toe is checked."""
    fm, sm = cast(d.FeatureManager, "IFeatureManager"), cast(d.SelectionManager, "ISelectionMgr")
    arr = lambda *v: VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(v))
    for order in ((toe, side, heel), (heel, side, toe)):
        for turn in (1, -1):
            d.ClearSelection2(True)
            ed = sorted(((x["mid"][0], e) for e, x in find_edges(d) if x["key"].startswith("Boss_Grip:bspline|Cut_Butt")), key=lambda q: turn * q[0])
            assert len(ed) == 2, len(ed)
            for _, e in ed:
                sd = sm.CreateSelectData()
                sd.Mark = 1
                assert cast(e, "IEntity").Select4(True, sd)
            f = fm.FeatureFillet3(195, side / 1e3, side / 1e3, 0, C.swFeatureFilletType_VariableRadius, 0, 0, arr(*[r / 1e3 for r in order]), arr(0, 0, 0), arr(0, 0, 0), arr(0, 0, 0), arr(), arr(), arr())
            if f is None:
                continue
            f = cast(f, "IFeature")
            b = cast(cast(d, "IPartDoc").GetBodies2(0, False)[0], "IBody2")
            tip, low = b.GetExtremePoint(1, 0, 0)[1] * 1e3, b.GetExtremePoint(-.7, 0, -.7)[1] * 1e3
            print("round", order, turn, "toe x %.2f heel x %.2f" % (tip, low), mass(d)["volume_mm3"])
            if abs(tip - 52.09) < .05 and low > 1.4:
                break
            f.Select2(False, 0)
            d.Extension.DeleteSelection2(0)
            f = None
        if f is not None:
            break
    assert f is not None, "variable round refused"
    f.Name = "Fillet_Butt"
    dd = f.GetFirstDisplayDimension()
    for _ in range(3):
        D = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        D.Name = {toe: "Toe_R", side: "Side_R", heel: "Heel_R"}[round(D.Value, 3)]
        dd = f.GetNextDisplayDimension(dd)
    d.ClearSelection2(True)
    return {"feature": "Fillet_Butt", "volume_mm3": mass(d)["volume_mm3"], "bodies": len(bodies(d)), "errors": rebuild(d)}
