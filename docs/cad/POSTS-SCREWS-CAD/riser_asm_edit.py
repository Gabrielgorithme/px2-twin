"""Run 28-29 December, on a copy, then on his files. A. Riser, three runs of run_edit.py. Not for cad_rehearse.py. FN="look", SAVE=False first: mates, mirror seeds, patterns, both configurations.
  STAGE "mates": after posts_edit "holes", riser_edit "holes", pin_part. The left posts' Concentric24 to 27 leave the riser's M3 holes for the pin holes.
  STAGE "hardware": spare TopCylLimbRetainer-2, M3x16, M3 nuts and washers out; 4 pins in.
  then riser_edit "shape", posts_edit "shape"; then STAGE "check": nothing moved, every pin in its hole, no clash.

Which component is which file (left = RiserLeft-1's side = local y < 0). Nothing changes file or configuration, all stay "Default":
  TopCylLimbRetainer-1     left upper    Components/TopCylLimbRetainer.SLDPRT      own mates, seed of MirrorComponent2
  BottomCylLimbRetainer-1  left lower    Components/BottomCylLimbRetainer.SLDPRT   own mates, seed of MirrorComponent2
  TopCylLimbRetainer-3     right upper   the same file as the left one             copy by MirrorComponent2, stays
  BottomCylLimbRetainer-2  right lower   the same file as the left one             copy by MirrorComponent2, stays
  TopCylLimbRetainer-2     spare, suppressed, copy by MirrorComponent1             goes
There never was a separate right-hand part. The right ones stay in the mirror because left and right are alike again. Its known fault is placing copies by a loose box (HOLDER-CAD: 0.69 mm off once a part became lopsided
along the bow's width); the posts stay the same on both sides of that line, and still() refuses a move over 0.001. If a right post does move after posts_edit "shape": RIGHT_OWN = True in STAGE "hardware" on a fresh copy takes both out of
the mirror and mates them to RiserRight themselves (same files, "Default").

FRAME (the first draft had this wrong): all numbers are A. Riser's OWN millimetres, not frame B's. Local x = B x + 305.644, y = -(B y + 0.05), z = 23.4 - B z. Read 27 December, cad_scratch/limb_display/mates_full.json.
Traps from RISER-MIRROR-FIX: after ModifyDefinition always ReleaseSelectionAccess (else the right side stays undrawn), and a new mate is on in one configuration only: Load and Preload both get it.
Six crashes on this file: copy of the folder first, save after each stage; EditRebuild3 only; new mates are found by name in the tree, without reading everyone's mate entities again."""
import math
exec(compile(open(REPO + "docs/cad/LEVER-MAGNET/asm_edit.py", encoding="utf-8").read(), "asm_edit.py", "exec"), globals())
exec(compile(open(REPO + "docs/cad/POSTS-SCREWS-CAD/common.py", encoding="utf-8").read(), "common.py", "exec"), globals())
EDITS = ["Assemblies/A. Riser.SLDASM"]
NEEDS = ["Fasteners/5mm/5x13.5 Dowel.SLDPRT", "Components/TopCylLimbRetainer.SLDPRT", "Components/BottomCylLimbRetainer.SLDPRT", "Components/RiserStock.SLDPRT", "Components/RiserLeft.SLDPRT", "Components/RiserRight.SLDPRT"]
CONFIGS = ("Load", "Preload")
LEFT = {"TopCylLimbRetainer-1": ("Concentric24", "Concentric25"), "BottomCylLimbRetainer-1": ("Concentric26", "Concentric27")}
SPARE, LEFT_TOP = "TopCylLimbRetainer-2", "TopCylLimbRetainer-1"
RIGHT = {"TopCylLimbRetainer-3": (NEEDS[1], "TopCylLimbRetainer-1"), "BottomCylLimbRetainer-2": (NEEDS[2], "BottomCylLimbRetainer-1")}
OUT = ("M3x16", "M3 Nut", "M3 Washer")
AXIS = {"RiserLeft-1": (35.841, -70.0), "RiserRight-1": (35.841, 70.0)}    # A. Riser's own frame, M5x50-1 and -2
WEB_Z = 0.0                                                                # middle of the 5 mm web; upper posts on its z -2.5 side, lower ones on +2.5
RIGHT_OWN = globals().get("RIGHT_OWN", False)
PATTERN = "LocalCirPattern1"                                               # of M3x16-1, M3 Nut-1, M3 Washer-1 (27 December); refused if it holds anything else
A15 = math.radians(15)


