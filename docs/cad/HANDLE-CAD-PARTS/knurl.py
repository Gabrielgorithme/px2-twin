"""The knurl of a side wood, used by exec at the end of wood_side.py: straight passes of the 2 mm ball mill at 45 degrees both ways, 4.4 apart, 0.8 deep, 1.3 of smooth wood left along the metal.
One spacing (Pitch), one width and one depth drive it all. Floor of the passes = the grip's own skin moved 0.8 inwards (Surface_KnurlFloor). Needs d, SD, SK, AT, step, bd (Sketch_Band)."""
import numpy as np
# The mill leaves a round groove, 1.96 wide at the skin; drawn flat-bottomed, 1.5 wide: same middle line, same depth, same area (1.2 mm2), 0.25 off at the most.
# Rounds at the foot are refused by SolidWorks on the crossed net (tried 0.3 to 0.75, all at once and family by family, 12-27).
PITCH, WIDTH = 4.4, 1.5
r2 = math.sqrt(.5)
# the pass along the metal, 1.3 of smooth wood beside it; construction lines: how far out the crossed passes go (2.3 inside the grip's edge)
zone = SK("Sketch_PassBorder", "Plane_Passes", AT(26, T=(1.05, -22.9), p1=(3.05, -11.9), p2=(9.09, -15.2), c2=(-141.2, -33.85), p3=(9.9, -43.8), c3=(541.2, -78.8), p4=(9.0, -94.7), c4=(-3.95, -95.15), p5=(4.9, -104.5), p6=(4, -104.5), p7=(1.3, -85.5), p8=(.15, -67), p9=(1.3, -48), p0=(2.75, -36.2),
                                                  f1=(61.25, -46.15), f2=(138.3, -62.9), f3=(81.6, -72.35), q1=(32.9, -28.2), q2=(28.55, -38.0), q3=(27.4, -81.2), q4=(32.3, -96.3), q5=(33.7, -96.3), q6=(31.8, -87), q7=(30.1, -67), q8=(30.4, -47.7)),
          {"BackTop": cw("T", "p1", "p2"), "Back2": cw("c2", "p2", "p3"), "Back3": ccw("c3", "p3", "p4"), "Back4": cw("c4", "p4", "p5"), "BackLow": ("line", "p5", "p6"), "BackOut4": ("c-line", "p6", "p7"), "BackOut3": ("c-line", "p7", "p8"), "BackOut2": ("c-line", "p8", "p9"), "BackOut1": ("c-line", "p9", "p0"), "BackOut0": ("c-line", "p0", "p1"),
           "Front1": ccw("f1", "q1", "q2"), "Front2": ccw("f2", "q2", "q3"), "Front3": ccw("f3", "q3", "q4"), "FrontLow": ("line", "q4", "q5"), "FrontOut4": ("c-line", "q5", "q6"), "FrontOut3": ("c-line", "q6", "q7"), "FrontOut2": ("c-line", "q7", "q8"), "FrontOut1": ("c-line", "q8", "q1")},
          [("coincident", "c2", "Rc2"), ("coincident", "c4", "Rc4"), ("coincident", "f1", "Rf1"), ("coincident", "f3", "Rf3"), ("along_x", "BackLow"), ("along_x", "FrontLow"), ("same_x", "p7", "p9")] + [("tangent", *x) for x in (("Back2", "Back3"), ("Back3", "Back4"), ("Front1", "Front2"), ("Front2", "Front3"))],
          {"BackTop_R": ("rad", "BackTop", 11.2), "BackTop_X": ("x", "O", "T", 1.05), "BackTop_Z": ("z", "O", "T", 22.9), "Back2_R": ("rad", "Back2", 151.4), "Back3_R": ("rad", "Back3", 532.3), "Back4_R": ("rad", "Back4", 12.9), "BackLow_Z": ("z", "O", "p5", 104.5), "BackLow_X": ("x", "O", "p6", 4), "Out3_X": ("x", "O", "p7", 1.3), "Out3_Z": ("z", "O", "p7", 85.5), "Out2_X": ("x", "O", "p8", .15), "Out2_Z": ("z", "O", "p8", 67), "Out1_Z": ("z", "O", "p9", 48),
           "Out0_X": ("x", "O", "p0", 2.75), "Out0_Z": ("z", "O", "p0", 36.2), "BackTopEnd_X": ("x", "O", "p1", 3.05), "Front1_R": ("rad", "Front1", 33.5), "Front2_R": ("rad", "Front2", 112.3), "Front3_R": ("rad", "Front3", 54.8), "FrontTop_Z": ("z", "O", "q1", 28.2), "FrontLow_Z": ("z", "O", "q4", 96.3), "FrontLow_X": ("x", "O", "q5", 33.7),
           "FrontOut3_X": ("x", "O", "q6", 31.8), "FrontOut3_Z": ("z", "O", "q6", 87), "FrontOut2_X": ("x", "O", "q7", 30.1), "FrontOut2_Z": ("z", "O", "q7", 67), "FrontOut1_X": ("x", "O", "q8", 30.4), "FrontOut1_Z": ("z", "O", "q8", 47.7)},
          refs={"Rc2": sketch_ref(d, bd, "c2"), "Rc4": sketch_ref(d, bd, "c4"), "Rf1": sketch_ref(d, bd, "f1"), "Rf3": sketch_ref(d, bd, "f3")})


