"""HOLDER-CAD, the dowel part and A. Riser: the middle M4x8 on each side becomes an 8 x 12 dowel."""


def dowel(d):
    """8 x 12 from a copy of his 3x10 Dowel: same sketch and extrusion, plus the end chamfers of a bought dowel (1.6 mm x 15 deg, assumed)."""
    for n, v in (("D1@DowelSketch", 0.008), ("D1@Dowel", 0.012)):
        cast(d.Parameter(n), "IDimension").SetSystemValue3(v, 1, None)
    d.ForceRebuild3(False)
    for side in (1, -1):                                                # one end at a time: SolidWorks picks the 15 deg side per edge
        for flip in (0, 1):
            e = [e for e in all_edges(d) if circle(e) and abs(circle(e)[2] - side * 6.0) < 0.001 and abs(circle(e)[6] - 4.0) < 0.001]
            assert len(e) == 1
            d.ClearSelection2(True)
            assert cast(e[0], "IEntity").Select4(False, None)
            f = d.FeatureManager.InsertFeatureChamfer(4 + flip, 1, 0.0016, math.radians(15), 0, 0, 0, 0)
            assert f is not None
            d.ForceRebuild3(False)
            if any(circle(e) and abs(circle(e)[6] - 3.5713) < 0.001 and abs(circle(e)[2] - side * 6.0) < 0.001 for e in all_edges(d)):
                break
            d.ClearSelection2(True)
            assert cast(f, "IFeature").Select2(False, 0) and cast(d.Extension, "IModelDocExtension").DeleteSelection2(0)
        else:
            raise AssertionError("chamfer the wrong way round")
        cast(f, "IFeature").Name = "Chamfer_Outer" if side > 0 else "Chamfer_Inner"
    rename_dim(d, "D1@DowelSketch", "Dowel_D")
    rename_dim(d, "D1@Dowel", "Dowel_L")
    for n in ("Chamfer_Outer", "Chamfer_Inner"):
        rename_dim(d, "D1@" + n, "End_L")
        rename_dim(d, "D2@" + n, "End_A")
    pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
    pm.Add3("Description", 30, "Dowel 8 m6 x 12, hardened, ISO 8734 / DIN 6325 (rear limb holder)", 2)
    r = [circle(e) for e in all_edges(d) if circle(e)]
    assert sorted((round(abs(c[2]), 2), round(c[6], 2)) for c in r) == [(4.4, 4.0)] * 2 + [(6.0, 3.57)] * 2, r


def circle(e):
    c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
    return [v * 1e3 for v in c.CircleParams] if c.IsCircle() else None


def faces(c, kind, test):
    """Faces of a component (part frame, mm), as assembly entities."""
    out = []
    for b in bodies_of(c):
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if kind == "cyl" and s.IsCylinder() and test([v * 1e3 for v in s.CylinderParams]):
                out.append(f)
            if kind == "plane" and s.IsPlane() and test(s.PlaneParams[:3], [v * 1e3 for v in s.PlaneParams[3:6]], cast(f, "IFace2").GetArea() * 1e6):
                out.append(f)
    return out


def bodies_of(c):
    return c.GetBodies3(0)[0]


def mate(a, kind, e1, e2, align, name, dist=0.0, flip=False):
    old = {m["name"] for m in mates(a)}
    a.ClearSelection2(True)
    assert cast(e1, "IEntity").Select4(False, None) and cast(e2, "IEntity").Select4(True, None), name
    m, err = cast(a, "IAssemblyDoc").AddMate5(kind, align, flip, dist, dist, dist, 0.0, 0.0, 0.0, 0.0, 0.0, False, False, 0)
    assert m is not None and err in (0, 1), (name, err)
    new = [m for m in mates(a) if m["name"] not in old]
    assert len(new) == 1, new
    new[0]["feature"].Name = name


