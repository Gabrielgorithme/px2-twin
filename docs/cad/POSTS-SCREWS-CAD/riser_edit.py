"""Run 28-29 December, on a copy, then on his files. The riser halves, drawn in RiserStock (Left and Right follow). Three runs of run_edit.py; not for cad_rehearse.py (it reads common.py).
  STAGE "holes": the two 5H7 pin holes at each post, M3 holes still there. Before the assembly's mates move.
  STAGE "shape": after they moved: M3 holes out, 10 mm hole to 6 (ream 6H7), pocket's side towards the limb flat, 0.3 at the pin holes' edges.
  STAGE "front": the front-most M4 hole 2.5 -> 6.0 deep (the other one is 6.0 already), and the two long edges under the front holder broken 0.6 (FEWER-SCREWS: the holder's pocket stands 0.05 from them). Both M4 stay.
FN="look", SAVE=False first. Frame: riser's own, web z -2.1 to 2.9, plate z -6.2 to 7.0; post axis (-7.641, -70), towards the limb 15 deg off -y, towards the tip -x.
From the records: Cut-Extrude3 (Sketch8) takes 113.22 = three 3.1 holes through 5 mm; Cut-Extrude5 takes 51.32 = a 3.3 hole 6.0 deep, so Cut-Extrude4 is the front-most one, 2.5 deep.
GUESSED: that Boss-Extrude6 (Sketch5, two circles) is the web, taken from Sketch2's 25 and 10 circles.
A choice to look at: the flat is a new boss (Boss-PocketFlat), not a change in Sketch2. The rule is to correct the original sketch, and patch_audit will name this boss. Kept because Sketch2 holds his whole outline
(30 segments) and isn't fully defined, sketch_edit refuses to leave it so, and the web's sketch hangs on its 25 mm circle. It stands right after his plate, before web and chamfers."""
import math
exec(compile(open(REPO + "docs/cad/POSTS-SCREWS-CAD/common.py", encoding="utf-8").read(), "common.py", "exec"), globals())

EDITS = ["Components/RiserStock.SLDPRT", "Components/RiserLeft.SLDPRT", "Components/RiserRight.SLDPRT"]
NEEDS = []
V_START = (34015.7, 34015.73, 34016.04)                                    # measured in SolidWorks 12-26
HOLES, NO_M3, SHAPED = -155.69, -83.13, 421.09                             # against V_START, computed on a plain block (check/riser_delta.json): plain pin holes; M3 holes out; flat, 6 mm hole and edges in
FRONT_DEPTH, FRONT_AREA = 6.0, math.pi * 1.65**2
EDGE, EDGES = 0.6, -6.05                                                   # two edges 16.81 long at n 17.0, z -6.2 and 7.0 (check/riser_edges.py), 45 deg
C, A = (-7.641, -70.0), math.radians(15)
N, S = (math.sin(A), -math.cos(A)), (-math.cos(A), -math.sin(A))           # towards the limb, towards the limb's tip
START = {"D6@Sketch2": 10.0, "D15@Sketch2": 25.0, "D1@Sketch8": 3.1, "D2@Sketch8": 8.5, "D2@Sketch9": 3.3, "D1@Cut-Extrude4": 2.5, "D1@Cut-Extrude5": 6.0}


def at(n, s, z=0.0):
    return (C[0] + n * N[0] + s * S[0], C[1] + n * N[1] + s * S[1], z)


def look(root):
    d, l, r = [open_doc(root + "/" + e) for e in EDITS]
    out = [report(d, ("Sketch2", "Sketch5", "Sketch8", "Sketch9", "Sketch9<3>"), START)] + [report(q, (), ()) for q in (l, r)]
    for q, o in zip((d, l, r), out):
        o["web hole, M3, M4"] = (holes(q, 5.0), holes(q, 1.55), [(i["origin"], i["area_mm2"]) for _, i in find_faces(q, type="cylinder", radius_mm=1.65)])
    print(json.dumps(out, indent=1, default=str))
    return {o["file"]: o["volume"] for o in out}


def centre(d):
    """Sketch2's own point on the post axis, to hang the new sketches on."""
    t = cast(cast(feature(d, "Sketch2").GetSpecificFeature2(), "ISketch").ModelToSketchTransform, "IMathTransform").ArrayData
    return sketch_ref(d, "Sketch2", near=tuple(C[0] * t[k] + C[1] * t[3 + k] + t[9 + k] * 1e3 for k in (0, 1)))


