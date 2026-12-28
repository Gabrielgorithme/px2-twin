"""HandleLinkLong and HandleLinkShort: root round of the notches and the set-screw holes (HANDLE-MILL-PLAN, CHANGES.md 6), the deep holes opened outside the lock screw so that a common hand tap gets to the bore (link_open.py). The old holes and their sketches go, the new ones take their place.
state["links_do"]: which ones."""
exec(open(r"C:/PX2work/wt2/w1/docs/cad/HANDLE-EASY-CAD/lib.py").read())


def hole(name, cut, c, a, drill, steps, end):
    """a stepped hole from a pin's middle outwards, as one revolve: drill radius, then (from, radius) with a 45 degree edge ending at `from`. Its line is one of the two parallel construction lines in Sketch_Link (LINE)"""
    w, n = (math.cos(math.radians(a)), math.sin(math.radians(a))), (-math.sin(math.radians(a)), math.cos(math.radians(a)))
    p = lambda s, h: (c[0] + w[0] * s + n[0] * h, c[1] + w[1] * s + n[1] * h)
    C = "O" if c == (0, 0) else "C"
    pts, ent, rel, dims = {"e": p(end, 0), "p0": p(0, drill)}, {"Start": ("line", C, "p0")}, [("coincident", "C", "PIN")] if C == "C" else [], {"Drill_R": ("len", "Start", drill)}
    last, r = "p0", drill
    for i, (s, r1) in enumerate(steps, 1):
        k = r1 - r
        pts["q%d" % i], pts["s%d" % i] = p(s - k, r), p(s, r1)
        ent["Wall%d" % i], ent["Edge%d" % i] = ("line", last, "q%d" % i), ("line", "q%d" % i, "s%d" % i)
        rel += [("parallel", "Wall%d" % i, "Axis")]
        dims["Wide_From"] = ("dist", "s%d" % i, "Start", s)
        dims["Edge_A"] = ("angle", "Wall%d" % i, "Edge%d" % i, 135)
        dims["Wide_R"] = ("dist", "s%d" % i, "Axis", r1)
        last, r = "s%d" % i, r1
    pts["f"] = p(end, r)
    ent |= {"WallOut": ("line", last, "f"), "End": ("line", "f", "e"), "Close": ("line", "e", C), "Axis": ("c-line", "e", C)}
    if C == "C":
        pts["C"] = c
    rel += [("perpendicular", "Start", "Axis"), ("parallel", "WallOut", "Axis"), ("perpendicular", "End", "Axis")]
    dims |= {"Out_L": ("len", "Axis", end)}
    return name, cut, pts, ent, rel, dims


def draw(h, refs):
    name, cut, pts, ent, rel, dims = h
    rel.append(("collinear", "Axis", "LINE"))
    SK(name, SIDE, XZ(**pts), ent, rel, dims, refs=refs, why={"Drill_R": "tap drill 2.05 for M2.5"} if dims["Drill_R"][2] == 1.025 else {})
    done(revolve_named(d, name, cut, cut=True))


def directions(b, h, a, line, ang, ent, pts):
    """two parallel construction lines in Sketch_Link, from the bow pin's and the handle pin's middle, `ang` off the link's line: the set-screw holes follow them"""
    L = 15
    w = (math.cos(math.radians(a)) * L, math.sin(math.radians(a)) * L)
    e = {k: (c[0] + w[0], 0, c[1] + w[1]) for k, c in (("SB", b), ("SH", h))}
    n = {k: "O" if c == (0, 0) else k for k, c in (("CB", b), ("CH", h))}
    far = b if n["CB"] != "O" else h
    k = "CB" if n["CB"] != "O" else "CH"
    pts = dict(pts, **e, **{k: (far[0], 0, far[1])})
    rel = [("coincident", k, "PIN"), ("parallel", "ScrewBow", "ScrewHandle"), ("equal", "ScrewBow", "ScrewHandle")] + ([("coincident", "PA", "PIN")] if "PA" in pts else [])
    r = sketch_edit(d, "Sketch_Link", points=pts, entities=dict(ent, ScrewBow=("c-line", n["CB"], "SB"), ScrewHandle=("c-line", n["CH"], "SH")), relations=rel,
                    dims={"Screw_A": ("angle", line, "ScrewHandle" if n["CH"] == "O" else "ScrewBow", ang), "ScrewLine_L": ("len", "ScrewBow", L)}, refs={"PIN": sk_point(d, "Sketch_Link", (far[0], 0, far[1]))})
    print({q: r[q] for q in ("status", "relations_not_added", "moved_mm")})
    at = lambda c, s: {"LINE": sk_line(d, "Sketch_Link", (c[0], 0, c[1]), s)} | ({"PIN": sk_point(d, "Sketch_Link", (c[0], 0, c[1]))} if c != (0, 0) else {})
    return at(b, e["SB"]), at(h, e["SH"]), a


