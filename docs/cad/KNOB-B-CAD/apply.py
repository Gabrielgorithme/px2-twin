"""KNOB-B-CAD: the whole edit, run in SolidWorks (sw_run_script) with ROOT (a PX2 folder), REPO and STAGE set, nothing open.
Stages in order: parts, cables, handles (each edits and saves), then check.py reads everything back. Any error raises before the save of that file."""
H_ = REPO + "/docs/cad/KNOB-B-CAD/"
CAD_STR_DIR = REPO + "/docs/cad/CAD-STR"
for _p in (CAD_STR_DIR + "/sw_build_strings.py", H_ + "parts.py", H_ + "cables.py", H_ + "handles.py"):
    exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), globals())
OUT = {}


def keep(d):
    assert not whats_wrong(d), (d.GetTitle(), whats_wrong(d))
    r = save_verified(d)
    assert r["ok"] and not r["errors"], r
    return dict(ok=r["ok"], errors=r["errors"], warnings=r["warnings"])


def stage_parts():
    import shutil
    new = ROOT + "/Fasteners/M6/M6x10 Countersunk.SLDPRT"
    assert not os.path.exists(new), new
    shutil.copy2(ROOT + "/Fasteners/M6/M6x20 Countersunk.SLDPRT", new)
    d = open_doc(new)
    activate(d)
    screw(d)
    OUT["screw"] = [mass(d)["volume_mm3"], keep(d)]
    d = open_doc(ROOT + "/Components/CableKnob.SLDPRT")
    activate(d)
    OUT["knob"] = [knob(d), keep(d)]
    d = open_doc(ROOT + "/Components/Tensioner.SLDPRT")
    activate(d)
    bar(d)
    OUT["bar"] = [mass(d)["volume_mm3"], mass(d)["mass_g"], keep(d)]


def stage_cables():
    for n in CABLES:
        d = open_doc(ROOT + "/Components/Strings/" + n + ".SLDPRT")
        activate(d)
        OUT[n] = [cable(d, n), keep(d)]


def stage_handles():
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM")
    activate(h)
    ref = watch_places(h, ["Tensioner-1", "CableKnob-1", "CableKnob-2"])
    handles(h, ROOT)
    OUT["handles"] = [save_watched(h, ["Tensioner-1", "CableKnob-1", "CableKnob-2"], ref), whats_wrong(h)]


assert not docs(), ("documents are open: nothing done", len(docs()))
with quiet():
    globals()["stage_" + STAGE]()
print(json.dumps(OUT, default=str))
