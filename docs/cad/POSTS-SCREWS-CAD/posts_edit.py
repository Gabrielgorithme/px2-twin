"""Run 28-29 December, on a copy, then on his files. The limb posts, two runs of run_edit.py with other edits between them. Not for cad_rehearse.py (it reads common.py).
  STAGE "holes": the two plain pin holes, drawn ONCE in CylLimbRetainerStock; Top and Bottom follow. M3 holes still there, nothing moves.
  then riser_edit "holes", pin_part, riser_asm_edit "mates" and "hardware"; then
  STAGE "shape": the stock's step, M3 holes and notches out, thicker back, foot round all round, flat edge, pin holes' floor round and mouth. All in the stock.
FN="look", SAVE=False first: prints sketches, tree, dimensions.
Final sizes: docs/handoffs/POST-ONE-KIND.md. Both holes 5.03, s +-7.50. No configurations: one upper part, one lower part, both sides of the bow. 6061 stays (Gabriel 12-28 17:24).
Why in the stock (the first draft drew them twice, in Top and Bottom, because the two holes differed): alike now, so one sketch and one number each; his M3 holes were there too.
Frames. Stock: x = n, y = s, z up from the old step's end (flange's underside 1.25), axis on the origin. Top, Bottom: the same + (7.6398, -20.1509, 4.4062).
GUESSED (in no record): how Sketch4 holds its left/right symmetry; whether D5@Sketch2 (1.25) goes with the step's line or stays and clashes with Under_Z.
Riskiest: (1) Sketch4, his crown must not move; (2) foot round and end round on new edges; (3) the inserted stock keeping its place in Top and Bottom when the step goes."""
import math
exec(compile(open(REPO + "docs/cad/POSTS-SCREWS-CAD/common.py", encoding="utf-8").read(), "common.py", "exec"), globals())

EDITS = ["Components/CylLimbRetainerStock.SLDPRT", "Components/TopCylLimbRetainer.SLDPRT", "Components/BottomCylLimbRetainer.SLDPRT"]
NEEDS = []
V_START = (5187.5, 4259.861, 4697.708)                                      # measured in SolidWorks
PIN_HOLES = 132.0                                                          # what the two plain holes take while the M3 notches overlap them, computed (check/stages.json)
CROWN_ENDS = 1.94                                                          # his crown's two R0.6 ends stand 0.08 over the flange's rim (0.03216 mm2 x 30.1, twice), as today; the computed solid trims them
V_FLAT = 7241.7 + CROWN_ENDS                                                            # stock with the flat edge and the plain holes, computed: 7424.48 - 2 x 91.40
V_SHAPE = tuple(v + CROWN_ENDS for v in (7241.8, 6339.9, 6769.5))                                         # finished, computed (check/stages.json), + 0.1 that SolidWorks reads more on today's posts
FLAT_TAKES = 124.4                                                         # flange only, computed
AX, UNDER = (7.6398, -20.1509), 5.6562                                     # post axis and flange's underside in Top and Bottom
STOCK_UNDER = 1.25
START = {"D1@Sketch2": 4.85, "D2@Sketch2": 12.35, "D3@Sketch2": 4.0, "D4@Sketch2": 30.1, "D5@Sketch2": 1.25, "D1@Sketch4": 10.0, "D3@Sketch4": 300.0, "D4@Sketch4": 15.0, "D5@Sketch4": 0.6,
         "D1@Fillet1": 2.6, "D1@CrownEndBreak": 0.5, "D1@Sketch3": 3.1}
CORNER = (3.6552, 11.2495)                                                 # centre of the crown's end round R0.6 (n, s), read 12-12
SIDE = ((3.2661, 11.7063), (-6.1444, 3.6926))                              # new straight side, crown end and back end


def look(root):
    d, t, b = [open_doc(root + "/" + e) for e in EDITS]
    out = [report(d, ("Sketch2", "Sketch4", "Sketch3", "Sketch3<3>"), START)] + [report(q, ("Sketch3", "Sketch4"), ("D1@Sketch3", "D1@Sketch4", "D1@Cut-Extrude2")) for q in (t, b)]
    for q, o in zip((t, b), out[1:]):
        o["axis and underside"] = (holes(q, 2.55), holes(q, 2.1), [q_ for _, q_ in flats(q, (0, 0, -1))])
        o["configurations"] = list(cast(q, "IModelDoc2").GetConfigurationNames())
    print(json.dumps(out, indent=1, default=str))
    return {o["file"]: o["volume"] for o in out}