if "long" in state.get("links_do", ("long", "short")):
    d = begin("HandleLinkLong")
    SIDE = plane_facing(d, "y")
    with quiet():
        drop(d, ["Cut_TapDrillHandle_M3", "Cut_TapDrillBow_M3"])
        for n in ("Sketch_SetScrewHandle", "Sketch_SetScrewBow"):
            try:
                if feature(d, n) is not None:
                    drop(d, [n])
            except LookupError:
                pass
        print(set_dim(d, "Root_R@Sketch_Link", value_mm=2.2, all_configs=True))
        B0 = (32.5 * math.cos(math.radians(135.2)), 32.5 * math.sin(math.radians(135.2)))
        bow, handle, a = directions(B0, (0, 0), 135.2 + 36, "Line11", 36, {}, {})
        draw(hole("Sketch_SetScrewBow", "Cut_TapDrillBow_M25", B0, a, 1.025, [(6.8, 1.35)], 14), bow)
        draw(hole("Sketch_SetScrewHandle", "Cut_TapDrillHandle_M25", (0, 0), a, 1.025, [(10.5, 1.5)], 20), handle)
        for c in ("Right", "Left"):
            assert d.ShowConfiguration2(c)
            print(c, mass(d)["volume_mm3"], rebuild(d))
        save(d, "Two needed, cut clamped as a pair. Left and Right differ only in which side gets the R2 edge (hand side) and the R0.8 edge (bone side). Both set-screw holes parallel, 36 degrees off the arm, one tilted set-up: start flat with a 4 mm cutter, drill 2.05, tap M2.5 right through into the bore while it is still 7.85 to 7.9, then ream 8H7. "
                "Bow end: 2.7 wide to 2.8 from the bore. Handle end: 3.0 wide to 6.5 from the bore, so that a common M2.5 tap (9 of thread, 2.8 shank) gets there. Screws, flat ends DIN 913: bow end M2.5x3; handle end M2.5x4 and M2.5x3 on top. Lock faces dry, no grease.")
if "short" in state.get("links_do", ("long", "short")):
    d = begin("HandleLinkShort")
    SIDE = plane_facing(d, "y")
    with quiet():
        drop(d, ["Cut_TapDrill_M3"])
        try:
            if feature(d, "Sketch_SetScrews") is not None:
                drop(d, ["Sketch_SetScrews"])
        except LookupError:
            pass
        A = (20.2, 0)
        bow, handle, a = directions((0, 0), A, -30, "PinLine", 30, {"PinLine": ("c-line", "O", "PA")}, {"PA": (20.2, 0, 0)})
        draw(hole("Sketch_SetScrewBow", "Cut_TapDrillBow_M3", (0, 0), a, 1.25, [(10.5, 1.8)], 20), bow)
        draw(hole("Sketch_SetScrewHandle", "Cut_TapDrillHandle_M3", A, a, 1.25, [], 12), handle)
        save(d, "Cut from 8 mm plate. The flat on the +z side stops the fold on the bow piece's nose: leave 0.2 of stock on it and fit it at assembly until, folded, the key has 1 mm of travel left. Both set-screw holes parallel, 30 degrees off the link's line, away from that flat: drill 2.5, tap M3 right through into the bore while it is still 7.85 to 7.9, "
                "then ream 8H7. Bow end opened to 3.6 down to 6.5 from the bore, for a common M3 tap (11 of thread, 3.5 shank). Screws, flat ends DIN 913: bow end M3x4 and M3x3 on top; handle end M3x3.")
