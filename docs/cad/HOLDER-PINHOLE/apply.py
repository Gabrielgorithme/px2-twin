"""HOLDER-PINHOLE: the whole edit. Run in SolidWorks (sw_run_script) with ROOT = a PX2 folder (a fresh copy first, then his CAD), ZIP = the backup and STAGE:
"parts" RearLimbHolder and the new Fasteners/10mm dowel; "stock" RiserStock with its children; "riser" A. Riser (8x12 swapped for 10x12); "px2" the top assembly.
Only named dimensions of HOLDER-CAD's own sketches change. Refuses if a file is not the one of the backup zip; nothing is saved while a rebuild error stands."""
import hashlib
import shutil
import zipfile

D, BACK, END, PROUD, REAR = 10.0, 1.5, 2.0, 0.5, 1.0                     # pin diameter; how far the pin's hole moves back along the limb; the pin's end chamfer (x 15 deg, assumed from ISO 8734); how far the pin stands out of the holder; the holder's outer rear round, mm
OLD = ROOT + "/Fasteners/8mm/8x12 Dowel.SLDPRT"
DOWEL = ROOT + "/Fasteners/10mm/10x12 Dowel.SLDPRT"
NOTE = ("Per holder: 2 screws M4x8 ISO 4762, grade 12.9 ONLY (8.8 is over its limit in a dry fire); 1 dowel 10 m6 x 12 hardened. "
        "Screw on, push the holder forward until its lip is hard against the riser's rear end, tighten both screws, open the pin hole to 9.8 through both parts in one set-up, "
        "ream 10 H7 through both; take apart, break the two edges 0.1 mm; dowel glued into the riser with retaining compound, its end 0.5 mm OUT of the holder's outer face. "
        "Both screws 2.4 N·m, tightened twice: first dry, before the pin hole is milled and reamed; at "
        "final assembly with wet medium threadlocker, then loosened and tightened again one at a time before it sets. Never without threadlocker.")


def as_backed_up(rel):
    with zipfile.ZipFile(ZIP) as z:
        a = z.read(rel)
    assert hashlib.sha256(a).digest() == hashlib.sha256(open(ROOT + "/" + rel, "rb").read()).digest(), rel + " is not the backed-up file"


def keep(d):
    bad = [w for w in whats_wrong(d) if not w["avertissement"]]
    assert not bad, (d.GetTitle(), bad)
    r = save_verified(d)
    assert r["ok"], r
    return {k: r[k] for k in ("ok", "errors", "warnings", "dirty")}


def put(d, table):
    for n, v in table.items():
        q = cast(d.Parameter(n), "IDimension")
        print("  ", n, round(q.SystemValue * 1e3, 3), "->", v)
        q.SetSystemValue3(v * 1e-3, 1, None)
    d.ForceRebuild3(False)
    assert not whats_wrong(d), whats_wrong(d)


