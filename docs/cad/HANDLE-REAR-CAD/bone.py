"""HandleBoneLeft / HandleBoneRight (the grip's metal halves): the rear carried up to the seam, the key's upper slot closed towards the outside, room for the strip's pegs (docs/handles/rear/CAD.md).
His sketches are corrected: Sketch_Neck (the plate's outline gets room above the arm), Sketch_Top (steps over the new rear), Sketch_PlatePocket (its lower edge is the new rear's outline), Sketch_KeySlots (upper slot in its own sketch: another depth).
state["bone_side"]: 1 left, -1 right; state["rear_save"]: save at the end. x, z as in the part; y times the side."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
SD = state.get("bone_side", 1)
NAME = "HandleBoneLeft" if SD > 0 else "HandleBoneRight"
OUT_, IN_ = ("+y", "-y") if SD > 0 else ("-y", "+y")
d = begin(NAME)
SIDE = plane_facing(d, "y")
v0 = mass(d)["volume_mm3"]
state["bone_inv"] = inventory(d)
AT = lambda y, **k: {n: (v[0], y * SD, v[1]) for n, v in k.items()}
A18 = math.radians(18)
U, N = (math.cos(A18), math.sin(A18)), (-math.sin(A18), math.cos(A18))       # level with the folded-down handle, and square to it
L = lambda s, h: (U[0] * s + N[0] * h, U[1] * s + N[1] * h)
on1 = lambda x: (9 + x * math.sin(A18)) / math.cos(A18)                       # his arm's top line
ez = lambda x: 2.1 / math.cos(math.radians(24.8)) + x * math.tan(math.radians(24.8))
c6, s6 = math.cos(math.radians(6)), math.sin(math.radians(6))
K = lambda u, v: (-36.73 + u * c6 - v * s6, -15.83 + u * s6 + v * c6)          # the key's own line, u from the pin


def seg(sk, p, q):
    """name of a sketch's line between two places (x, z), either way round"""
    return min((min(math.dist(a, p) + math.dist(b, q), math.dist(a, q) + math.dist(b, p)), n) for n, a, b in LINES[sk])[1]


def read(sk):
    s = cast(cast(feature(d, sk), "IFeature").GetSpecificFeature2(), "ISketch")
    T = cast(cast(s.ModelToSketchTransform, "IMathTransform").Inverse(), "IMathTransform").ArrayData
    at = lambda p: tuple((p.X * T[i] + p.Y * T[3 + i] + T[9 + i]) * 1e3 for i in (0, 2))
    r, S_ = [], s.GetSketchSegments()
    for g in S_:
        t = cast(g, "ISketchSegment")
        if t.GetType() in (0, 1):
            k = cast(g, "ISketchLine" if t.GetType() == 0 else "ISketchArc")
            r.append((t.GetName(), at(cast(k.GetStartPoint2(), "ISketchPoint")), at(cast(k.GetEndPoint2(), "ISketchPoint"))))
    return r


def end(sk, n, p):
    """"Line.start" or "Line.end", whichever lies at p"""
    _, a, b = next(x for x in LINES[sk] if x[0] == n)
    return n + (".start" if math.dist(a, p) < math.dist(b, p) else ".end")


def edges_at(pts, tol=0.7):
    """the model edges nearest rounded places, each once -> places exactly on them"""
    out, seen = [], []
    E = [cast(e, "IEdge") for b_ in SI._H().body_list(d) for e in b_.GetEdges()]
    for p in pts:
        q = [p[0] / 1e3, p[1] * SD / 1e3, p[2] / 1e3]
        dist, i = min((math.dist(e.GetClosestPointOn(*q)[:3], q) * 1e3, i) for i, e in enumerate(E))
        assert dist < tol, (p, dist)
        if i not in seen:
            seen.append(i)
            out.append(tuple(v * 1e3 for v in E[i].GetClosestPointOn(*q)[:3]))
    return out


