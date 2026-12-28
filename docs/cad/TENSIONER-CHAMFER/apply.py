"""TENSIONER-CHAMFER-CAD: the edit in his CAD, run in SolidWorks (sw_run_script) with ROOT (a PX2 folder), OUT and STAGE set, nothing open.

Stages in order, each its own call: "before" (PX2 read-only: every part's place in both configurations), "part" (tensioner_edit.py; saves Tensioner only if its
state equals rehearsal.json), "after" (A. Handles and PX2 read-only: 0 errors, no part moved; neither is saved). Nothing is saved on any difference."""
import hashlib
import zipfile

HERE = r"C:/PX2work/wt2/w1/docs/cad/TENSIONER-CHAMFER/"
ZIP = r"C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_TENSIONER-CHAMFER-CAD_run2.zip"
for _p in (HERE + "../../../tools/cad_rehearse_sw.py", HERE + "tensioner_edit.py"):
    exec(compile(open(_p, encoding="utf8").read(), _p, "exec"), globals())


def as_backed_up(rel):
    with zipfile.ZipFile(ZIP) as z:
        a = z.read(rel)
    assert hashlib.sha256(a).hexdigest() == px2_sha(ROOT + "/" + rel), rel + " is not the backed-up file"


def own_files():
    """Every loaded document comes from ROOT: a copy is never compared with, or saved over, his files."""
    root = px2_key(ROOT) + os.sep
    bad = sorted(q for q in (d.GetPathName() for d in docs()) if q and not px2_key(q).startswith(root))
    assert not bad, bad[:5]


def places(p):
    out = {}
    for c in cast(p, "IAssemblyDoc").GetComponents(False) or ():
        c = cast(c, "IComponent2")
        if c.Transform2 is not None:
            a = cast(c.Transform2, "IMathTransform").ArrayData
            out[c.Name2] = [*(round(v, 7) for v in a[:9]), *(round(v * 1e3, 5) for v in a[9:12])]
    return out


def bow():
    """PX2 read-only in Load, then in the configuration he left active: every part's place, and the errors and warnings."""
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
    activate(p)
    own_files()
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    out, errors = {}, {}
    for cfg in ("Load", "Preload") if start == "Preload" else ("Preload", start):
        assert p.ShowConfiguration2(cfg)
        p.EditRebuild3()
        errors[cfg] = [str(e) for e in whats_wrong(p)]
        out[cfg] = places(p)
    return out, errors


def stage_before():
    out, errors = bow()
    json.dump(out, open(OUT + "/places_before.json", "w", newline="\n"))
    print("before", {k: len(v) for k, v in out.items()}, errors)


def stage_part():
    as_backed_up(EDITS[0])
    want = json.load(open(HERE + "rehearsal.json", encoding="utf8"))["state"]
    d = open_doc(ROOT + "/" + EDITS[0])
    tree = [f.Name for f in features(d)]
    r = edit(ROOT)
    d.ForceRebuild3(False)
    got = json.loads(json.dumps(px2_state(d)))
    diff = px2_compare(want, got)
    assert not got["errors"] and not diff, diff
    s = save_verified(d)
    assert s["ok"], s
    print("part", r, s, export_step(d, OUT + "/Tensioner_saved.step"))
    json.dump(dict(tree_before=tree, tree_after=[f.Name for f in features(d)], saved_sha256=px2_sha(ROOT + "/" + EDITS[0])), open(OUT + "/part.json", "w", newline="\n"), indent=1)


def stage_after():
    """The nine needles in the sear roller roll freely (docs/cad/MOUNT-TAKEUP/control.json): judged on their distance to the roller's axis."""
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM", readonly=True)
    activate(h)
    own_files()
    h.EditRebuild3()
    errors = {"Tensioner": whats_wrong(open_doc(ROOT + "/" + EDITS[0])), "A. Handles": [str(e) for e in whats_wrong(h)]}
    new, e = bow()
    errors.update({"PX2 " + k: v for k, v in e.items()})
    old, rows = json.load(open(OUT + "/places_before.json")), {}
    for cfg in old:
        assert set(old[cfg]) == set(new[cfg]), set(old[cfg]) ^ set(new[cfg])
        mv = {k: max(abs(x - y) for x, y in zip(old[cfg][k][9:], new[cfg][k][9:])) for k in old[cfg]}
        ndl = [k for k in mv if "SearNeedle-" in k]
        r = lambda q, k: math.dist(q[cfg][k][9:], q[cfg]["A. Slider-1/SearRoller-1"][9:])  # noqa: E731
        rest = {k: v for k, v in mv.items() if k not in ndl}
        rows[cfg] = dict(parts=len(mv), largest_move_mm=max(rest.values()), over_0001={k: v for k, v in rest.items() if v > 0.001},
                         needles_largest_radius_change_mm=max((round(abs(r(old, k) - r(new, k)), 5) for k in ndl), default=0))
    out = dict(errors=errors, places=rows)
    json.dump(out, open(OUT + "/after.json", "w", newline="\n"), indent=1)
    print("after", json.dumps(out))


assert not docs(), ("documents are open: nothing done", len(docs()))
with quiet():
    globals()["stage_" + STAGE]()