def pin_holes(d):
    """One sketch in the stock, two equal circles, 15.0 apart across the post's own middle plane: they can't become unlike."""
    under = [f for f, q_ in flats(d, (0, 0, -1)) if abs(q_[2] - STOCK_UNDER) < 1e-3]
    assert len(under) == 1, ("flange's underside", len(under))
    z = STOCK_UNDER
    s = sketch_from_intent(d, "Sketch_PinHoles", under[0], {"P": (PIN_N, PIN_S, z), "M": (PIN_N, -PIN_S, z), "Mid": (PIN_N, 0, z)},
                           {"PinLine": ("c-line", "M", "P"), "Middle": ("point", "Mid"), "PlusHole": ("circle", "P", 5), "MinusHole": ("circle", "M", 5)},
                           [("along_y", "PinLine"), ("midpoint", "Mid", "PinLine"), ("same_y", "Mid", "O"), ("equal", "PlusHole", "MinusHole")],
                           {"Pin_N": ("x", "O", "Mid", PIN_N), "Pin_Apart": ("len", "PinLine", 2 * PIN_S), "PinHole_D": ("dia", "PlusHole", PIN_HOLE)},
                           why={"PinHole_D": "5 m6 pin, both holes 5.02 to 5.035 (POST-ONE-KIND)"})
    r = extrude_named(d, s, "Cut-PinHoles", PIN_DEEP, "Pin_Deep", cut=True, toward="+z")
    assert not r["errors"], r


def pin_places(q, ax=(0.0, 0.0)):
    """Both holes, and nothing else of that size, where they belong."""
    got = {(round(h[0] - ax[0], 2), round(h[1] - ax[1], 2)) for h in holes(q, PIN_HOLE / 2)}
    assert got == {(PIN_N, PIN_S), (PIN_N, -PIN_S)}, (q.GetTitle(), got)


def pin_edges(d):
    """Floor round and mouth break: only once the M3 notches are gone (they cut into the holes' floor and mouth)."""
    r_ = PIN_HOLE / 2
    r = fillet_named(d, "PinHoleFloor", FLOOR_R, near=[(PIN_N, k * (PIN_S + r_), STOCK_UNDER + PIN_DEEP) for k in (1, -1)], radius_name="Floor_R")
    assert not r["errors"], r
    chamfer(d, "PinHoleMouth", [(PIN_N, k * (PIN_S + r_), STOCK_UNDER) for k in (1, -1)], MOUTH, "Mouth_W")


def outline(d):
    """Sketch4: the chord behind and the two sides go; the back's round and the new sides come. The crown's arcs stay, held by the end round's own centre."""
    segs, status = read(d, "Sketch4")
    assert status == 3 and len(segs) == 13, (status, len(segs))
    arc = lambda c: [s["name"] for s in segs if s["kind"] == "arc" and math.dist(s["pc"][:2], c) < 0.002]  # noqa: E731
    up, lo = arc(CORNER), arc((CORNER[0], -CORNER[1]))
    assert len(up) == 1 and len(lo) == 1, (up, lo)
    lines = [s for s in segs if s["kind"] == "line" and not s["constr"]]
    assert len(lines) == 3, lines
    z = segs[0]["p0"][2]
    at = lambda n, s: (n, s, z)  # noqa: E731
    seg = {s["name"]: s for s in segs}

    def loose_end(a):                                                      # the end where today's side line starts
        s = seg[a]
        return a + (".start" if s["p0"][0] < s["p1"][0] else ".end")
    uu, ll = loose_end(up[0]), loose_end(lo[0])
    (fn, fs), (gn, gs) = SIDE
    pts = {"Back": at(-3, 0), "Gu": at(gn, gs), "Gl": at(gn, -gs), uu: at(fn, fs), ll: at(fn, -fs)}
    ent = {"SideUp": ("line", uu, "Gu"), "BackRound": ("arc", "Back", "Gu", "Gl", "ccw"), "SideLow": ("line", "Gl", ll)}
    rel = [("tangent", "SideUp", up[0]), ("tangent", "SideUp", "BackRound"), ("tangent", "SideLow", "BackRound"), ("tangent", "SideLow", lo[0]), ("same_y", "Back", "O")]
    dims = {"Back_R": ("rad", "BackRound", 4.85), "Back_N": ("x", "Back", "O", 3.0), "CrownEnd_S": ("y", "O", up[0] + ".center", CORNER[1])}
    why = {"CrownEnd_S": "crown unchanged: centre of its R0.6 end as read 12-12"}
    gone = [s["name"] for s in lines]
    if globals().get("LOW_TOO"):                                           # GUESSED: his sketch mirrors the crown about its middle line. If it says under-defined: close, open again, LOW_TOO = True
        dims["CrownEndLow_S"], why["CrownEndLow_S"] = ("y", lo[0] + ".center", "O", CORNER[1]), why["CrownEnd_S"]
    res = sketch_edit(d, "Sketch4", remove=gone, points=pts, entities=ent, relations=rel, dims=dims, why=why)
    now, status = read(d, "Sketch4")
    byn = {s["name"]: s for s in now}
    assert status == 3
    for s in segs:                                                         # his crown, to a micron
        if s["kind"] == "arc" and not s["constr"]:
            m = byn[s["name"]]
            assert math.dist(s["pc"], m["pc"]) < 0.002 and abs(s["r"] - m["r"]) < 0.001, ("crown moved", s, m)
    new = [s for s in now if s["kind"] == "line" and not s["constr"]]
    ends = sorted((round(s[k][0], 2), round(s[k][1], 2)) for s in new for k in ("p0", "p1"))
    assert ends == [(-6.14, -3.69), (-6.14, 3.69), (3.27, -11.71), (3.27, 11.71)], ends