def top_faces():
    """flat faces level with the handle, looking up"""
    r = []
    for b_ in SI._H().body_list(d):
        for f in b_.GetFaces():
            f = cast(f, "IFace2")
            n = f.Normal
            if abs(n[0] - N[0]) < 1e-4 and abs(n[2] - N[1]) < 1e-4:
                r.append(f)
    return r


def pegs(name, plane, y, at):
    """keyhole pockets under the new rear's top edge: each stands square to that edge"""
    P, E_, R_, D_ = {}, {}, [], {}
    refs = {"Crest": sk_arc(d, "Sketch_PlatePocket", 40), "Level": sk_line(d, "Sketch_PlatePocket", *[(q[0], 6.9 * SD, q[1]) for q in (LV)])}
    for i, (x, on) in enumerate(at):
        if on == "Level":
            m, c = N, (x, (4.6 + x * math.sin(A18)) / math.cos(A18))
        else:
            r = 40 - 1.4
            c = (x, -34.4 + math.sqrt(r * r - (x + 22.7) ** 2))
            m = ((c[0] + 22.7) / r, (c[1] + 34.4) / r)
        t, k = (m[1], -m[0]), chr(65 + i)
        h = math.sqrt(1.05 ** 2 - .85 ** 2)
        pt = lambda a, b_: (c[0] + t[0] * a + m[0] * b_, y * SD, c[1] + t[1] * a + m[1] * b_)
        P.update({k + "c": pt(0, 0), k + "r": pt(.85, h), k + "l": pt(-.85, h), k + "ru": pt(.85, 2.2), k + "lu": pt(-.85, 2.2), k + "u": pt(0, 2.2), k + "e": pt(0, 1.4)})
        E_.update({k + "Round": ("arc", k + "c", k + "r", k + "l", "ccw"), k + "Right": ("line", k + "r", k + "ru"), k + "Left": ("line", k + "l", k + "lu"), k + "Over": ("line", k + "lu", k + "ru"), k + "Axis": ("c-line", k + "c", k + "e")})
        R_ += [("parallel", k + "Right", k + "Axis"), ("parallel", k + "Left", k + "Axis"), ("perpendicular", k + "Over", k + "Axis"), ("coincident", k + "e", on), ("symmetric", k + "r", k + "l", k + "Axis")]
        R_ += [("perpendicular", k + "Axis", "Level")] if on == "Level" else [("coincident", "CC", k + "Axis")]
        R_ = [q for q in R_ if q[0] != "point"]
        E_.pop(k + "u", None); P.pop(k + "u")
        n = "" if i == 0 else "2"
        D_.update({"Peg%d_X" % (i + 1): ("x", "O", k + "c", abs(x)), "Peg_D" + n: ("rad", k + "Round", 1.05), "Neck_W" + n: ("dist", k + "Right", k + "Left", 1.7), "Under_Edge" + n: ("len", k + "Axis", 1.4), "Over_L" + n: ("len", k + "Right", round((2.2 - h) / .05) * .05)})
    if any(on == "Crest" for _, on in at):
        refs["CC"] = sk_point(d, "Sketch_PlatePocket", (-22.7, 6.9 * SD, -34.4))
    else:
        refs.pop("Crest")
    if not any(on == "Level" for _, on in at):
        refs.pop("Level")
    return SK(name, plane, P, E_, R_, D_, refs=refs)


def sk_arc(d, name, r):
    """the arc of a sketch with this radius"""
    s = cast(cast(feature(d, name), "IFeature").GetSpecificFeature2(), "ISketch")
    S_ = s.GetSketchSegments()
    g = next(g for g in S_ if cast(g, "ISketchSegment").GetType() == 1 and abs(cast(g, "ISketchArc").GetRadius() * 1e3 - r) < 1e-3)
    return SI._Ref(cast(g, "ISketchSegment"), "ISketchSegment")


