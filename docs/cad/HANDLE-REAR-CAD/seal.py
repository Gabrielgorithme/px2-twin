"""HandleSeal (new): the soft strip round the folding handle's seam, printed in TPU 98A, one piece (docs/handles/rear/CAD.md).
Part origin: frame B (-300, -0.05, -3.474): on the grip halves' level top, in the middle; x to the front, z up, handle down. Left = +y.
Two configurations: InBow = pressed shut as it sits in the bow, Print = free, the outer lips 0.1 higher (Squeeze). state["seal_out"]: folder to save in."""
import numpy as np
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
import importlib
import sys
H_ = W6 + "/docs/cad/HANDLE-REAR-CAD"
if H_ not in sys.path:
    sys.path.insert(0, H_)
import seal_shape as H
importlib.reload(H)
for x_ in [cast(v, "IModelDoc2") for v in swApp.GetDocuments() or ()]:
    if not x_.GetPathName() or x_.GetTitle().split(".")[0] == "HandleSeal":   # also an old HandleSeal still open: this one replaces it
        activate(x_)
        sm_ = cast(x_.SketchManager, "ISketchManager")
        if sm_.ActiveSketch is not None:
            sm_.InsertSketch(False)
        swApp.CloseDoc(x_.GetTitle())
d = activate(cast(swApp.NewDocument(swApp.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2"))
d.Extension.SetUserPreferenceInteger(C.swUnitSystem, 0, C.swUnitSystem_MMGS)
SIDE, FACE, TOP = plane_facing(d, "y"), plane_facing(d, "x"), plane_facing(d, "z")
RISE = []                                                            # (dimension, sketch, closed value signed): rises by Squeeze
WHY = "place in the part, from the table seal_shape.py"


def outline(name, plane, ax, at, pts, start=None, ref=None):
    """closed outline from the table: points that share a place are tied, places come from the origin (or a point of another sketch), sizes from the length of straight edges"""
    P3 = {k: ((v[0], at, v[1]) if ax == "xz" else (at, v[0], v[1])) for k, v in pts.items()}
    k = list(pts)
    ent = {"%s_%s" % (a, b): ("line", a, b) for a, b in zip(k, k[1:] + k[:1])}
    rel, dims, why, o, rf, had = [], {}, {}, start or (0, 0), "Ref" if ref else "O", set()
    for j, c in ((0, ax[0]), (1, "z")):
        up = lambda n: len(pts[n]) > 2 and j == 1
        grp = {}
        for n in k:
            grp.setdefault((round(pts[n][j], 3), up(n)), []).append(n)
        for g in grp.values():
            rel += [("same_" + c, g[0], n) for n in g[1:]]

        def give(dn, spec, w):
            dims[dn] = (*spec, abs(w))
            if abs(round(w / .05) * .05 - w) > 1e-6:
                why[dn] = WHY
        todo, put = [], set()
        if j == 1:
            for n, e, f in H.PARALLEL.get(name[7:], ()):
                rel.append(("parallel", e, f))
                grp.pop((round(pts[n][1], 3), up(n)))
        for key, g in grp.items():
            w = round(key[0] - o[j], 3)
            if w == 0:
                rel.append(("same_" + c, rf, g[0]))
                put |= set(g)
            else:
                todo.append((key, g, w))
        while todo:
            hit = next(((t, e, n) for t in todo if not t[0][1] for e, (_, p, q) in ent.items() for m, n in ((p, q), (q, p)) if n in t[1] and m in put and not up(m) and pts[p][1 - j] == pts[q][1 - j]), None)
            if hit:                                                  # a straight edge reaches a place that is set already: its length is the size
                t, e, n = hit
                give(n + "_L" if j == 0 else n + "_H", ("len", e), round(pts[n][j] - pts[next(m for m in ent[e][1:] if m != n)][j], 3))
            else:                                                    # from the origin, on a point that has no other dimension yet where there is one
                t = todo[0]
                free_ = lambda n: j == 0 and (any(n == q[0] for q in H.PARALLEL.get(name[7:], ())) or pts[n][1] == o[1] or sum(pts[m][1:] == pts[n][1:] for m in k) > 1)
                n = min(t[1], key=lambda n: (n in had, not free_(n) and j == 0))
                dn = "%s_%s" % (n, c.upper())
                give(dn, (c, rf, n), t[2])
                had.add(n)
                if t[0][1]:
                    RISE.append((dn, name, t[2]))
            put |= set(t[1])
            todo.remove(t)
    SK(name, plane, P3, ent, rel, dims, refs={"Ref": ref} if ref else None, why=why)


PL = {}


def plane_at(ax, v):
    """SIDE or FACE itself, or a plane beside it, drawn once"""
    if (ax, v) not in PL:
        n = "Plane_%s%s" % ("Y" if ax == "y" else "X", ("%g" % abs(v)).replace(".", "_") + ("R" if v < 0 and ax == "y" else ""))
        plane_named(d, n, SIDE if ax == "y" else FACE, abs(v), flip=v < 0, offset_name="Place")
        PL[ax, v] = n
    return PL[ax, v]


def boxed(name, t):
    ax, a, e, o = t
    outline("Sketch_" + name, plane_at("y" if ax == "xz" else "x", a), ax, a, o)
    done(extrude_named(d, "Sketch_" + name, "Boss_" + name, round(abs(e - a), 3), "Width", toward=("+" if e > a else "-") + ("y" if ax == "xz" else "x")))


def sweep(name, prof, pth):
    d.ClearSelection2(True)
    x = cast(d.Extension, "IModelDocExtension")
    assert x.SelectByID2(prof, "SKETCH", 0, 0, 0, False, 1, None, 0) and x.SelectByID2(pth, "SKETCH", 0, 0, 0, True, 4, None, 0)
    f = cast(d.FeatureManager, "IFeatureManager").InsertProtrusionSwept4(False, False, 0, False, False, 0, 0, False, 0, 0, 0, 0, True, True, True, 0, False, False, 0, 0)
    assert f is not None, ("sweep refused", name, whats_wrong(d))
    cast(f, "IFeature").Name = name
    d.ClearSelection2(True)
    print("%5.1f s" % (time.time() - T0), name, mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))


def rim_path(x0, s):
    R_ = H.RIM
    t = math.radians(R_["Front_A"])
    P = {"s": (x0, R_["Edge_Y"] + (x0 - R_["Front_X"]) * math.tan(t)), "a": (R_["Front_X"], R_["Edge_Y"])}
    x, y, t = *P["a"], math.pi + t
    for R, xn, m, n in ((R_["Arc1_R"], R_["Arc1_X"], "A", "b"), (R_["Arc2_R"], R_["Arc2_X"], "B", "c"), (R_["Arc3_R"], R_["Arc3_X"], "C", "e"), (R_["Arc4_R"], None, "D", "f")):
        cx, cy = x - math.sin(t) * R, y + math.cos(t) * R
        t = math.pi - math.asin((xn - cx) / R) if xn else 2 * math.pi - math.acos((cy - R_["End_Y"]) / R)
        x, y = cx + math.sin(t) * R, cy - math.cos(t) * R
        P[m], P[n] = (cx, cy), (x, y)
    P["u"] = (P["s"][0] - 15, P["s"][1])
    return {k: (v[0], s * v[1], 0.0) for k, v in P.items()}


with quiet():
    K = H.CREST
    C_, R_, r_, Z0 = (K["Centre_X"], K["Centre_Z"]), K["Crest_R"], K["Hollow_R"], K["Level_Z"]
    zc = Z0 + r_
    xc = C_[0] + math.sqrt((R_ + r_) ** 2 - (zc - C_[1]) ** 2)
    Tt = tuple(C_[i] + ((xc, zc)[i] - C_[i]) * R_ / (R_ + r_) for i in (0, 1))
    xe, Y = K["End_X"], K["Edge_Y"]
    SK("Sketch_PathCrest", plane_at("y", Y), XZ(Y, s=(K["Start_X"], Z0), h=(xc, Z0), H=(xc, zc), t=Tt, C=C_, e=(xe, C_[1] + math.sqrt(R_ ** 2 - (xe - C_[0]) ** 2))),
       {"Level": ("line", "s", "h"), "Hollow": ("arc", "H", "h", "t", "ccw"), "Crest": ("arc", "C", "t", "e", "cw")}, [("along_x", "Level")] + chain("Level", "Hollow", "Crest"),
       {"Start_X": ("x", "O", "s", K["Start_X"]), "Level_Z": ("z", "O", "s", Z0), "Hollow_R": ("rad", "Hollow", r_), "Crest_R": ("rad", "Crest", R_), "Centre_X": ("x", "O", "C", -C_[0]), "Centre_Z": ("z", "O", "C", -C_[1]), "End_X": ("x", "O", "e", -xe)})
    outline("Sketch_LipCrest", plane_at("x", K["Start_X"]), "yz", K["Start_X"], {k: (Y - v[0], Z0 + v[1], *v[2:]) for k, v in H.TONGUE.items()}, start=(Y, Z0), ref=sk_point(d, "Sketch_PathCrest", (K["Start_X"], Y, Z0)))
    sweep("Sweep_Crest", "Sketch_LipCrest", "Sketch_PathCrest")
    for n, t in H.LINKS.items():
        boxed(n, t)
    Q = H.KEYHOLE
    at = [(x, C_[1] + math.sqrt(H.SNAP_REACH ** 2 - (x - C_[0]) ** 2)) for x in H.SNAP_REAR_X]


    def keyhole(pt, en, rl, dm, i, p, e, length):
        """round peg with its neck as one outline; e: the way the neck goes"""
        h, tt = math.sqrt(Q["Snap_R"] ** 2 - Q["Neck_W"] ** 2 / 4), (-e[1], e[0])
        at_ = lambda u, v: tuple(p[j] + tt[j] * u + e[j] * v for j in (0, 1))
        w = Q["Neck_W"] / 2
        pt.update({"p" + i: p, "a" + i: at_(w, h), "b" + i: at_(-w, h), "c" + i: at_(-w, length), "e" + i: at_(w, length), "m" + i: at_(0, length)})
        en.update({"Snap" + i: ("arc", "p" + i, "a" + i, "b" + i, "cw"), "Side" + i: ("line", "b" + i, "c" + i), "Top" + i: ("line", "c" + i, "e" + i), "Back" + i: ("line", "e" + i, "a" + i), "Axis" + i: ("c-line", "p" + i, "m" + i)})
        rl += [("midpoint", "m" + i, "Top" + i), ("perpendicular", "Top" + i, "Axis" + i), ("parallel", "Side" + i, "Axis" + i), ("parallel", "Back" + i, "Axis" + i)]
        dm.update({"Snap_R" + i: ("rad", "Snap" + i, Q["Snap_R"]), "Neck_W" + i: ("len", "Top" + i, Q["Neck_W"]), "Neck_L" + i: ("len", "Axis" + i, length)})


    y0, y1 = Q["Rear_Y"]
    pt, en, rl, dm = {"C": C_}, {}, [], {"Centre_X": ("x", "O", "C", -C_[0]), "Centre_Z": ("z", "O", "C", -C_[1])}
    for i, p in zip("12", at):
        e = [(p[j] - C_[j]) / H.SNAP_REACH for j in (0, 1)]
        keyhole(pt, en, rl, dm, i, p, e, Q["Rear_L"])
        en["Reach" + i] = ("c-line", "C", "p" + i)
        rl.append(("parallel", "Axis" + i, "Reach" + i))
        dm.update({"Reach_L" + i: ("len", "Reach" + i, H.SNAP_REACH), "Peg_X" + i: ("x", "O", "p" + i, -p[0])})
    SK("Sketch_Snaps", plane_at("y", y0), XZ(y0, **pt), en, rl, dm)
    done(extrude_named(d, "Sketch_Snaps", "Boss_Snaps", round(y1 - y0, 3), "Width", toward="+y"))
    y0, y1 = Q["Front_Y"]
    pt, en, rl, dm = {}, {}, [("along_z", "Axis")], {"Peg_X": ("x", "O", "p", H.SNAP_FRONT[0]), "Peg_Z": ("z", "O", "p", -H.SNAP_FRONT[1])}
    keyhole(pt, en, rl, dm, "", H.SNAP_FRONT, (0, 1), Q["Front_L"])
    SK("Sketch_SnapFront", plane_at("y", y0), XZ(y0, **pt), en, rl, dm)
    done(extrude_named(d, "Sketch_SnapFront", "Boss_SnapFront", round(y1 - y0, 3), "Width", toward="+y"))
    d.ClearSelection2(True)
    assert len(bodies(d)) == 1 and d.Extension.SelectByID2(SIDE, "PLANE", 0, 0, 0, False, 2, None, 0)
    sd_ = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
    sd_.Mark = 256
    assert cast(bodies(d)[0], "IBody2").Select2(True, sd_)
    f_ = cast(d.FeatureManager, "IFeatureManager").InsertMirrorFeature2(True, False, False, False, 0)
    assert f_ is not None, "mirror refused"
    cast(f_, "IFeature").Name = "Mirror_Rear"
    d.ClearSelection2(True)
    print("Mirror_Rear", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    for s, tag in ((1, "Left"), (-1, "Right")):
        x0, P, w, q = H.RIM_START[tag], rim_path(H.RIM_START[tag], s), "ccw" if s > 0 else "cw", H.RIM
        SK("Sketch_Path" + tag, TOP, P, {"Front": ("line", "s", "a"), "Arc1": ("arc", "A", "a", "b", w), "Arc2": ("arc", "B", "b", "c", w), "Arc3": ("arc", "C", "c", "e", w), "Arc4": ("arc", "D", "e", "f", w), "Level": ("c-line", "s", "u")},
           chain("Front", "Arc1", "Arc2", "Arc3", "Arc4") + [("along_x", "Level")],
           {"Start_X": ("x", "O", "s", x0), "Edge_Y": ("y", "O", "a", q["Edge_Y"]), "Front_A": ("angle", "Level", "Front", q["Front_A"]), "Front_X": ("x", "O", "a", q["Front_X"]), "Arc1_R": ("rad", "Arc1", q["Arc1_R"]), "Arc1_X": ("x", "O", "b", q["Arc1_X"]), "Arc2_R": ("rad", "Arc2", q["Arc2_R"]), "Arc2_X": ("x", "O", "c", q["Arc2_X"]),
            "Arc3_R": ("rad", "Arc3", q["Arc3_R"]), "Arc3_X": ("x", "O", "e", q["Arc3_X"]), "Arc4_R": ("rad", "Arc4", q["Arc4_R"]), "End_Y": ("y", "O", "f", q["End_Y"]), "Level_L": ("len", "Level", 15)}, why={"Front_A": "the wood's own side line"})
        ye = P["s"][1]
        outline("Sketch_Lip" + tag, plane_at("x", x0), "yz", x0, {k: (ye - s * v[0], *v[1:]) for k, v in H.LIP.items()}, start=(ye, 0), ref=sk_point(d, "Sketch_Path" + tag, P["s"]))
        sweep("Sweep_Rim" + tag, "Sketch_Lip" + tag, "Sketch_Path" + tag)
    R4 = {"a": (4, 8, 0), "b": (6.95, 8, 0), "c": (6.95, 9.25, 0), "e": (4, 9.25, 0), "a2": (4, -8, 0), "b2": (6.95, -8, 0), "c2": (6.95, -9.25, 0), "e2": (4, -9.25, 0)}
    SK("Sketch_RimEnds", TOP, R4, {"%s_%s%s" % (i, j, m): ("line", i + m, j + m) for m in ("", "2") for i, j in (("a", "b"), ("b", "c"), ("c", "e"), ("e", "a"))},
       [(r, i + m, j + m) for m in ("", "2") for r, i, j in (("same_x", "a", "e"), ("same_x", "b", "c"), ("same_y", "a", "b"), ("same_y", "c", "e"))] + [("same_x", "a", "a2"), ("same_x", "b", "b2")],
       {"Rear_X": ("x", "O", "a", 4), "Front_X": ("x", "O", "b", 6.95), "In_Y": ("y", "O", "a", 8), "Skin_Y": ("y", "O", "c", 9.25), "In_Y_Right": ("y", "O", "a2", 8), "Skin_Y_Right": ("y", "O", "c2", 9.25)})
    done(extrude_named(d, "Sketch_RimEnds", "Cut_RimEnds", .5, "Up_H", cut=True, toward="+z", back_mm=.5, back_name="Down_H"))
    if state.get("seal_stop") == 1:
        raise SystemExit
    if state.get("seal_stop") == 2:
        raise SystemExit
    for n, t in H.BOXES.items():
        boxed(n, t)
    for i, (x, o) in enumerate(H.WALL.items()):
        outline("Sketch_Wall%d" % (i + 1), plane_at("x", x), "yz", x, o)
    loft("Loft_Wall", ["Sketch_Wall1", "Sketch_Wall2"], [(x, o["In"][0], o["In"][1]) for x, o in H.WALL.items()])
    SK("Sketch_LipPegs", TOP, {"p": (*H.LIP_PEGS[0], 0), "q": (*H.LIP_PEGS[1], 0)}, {"PegLeft": ("circle", "p", 2.1), "PegRight": ("circle", "q", 2.1)}, [("same_x", "p", "q"), ("equal", "PegLeft", "PegRight")],
       {"Peg_D": ("dia", "PegLeft", 2.1), "Peg_X": ("x", "O", "p", H.LIP_PEGS[0][0]), "Left_Y": ("y", "O", "p", H.LIP_PEGS[0][1]), "Right_Y": ("y", "O", "q", -H.LIP_PEGS[1][1])})
    done(extrude_named(d, "Sketch_LipPegs", "Boss_LipPegs", 2.5, "Peg_L", toward="-z", back_mm=.1, back_name="Root_L"))
    print("drawn", mass(d)["volume_mm3"], len(bodies(d)), whats_wrong(d))
state["rise"] = RISE
json.dump(RISE, open(STEP + "/rise.json", "w"))
state["seal_title"] = d.GetTitle()