def circles(sk):
    out = []
    for g in sk.GetSketchSegments():
        g = cast(g, "ISketchSegment")
        if g.GetType() == 1 and not g.ConstructionGeometry:
            c = cast(cast(g, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
            out.append((round(c.X * 1e3, 3), round(cast(g, "ISketchArc").GetRadius() * 1e3, 3), c))
    return sorted(out, key=lambda q: q[0])


def riser_sketch(d):
    """His pin hole sat on the midpoint of a 30 mm construction line and the two screw holes hung on it. Now the front screw hole is 3.5 mm from the line's
    front end (the holder's own 3.5), so the screws stay and only the pin moves back."""
    name = "Sketch_RearHolderHoles"
    d.ClearSelection2(True)
    assert feature(d, name).Select2(False, 0)
    d.EditSketch()
    sk = cast(d.SketchManager.ActiveSketch, "ISketch")
    was = circles(sk)
    assert [q[:2] for q in was] == [(21.345, 1.65), (32.845, 4.0), (44.345, 1.65)], [q[:2] for q in was]
    n = 0
    for r in was[1][2].GetRelations():
        r = cast(r, "ISketchRelation")
        if r.GetRelationType() == 12:                                  # at the middle of the line
            assert sk.RelationManager.DeleteRelation(r)
            n += 1
    assert n == 1
    line = [cast(g, "ISketchSegment") for g in sk.GetSketchSegments() if cast(g, "ISketchSegment").GetType() == 0]
    assert len(line) == 1
    ends = [cast(p, "ISketchPoint") for p in (cast(line[0], "ISketchLine").GetStartPoint2(), cast(line[0], "ISketchLine").GetEndPoint2())]
    front = min(ends, key=lambda p: p.X)
    d.ClearSelection2(True)
    assert was[1][2].Select4(False, None) and line[0].Select4(True, None)
    d.SketchAddConstraints("sgCOINCIDENT")
    d.ClearSelection2(True)
    assert front.Select4(False, None) and circles(sk)[0][2].Select4(True, None)
    with dim_input_off():
        dd = cast(d.AddHorizontalDimension2(front.X + 0.002, front.Y - 0.008, 0), "IDisplayDimension")
    q = cast(dd.GetDimension2(0), "IDimension")
    q.Name = "EndToFront"
    print("   EndToFront", round(q.SystemValue * 1e3, 3))
    q.SetSystemValue3(0.0035, 1, None)
    d.ClearSelection2(True)
    st = sk.GetConstrainedStatus()
    d.SketchManager.InsertSketch(True)
    assert st == 3, ("status", st)
    put(d, {"FrontToMiddle@" + name: 11.5 + BACK, "MiddleToRear@" + name: 11.5 - BACK, "Dowel_D@" + name: D})
    now = [q[:2] for q in circles(cast(feature(d, name).GetSpecificFeature2(), "ISketch"))]
    print("   holes now", now)
    assert now == [(21.345, 1.65), (round(32.845 + BACK, 3), D / 2), (44.345, 1.65)], now


def prop(d, name, text):
    pm = cast(cast(d.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
    pm.Add3(name, 30, text, 2)


def stage_parts():
    for n in ("RearLimbHolder",):
        as_backed_up("Components/" + n + ".SLDPRT")
    assert not os.path.exists(DOWEL)
    d = open_doc(ROOT + "/Components/RearLimbHolder.SLDPRT")
    activate(d)
    fil = fillet_record(d)
    put(d, {"Dowel_D@Sketch_Holes": D, "Middle_X@Sketch_Holes": 16 + BACK, "FrontToMiddle@Sketch_Holes": 11.5 + BACK, "MiddleToRear@Sketch_Holes": 11.5 - BACK, "RearRound_R@Fillet3": REAR})
    assert [(r["feature"], len(r["edges"])) for r in fillet_record(d)] == [(r["feature"], len(r["edges"])) for r in fil]
    prop(d, "AssemblyNote", NOTE)
    print("holder", mass(d), keep(d))
    close_doc(d)
    os.makedirs(os.path.dirname(DOWEL), exist_ok=True)
    shutil.copy(OLD, DOWEL)
    os.chmod(DOWEL, 0o666)
    d = open_doc(DOWEL)
    activate(d)
    put(d, {"Dowel_D@DowelSketch": D, "End_L@Chamfer_Outer": END, "End_L@Chamfer_Inner": END})
    prop(d, "Description", "Dowel 10 m6 x 12, hardened, ISO 8734 / DIN 6325 (rear limb holder)")
    print("dowel", mass(d), keep(d))
    close_doc(d)


def stage_stock():
    for n in ("RiserStock", "RiserLeft", "RiserRight"):
        as_backed_up("Components/" + n + ".SLDPRT")
    s = open_doc(ROOT + "/Components/RiserStock.SLDPRT")
    activate(s)
    fil = fillet_record(s)
    riser_sketch(s)
    assert [(r["feature"], len(r["edges"])) for r in fillet_record(s)] == [(r["feature"], len(r["edges"])) for r in fil]
    vs = mass(s)["volume_mm3"]
    print("stock", mass(s), keep(s))
    for n in ("RiserLeft", "RiserRight"):
        r = open_doc(ROOT + "/Components/" + n + ".SLDPRT")
        activate(r)
        r.ForceRebuild3(False)
        w = mass(r)
        print(n, w["volume_mm3"], len(bodies(r)), keep(r))
        assert abs(vs - w["volume_mm3"]) < 1, "the child did not follow the master"


def cylinders(c):
    """Axis point, direction (assembly frame, mm) and radius of every round face of a component."""
    T = cast(c.Transform2, "IMathTransform").ArrayData
    out = []
    for b in c.GetBodies3(0)[0]:
        for f in cast(b, "IBody2").GetFaces():
            s = cast(cast(f, "IFace2").GetSurface(), "ISurface")
            if s.IsCylinder():
                q = s.CylinderParams
                out.append(([(sum(q[i] * T[3 * i + j] for i in range(3)) + T[9 + j]) * 1e3 for j in range(3)], [sum(q[3 + i] * T[3 * i + j] for i in range(3)) for j in range(3)], q[6] * 1e3))
    return out


def off(p, q):
    d = [q[0][i] - p[0][i] for i in range(3)]
    t = sum(d[i] * p[1][i] for i in range(3))
    return sum((d[i] - t * p[1][i]) ** 2 for i in range(3)) ** 0.5


def axis_gaps(a):
    """Largest distance (mm) between each holder hole and the riser's, and between the dowel and its hole."""
    out = {}
    for h, r, w in (("RearLimbHolder-1", "RiserLeft-1", 0), ("RearLimbHolder-3", "RiserRight-1", 1)):
        H, Rr = cylinders(comp(a, h)), cylinders(comp(a, r))
        pins = [cylinders(c)[0] for c in components(a) if "10x12 Dowel" in c.Name2]
        row = []
        for rh, rr in ((2.15, 1.65), (D / 2, D / 2)):
            for p in (p for p in H if abs(p[2] - rh) < 0.002):
                row.append(round(min(off(p, q) for q in Rr if abs(q[2] - rr) < 0.002), 4))
        row.append(round(min(off(p, q) for q in pins for p in H if abs(p[2] - D / 2) < 0.002), 4))
        assert len(row) >= 4, (h, row)
        out[h] = row
    return out


def pin_end(a, n):
    """The dowel's distance mate: from 0.2 mm under the holder's outer face to PROUD out of it. Checked on the dowel's centre in the holder's frame."""
    f = feature(a, f"HolderDowel{n}_UnderFace")
    h, w = comp(a, "RearLimbHolder-1" if n == 1 else "RearLimbHolder-3"), None
    want = [0.015 + BACK * 1e-3, 0.0045 + PROUD * 1e-3 - 0.006, 0.0]

    def centre():
        T = cast(h.Transform2, "IMathTransform").ArrayData
        best = None
        for c in components(a):
            if "10x12 Dowel" in c.Name2:
                q = [cast(c.Transform2, "IMathTransform").ArrayData[9 + i] - T[9 + i] for i in range(3)]
                q = [sum(q[j] * T[3 * i + j] for j in range(3)) for i in range(3)]
                if best is None or abs(q[2]) < abs(best[2]):
                    best = q
        return best
    for flip in (True, False):
        g = cast(f.GetDefinition(), "IDistanceMateFeatureData")
        g.Distance = PROUD * 1e-3
        g.FlipDimension = flip
        assert f.ModifyDefinition(g, a, None), n
        a.EditRebuild3()
        got = centre()
        if max(abs(x - y) for x, y in zip(got, want)) < 1e-6:
            break
    else:
        raise AssertionError((n, got, want))
    f.Name = f"HolderDowel{n}_OutOfFace"
    print("dowel", n, "centre in the holder, mm", [round(v * 1e3, 3) for v in got])


def both(a, check):
    start = cast(a.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    before = snapshot_all(a)
    for cfg in ("Load", "Preload"):
        a.ShowConfiguration2(cfg)
        a.EditRebuild3()
        print(cfg, whats_wrong(a), check(a) if check else "")
        assert not check or max(max(v) for v in check(a).values()) < 0.002
    a.ShowConfiguration2(start)
    a.EditRebuild3()
    for k, v in nothing_moved(before, snapshot_all(a)).items():
        print("moved", k, [(x["composant"], x["deplacement_m"] and round(x["deplacement_m"] * 1e3, 3)) for x in v])


def stage_riser():
    as_backed_up("Assemblies/A. Riser.SLDASM")
    open_doc(DOWEL)
    a = open_doc(ROOT + "/Assemblies/A. Riser.SLDASM")
    activate(a)
    n0 = [m["name"] for m in mates(a)]
    place = lambda: {c.Name2: [v * 1e3 for v in cast(c.Transform2, "IMathTransform").ArrayData[9:12]] for c in components(a) if "x12 Dowel" not in c.Name2}  # noqa: E731
    was = place()
    a.ClearSelection2(True)
    olds = [c for c in components(a) if "8x12 Dowel" in c.Name2]
    assert len(olds) == 2
    for i, c in enumerate(olds):
        assert c.Select4(i > 0, None, False)
    assert cast(a, "IAssemblyDoc").ReplaceComponents2(DOWEL.replace("/", "\\"), "", True, 0, True)
    a.EditRebuild3()
    print([(c.Name2, c.GetConstrainedStatus()) for c in components(a) if "Dowel" in c.Name2])
    assert [m["name"] for m in mates(a)] == n0 and not [c for c in components(a) if "8x12" in c.Name2]
    assert not [m["name"] for m in mates(a) if "HolderDowel" in m["name"] and (m["suppressed"] or m["error"])]
    for n in (1, 2):
        pin_end(a, n)
    both(a, axis_gaps)
    far = {k: round(max(abs(x - y) for x, y in zip(v, was[k])), 4) for k, v in place().items()}
    print("parts moved against the backup", {k: v for k, v in far.items() if v > 0.001}, "of", len(far))
    assert max(far.values()) < 0.001
    print("A. Riser", keep(a))


def stage_px2():
    as_backed_up("Assemblies/PX2.SLDASM")
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
    activate(p)
    print("on opening", whats_wrong(p))
    both(p, None)
    print("PX2", keep(p))


assert not docs(), ("documents are open: nothing done", [x.GetTitle() for x in docs()])
with quiet():
    globals()["stage_" + STAGE]()