def pins(d):
    a, b, m, v = at(PIN_N, PIN_S), at(PIN_N, -PIN_S), at(PIN_N, 0), (C[0], C[1] - 5, 0)
    s = sketch_from_intent(d, "Sketch_PostPins", plane_facing(d, "z"), {"P0": (*C, 0), "V": v, "M": m, "Tip": a, "Other": b},
                           {"Straight": ("c-line", "P0", "V"), "ToLimb": ("c-line", "P0", "M"), "AlongTip": ("c-line", "M", "Tip"), "AlongOther": ("c-line", "M", "Other"), "TipHole": ("circle", "Tip", 5), "OtherHole": ("circle", "Other", 5)},
                           [("coincident", "P0", "Post"), ("along_y", "Straight"), ("perpendicular", "ToLimb", "AlongTip"), ("perpendicular", "ToLimb", "AlongOther"), ("equal", "TipHole", "OtherHole"), ("equal", "AlongTip", "AlongOther")],
                           {"Pin_D": ("dia", "TipHole", 5.0), "Pin_N": ("len", "ToLimb", PIN_N), "Pin_S": ("len", "AlongTip", PIN_S), 
                            "Limb_A": ("angle", "Straight", "ToLimb", 15), "Straight_L": ("len", "Straight", 5)}, refs={"Post": centre(d)})
    r = extrude_named(d, s, "Cut-PostPins", cut=True, through=True)
    assert not r["errors"], r
    got = sorted(h[:2] for h in holes(d, 2.5) if min(math.dist(h[:2], a[:2]), math.dist(h[:2], b[:2])) < 0.002)
    assert len({tuple(round(v, 2) for v in h) for h in got}) == 2, ("pin holes", holes(d, 2.5))


def flat(d):
    """The pocket's side towards the limb filled to a flat at n 9.65, corners R2.5 (open corners, any cutter up to 5). Its back half runs 1 mm into the bar so that no thin edge is left."""
    k = 12.5 - POCKET_R
    cn = POCKET_N - POCKET_R
    cs = math.sqrt(k * k - cn * cn)
    q = lambda f: (cn * f / k, cs * f / k)  # noqa: E731
    P = {"Pc": (*C, 0), "V": (C[0], C[1] - 5, 0), "F": at(POCKET_N, 0), "a": at(POCKET_N, cs), "b": at(POCKET_N, -cs), "ca": at(cn, cs), "cb": at(cn, -cs)}
    for n, s in (("a", 1), ("b", -1)):
        P[n + "1"], P[n + "2"] = at(q(12.5)[0], s * q(12.5)[1]), at(q(13.5)[0], s * q(13.5)[1])
    turn = "ccw"                                                           # seen from +z: tip side is clockwise of the limb side here
    s = sketch_from_intent(d, "Sketch_PocketFlat", plane_facing(d, "z"), P,
                           {"Straight": ("c-line", "Pc", "V"), "ToLimb": ("c-line", "Pc", "F"), "Flat": ("line", "a", "b"), "CornerTip": ("arc", "ca", "a1", "a", turn), "CornerOther": ("arc", "cb", "b", "b1", turn),
                            "OutTip": ("line", "a1", "a2"), "OutOther": ("line", "b1", "b2"), "Behind": ("arc", "Pc", "a2", "b2", turn), "RimTip": ("c-line", "Pc", "ca"), "RimOther": ("c-line", "Pc", "cb")},
                           [("coincident", "Pc", "Post"), ("along_y", "Straight"), ("midpoint", "F", "Flat"), ("perpendicular", "ToLimb", "Flat"), ("tangent", "Flat", "CornerTip"), ("tangent", "Flat", "CornerOther"),
                            ("equal", "CornerTip", "CornerOther"), ("collinear", "RimTip", "OutTip"), ("collinear", "RimOther", "OutOther"), ("equal", "RimTip", "RimOther")],
                           {"Flat_N": ("len", "ToLimb", POCKET_N), "Corner_R": ("rad", "CornerTip", POCKET_R), "Limb_A": ("angle", "Straight", "ToLimb", 15), "Straight_L": ("len", "Straight", 5),
                            "Rim_R": ("len", "RimTip", k), "Behind_R": ("rad", "Behind", 13.5)}, refs={"Post": centre(d)})
    r = extrude_named(d, s, "Boss-PocketFlat", 7.0, "Up_Z", back_mm=6.2, back_name="Down_Z", toward="+z")
    assert not r["errors"], r


