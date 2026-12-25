"""MOUNT-TAKEUP: the whole edit in his CAD, run in SolidWorks (sw_run_script) with ROOT (a PX2 folder) and STAGE set, nothing open.

Stage "part" edits and saves Tensioner; "assemblies" opens A. Handles and PX2, lets the knob's mate follow the slot's knob point, and saves them.
Each refuses if a file is not the one of the backup zip or a rebuild error appears; nothing is saved then."""
import hashlib
import zipfile

HERE = r"C:/PX2work/wt2/w3/docs/cad/MOUNT-TAKEUP/"
ZIP = r"C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_DRYFIRE-PARTS-CAD_run2.zip"
exec(compile(open(HERE + "tensioner_edit.py", encoding="utf8").read(), "tensioner_edit.py", "exec"), globals())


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


def poses(p, cfg):
    p.ShowConfiguration2(cfg)
    p.EditRebuild3()
    print(cfg, whats_wrong(p))
    return places(p)


def places(p):
    """Every part's place, mm, by its full name in the tree."""
    out = {}
    for c in cast(p, "IAssemblyDoc").GetComponents(False) or ():
        c = cast(c, "IComponent2")
        if c.Transform2 is not None:
            a = cast(c.Transform2, "IMathTransform").ArrayData
            out[c.Name2] = [*(round(v, 7) for v in a[:9]), *(round(v * 1e3, 5) for v in a[9:12])]
    return out


def stage_part():
    as_backed_up(EDITS[0])
    print("Tensioner", edit(ROOT))
    d = active_doc()
    print(mass(d), keep(d))
    print(export_step(d, HERE + "../../../scratch/mt/Tensioner_saved.step"))
    close_doc(d)


def stage_assemblies():
    for rel in ("Assemblies/A. Handles.SLDASM", "Assemblies/PX2.SLDASM"):
        as_backed_up(rel)
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM")
    activate(h)
    h.EditRebuild3()
    print("A. Handles", keep(h))
    close_doc(h)
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
    activate(p)
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    state["after"] = {c: poses(p, c) for c in ("Load", start)}
    print("PX2", start, keep(p))


if globals().get("STAGE"):
    assert not docs(), ("documents are open: nothing done", docs())
    with quiet():
        globals()["stage_" + STAGE]()