def base(n):
    return n.split("/")[-1].rpartition("-")[0]


def spot(riser, n, s):
    """A place of the post frame (n, s) in the assembly."""
    x, y = AXIS[riser]
    k = 1 if y > 0 else -1
    return (x - n * math.sin(A15) + s * math.cos(A15), y + k * (n * math.cos(A15) + s * math.sin(A15)))


def show(a, c):
    m = cast(a, "IModelDoc2")
    m.ShowConfiguration2(c)
    assert cast(cast(m.ConfigurationManager, "IConfigurationManager").ActiveConfiguration, "IConfiguration").Name == c, c


def kill(a, feat, what):
    a.ClearSelection2(True)
    assert feat.Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), what


def rows(a):
    return [(m["name"], m["type_name"], [e["composant"] for e in m["entites"]], m["suppressed"], m["error"]) for m in mates(a)]


def seeds(a, name):
    f = feature(a, name)
    g = cast(f.GetDefinition(), "IMirrorComponentFeatureData")
    assert g.AccessSelections(a, None), name
    raw = list(g._oleobj_.Invoke(g._oleobj_.GetIDsOfNames("ComponentsToInstanceAlignToComponentOrigin"), 0, 2, True) or [])
    return f, g, raw, list(g.ComponentOrientationsAlignToComponentOrigin or [])


def mirrors(a):
    out = {}
    for f in features(a):
        if f.GetTypeName2() in ("MirrorCompFeat", "MirrorComponent") or f.Name.startswith("MirrorComponent"):
            _, g, raw, _ = seeds(a, f.Name)
            out[f.Name] = [cast(c, "IComponent2").Name2 for c in raw]
            g.ReleaseSelectionAccess()
    return out


def look(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    out = {"mirrors": mirrors(a), "tree": tree(a), "fixed": [c.Name2 for c in components(a, True) if c.IsFixed()]}
    for c in CONFIGS:
        show(a, c)
        out[c] = {"mates": rows(a), "places": {k.Name2: [round(v, 4) for v in xf(k)] for k in components(a, True) if base(k.Name2) in OUT + ("TopCylLimbRetainer", "BottomCylLimbRetainer", "M5x50", "RiserLeft", "RiserRight")},
                  "drawn": len(cast(a, "IAssemblyDoc").GetVisibleComponentsInView() or ()), "errors": whats_wrong(a)}
    print(json.dumps(out, indent=1, default=str))
    return {"mirrors": out["mirrors"], "drawn": [out[c]["drawn"] for c in CONFIGS]}


def hole(c, xy, r, tol=0.05):
    """The largest cylinder face of a component, radius r, upright, through the place xy of the assembly."""
    hit = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            s = cast(f.GetSurface(), "ISurface")
            if s.IsCylinder():
                q = s.CylinderParams
                p, u = out(c, [v * 1e3 for v in q[:3]]), out(c, q[3:6], True)
                if abs(abs(u[2]) - 1) < 1e-6 and math.dist(p[:2], xy) < 0.005 and abs(q[6] * 1e3 - r) < tol:
                    hit.append((f.GetArea(), f, u[2]))
    assert hit, (c.Name2, xy, r)
    return max(hit, key=lambda h: h[0])


def web_face(c, riser, z, up):
    """The flat face of a component at height z looking up (+1) or down (-1), nearest to the post axis."""
    hit = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            f = cast(f, "IFace2")
            if cast(f.GetSurface(), "ISurface").IsPlane():
                p, n = f.GetClosestPointOn(0, 0, 0)[:3], out(c, f.Normal, True)
                if abs(out(c, [v * 1e3 for v in p])[2] - z) < 0.002 and n[2] * up > 0.999999:
                    hit.append((f.GetArea(), f))
    assert hit, (c.Name2, z, up)
    return max(hit, key=lambda h: h[0])[1]


def mate_names(a):
    """Names in the mate folder, in order, no entity read."""
    out, f = [], feature(a, "Mates")
    s = cast(f, "IFeature").GetFirstSubFeature()
    while s is not None:
        s = cast(s, "IFeature")
        out.append((s.Name, s))
        s = s.GetNextSubFeature()
    return out


def join(a, kind, pick, align, name, who, want, mm=0.0, flip=False):
    """One mate that leaves `who` where it is, on in both configurations."""
    before = {n for n, _ in mate_names(a)}
    a.ClearSelection2(True)
    pick()
    q = mm / 1e3
    m, err = cast(a, "IAssemblyDoc").AddMate5(kind, align, flip, q, q, q, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), (name, err)
    a.EditRebuild3()
    new = [f for n, f in mate_names(a) if n not in before]
    assert len(new) == 1, (name, len(new))
    f = new[0]
    if off(xf(who), want) > 1e-3 and kind == 5 and not flip:               # a distance took the other side: back, and the other way
        kill(a, f, name)
        put(who, (want[0:3], want[3:6], want[6:9]), want[9:12])
        return join(a, kind, pick, align, name, who, want, mm, True)
    f.Name = name
    v = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, list(CONFIGS))
    assert f.SetSuppression2(1, 3, v), (name, "on in both configurations")
    assert off(xf(who), want) < 1e-3, (name, "moved the part", off(xf(who), want))