def web_hole(d):
    """10 -> 6 mm in Sketch5, the web's own sketch. Not D6@Sketch2: his 10 mm circle there carries the limb's plane (Line14 is tangent to it), so 6 would turn the whole front of the outline 2 mm (seen on the copy)."""
    ring = [s["name"] for s in read(d, "Sketch5")[0] if s["kind"] == "circle" and abs(s["r"] - 5.0) < 1e-3]
    wall = [s["name"] for s in read(d, "Sketch5")[0] if s["kind"] == "circle" and abs(s["r"] - 12.5) < 1e-3]
    assert len(ring) == len(wall) == 1, (ring, wall)
    # the circle itself stays (Sketch4's 35 mm circle hangs on its edge): only its "on edge" link to Sketch2 goes
    unlink(d, "Sketch5", lambda sk: [q for q in (cast(x, "ISketchSegment") for x in sk.GetSketchSegments()) if q.GetName() == ring[0]][0], (32,))
    sketch_edit(d, "Sketch5", relations=[("concentric", ring[0], wall[0])], dims={"PostScrew_D": ("dia", ring[0], 6.0)})


def shape(d):
    rounds = fillet_record(d)
    delete(d, ("Cut-Extrude3", "Sketch8"))
    clean(d, "M3 holes out")
    v = vol(d)
    close(v, V_START[0] + NO_M3, 0.3, "M3 holes out")
    web_hole(d)
    print("6 mm hole", vol(d) - v, [f.Name for f in features(d) if f.IsSuppressed()])
    bar(d, "Sketch5")
    v = vol(d)
    flat(d)
    print("flat, before the web", vol(d) - v)
    bar(d)
    if rebuild(d):
        print("to take up again:", whats_wrong(d))
        print(fillet_reapply(d, rounds))                                   # 4 minutes: only when an edge was really lost
    print("all back", vol(d), [f.Name for f in features(d) if f.IsSuppressed()])
    clean(d, "flat edge")
    near = [(x + 2.5, y, z) for x, y, _ in (at(PIN_N, PIN_S), at(PIN_N, -PIN_S)) for z in (2.9, -2.1)]
    chamfer(d, "Chamfer_PostPins", near, MOUTH, "Edge_W")
    clean(d, "all")
    return vol(d)


def front(d):
    assert feature(d, "Boss-PocketFlat") is not None, "STAGE shape first: 6.0 deep is only sound with the flat edge (RISER-FLAT)"
    close(dim(d, "D1@Cut-Extrude4")["value_mm"], 2.5, 1e-4, "front-most hole")
    v = vol(d)
    set_dim(d, "D1@Cut-Extrude4", value_mm=FRONT_DEPTH, all_configs=True)
    dim_rename(d, "D1@Cut-Extrude4", "FrontHole_Deep")
    clean(d, "front hole")
    close(vol(d) - v, -FRONT_AREA * (FRONT_DEPTH - 2.5), 0.1, "front hole")
    v = vol(d)
    chamfer(d, "Chamfer_HolderEdges", [at(17.0, -3.735, z) for z in (-6.2, 7.0)], EDGE, "HolderEdge_W", tangent=False)      # these two edges only, not on round the outline
    clean(d, "holder edges")
    close(vol(d) - v, EDGES, 0.5, "holder edges")


def edit(root):
    d, l, r = [open_doc(root + "/" + e) for e in EDITS]
    stage, was = globals()["STAGE"], {}
    for q in (d, l, r):
        activate(q)
        clean(q, q.GetTitle())
        was[q.GetTitle()] = vol(q)
    activate(d)
    if stage == "holes":
        for q, v in zip((d, l, r), V_START):
            close(was[q.GetTitle()], v, 0.1, ("start", q.GetTitle()))
        for k, v in START.items():
            close(dim(d, k)["value_mm"], v, 1e-4, k)
        assert any(math.dist(h[:2], C) < 0.002 for h in holes(d, 5.0)), ("post axis", holes(d, 5.0))
        pins(d)
        want = HOLES
    elif stage == "shape":
        assert feature(d, "Cut-PostPins") is not None and globals().get("MATES_MOVED"), "the assembly's mates leave the M3 holes first (riser_asm_edit), then MATES_MOVED = True"
        shape(d)
        want = None
    else:
        assert stage == "front", stage
        front(d)
        want = EDGES - FRONT_AREA * (FRONT_DEPTH - 2.5)
    out = {}
    for q in (d, l, r):
        activate(q)
        clean(q, q.GetTitle())
        out[q.GetTitle()] = [was[q.GetTitle()], vol(q), "5H7: %d" % len(holes(q, 2.5))]
        if stage == "shape":
            close(vol(q), dict(zip((d.GetTitle(), l.GetTitle(), r.GetTitle()), V_START))[q.GetTitle()] + SHAPED, 1.0, (stage, q.GetTitle()))
        else:
            close(vol(q) - was[q.GetTitle()], want, 1.0, (stage, q.GetTitle()))
    if stage == "shape":
        assert not holes(d, 1.55), "M3 holes left"
    return out