def step_out(d):
    """Sketch2: the flange's underside runs to the axis. That line stays: Coincident34/35 of A. Riser hang on its face."""
    segs, status = read(d, "Sketch2")
    assert status == 3 and len(segs) == 8, (status, len(segs))
    z = lambda p: p[2]  # noqa: E731
    r = lambda p: math.hypot(p[0], p[1])  # noqa: E731
    find = lambda f: [s for s in segs if s["kind"] == "line" and f(s["p0"], s["p1"])]  # noqa: E731
    end_, side = find(lambda a, b: abs(z(a)) < 1e-3 and abs(z(b)) < 1e-3), find(lambda a, b: abs(r(a) - 4.85) < 1e-3 and abs(r(b) - 4.85) < 1e-3 and max(z(a), z(b)) < 1.3)
    under, axis = find(lambda a, b: abs(z(a) - 1.25) < 1e-3 and abs(z(b) - 1.25) < 1e-3), find(lambda a, b: r(a) < 1e-3 and r(b) < 1e-3)
    assert [len(q) for q in (end_, side, under, axis)] == [1] * 4, segs
    e = lambda s, f: s["name"] + (".start" if f(s["p0"]) else ".end")  # noqa: E731
    inner, foot = e(under[0], lambda p: r(p) < 5), e(axis[0], lambda p: z(p) < 0.01)
    post, rim = find(lambda a, b: abs(r(a) - 4.85) < 1e-3 and abs(r(b) - 4.85) < 1e-3 and max(z(a), z(b)) > 30), find(lambda a, b: abs(r(a) - 12.35) < 1e-3 and abs(r(b) - 12.35) < 1e-3)
    assert len(post) == len(rim) == 1, segs
    # the step's lines carried the post's radius and the origin; both come again. The origin stays where it was, so Top and Bottom keep their place
    unlink(d, "Sketch2", lambda sk: [q for q in (cast(x, "ISketchPoint") for x in sk.GetSketchPoints2()) if math.hypot(q.X, q.Y) < 1e-7][0], (9,))
    merging()                                                              # the two ends grow together when they are moved to one place
    top = axis[0]["name"] + (".start" if axis[0]["p0"][2] > axis[0]["p1"][2] else ".end")
    sketch_edit(d, "Sketch2", remove=[end_[0]["name"], side[0]["name"]], points={inner: (0, 0, 1.25), foot: (0, 0, 1.25)}, relations=[("same_y", top, "O")],
                dims={"Under_Z": ("z", "O", e(under[0], lambda p: r(p) > 5), 1.25), "Post_R": ("y", "O", post[0]["name"] + ".start", 4.85)})


