"""HandleLinkShort: flat bar between pin A0 (bow, origin) and pin A (handle, along +x). Part y = 0 is the bow's mid-plane."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-CAD-PARTS/common.py").read())
d = new_part()
SIDE = plane_facing(d, "y")
with quiet():
    link = SK("Sketch_Link", SIDE, XZ(A=(20, 0), P1=(0, 6.7), P2=(0, -6.7), Q1=(20, 7), Q2=(20, -7)),
       {"BowEnd": ccw("O", "P1", "P2"), "HandleEnd": ccw("A", "Q2", "Q1"), "Top": ("line", "P1", "Q1"), "Bottom": ("line", "P2", "Q2"),
        "BowPin": ("circle", "O", 8), "HandlePin": ("circle", "A", 8)},
       [("same_z", "O", "A"), ("tangent", "Top", "BowEnd"), ("tangent", "Top", "HandleEnd"), ("tangent", "Bottom", "BowEnd"), ("tangent", "Bottom", "HandleEnd")],
       {"Pins_L": ("x", "O", "A", 20.2), "BowEnd_R": ("rad", "BowEnd", 6.7), "HandleEnd_R": ("rad", "HandleEnd", 7), "BowPin_D": ("dia", "BowPin", 8), "HandlePin_D": ("dia", "HandlePin", 8)})
    done(extrude_named(d, "Sketch_Link", "Boss_Link", 4, "Half_T", toward="+y", back_mm=4, back_name="Half_T_Back"))
    done(fillet_named(d, "Fillet_Edges", 1.5, near=[(-6.7, 4, 0), (-6.7, -4, 0)], radius_name="Edge_R"))
    SK("Sketch_SetScrews", SIDE, XZ(a=(-9, 0), a1=(-9, 1.25), b1=(0, 1.25), A=(20.2, 0), e1=(20.2, 1.25), f1=(30, 1.25), f=(30, 0)),
       {"Axis": ("c-line", "O", "A"), "s1": ("line", "O", "a"), "s2": ("line", "a", "a1"), "Wall0": ("line", "a1", "b1"), "s4": ("line", "b1", "O"),
        "t1": ("line", "A", "f"), "t2": ("line", "f", "f1"), "Wall1": ("line", "f1", "e1"), "t4": ("line", "e1", "A")},
       [("coincident", "A", "HP"), ("along_x", "s1"), ("along_x", "t1"), ("along_x", "Wall0"), ("along_x", "Wall1"), ("along_z", "s2"), ("along_z", "s4"), ("along_z", "t2"), ("along_z", "t4"), ("collinear", "Wall0", "Wall1")],
       {"TapDrill_R": ("z", "O", "b1", 1.25), "Out0": ("len", "s1", 9), "Out1": ("len", "t1", 9)}, refs={"HP": sketch_ref(d, link, "A")})
    done(revolve_named(d, "Sketch_SetScrews", "Cut_TapDrill_M3", cut=True))
finish("HandleLinkShort", (SMDB, "7075-T6 (SN)"), "Tap both end holes M3 for the set screws (drill 2.5); each screw sits on a small flat of its pin. Cut from 8 mm plate.", "Folding handle: short link, pin A0 (bow) to pin A (handle)")
