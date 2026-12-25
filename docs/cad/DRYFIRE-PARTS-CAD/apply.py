"""DRYFIRE-PARTS-CAD: the whole edit in one go. Run in SolidWorks (sw_run_script) with ROOT set to a PX2 folder: a fresh copy first, then his CAD.

Stage "parts" edits and saves Tensioner, CableKnob and the three new Fasteners/M8 files; "handles" A. Handles; "px2" the assembly (the lower
right clamp group's place in Load). Each refuses if a file is not the one of the backup zip or a rebuild error appears; nothing is saved then."""
import hashlib
import shutil
import zipfile

HERE = r"C:/PX2work/wt2/w6/docs/cad/DRYFIRE-PARTS-CAD/"
ZIP = r"C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_CAD-RESYNC-LAST_run2.zip"
M8 = {"M8 Nut": ("M6 Nut", "nut"), "M8 Washer": ("M6 Washer", "washer"), "M8x12 Shoulder": ("M6x16", "shoulder_screw")}
for _n in ("tensioner_edit.py", "small_parts.py", "handles_edit.py"):
    exec(compile(open(HERE + _n, encoding="utf8").read(), _n, "exec"), globals())


def as_backed_up(rel):
    with zipfile.ZipFile(ZIP) as z:
        a = z.read(rel)
    b = open(ROOT + "/" + rel, "rb").read()
    assert hashlib.sha256(a).digest() == hashlib.sha256(b).digest(), rel + " is not the backed-up file"


def keep(d):
    assert not whats_wrong(d), (d.GetTitle(), whats_wrong(d))
    r = save_verified(d)
    assert r["ok"], r
    return r


def stage_parts():
    as_backed_up("Components/Tensioner.SLDPRT")
    as_backed_up("Components/CableKnob.SLDPRT")
    os.makedirs(ROOT + "/Fasteners/M8", exist_ok=True)
    for new, (old, fn) in M8.items():
        q = ROOT + "/Fasteners/M8/" + new + ".SLDPRT"
        assert not os.path.exists(q), q
        shutil.copy(ROOT + "/Fasteners/M6/" + old + ".SLDPRT", q)
        os.chmod(q, 0o666)
        d = open_doc(q)
        activate(d)
        globals()[fn](d)
        print(new, mass(d), keep(d))
        close_doc(d)
    d = open_doc(ROOT + "/Components/CableKnob.SLDPRT")
    activate(d)
    cable_knob(d)
    print("CableKnob", mass(d), keep(d))
    close_doc(d)
    print("Tensioner", edit(ROOT))
    d = active_doc()
    print(mass(d), keep(d))
    close_doc(d)


def stage_handles():
    as_backed_up("Assemblies/A. Handles.SLDASM")
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM")
    activate(h)
    before = snapshot_all(h)
    h = edit_handles(ROOT)
    for v in nothing_moved(before, snapshot_all(h)).values():
        print("moved", [(x["composant"], x["deplacement_m"] and round(x["deplacement_m"] * 1e3, 3)) for x in v])
    print("A. Handles", keep(h))


def stage_px2():
    as_backed_up("Assemblies/PX2.SLDASM")
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
    activate(p)
    print("on opening", whats_wrong(p))
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    before = snapshot_all(p)
    p.ShowConfiguration2("Load")
    p.EditRebuild3()
    # the group's fixed places are kept per configuration while the cam group is flexible: rigid, then flexible again, reads them from MirrorA. Cam
    for solving in (0, 1):
        p.ClearSelection2(True)
        comp(p, "MirrorA. Cam-3").Select4(False, None, False)
        assert cast(p, "IAssemblyDoc").CompConfigProperties6(2, solving, 1, False, "Default", False, False, 1)
        p.EditRebuild3()
    print("Load", whats_wrong(p))
    p.ShowConfiguration2(start)
    p.EditRebuild3()
    for k, v in nothing_moved(before, snapshot_all(p)).items():
        print("moved", k, [(x["composant"], round(x["deplacement_m"] * 1e3, 3)) for x in v if x["deplacement_m"] and x["deplacement_m"] > 1e-6])
    print("PX2", start, keep(p))


assert not docs(), ("documents are open: nothing done", docs())
with quiet():
    globals()["stage_" + STAGE]()