def shape(d):
    first = tree(d)
    delete(d, ("CirPattern1", "Cut-Extrude2", "Sketch3<3>", "Cut-Extrude1", "Sketch3"))
    clean(d, "without M3 holes and notches")
    # rounds are made again on the new edges, at their old place in the tree
    delete(d, ("CrownEndBreak", "Fillet1"))
    outline(d)
    step_out(d)
    clean(d, "outline and step")
    h = 5.25
    # before the pin holes: their closed ends stand 0.6 inside the round, so without it they would break through the corner and cut its edges
    bar(d, "Sketch_PinHoles")
    r = fillet_named(d, "FootRound", 2.6, near=[(4.85, 0, h), (-7.85, 0, h)], radius_name="Foot_R")       # front and flanks: two chains, his crown's ends stand 0.08 over the rim
    assert not r["errors"], r
    print("foot round", vol(d), [round(i["area_mm2"], 1) for _, i in find_faces(d, feature_name="FootRound")])
    r = fillet_named(d, "CrownEndBreak", 0.5, near=[(4.85, 0, 35.35)], radius_name="Edge_R")
    assert not r["errors"], r
    bar(d)
    clean(d, "rounds under the pin holes")
    v = vol(d)
    a = math.sqrt(12.35**2 - FLAT_N**2)
    s = sketch_from_intent(d, "Sketch_FlatEdge", plane_facing(d, "z"),
                           {"a": (FLAT_N, 14, 0), "b": (FLAT_N, -14, 0), "c": (14, -14, 0), "e": (14, 14, 0)},
                           {"Flat": ("line", "a", "b"), "Low": ("line", "b", "c"), "Far": ("line", "c", "e"), "Up": ("line", "e", "a")},
                           [("along_y", "Flat"), ("along_x", "Low"), ("along_y", "Far"), ("along_x", "Up")],
                           {"Flat_N": ("x", "O", "a", FLAT_N), "Out_N": ("x", "O", "c", 14), "Out_Up": ("y", "O", "a", 14), "Out_Low": ("y", "b", "O", 14)})
    r = extrude_named(d, s, "Cut-FlatEdge", cut=True, through=True)
    assert not r["errors"], r
    r = fillet_named(d, "FlatEdgeCorners", FLAT_R, near=[(FLAT_N, a, 3), (FLAT_N, -a, 3)], radius_name="Corner_R", tangent=False)
    assert not r["errors"], r
    print("flat edge and corners took", v - vol(d), "expected", FLAT_TAKES)
    clean(d, "flat edge")
    close(vol(d), V_FLAT, 0.5, "stock, pin holes still plain")
    pin_edges(d)
    clean(d, "stock")
    close(vol(d), V_SHAPE[0], 0.5, "stock")
    left = {n for n, _ in first} - {n for n, _ in tree(d)}
    assert left == {"CirPattern1", "Cut-Extrude2", "Cut-Extrude1", "Sketch3", "Fillet1"}, left
    assert not [i for _, i in find_faces(d, type="cylinder", radius_mm=1.55)], "M3 holes left"


def rehang(q):
    """The M5 hole's sketch hung on the old round back, which was on the post's axis and is not any more: now on the flange's rim, which is."""
    unlink(q, "Sketch3", lambda sk: [p for p in (cast(x, "ISketchPoint") for x in sk.GetSketchPoints2())][0], None)
    circle = [s["name"] for s in read(q, "Sketch3")[0] if s["kind"] == "circle"]
    assert len(circle) == 1, circle
    sketch_edit(q, "Sketch3", relations=[("concentric", circle[0], "Rim")], refs={"Rim": (AX[0] - 12.35, AX[1], UNDER + 4.0)})


def edit(root):
    d, t, b = [open_doc(root + "/" + e) for e in EDITS]
    stage = globals()["STAGE"]
    out = {}
    AXIS_R = ((t, 2.55), (b, 2.1))                                         # clear hole of the upper post, tapped hole of the lower one
    for q in (t, b):
        assert list(cast(q, "IModelDoc2").GetConfigurationNames()) == ["Default"], (q.GetTitle(), "one configuration only")
    if stage == "holes":
        for q, v in zip((d, t, b), V_START):
            clean(q, q.GetTitle())
            close(vol(q), v, 0.1, ("start", q.GetTitle()))
        for q, r in AXIS_R:
            assert holes(q, r) and all(math.dist(h[:2], AX) < 0.001 for h in holes(q, r)), ("post axis", holes(q, r))
        activate(d)
        assert feature(d, "Cut-PinHoles") is None
        pin_holes(d)
        for q, v, ax in ((d, V_START[0], (0, 0)), (t, V_START[1], AX), (b, V_START[2], AX)):
            activate(q)
            clean(q, q.GetTitle())
            close(vol(q), v - PIN_HOLES, 0.5, ("pin holes", q.GetTitle()))
            pin_places(q, ax)
            out[q.GetTitle()] = vol(q)
        return out
    assert stage == "shape", stage
    assert feature(d, "Cut-PinHoles") is not None and globals().get("MATES_MOVED"), "STAGE holes and riser_asm_edit's mates and hardware first, then MATES_MOVED = True"
    activate(d)
    for k, v in START.items():
        close(dim(d, k)["value_mm"], v, 1e-4, k)
    shape(d)
    pin_places(d)
    for (q, r), v in zip(AXIS_R, V_SHAPE[1:]):
        activate(q)
        rebuild(q)
        rehang(q)
        clean(q, q.GetTitle())
        h = holes(q, r)
        assert h and all(math.dist(x[:2], AX) < 0.001 for x in h), ("the stock moved inside the part", q.GetTitle(), h)
        under = min(q_[2] for _, q_ in flats(q, (0, 0, -1)))
        close(under, UNDER, 0.001, "flange's underside is the lowest face now")
        close(vol(q), v, 0.5, q.GetTitle())
        pin_places(q, AX)
        out[q.GetTitle()] = {"volume": vol(q), "mass_g": mass(q)["mass_g"], "pin holes": holes(q, PIN_HOLE / 2)}
    return {"stock": vol(d), **out}