def two(e1, e2, name):
    def pick():
        assert cast(e1, "IEntity").Select4(False, None) and cast(e2, "IEntity").Select4(True, None), name
    return pick


def hold_pin(a, c, want, base_, tag):
    """Three plane mates of the pin to the riser half: coincident at 0, else a distance (as LEVER-MAGNET holds its magnets)."""
    mine = planes(c)
    for f, n, p in planes(base_):
        g, m, q = max(mine, key=lambda x: abs(sum(u * v for u, v in zip(x[1], n))))
        assert abs(abs(sum(u * v for u, v in zip(m, n))) - 1) < 1e-6, tag
        mm = abs(sum((u - v) * w for u, v, w in zip(q, p, n)))

        def pick(f=f, g=g):
            assert g.Select2(False, 0) and f.Select2(True, 0), tag
        join(a, 0 if mm < 1e-6 else 5, pick, 2, tag + "_" + "xyz"[max(range(3), key=lambda k: abs(n[k]))], c, want, round(mm, 6))


def seat_post(a, post, riser, tag):
    """Both pin holes of the post on the riser's pin holes (its web mate seats the flange)."""
    c, r = comp(a, post), comp(a, riser)
    want = xf(c)
    for k, s in (("Tip", PIN_S), ("Other", -PIN_S)):
        p = spot(riser, PIN_N, s)
        (_, f1, u1), (_, f2, u2) = hole(c, p, PIN_HOLE / 2, 0.004), hole(r, p, 2.5, 0.004)
        join(a, 1, two(f1, f2, tag), 0 if u1 * u2 > 0 else 1, "%s_%sPin" % (tag, k), c, want)


def still(a, was, but=()):
    """Every part that was there and may stay is still at its place: by name, or by an equal part there if the mirror gave it another name."""
    now = {c.Name2: xf(c) for c in components(a, True)}
    lost = []
    for n, p in was.items():
        if n in but or base(n) in OUT:
            continue
        if n in now and off(now[n], p) <= 1e-3:
            continue
        if not any(base(q) == base(n) and off(w, p) <= 1e-3 for q, w in now.items()):
            lost.append((n, now.get(n) and round(off(now[n], p), 4)))
    assert not lost, ("moved or gone", lost)
    return now


def stage_mates(a):
    """Both old mates of a post out, both new ones in (four at once would be over-defined). Its web mate holds meanwhile and join() checks to a micron that it did not move."""
    assert set(sum(LEFT.values(), ())) <= {m["name"] for m in mates(a)}
    for post, old in LEFT.items():
        for n in old:
            m = [q for q in mates(a) if q["name"] == n][0]
            assert sorted(base(e["composant"]) for e in m["entites"]) == sorted((base(post), "RiserLeft")), (n, m["entites"])
        kill(a, [q for q in mates(a) if q["name"] == old[1]][0]["feature"], old[1])
        kill(a, [q for q in mates(a) if q["name"] == old[0]][0]["feature"], old[0])
        seat_post(a, post, "RiserLeft-1", "TopLeft" if post.startswith("Top") else "BottomLeft")
    left = [m["name"] for m in mates(a) if any(base(e["composant"] or "") == "RiserLeft" for e in m["entites"]) and any(base(e["composant"] or "") in OUT for e in m["entites"])]
    left += [m["name"] for m in mates(a) if any(base(e["composant"] or "") in OUT for e in m["entites"])]
    print("screw mates still on M3 holes, they go with the screws:", sorted(set(left)))


