"""HOLDER-CAD: the whole edit. Run in SolidWorks (sw_run_script) with ROOT = a PX2 folder (a fresh copy first, then his CAD) and STAGE:
"parts" RearLimbHolder, RiserStock with its children RiserLeft and RiserRight, the new Fasteners/8mm dowel; "riser" A. Riser; "right" the right holder mated instead of mirrored; "px2" the top assembly (FIRST = False once it has been saved).
Refuses if a file is not the one of the backup zip; nothing is saved while a rebuild error stands."""
import hashlib
import shutil
import zipfile

SAVE = globals().get("SAVE", True)
FIRST = globals().get("FIRST", True)
HERE = r"C:/PX2work/wt2/w2/docs/cad/HOLDER-CAD/"
ZIP = r"C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_DRYFIRE-PARTS-CAD_run2.zip"
DOWEL = ROOT + "/Fasteners/8mm/8x12 Dowel.SLDPRT"
for _n in ("parts_edit.py", "asm_edit.py"):
    exec(compile(open(HERE + _n, encoding="utf8").read(), _n, "exec"), globals())


def as_backed_up(rel):
    with zipfile.ZipFile(ZIP) as z:
        a = z.read(rel)
    b = open(ROOT + "/" + rel, "rb").read()
    assert hashlib.sha256(a).digest() == hashlib.sha256(b).digest(), rel + " is not the backed-up file"


def keep(d):
    bad = [w for w in whats_wrong(d) if not w["avertissement"]]
    assert not bad, (d.GetTitle(), bad)
    r = save_verified(d)
    assert r["ok"], r
    return {k: r[k] for k in ("ok", "errors", "warnings", "dirty")}


def stage_parts():
    for n in ("RearLimbHolder", "RiserStock", "RiserLeft", "RiserRight"):
        as_backed_up("Components/" + n + ".SLDPRT")
    assert not os.path.exists(DOWEL)
    d = open_doc(ROOT + "/Components/RearLimbHolder.SLDPRT")
    activate(d)
    holder(d)
    holder_edges(d)
    print("holder", mass(d), keep(d))
    close_doc(d)
    os.makedirs(os.path.dirname(DOWEL), exist_ok=True)
    shutil.copy(ROOT + "/Fasteners/3mm/3x10 Dowel.SLDPRT", DOWEL)
    os.chmod(DOWEL, 0o666)
    d = open_doc(DOWEL)
    activate(d)
    dowel(d)
    print("dowel", mass(d), keep(d))
    close_doc(d)
    s = open_doc(ROOT + "/Components/RiserStock.SLDPRT")
    activate(s)
    before = fillet_record(s)
    riser(s)
    assert [(r["feature"], len(r["edges"])) for r in fillet_record(s)][:len(before)] == [(r["feature"], len(r["edges"])) for r in before]
    vs = mass(s)["volume_mm3"]
    print("stock", mass(s), keep(s))
    for n in ("RiserLeft", "RiserRight"):
        r = open_doc(ROOT + "/Components/" + n + ".SLDPRT")
        activate(r)
        r.ForceRebuild3(False)
        w = mass(r)
        print(n, w["volume_mm3"], len(bodies(r)), keep(r))
        assert abs(vs - w["volume_mm3"]) < 1, "the child did not follow the master"


def stage_riser():
    as_backed_up("Assemblies/A. Riser.SLDASM")
    a = open_doc(ROOT + "/Assemblies/A. Riser.SLDASM")
    activate(a)
    start = cast(a.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    before = snapshot_all(a)
    riser_asm(a, DOWEL)
    for k, v in nothing_moved(before, snapshot_all(a)).items():
        print("moved", k, [(x["composant"], x["deplacement_m"] and round(x["deplacement_m"] * 1e3, 3)) for x in v])
    for cfg in ("Load", "Preload"):
        a.ShowConfiguration2(cfg)
        a.EditRebuild3()
        print(cfg, whats_wrong(a), [(c.Name2, c.GetSuppression2(), c.GetConstrainedStatus()) for c in components(a) if "Dowel" in c.Name2 or "RearLimb" in c.Name2])
    a.ShowConfiguration2(start)
    a.EditRebuild3()
    print("A. Riser", start, keep(a))


def stage_right():
    a = open_doc(ROOT + "/Assemblies/A. Riser.SLDASM")
    activate(a)
    start = cast(a.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    before = snapshot_all(a)
    print("hole axes before", axis_gaps(a))
    right_holder(a, ROOT + "/Components/RearLimbHolder.SLDPRT", DOWEL)
    new = [m for m in mates(a) if "HolderDowel" in m["name"] or "RightHolder" in m["name"]]
    assert len(new) == 7
    for m in new:                                                       # a new mate only works in the configuration it was made in
        assert m["feature"].SetSuppression2(1, 2, None), m["name"]
    for cfg in ("Load", "Preload"):
        a.ShowConfiguration2(cfg)
        a.EditRebuild3()
        gaps = axis_gaps(a)
        print(cfg, whats_wrong(a), "hole axes", gaps, [(c.Name2, c.GetSuppression2(), c.GetConstrainedStatus()) for c in components(a) if "Dowel" in c.Name2 or "RearLimb" in c.Name2])
        assert max(max(v) for v in gaps.values()) < 0.002, gaps
        assert not [m["name"] for m in mates(a) if ("HolderDowel" in m["name"] or "RightHolder" in m["name"]) and m["suppressed"]], cfg
        assert all(comp(a, n).GetConstrainedStatus() == 3 for n in gaps), cfg
    a.ShowConfiguration2(start)
    a.EditRebuild3()
    for k, v in nothing_moved(before, snapshot_all(a)).items():
        print("moved", k, [(x["composant"], x["deplacement_m"] and round(x["deplacement_m"] * 1e3, 3)) for x in v])
    print("A. Riser", start, keep(a) if SAVE else "not saved")


def stage_px2():
    if FIRST:
        as_backed_up("Assemblies/PX2.SLDASM")
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
    activate(p)
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    print("on opening", start, whats_wrong(p))
    before = snapshot_all(p)
    for cfg in ("Load", "Preload"):
        p.ShowConfiguration2(cfg)
        p.EditRebuild3()
        print(cfg, whats_wrong(p))
    p.ShowConfiguration2(start)
    p.EditRebuild3()
    for k, v in nothing_moved(before, snapshot_all(p)).items():
        print("moved", k, [(x["composant"], x["deplacement_m"] and round(x["deplacement_m"] * 1e3, 3)) for x in v])
    print("PX2", start, keep(p))


assert not docs(), ("documents are open: nothing done", [x.GetTitle() for x in docs()])
with quiet():
    globals()["stage_" + STAGE]()
