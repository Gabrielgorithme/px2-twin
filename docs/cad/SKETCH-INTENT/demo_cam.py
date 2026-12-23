"""SKETCH-INTENT demo: the base of the left cam from an empty part, drawn from intent (named round dimensions, relations, few
features). Run inside SolidWorks with sw_run_script(path=this file); about a minute. Part frame, mm, +z = string side.

Base only: plate, windows, bore, posts, both grooves. No strength patches, no fillets: this is not a part to machine or to simulate.
Set OUT before exec to save somewhere else; an existing file is never overwritten."""
OUT = globals().get("OUT") or time.strftime(r"C:/PX2work/sw_jobs/SKETCH-INTENT/DemoCam_%H%M%S.SLDPRT")
assert not os.path.exists(OUT), OUT
T0 = time.time()
d = cast(swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2")
TOP, FRONT, RIGHT = (plane_facing(d, a) for a in "zxy")      # by direction, not by name: templates differ
log = []


def done(r):
    log.append(r)
    print("%5.1f s" % (time.time() - T0), {k: v for k, v in r.items() if k not in ("ids", "axes")})
    assert not r.get("errors"), r
    return r


def P(**k):
    """Rough places in the part's own x, y on the Top Plane."""
    return {n: (v[0], v[1], 0.0) for n, v in k.items()}


# values used by more than one feature: change one, everything follows
globals_set(d, {"Layer_T": 4.2, "Groove_R": 1.5, "Flange_T": 0.6, "Window_R": 2.5, "Spoke_W": 4})

# ---- where things are: the only sketch with frame coordinates
frame = "frame coordinate from the bow model"
lay = done(sketch_from_intent(
    d, "Sketch_Layout", TOP,
    P(Track=(1, 1), StringPost=(13, 9), CablePost=(-8, 21)),
    {"pT": ("point", "Track"), "pS": ("point", "StringPost"), "pC": ("point", "CablePost")},
    dims={"Track_X": ("x", "O", "Track", 0.4394), "Track_Y": ("y", "O", "Track", 0.4932),
          "StringPost_X": ("x", "O", "StringPost", 12.5805), "StringPost_Y": ("y", "O", "StringPost", 8.5594),
          "CablePost_X": ("x", "O", "CablePost", 8.1149), "CablePost_Y": ("y", "O", "CablePost", 21.332)},
    why={"Track_X": "track eccentricity, " + frame, "Track_Y": "track eccentricity, " + frame, "StringPost_X": frame, "StringPost_Y": frame,
         "CablePost_X": frame, "CablePost_Y": frame}))
TRACK, SPOST, CPOST = (sketch_ref(d, lay, n) for n in ("Track", "StringPost", "CablePost"))

# ---- string-side layer: the let-out track, the nose, the neck, the cable post, the string post
done(sketch_from_intent(
    d, "Sketch_TrackPlate", TOP,
    P(T=(0.4, 0.5), A=(-33, 0.5), B=(0.4, -33), N=(0.4, -22.5), E=(9, -18), H1=(3.5, -6.7), H2=(-6.6, 3.5), C=(-8, 21), F=(-0.7, 18),
      G=(-13.5, 27), R=(-26.5, 7.4), J=(-30.5, 12), K=(-32.5, 7.4), S=(12.6, 8.6)),
    {"Track": ("arc", "T", "A", "B", "ccw"), "Nose": ("arc", "N", "B", "E", "ccw"), "NoseEdge": ("line", "E", "H1"),
     "Hub": ("arc", "O", "H1", "H2", "ccw"), "NeckEdge": ("line", "H2", "F"), "Post": ("arc", "C", "F", "G", "ccw"),
     "BackEdge": ("line", "G", "J"), "Rear": ("arc", "R", "J", "K", "ccw"), "TrackFlat": ("line", "K", "A"), "StringPost": ("circle", "S", 8)},
    [("coincident", "T", "TRACK"), ("coincident", "C", "CPOST"), ("coincident", "S", "SPOST"), ("same_x", "T", "N"), ("tangent", "Track", "Nose"),
     ("tangent", "Nose", "NoseEdge"), ("coincident", "O", "NoseEdge"), ("tangent", "NeckEdge", "Post"), ("tangent", "Post", "BackEdge"),
     ("tangent", "BackEdge", "Rear"), ("tangent", "Rear", "TrackFlat"), ("tangent", "TrackFlat", "Track"), ("along_y", "TrackFlat")],
    {"Track_R": ("rad", "Track", 33), "Nose_R": ("rad", "Nose", 10), "Rear_R": ("rad", "Rear", 6), "Post_R": ("rad", "Post", 8),
     "Hub_R": ("rad", "Hub", 7.5), "TrackFlat_L": ("len", "TrackFlat", 6.8788), "NeckRoot_X": ("x", "O", "H2", 6.6), "StringPost_D": ("dia", "StringPost", 8)},
    refs={"TRACK": TRACK, "CPOST": CPOST, "SPOST": SPOST}, why={"TrackFlat_L": "let-out track length, from the bow model"}))
done(extrude_named(d, "Sketch_TrackPlate", "Boss_TrackPlate", "=Layer_T", "Plate_T", toward="+z"))

# ---- cable-side layer: hub, arm to the string post, cable post
done(sketch_from_intent(
    d, "Sketch_CableLayer", TOP,
    P(P1=(-1.3, 11), P2=(11, -0.5), P3=(11.1, 3), Q=(12.6, 3), P4=(12.6, 4.5), S=(12.6, 8.6), P5=(12, 12.5), C=(-8, 21)),
    {"Hub": ("arc", "O", "P1", "P2", "ccw"), "ArmFront": ("line", "P2", "P3"), "ArmCorner": ("arc", "Q", "P3", "P4", "cw"),
     "ArmEnd": ("arc", "S", "P4", "P5", "ccw"), "ArmBack": ("line", "P5", "P1"), "CablePost": ("circle", "C", 16)},
    [("coincident", "S", "SPOST"), ("coincident", "C", "CPOST"), ("tangent", "Hub", "ArmFront"), ("tangent", "ArmFront", "ArmCorner"),
     ("tangent", "ArmCorner", "ArmEnd"), ("tangent", "ArmEnd", "ArmBack"), ("tangent", "ArmBack", "Hub")],
    {"Hub_R": ("rad", "Hub", 11), "ArmEnd_R": ("rad", "ArmEnd", 4), "ArmCorner_R": ("rad", "ArmCorner", 1.5),
     "ArmFront_Y": ("y", "O", "P2", 0.5), "CablePost_D": ("dia", "CablePost", 16)},
    refs={"SPOST": SPOST, "CPOST": CPOST}))
done(extrude_named(d, "Sketch_CableLayer", "Boss_CableLayer", "=Layer_T", "Cable_T", toward="-z"))

done(sketch_from_intent(d, "Sketch_Holes", TOP, P(C=(-8, 21)), {"Bore": ("circle", "O", 10), "PostHole": ("circle", "C", 7)},
                        [("coincident", "C", "CPOST")], {"Bore_D": ("dia", "Bore", 10), "PostHole_D": ("dia", "PostHole", 7)}, refs={"CPOST": CPOST}))
done(extrude_named(d, "Sketch_Holes", "Cut_Holes", cut=True, through=True))

# ---- four windows in one sketch: corners on two circles, spokes of one width between them
W = {"a1": (-15.3, 4.7), "b1": (-20.8, 11.9), "c1": (-26, 7.2), "a2": (-15.4, -4.5), "b2": (-26.9, -1.8), "c2": (-25.6, -8.6),
     "a3": (-10.5, -12.1), "b3": (-21.3, -16.5), "c3": (-14.7, -22.6), "a4": (-2.8, -16.3), "b4": (-6.1, -25.2), "n4": (0.4, -22.5),
     "a1s": (-15.8, 2.3), "a1e": (-13.3, 6.3), "b1s": (-22.4, 13.8), "b1e": (-18.8, 13.5), "c1s": (-27.7, 9.0), "c1e": (-26.6, 4.7),
     "a2s": (-14.4, -6.8), "a2e": (-14.8, -2.0), "b2s": (-29.4, -2.3), "b2e": (-26.4, 0.6), "c2s": (-28.0, -9.1), "c2e": (-24.6, -11.0),
     "a3s": (-8.2, -13.0), "a3e": (-11.4, -9.9), "b3s": (-23.0, -18.3), "b3e": (-22.3, -14.3), "c3s": (-16.4, -24.4), "c3e": (-12.5, -23.5),
     "a4s": (-1.3, -14.5), "a4e": (-4.9, -15.4), "b4s": (-6.1, -27.7), "b4e": (-8.5, -24.3), "n4s": (0.4, -27.7), "n4e": (3.7, -18.4), "X": (-10, 0)}
corner = {"A1": ("arc", "a1", "a1s", "a1e", "ccw"), "B1": ("arc", "b1", "b1s", "b1e", "cw"), "C1": ("arc", "c1", "c1s", "c1e", "ccw"),
          "A2": ("arc", "a2", "a2s", "a2e", "ccw"), "B2": ("arc", "b2", "b2s", "b2e", "cw"), "C2": ("arc", "c2", "c2s", "c2e", "ccw"),
          "A3": ("arc", "a3", "a3s", "a3e", "ccw"), "B3": ("arc", "b3", "b3s", "b3e", "cw"), "C3": ("arc", "c3", "c3s", "c3e", "ccw"),
          "B4": ("arc", "b4", "b4s", "b4e", "cw"), "A4": ("arc", "a4", "a4s", "a4e", "ccw"), "N4": ("arc", "n4", "n4s", "n4e", "ccw")}
edge = {"W1_low": ("line", "c1e", "a1s"), "W1_in": ("line", "a1e", "b1e"), "W1_out": ("line", "b1s", "c1s"),
        "W2_up": ("line", "a2e", "b2e"), "W2_out": ("line", "b2s", "c2s"), "W2_low": ("line", "c2e", "a2s"),
        "W3_up": ("line", "a3e", "b3e"), "W3_out": ("line", "b3s", "c3s"), "W3_low": ("line", "c3e", "a3s"),
        "W4_up": ("line", "a4e", "b4e"), "W4_out": ("line", "b4s", "n4s"), "W4_in": ("line", "n4e", "a4s")}
tangent = [("tangent", a, e) for a, es in {
    "A1": ("W1_low", "W1_in"), "B1": ("W1_in", "W1_out"), "C1": ("W1_out", "W1_low"), "A2": ("W2_up", "W2_low"), "B2": ("W2_up", "W2_out"),
    "C2": ("W2_out", "W2_low"), "A3": ("W3_up", "W3_low"), "B3": ("W3_up", "W3_out"), "C3": ("W3_out", "W3_low"), "A4": ("W4_up", "W4_in"),
    "B4": ("W4_up", "W4_out"), "N4": ("W4_out", "W4_in")}.items() for e in es]
done(sketch_from_intent(
    d, "Sketch_Windows", TOP, P(**W),
    {"Outer": ("c-circle", "O", 54), "Inner": ("c-circle", "O", 32), "Level": ("c-line", "O", "X"), **corner, **edge},
    tangent + [("equal", "A1", n) for n in ("B1", "C1", "A2", "B2", "C2", "A3", "B3", "C3", "B4")]
    + [("coincident", c, "Inner") for c in ("a1", "a2", "a3")] + [("coincident", c, "Outer") for c in ("c1", "b2", "c2", "b3", "c3")]
    + [("along_x", "Level"), ("along_x", "W4_out"), ("parallel", "W1_out", "BackEdge"), ("parallel", "W1_low", "W2_up"),
       ("parallel", "W2_low", "W3_up"), ("parallel", "W3_low", "W4_up"), ("concentric", "N4", "NoseEdge")],
    {"Outer_D": ("dia", "Outer", 54), "Inner_D": ("dia", "Inner", 32), "Level_L": ("len", "Level", 10), "Window_R": ("rad", "A1", "=Window_R"),
     "Rim_W": ("dist", "W1_out", "BackEdge", "=Spoke_W"), "Spoke12_W": ("dist", "W1_low", "W2_up", "=Spoke_W"),
     "Spoke23_W": ("dist", "W2_low", "W3_up", "=Spoke_W"), "Spoke34_W": ("dist", "W3_low", "W4_up", "=Spoke_W"),
     "Spoke12_A": ("angle", "Level", "W2_up", 13), "Window2_A": ("angle", "W2_up", "W2_low", 35), "Window1_A": ("angle", "W1_low", "W1_in", 40),
     "Window3_L": ("len", "W3_out", 9), "Nose_R": ("rad", "N4", 5.2), "Window4In_R": ("rad", "A4", 2.3), "Window4_A": ("angle", "W4_out", "W4_in", 38.5)},
    refs={"BackEdge": (-22.0288, 19.5475, 4.2), "NoseEdge": (5.4394, -31.1671, 4.2)}))
done(extrude_named(d, "Sketch_Windows", "Cut_Windows", cut=True, through=True))


# ---- grooves: one section, a half-round floor between two flanges, used four times
def section(name, plane, axis, sign, z, depth, face, ref, rough_at, body):
    """Half-round groove section, opening towards `sign` along the part axis `axis`. z = +1 / -1 layer. face: distance from the turning axis
    to the surface, None for a sweep (then `ref` is the rim edge that crosses the plane)."""
    def p(r, h):
        v = {"x": (rough_at + sign * r, body, h), "y": (body, rough_at + sign * r, h)}[axis]
        return v
    f = face or 0.0
    pts = {"M": p(f - depth + 1.5, 2.1 * z), "U0": p(f - depth + 1.5, 3.6 * z), "L0": p(f - depth + 1.5, 0.6 * z), "U1": p(f + .5, 3.6 * z),
           "L1": p(f + .5, 0.6 * z), "Z0": p(0, 0), "Z1": p(0, 4.2 * z)}
    ent = {"Floor": ("arc", "M", "U0", "L0", TURN[name]), "Upper": ("line", "U0", "U1"), "Lower": ("line", "L0", "L1"), "Open": ("line", "U1", "L1")}
    rel = [("tangent", "Floor", "Upper"), ("tangent", "Floor", "Lower"), ("along_" + axis, "Upper"), ("along_" + axis, "Lower"), ("along_z", "Open")]
    dims = {"Floor_R": ("rad", "Floor", "=Groove_R"), "Flange_T": ("z", "Z0", "L1", "=Flange_T")}
    refs = {}
    if face is None:
        ent["Rim"] = ("point", "Z0")
        refs["RIM"] = ref
        rel += [("pierce", "Z0", "RIM")]
        rel += [("same_" + axis, "M", "Z0")]                # depth = floor radius: the centre is on the rim
        dims["Overrun"] = (axis, "Z0", "U1", .5)
    else:
        ent["Axis"] = ("c-line", "Z0", "Z1")
        rel += [("along_z", "Axis")]
        if ref is not None:
            refs["AT"] = ref
            rel += [("coincident", "Z0", "AT")]
        dims["Axis_L"] = ("len", "Axis", 4.2)
        dims["Centre_R"] = (axis, "Z0", "M", f - depth + 1.5)
        dims["Overrun_R"] = (axis, "Z0", "U1", f + .5)
        if ref is None:
            del pts["Z0"]
            ent["Axis"] = ("c-line", "O", "Z1")
            dims["Flange_T"] = ("z", "O", "L1", "=Flange_T")
            dims["Centre_R"] = (axis, "O", "M", f - depth + 1.5)
            dims["Overrun_R"] = (axis, "O", "U1", f + .5)
    return done(sketch_from_intent(d, name, plane, pts, ent, rel, dims, refs=refs))


# which way the floor arc turns, seen from the + side of the part axis across the plane
TURN = {"Sketch_StringGroove": "cw", "Sketch_HubGroove": "cw", "Sketch_CablePostGroove": "ccw", "Sketch_StringPostGroove": "cw"}

section("Sketch_StringGroove", FRONT, "y", -1, 1, 1.5, None, (0.0, -32.5039, 0.0), -32.5, 0.0)
done(sweep_named(d, "Sketch_StringGroove", (-32.5606, 4.0, 0.0), "Cut_StringGroove"))      # both ways from the section, up to the hub and to the cable post
section("Sketch_HubGroove", RIGHT, "x", -1, -1, 1.5, 11.0, None, 0.0, 0.0)
done(revolve_named(d, "Sketch_HubGroove", "Cut_HubGroove", cut=True, angle_deg=165, angle_name="ToNose_A", back_deg=98, back_name="ToArm_A"))
plane_named(d, "Plane_CablePost", FRONT, through=CPOST)
section("Sketch_CablePostGroove", "Plane_CablePost", "y", -1, -1, 1.5, 8.0, CPOST, 21.3, -8.1149)
done(revolve_named(d, "Sketch_CablePostGroove", "Cut_CablePostGroove", cut=True))
plane_named(d, "Plane_StringPost", FRONT, through=SPOST)
section("Sketch_StringPostGroove", "Plane_StringPost", "y", -1, 1, 1.5, 4.0, SPOST, 8.6, 12.5805)
done(revolve_named(d, "Sketch_StringPostGroove", "Cut_StringPostGroove", cut=True))

secs = time.time() - T0
d.Extension.SaveAs3(OUT, 0, 1, None, None, 0, 0)
result = {"file": OUT, "seconds": round(secs, 1), "volume_mm3": mass(d)["volume_mm3"], "bodies": len(bodies(d)), "errors": whats_wrong(d)}
print(result)