def out_of_mirror(a, name, gone):
    f, g, raw, ori = seeds(a, name)
    names = [cast(c, "IComponent2").Name2 for c in raw]
    stay = [i for i, n in enumerate(names) if n not in gone and base(n) not in OUT]
    print(name, "seeds", len(names), "->", len(stay), [n for i, n in enumerate(names) if i not in stay])
    if len(stay) == len(names):
        g.ReleaseSelectionAccess()
        return
    assert stay, (name, "would be empty: delete it instead")
    g.ComponentsToInstanceAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [raw[i] for i in stay])
    g.ComponentOrientationsAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, [ori[i] for i in stay])
    ok = f.ModifyDefinition(g, a, None)
    g.ReleaseSelectionAccess()                                             # without this the right side stays undrawn for good
    assert ok, name
    a.EditRebuild3()


def stage_hardware(a, root):
    was = {c.Name2: xf(c) for c in components(a, True)}
    drawn = len(cast(a, "IAssemblyDoc").GetVisibleComponentsInView() or ())
    m = mirrors(a)
    print("mirror seeds", m)
    assert set(m) == {"MirrorComponent1", "MirrorComponent2"} and LEFT_TOP in m["MirrorComponent1"] and set(LEFT) <= set(m["MirrorComponent2"]), m
    # the mirrors first, the screws after: editing a mirror whose list names a part that is already gone crashed SolidWorks
    out_of_mirror(a, "MirrorComponent1", {LEFT_TOP})                       # over the web's plane: made only the spare from the upper post
    # left to right: screws out, posts stay. RearLimbHolder-1 and M4x8-5 still stand in the list SolidWorks gives back although they left the mirror on
    # 26 December (HOLDER-CAD); handed in again they come back as a second right rear holder (seen on the copy)
    out_of_mirror(a, "MirrorComponent2", {"RearLimbHolder-1", "M4x8-5"} | (set(LEFT) if RIGHT_OWN else set()))
    want = sorted([*LEFT] if RIGHT_OWN else [*LEFT, *RIGHT])
    left = sorted(c.Name2 for c in components(a, True) if base(c.Name2) in ("TopCylLimbRetainer", "BottomCylLimbRetainer"))
    assert len(left) == len(want), ("the spare is gone, the right ones stay" if not RIGHT_OWN else "spare and right copies are gone", left)
    # the pattern of the screws, then its seeds
    f = feature(a, PATTERN)
    if f is not None:
        n0 = {c.Name2 for c in components(a, True)}
        kill(a, f, PATTERN)
        a.EditRebuild3()
        took = n0 - {c.Name2 for c in components(a, True)}
        assert took and {base(n) for n in took} <= set(OUT), ("the pattern held something else", took)
    for _ in range(20):
        go = sorted((c.Name2 for c in components(a, True) if base(c.Name2) in OUT), key=lambda n: (("M3 Nut", "M3 Washer", "M3x16").index(base(n)), int(n.rpartition("-")[2])))
        if not go:
            break
        a.ClearSelection2(True)
        assert comp(a, go[0]).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), go[0]
        a.EditRebuild3()
    assert not go, go
    new = []
    for n, (path, twin) in (RIGHT.items() if RIGHT_OWN else ()):
        w = was[n]
        c, _ = add(a, root + "/" + path, (w[0:3], w[3:6], w[6:9]), w[9:12])
        top = path == NEEDS[1]
        z, up = (WEB_Z - 2.5, -1) if top else (WEB_Z + 2.5, 1)
        tag = "TopRight" if top else "BottomRight"
        join(a, 0, two(web_face(c, "RiserRight-1", z, -up), web_face(comp(a, "RiserRight-1"), "RiserRight-1", z, up), tag), 1, tag + "_OnWeb", c, w)
        seat_post(a, c.Name2, "RiserRight-1", tag)
        new.append(c.Name2)
    for riser in AXIS:
        for k, s in (("Tip", PIN_S), ("Other", -PIN_S)):
            x, y = spot(riser, PIN_N, s)
            c, w = add(a, root + "/" + NEEDS[0], ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (x, y, WEB_Z))
            hold_pin(a, c, w, comp(a, riser), "PostPin_%s_%s" % (riser.split("-")[0][5:], k))
            new.append(c.Name2)
    now = still(a, was, {SPARE})
    gone = set(was) - set(now)
    assert {base(n) for n in gone} <= set(OUT) | {"TopCylLimbRetainer", "BottomCylLimbRetainer"}, gone
    assert set(now) - set(was) == set(new), ("parts nobody added", set(now) - set(was))
    print("gone", sorted(gone), "new", new, "drawn before", drawn, "now", len(cast(a, "IAssemblyDoc").GetVisibleComponentsInView() or ()))