LINES = {s: read(s) for s in ("Sketch_Neck", "Sketch_Top", "Sketch_PlatePocket", "Sketch_KeySlots")}
step = lambda t: print("%5.1f s" % (time.time() - T0), t, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
with quiet():
    for n in ("Fillet_Slot1Outer", "Fillet_SlotEdges", "Fillet_PocketFloor", "Fillet_Slot2Rear", "Fillet_KeySlots"):
        drop(d, [n])
    # the plate's outline: room above the arm for the new rear; what is over it goes with Cut_Top and the pocket, as before
    s = "Sketch_Neck"
    top, front = seg(s, (14, 14.01), (-36.17, -2.29)), seg(s, (14, -30), (14, 14.01))
    done(sketch_edit(d, s, remove=[front], points={**AT(4.2, r1=(-30, 11), r2=(14, 11)), end(s, top, (14, 14.01)): (-30, 4.2 * SD, on1(-30))}, entities={"RearUp": ("line", end(s, top, (14, 14.01)), "r1"), "RearOver": ("line", "r1", "r2"), "Front": ("line", "r2", end(s, seg(s, (-.36, -30), (14, -30)), (14, -30)))},
                     relations=[("along_z", "RearUp"), ("along_x", "RearOver"), ("along_z", "Front")], dims={"Rear_X": ("x", "O", "r1", 30), "RearOver_Z": ("z", "O", "r1", 11)}))
    step("neck")
    s = "Sketch_Top"
    l1, back = seg(s, (-60, -10.03), (-7.07, 7.17)), seg(s, (-60, 45), (-60, -10.03))
    l3 = seg(s, (4.64, 7.29), (30.38, 15.66))
    arc1 = seg(s, (-7.066, 7.167), (-4.95, 7.455))
    done(sketch_edit(d, s, remove=[l1], points={k: (v[0], 0, v[1]) for k, v in dict(q1=(-30, on1(-30)), q2=(-30, 9), q3=(-12, 9), q4=(-12, on1(-12))).items()},
                     entities={"ArmTop": ("line", end(s, back, (-60, -10.03)), "q1"), "RearUp": ("line", "q1", "q2"), "RearOver": ("line", "q2", "q3"), "RearDown": ("line", "q3", "q4"), "ArmTopFront": ("line", "q4", end(s, arc1, (-7.066, 7.167)))},
                     relations=[("collinear", "ArmTop", "NeckTop"), ("collinear", "ArmTopFront", "NeckTop"), ("parallel", l3, "ArmTopFront"), ("tangent", arc1, "ArmTopFront"), ("along_z", "RearUp"), ("along_x", "RearOver"), ("along_z", "RearDown")],
                     dims={"Rear_X": ("x", "O", "q1", 30), "RearOver_Z": ("z", "O", "q2", 9), "RearFront_X": ("x", "O", "q4", 12)},
                     refs={"NeckTop": sk_line(d, "Sketch_Neck", (-36.169, 4.2 * SD, -2.289), (-30, 4.2 * SD, on1(-30)))}))
    step("top")
    # room for the handle's middle above the arm: floor 7.75 from the middle, reached from the inside
    bar("Sketch_BackField")
    plane_new("Plane_MiddleRoom", SIDE, 7.75, "Room_Y", flip=SD < 0)
    SK("Sketch_MiddleRoom", "Plane_MiddleRoom", AT(7.75, a=(-30.5, on1(-30.5)), b=(-11, on1(-11)), c=(-11, 10), e=(-30.5, 10)), {"Floor": ("line", "a", "b"), "Fr": ("line", "b", "c"), "Over": ("line", "c", "e"), "Rear": ("line", "e", "a")},
       [("collinear", "Floor", "NeckTop"), ("along_z", "Fr"), ("along_z", "Rear"), ("along_x", "Over")], {"Rear_X": ("x", "O", "a", 30.5), "Front_X": ("x", "O", "b", 11), "Over_Z": ("z", "O", "c", 10)}, refs={"NeckTop": sk_line(d, "Sketch_Neck", (-36.169, 4.2 * SD, -2.289), (-30, 4.2 * SD, on1(-30)))})
    done(extrude_named(d, "Sketch_MiddleRoom", "Cut_MiddleRoom", 4, "In_L", cut=True, toward=IN_))
    bar()
    step("middle's room")
    # the key's slots: the upper one stops 7.3 from the middle now, so it is its own sketch and depth; same four flanks
    s = "Sketch_KeySlots"
    q = [K(u, v) for u, v in ((19, 7.55), (37.1, 7.55), (37.1, 13.25), (19, 13.25))]
    done(sketch_edit(d, s, remove=[seg(s, q[i], q[(i + 1) % 4]) for i in range(4)]))
    bar("Sketch_Pins")
    SK("Sketch_KeySlotUp", "Plane_Inside", AT(4.2, a=q[0], b=q[1], c=q[2], e=q[3]), {"Low": ("line", "a", "b"), "Fr": ("line", "b", "c"), "Top": ("line", "c", "e"), "Rear": ("line", "e", "a")},
       [("parallel", "Low", "Key"), ("parallel", "Top", "Key"), ("perpendicular", "Fr", "Key"), ("perpendicular", "Rear", "Key")],
       {"SlotRear_U": ("dist", "PinB", "Rear", 19), "Slot_L": ("dist", "Rear", "Fr", 18.1), "SlotLow_V": ("dist", "PinB", "Low", 7.55), "Slot_H": ("dist", "Low", "Top", 5.7)},
       refs={"PinB": sk_point(d, "Sketch_Places", (-36.73, 4.2 * SD, -15.83)), "Key": sk_line(d, "Sketch_Places", (K(0, 0)[0], 4.2 * SD, K(0, 0)[1]), (K(60, 0)[0], 4.2 * SD, K(60, 0)[1]))})
    done(extrude_named(d, "Sketch_KeySlotUp", "Cut_KeySlotUp", 3.1, "Slot_T", cut=True, toward=OUT_))
    low = [K(u, v) for u, v in ((7.8, -3.55), (21.3, -3.55), (21.3, 3.55), (7.8, 3.55))]
    done(fillet_named(d, "Fillet_KeySlots", 2, near=[(x, 6.5 * SD, z) for x, z in low] + [(x, 5.5 * SD, z) for x, z in (q[1], q[2])], radius_name="Slot_R", tangent=False))
    done(fillet_named(d, "Fillet_Slot2Rear", 1.5, near=[(x, 5.5 * SD, z) for x, z in (q[0], q[3])], radius_name="SlotRear_R", tangent=False))
    bar()
    step("slots")
    # the side plates' room: its lower edge is the new rear's outline
    s = "Sketch_PlatePocket"
    a52 = math.radians(5.2)
    ru, rn = (math.sin(a52), math.cos(a52)), (math.cos(a52), -math.sin(a52))   # up the rear edge, and into the metal
    X = lambda n1, h1, n2, h2: ((h1 * n2[1] - h2 * n1[1]) / (n1[0] * n2[1] - n2[0] * n1[1]), (n1[0] * h2 - n2[0] * h1) / (n1[0] * n2[1] - n2[0] * n1[1]))
    fc = X(N, 4.4 + 1.1, rn, -28.05 - 1.1)                                     # foot corner's centre, in the air
    C0, R0, HR = (-22.7, -34.4), 40.0, 2.5

    def on_circle(n, h, c, r, sign):
        k = h - (c[0] * n[0] + c[1] * n[1])
        w = math.sqrt(r * r - k * k) * sign
        return (c[0] + n[0] * k - n[1] * w, c[1] + n[1] * k + n[0] * w)
    rc = max((on_circle(rn, -28.05 + 1.5, C0, R0 - 1.5, k) for k in (1, -1)), key=lambda p: p[1])
    hc = max((on_circle(N, 6 + HR, C0, R0 + HR, k) for k in (1, -1)), key=lambda p: p[0])
    far = lambda c, p, r: (c[0] + (p[0] - c[0]) * r / math.dist(c, p), c[1] + (p[1] - c[1]) * r / math.dist(c, p))
    fe = L(5.6, 6)
    e3 = math.tan(math.radians(24.8))
    f0 = 2.1 / math.cos(math.radians(24.8))                                    # plate edge z = f0 + e3 x ; front end: U.p = 5.6
    xe = (5.6 - U[1] * f0) / (U[0] + U[1] * e3)
    edge, rear = seg(s, (-27.161, -10.237), (62, 30.961)), seg(s, (-31.9, 35), (-31.9, -4.05))
    gone = [seg(s, a, b) for a, b in (((-31.135, -6.703), (-31.556, -8.684)), ((-31.556, -8.684), (-28.348, -10.66)), ((-28.348, -10.66), (-27.748, -10.405)), ((-27.748, -10.405), (-27.161, -10.237)))]
    hump, turn = seg(s, (-31.467, -5.293), (-31.135, -6.703)), seg(s, (-31.9, -4.05), (-31.467, -5.293))
    he, es = end(s, hump, (-31.135, -6.703)), end(s, edge, (-27.161, -10.237))
    done(sketch_edit(d, s, remove=gone, points={**AT(6.9, f1=(fc[0] - N[0] * 1.1, fc[1] - N[1] * 1.1), fc=fc, f2=(fc[0] + rn[0] * 1.1, fc[1] + rn[1] * 1.1), r1=(rc[0] - rn[0] * 1.5, rc[1] - rn[1] * 1.5), rc=rc, r2=far(C0, rc, R0), C=C0, h1=far(C0, hc, R0), hc=hc, h2=(hc[0] - N[0] * HR, hc[1] - N[1] * HR), fe=fe),
                                                     he: (-31.293, 6.9 * SD, -5.56), es: (xe, 6.9 * SD, f0 + e3 * xe)},
                     entities={"Foot": ("line", he, "f1"), "FootCorner": ccw("fc", "f1", "f2"), "RearEdge": ("line", "f2", "r1"), "RearCorner": cw("rc", "r1", "r2"), "Crest": cw("C", "r2", "h1"), "Hollow": ccw("hc", "h1", "h2"), "Level": ("line", "h2", "fe"), "FrontEnd": ("line", "fe", es)},
                     relations=[("parallel", "Foot", "NeckTop"), ("parallel", "Level", "NeckTop"), ("perpendicular", "FrontEnd", "Level")] + chain("Foot", "FootCorner", "RearEdge", "RearCorner", "Crest", "Hollow", "Level"),
                     dims={"Cutter_R": ("rad", turn, 2), "FootCorner_R": ("rad", "FootCorner", 1.1), "RearCorner_R": ("rad", "RearCorner", 1.5), "Crest_R": ("rad", "Crest", 40), "Hollow_R": ("rad", "Hollow", 2.5), "CrestCentre_X": ("x", "O", "C", 22.7), "CrestCentre_Z": ("z", "O", "C", 34.4),
                           "Foot_D": ("dist", "O", "Foot", 4.4), "Level_D": ("dist", "O", "Level", 6), "RearEdge_A": ("angle", rear, "RearEdge", 5.2), "RearEdge_D": ("dist", "O", "RearEdge", 28.05), "FrontEnd_D": ("dist", "O", "FrontEnd", 5.6)},
                     refs={"NeckTop": sk_line(d, "Sketch_Neck", (-36.169, 4.2 * SD, -2.289), (-30, 4.2 * SD, on1(-30)))}, why={"RearEdge_A": "parallel to the bow's rear face, 23.227 degrees off upright, handle down"}))
    step("rear")
    LV = next((a, b_) for n_, a, b_ in read(s) if min(math.dist(a, fe), math.dist(b_, fe)) < .05 and abs((a[0] - b_[0]) * N[0] + (a[1] - b_[1]) * N[1]) < 1e-3)
    bar("Sketch_PlateCorner")
    done(fillet_named(d, "Fillet_PocketFloor", 1.0, near=[(20, 6.9 * SD, ez(20)), (-31.9, 6.9 * SD, -3)], radius_name="Floor_R"))
    bar("Fillet_Hollows")
    done(fillet_named(d, "Fillet_SlotEdges", 1, near=[(K(*p)[0], 4.2 * SD, K(*p)[1]) for p in ((15, -3.55), (28, 7.55))], radius_name="Edge_R"))
    w = 2 - 2 / math.sqrt(2)
    done(fillet_named(d, "Fillet_Slot1Outer", 1, near=[(K(*p)[0], 9.2 * SD, K(*p)[1]) for p in ((14.5, -3.55), (7.8 + w, -3.55 + w), (21.3 - w, -3.55 + w))], radius_name="Outer_R", tangent=False))
    bar()
    step("rounds")
    if SD > 0 and state.get("lever_c", True):                        # the sharp edge a finger met: the lever pocket's rim, then the front edge above it
        rim = [(19.34, 14.54, -15.16), (27.37, 14.26, -15.21), (34.99, 12.49, -15.56), (37.0, 10.69, -7.1), (35.78, 12.63, 1.95), (35.34, 13.49, 9.78)]
        for nm, ix in (("LeverRimLow_C", (0,)), ("LeverRimCorner_C", (1, 2)), ("LeverRimSide_C", (3, 4, 5))):    # in one feature SolidWorks refuses 1.0; in this order it takes it
            chamfer(nm, edges_at([rim[i] for i in ix], 1.5), 1.0, nm, tangent=False, kind=1)
        chamfer("LeverFront_C", edges_at([(27, 9.2, 14.56), (32.5, 9.2, 15.87), (35.51, 9.2, 12.48)], 1.5), 1.0, "LeverFront_C", tangent=False, kind=1)
        step("lever's bevels")
    # snap pockets for the strip's pegs: round 2.1, middle 1.4 under the edge, neck 1.7. Rear two from the inside, front two from the outside
    pegs("Sketch_PegsRear", "Plane_MiddleRoom", 7.75, [(-25.4, "Crest"), (-21.8, "Crest")])
    done(extrude_named(d, "Sketch_PegsRear", "Cut_PegsRear", 0.9, "Peg_T", cut=True, toward=OUT_))
    pegs("Sketch_PegsFront", "Plane_Outside", 9.2, [(-4.9, "Level"), (1, "Level")])
    done(extrude_named(d, "Sketch_PegsFront", "Cut_PegsFront", 1.55, "Peg_T", cut=True, toward=IN_))
    # one hole a side for the strip's front peg, drilled by hand from above after a strip has been tried
    hx, hz = L(30.1, 5.5)
    hy = 6.65 if SD > 0 else -7.35
    face = min((f for f in top_faces()), key=lambda f: math.dist(f.GetClosestPointOn(hx / 1e3, hy / 1e3, hz / 1e3)[:3], (hx / 1e3, hy / 1e3, hz / 1e3)))
    sk = sketch_from_intent(d, "Sketch_PegHole", face, {"H": (hx, hy, hz), "e1": (fe[0], 6.9 * SD, fe[1]), "e2": (fe[0], 4.5 * SD, fe[1])}, {"Hole": ("circle", "H", 1), "FrontEdge": ("c-line", "e1", "e2")}, [("coincident", "e1", "Fe"), ("along_y", "FrontEdge")],
                            {"Hole_D": ("dia", "Hole", 2), "Hole_Y": ("y", "O", "H", abs(hy)), "Hole_S": ("dist", "FrontEdge", "H", 24.5), "Edge_L": ("len", "FrontEdge", 2.4)}, refs={"Fe": sk_point(d, "Sketch_PlatePocket", (fe[0], 6.9 * SD, fe[1]))})
    done(sk)
    done(extrude_named(d, sk, "Drill_PegHole", 2.8, "Hole_L", cut=True, toward="-z"))
    step("strip's pockets and hole")
    print([n for n, _ in tree_names(d)][40:])
    if state.get("rear_save"):
        save(d, add_note("Rear carried up to the seam (1 January 2027). Key slots: each flank in one pass in one set-up, from the lip down through the new metal; no proud step above the lip. Snap pockets for the soft strip: 2 mm flat end mill, neck 1.7, round 2.1; rear two from the inside 0.9 deep, front two from the outside 1.55 deep. "
                         "The 2.0 hole on top at the front is drilled by hand, 2.8 deep, only after one strip has been printed and tried on." + (" Lever pocket's rim and the front edge above it: bevel 1.0." if SD > 0 else "")), strict=False)
    step_out(tag="_a")