def riser_asm(a, path):
    open_doc(path)                                                      # AddComponent5 wants it open
    activate(a)
    f = feature(a, "LocalLPattern2")
    g = cast(f.GetDefinition(), "ILocalLinearPatternFeatureData")
    assert g.AccessSelections(a, None)
    g.D1TotalInstances = 2
    g.D1Spacing = 0.023
    assert f.ModifyDefinition(g, a, None)
    a.EditRebuild3()
    print("screws now", [(c.Name2, [round(v * 1e3, 2) for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]]) for c in components(a) if "M4x8" in c.Name2], whats_wrong(a))
    for n in (1, 2):
        h = comp(a, f"RearLimbHolder-{n}")
        T = cast(h.Transform2, "IMathTransform").ArrayData
        p = [0.015, 0.0, 0.0]
        w = [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] for j in range(3)]
        c = cast(cast(a, "IAssemblyDoc").AddComponent5(path.replace("/", "\\"), 0, "", False, "", *w), "IComponent2")
        assert c is not None, path
        print("added", c.Name2)
        hole = faces(h, "cyl", lambda q: abs(q[6] - 4.0) < 0.001 and abs(q[0] - 15) < 0.01)
        out = faces(h, "plane", lambda nn, q, area: abs(abs(nn[1]) - 1) < 1e-6 and abs(q[1] - 4.5) < 0.001 and area > 100)
        body = faces(c, "cyl", lambda q: abs(q[6] - 4.0) < 0.001)
        end = faces(c, "plane", lambda nn, q, area: abs(q[2] - 6.0) < 0.001)
        assert len(hole) and len(out) == 1 and len(body) == 1 and len(end) == 1, (len(hole), len(out), len(body), len(end))
        mate(a, 1, hole[0], body[0], 2, f"HolderDowel{n}_InHole")
        mate(a, 5, out[0], end[0], 2, f"HolderDowel{n}_UnderFace", 0.0002, True)
        a.EditRebuild3()
        ch = [v * 1e3 for v in w2p(h, cast(c.Transform2, "IMathTransform").ArrayData[9:12])]
        print("dowel centre in the holder (want 15, -1.7, 0)", [round(v, 3) for v in ch])
        assert abs(ch[0] - 15) < 0.001 and abs(ch[1] + 1.7) < 0.001 and abs(ch[2]) < 0.001, ch
    print(whats_wrong(a))


def w2p(c, P):
    T = cast(c.Transform2, "IMathTransform").ArrayData
    q = [P[i] - T[9 + i] for i in range(3)]
    return [sum(q[j] * T[3 * i + j] for j in range(3)) for i in range(3)]


def axis_gaps(a):
    """Every screw and dowel hole of both rear holders against the nearest hole of its riser half: distance between the axes, mm."""
    out = {}
    for h, r in (("RearLimbHolder-1", "RiserLeft-1"), (right_name(a), "RiserRight-1")):
        got = []
        for c, radii in ((comp(a, h), (2.15, 4.0)), (comp(a, r), (1.65, 4.0))):
            T = cast(c.Transform2, "IMathTransform").ArrayData
            ax = []
            for f in faces(c, "cyl", lambda q: any(abs(q[6] - x) < 0.002 for x in radii)):
                q = cast(cast(f, "IFace2").GetSurface(), "ISurface").CylinderParams
                ax.append(([(sum(q[i] * T[3 * i + j] for i in range(3)) + T[9 + j]) * 1e3 for j in range(3)], [sum(q[3 + i] * T[3 * i + j] for i in range(3)) for j in range(3)], q[6]))
            got.append(ax)
        gaps = []
        for p, u, rad in got[0]:
            best = 1e9
            for p2, _, r2 in got[1]:
                if (abs(rad - 0.004) < 1e-6) != (abs(r2 - 0.004) < 1e-6):
                    continue                                            # a dowel hole against a dowel hole, a screw hole against a tap
                d = [p2[i] - p[i] for i in range(3)]
                t = sum(d[i] * u[i] for i in range(3))
                best = min(best, sum((d[i] - t * u[i]) ** 2 for i in range(3)) ** 0.5)
            gaps.append(round(best, 4))
        assert len(gaps) == 3, (h, gaps)
        out[h] = gaps
    return out


def right_name(a):
    n = [c.Name2 for c in components(a) if c.Name2.startswith("RearLimbHolder-") and c.Name2 != "RearLimbHolder-1"]
    assert len(n) == 1, n
    return n[0]