def zone_lines():
    """[(name, points)] of the drawn zone, read back from the sketch's places above, fine enough to find where a pass meets it"""
    P = {"T": (1.05, -22.9)}
    arc = lambda c, r, z0, z1, s: [(c[0] + s * math.sqrt(r * r - (z - c[1]) ** 2), z) for z in np.linspace(z0, z1, 400)]
    c2, c4, f1, f3 = (-141.2, -33.85), (-3.95, -95.15), (61.25, -46.15), (81.6, -72.35)

    def between(a, ra, b, rb, r, s):                               # centre of the arc r that touches both circles, on the side s
        da, db = (r + ra, r + rb) if s > 0 else (r - ra, r - rb)
        dx, dy = b[0] - a[0], b[1] - a[1]
        D = math.hypot(dx, dy)
        x = (D * D + da * da - db * db) / (2 * D)
        h = math.sqrt(da * da - x * x)
        return max(((a[0] + (dx * x - k * dy * h) / D, a[1] + (dy * x + k * dx * h) / D) for k in (1, -1)), key=lambda q: q[0])
    c3, f2 = between(c2, 151.4, c4, 12.9, 532.3, 1), between(f1, 33.5, f3, 54.8, 112.3, -1)
    at = lambda a, b, ra: a[1] + (b[1] - a[1]) * ra / math.hypot(b[0] - a[0], b[1] - a[1])
    j3, j4 = at(c2, c3, 151.4), at(c4, c3, 12.9)
    k2, k3 = f2[1] + (f1[1] - f2[1]) * 112.3 / math.hypot(f1[0] - f2[0], f1[1] - f2[1]), f2[1] + (f3[1] - f2[1]) * 112.3 / math.hypot(f3[0] - f2[0], f3[1] - f2[1])
    top = [(x, -22.9 + math.sqrt(11.2 ** 2 - (x - 1.05) ** 2)) for x in np.linspace(3.05, 9.3, 400)]
    b2 = arc(c2, 151.4, -14.0, j3, 1)
    i = min(range(400), key=lambda i: abs(top[i][0] - (c2[0] + math.sqrt(151.4 ** 2 - (top[i][1] - c2[1]) ** 2))))
    top, b2 = top[:i + 1], [p for p in b2 if p[1] <= top[i][1]]
    b4 = arc(c4, 12.9, j4, -104.5, 1)
    f1a, f3a = arc(f1, 33.5, -28.2, k2, -1), arc(f3, 54.8, k3, -96.3, -1)
    out = lambda name, P: [(name + str(len(P) - 2 - k), list(ab)) for k, ab in enumerate(zip(P, P[1:]))]
    back = out("BackOut", [(4, -104.5), (1.3, -85.5), (.15, -67), (1.3, -48), (2.75, -36.2), (3.05, -11.9)])
    front = [("FrontOut%d" % (4 - k), list(ab)) for k, ab in enumerate(zip(*(lambda P: (P, P[1:]))([(33.7, -96.3), (31.8, -87), (30.1, -67), (30.4, -47.7), f1a[0]])))]
    return [("BackTop", top), ("Back2", b2), ("Back3", arc(c3, 532.3, j3, j4, -1)), ("Back4", b4), ("BackLow", [b4[-1], (4, -104.5)])] + back, \
           [("Front1", f1a), ("Front2", arc(f2, 112.3, k2, k3, -1)), ("Front3", f3a), ("FrontLow", [f3a[-1], (33.7, -96.3)])] + front