def stage_check(a):
    """After the parts got their final shape."""
    r = {}
    posts = [c.Name2 for c in components(a, True) if base(c.Name2) in ("TopCylLimbRetainer", "BottomCylLimbRetainer")]
    pins_ = [c.Name2 for c in components(a, True) if base(c.Name2) == "5x13.5 Dowel"]
    assert len(posts) == 4 and len(pins_) == 4, (posts, pins_)
    for n in posts:
        c = comp(a, n)
        y = xf(c)[10]
        riser = "RiserLeft-1" if y < 0 else "RiserRight-1"                 # A. Riser's own frame
        assert c.ReferencedConfiguration == "Default", (n, c.ReferencedConfiguration)
        for s in (PIN_S, -PIN_S):
            hole(c, spot(riser, PIN_N, s), PIN_HOLE / 2, 0.004)            # through the same place as the riser's, to 0.005
            hole(comp(a, riser), spot(riser, PIN_N, s), 2.5, 0.004)
        assert abs(hole(c, AXIS[riser], 2.55 if n.startswith("Top") else 2.1)[0]) > 0
        hits = [h for h in interference(a, n)["hits"] if n in (h["a"], h["b"]) and h["volume_mm3"] > 0.01 and not any(k in h["a"] + h["b"] for k in ("Limb-", "M5x50"))]      # the limb is drawn straight and dips into the crown; the thread is drawn
        assert not hits, hits
        r[n] = {k: clearance(a, n, k)["distance_mm"] for k in [c.Name2 for c in components(a, True) if base(c.Name2) in ("LimbCushion", "FrontLimbHolder", "RiserClamp")]}
    for n in pins_:
        assert not [h for h in interference(a, n)["hits"] if n in (h["a"], h["b"]) and h["volume_mm3"] > 0.01], n
        close(xf(comp(a, n))[11], WEB_Z, 0.001, n)
    return r


def edit(root):
    a = open_doc(root + "/" + EDITS[0])
    activate(a)
    stage = globals()["STAGE"]
    res = None
    for c in CONFIGS[::-1]:                                                # work with Load active, as the file was saved
        show(a, c)
        assert stage == "check" or not whats_wrong(a), (c, whats_wrong(a))
    was = {c: None for c in CONFIGS}
    for c in CONFIGS[::-1]:
        show(a, c)
        was[c] = {k.Name2: xf(k) for k in components(a, True)}
    if stage == "mates":
        stage_mates(a)
    elif stage == "hardware":
        stage_hardware(a, root)
    else:
        assert stage == "check", stage
        res = stage_check(a)
    for c in CONFIGS[::-1]:
        show(a, c)
        assert not rebuild(a, force=False), (c, whats_wrong(a))
        assert not [m for m in mates(a) if (m["error"] or {}).get("code", 0)], c
        still(a, was[c], {SPARE})
        assert not [n for n, f in mate_names(a) if f.IsSuppressed() and (n.startswith("PostPin_") or n.endswith(("_TipPin", "_OtherPin", "_OnWeb")))], c
    return res or {"parts": len(components(a, True)), "mates": len(mate_names(a))}