def right_holder(a, part, dowel_path):
    """MirrorComponent2 centres a copy on SolidWorks' loose bounding box, which the new round made lopsided (-34.86 / +34.17 on a part that is symmetric):
    the right holder sat 0.69 mm off its riser holes. It leaves the mirror and is mated to RiserRight with the left holder's three mates."""
    for n in ("HolderDowel2_InHole", "HolderDowel2_UnderFace"):
        a.ClearSelection2(True)
        assert cast(feature(a, n), "IFeature").Select2(False, 0) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
    F = feature(a, "MirrorComponent2")
    g = cast(F.GetDefinition(), "IMirrorComponentFeatureData")
    assert g.AccessSelections(a, None)
    raw = list(g._oleobj_.Invoke(g._oleobj_.GetIDsOfNames("ComponentsToInstanceAlignToComponentOrigin"), 0, 2, True))
    ori = list(g.ComponentOrientationsAlignToComponentOrigin)
    stay = [i for i, c in enumerate(raw) if cast(c, "IComponent2").Name2 not in ("RearLimbHolder-1", "M4x8-5")]       # M4x8-5: the screw the dowel replaced
    assert len(stay) == len(raw) - 2
    g.ComponentsToInstanceAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [raw[i] for i in stay])
    g.ComponentOrientationsAlignToComponentOrigin = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_I4, [ori[i] for i in stay])
    assert F.ModifyDefinition(g, a, None)
    a.EditRebuild3()
    assert [c.Name2 for c in components(a) if "RearLimbHolder" in c.Name2] == ["RearLimbHolder-1"]
    open_doc(part)
    activate(a)
    left = comp(a, "RearLimbHolder-1")
    T = list(cast(left.Transform2, "IMathTransform").ArrayData)
    c = cast(cast(a, "IAssemblyDoc").AddComponent5(part.replace("/", "\\"), 0, "", False, "", 0, 0, 0), "IComponent2")
    M = [T[0], -T[1], T[2], T[3], -T[4], T[5], -T[6], T[7], -T[8], T[9], -T[10], T[11]] + T[12:]      # mirrored in y, its own z turned over
    mu = cast(swApp.GetMathUtility(), "IMathUtility")
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, M))
    print("added", c.Name2)
    riser = comp(a, "RiserRight-1")
    byname = {m["name"]: m["mate"] for m in mates(a)}
    for old, kind, new in (("Coincident38", 0, "RightHolder_OnRiser"), ("Concentric30", 1, "RightHolder_Hole1"), ("Concentric31", 1, "RightHolder_Hole2")):
        ents = [cast(byname[old].MateEntity(i), "IMateEntity2") for i in range(2)]
        eh = [e for e in ents if cast(e.ReferenceComponent, "IComponent2").Name2 == "RearLimbHolder-1"][0]
        P = eh.EntityParams                                             # assembly frame, m: point, direction, radius
        want = ([P[0], -P[1], P[2]], [P[3], -P[4], P[5]])
        mate(a, kind, near(c, kind, want), near(riser, kind, want), 2, new)
    a.EditRebuild3()
    path_name = c.Name2
    hole = faces(c, "cyl", lambda q: abs(q[6] - 4.0) < 0.001 and abs(q[0] - 15) < 0.01)
    out = faces(c, "plane", lambda nn, q, area: abs(abs(nn[1]) - 1) < 1e-6 and abs(q[1] - 4.5) < 0.001 and area > 100)
    w = comp(a, "8x12 Dowel-2")
    mate(a, 1, hole[0], faces(w, "cyl", lambda q: abs(q[6] - 4.0) < 0.001)[0], 2, "HolderDowel2_InHole")
    mate(a, 5, out[0], faces(w, "plane", lambda nn, q, area: abs(q[2] - 6.0) < 0.001)[0], 2, "HolderDowel2_UnderFace", 0.0002, True)
    a.EditRebuild3()
    ch = [v * 1e3 for v in w2p(c, cast(w.Transform2, "IMathTransform").ArrayData[9:12])]
    assert abs(ch[0] - 15) < 0.001 and abs(ch[1] + 1.7) < 0.001 and abs(ch[2]) < 0.001, ch
    got = list(cast(c.Transform2, "IMathTransform").ArrayData)[:12]
    print(path_name, "off the exact mirror of the left one by at most", max(abs(x - y) for x, y in zip(got, M)))
    assert max(abs(x - y) for x, y in zip(got, M)) < 1e-6


def near(c, kind, want):
    """The face of a component lying on a plane or hole axis given in the assembly frame."""
    T = cast(c.Transform2, "IMathTransform").ArrayData
    hit = []
    for b in bodies_of(c):
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if kind == 1 and s.IsCylinder():
                q = s.CylinderParams
                p, u = q[:3], q[3:6]
            elif kind == 0 and s.IsPlane():
                q = s.PlaneParams
                p, u = q[3:6], q[:3]
            else:
                continue
            p = [sum(p[i] * T[3 * i + j] for i in range(3)) + T[9 + j] for j in range(3)]
            u = [sum(u[i] * T[3 * i + j] for i in range(3)) for j in range(3)]
            if abs(abs(sum(x * y for x, y in zip(u, want[1]))) - 1) > 1e-6:
                continue
            d = [x - y for x, y in zip(p, want[0])]
            t = sum(x * y for x, y in zip(d, want[1]))
            off = abs(t) if kind == 0 else sum((x - t * y) ** 2 for x, y in zip(d, want[1])) ** 0.5
            if off < 2e-6:
                hit.append((cast(f, "IFace2").GetArea(), f))
    assert hit, (c.Name2, kind, want)
    return max(hit, key=lambda h: h[0])[1]