def family(name, sx):
    """passes square to the spine that runs from the origin 45 degrees down, to the front (sx 1) or back (-1)"""
    pts, ent, rel, refs = {"H": (12 * sx, 0)}, {"Level": ("c-line", "O", "H")}, [("along_x", "Level")], {}
    n, rows = 0, []
    for piece, tag in zip(zone_lines(), "BF"):
        for k in range(0, 26):
            hit = []
            for seg, P in piece:
                v = [(sx * x - z) * r2 - k * PITCH for x, z in P]
                for a, b, p, q in zip(v, v[1:], P, P[1:]):
                    if a * b < 0:
                        t = a / (a - b)
                        hit.append((seg, (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))))
            if len(hit) == 2 and math.dist(hit[0][1], hit[1][1]) > 2.0:
                rows.append((tag, k, *sorted(hit, key=lambda h: h[1][0])))
                n = max(n, k)
    for k in range(1, n + 1):
        pts["S%d" % k] = (sx * k * PITCH * r2, -k * PITCH * r2)
        ent["Step%d" % k] = ("c-line", "S%d" % (k - 1) if k > 1 else "O", "S%d" % k)
        if k > 1:
            rel += [("equal", "Step1", "Step%d" % k), ("parallel", "Step1", "Step%d" % k)]
    for tag, k, (s0, p0), (s1, p1) in rows:
        a, b, m = "%s%da" % (tag, k), "%s%db" % (tag, k), "Pass%s%d" % (tag, k)
        pts[a], pts[b] = p0, p1
        ent[m] = ("line", a, b)
        rel += [("perpendicular", m, "Step1"), ("coincident", "S%d" % k if k else "O", m), ("coincident", a, "Z" + s0), ("coincident", b, "Z" + s1)]
        refs.update({"Z" + s: sketch_ref(d, zone, s) for s in (s0, s1)})
    print(name, len(rows), "passes")
    return SK("Sketch_" + name, "Plane_Passes", AT(26, **pts), ent, rel, {"Pitch": ("len", "Step1", PITCH), "Pass_A": ("angle", "Level", "Step1", 45)}, refs=refs)


def pass_cut(sk, name):
    """a groove WIDTH wide along every line of the sketch, down to the knurl's floor"""
    d.ClearSelection2(True)
    sheet = cast(d, "IPartDoc").GetBodies2(C.swSheetBody, False)
    assert len(sheet) == 1 and feature(d, sk).Select2(False, 0)
    sd = cast(d.SelectionManager, "ISelectionMgr").CreateSelectData()
    sd.Mark = 1
    assert cast(sheet[0], "IBody2").Select2(True, sd)
    f = cast(d.FeatureManager, "IFeatureManager").FeatureCutThin2(True, False, SD < 0, C.swEndCondUpToBody, 0, .03, 0, False, False, False, False, 0, 0, False, False, False, False, WIDTH / 1e3, 0, 0, 2, 0, False, 0, True, True, 0, 0, False)
    assert f is not None, "groove refused: " + name
    f = cast(f, "IFeature")
    f.Name = name
    dd = f.GetFirstDisplayDimension()
    while dd:
        q = cast(cast(dd, "IDisplayDimension").GetDimension2(0), "IDimension")
        if q.FullName.startswith("D") and "@" + name in q.FullName:
            q.Name = "Width" if abs(q.Value - WIDTH) < 1e-6 else "Reach_L"
        dd = f.GetNextDisplayDimension(dd)
    d.ClearSelection2(True)
    return {"feature": name, "volume_mm3": mass(d)["volume_mm3"], "bodies": len(bodies(d)), "errors": rebuild(d)}


family("PassesDown", 1)
family("PassesUp", -1)
for n in ("PassBorder", "PassesDown", "PassesUp"):
    step(pass_cut("Sketch_" + n, "Cut_" + n))
names = ["Cut_PassBorder", "Cut_PassesDown", "Cut_PassesUp"]
for b in cast(d, "IPartDoc").GetBodies2(C.swSheetBody, False):
    cast(b, "IBody2").HideBody(True)
d.ClearSelection2(True)
for i, n in enumerate(names):
    assert feature(d, n).Select2(i > 0, 0)
f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureTreeFolder2(C.swFeatureTreeFolder_Containing)
if f is not None:
    cast(f, "IFeature").Name = "Knurl"
d.ClearSelection2(True)
t = time.time()
d.ForceRebuild3(False)
print("rebuild with the knurl %.1f s" % (time.time() - t), rebuild(d))      # 2 s: no Light configuration needed
