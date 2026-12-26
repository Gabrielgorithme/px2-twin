"""MOUNT-TAKEUP: the whole edit in his CAD (the plain hole), run in SolidWorks (sw_run_script) with ROOT (a PX2 folder), OUT and STAGE set, nothing open.

Stage "parts" edits and saves Tensioner and CableKnob; "assemblies" opens A. Handles and PX2, lets the knob's mate follow the hole's centre,
compares every part's place before and after, and saves them. Each refuses if a file is not the one of the backup zip or a rebuild error appears;
nothing is saved then. SAVE = False: the assemblies are opened and compared, not saved."""
import hashlib
import zipfile

HERE = r"C:/PX2work/wt2/w4/docs/cad/MOUNT-TAKEUP/"
ZIP = r"C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip"
FLOORS = [15.4, 15.8, 16.2, 16.6, 17.0, 17.4]                    # groove floors, docs/strings/knob_size.py; Default is 15.0
MOVES = ("CableKnob", "M8x12 Shoulder", "M8 Nut", "M8 Washer")   # they follow the hole's centre by 0.009 mm
for _n in ("tensioner_edit.py", "hole_edit.py"):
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


def knob_sizes(d):
    """One configuration per groove floor. The rim is 1.5 outside the floor and the foot 1.0 inside the rim, as on his knob; the rest is shared."""
    start = cast(d.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    rows = {start: mass(d)["volume_mm3"]}
    names = [f"Floor_{f:.1f}" for f in FLOORS]
    for n in names:
        assert cast(d.ConfigurationManager, "IConfigurationManager").AddConfiguration2(n, "groove floor diameter, mm", "", 0, "", "", True), n
    for f, n in zip(FLOORS, names):
        assert d.ShowConfiguration2(n)
        for k, v in (("Knob_R", f / 2 + 1.5), ("Foot_R", f / 2 + 0.5)):
            q = cast(d.Parameter(k + "@Sketch_Knob"), "IDimension")
            assert q.SetSystemValue3(v * 1e-3, C.swSetValue_InThisConfiguration, None) == 0, (n, k)
        d.EditRebuild3()
        assert not whats_wrong(d), (n, whats_wrong(d))
        rows[n] = mass(d)["volume_mm3"]
    for n in (*names, start):                                    # read again once all are set: no size changed another
        assert d.ShowConfiguration2(n)
        d.EditRebuild3()
        assert abs(mass(d)["volume_mm3"] - rows[n]) < 1e-3, n
        rows[n] = [round(rows[n], 1), *(round(dim(d, k + "@Sketch_Knob")["value_mm"], 3) for k in ("Knob_R", "Foot_R"))]
    return rows


def places(p):
    """Every part's place, mm, by its full name in the tree."""
    out = {}
    for c in cast(p, "IAssemblyDoc").GetComponents(False) or ():
        c = cast(c, "IComponent2")
        if c.Transform2 is not None:
            a = cast(c.Transform2, "IMathTransform").ArrayData
            out[c.Name2] = [*(round(v, 7) for v in a[:9]), *(round(v * 1e3, 5) for v in a[9:12])]
    return out


def own_files():
    """Every loaded document comes from ROOT: a copy must never be compared with, or saved over, his files. (Suppressed parts only keep a stored path.)"""
    root = os.path.normcase(os.path.abspath(ROOT)) + os.sep
    bad = sorted(q for q in (d.GetPathName() for d in docs()) if q and not os.path.normcase(os.path.abspath(q)).startswith(root))
    assert not bad, bad[:5]


def poses(p, start):
    """Load first, then the configuration he left active."""
    out = {}
    for cfg in ("Load", start):
        assert p.ShowConfiguration2(cfg)
        p.EditRebuild3()
        assert not whats_wrong(p), (cfg, whats_wrong(p))
        out[cfg] = places(p)
    return out


def compare(a, b):
    out = {}
    for cfg in a:
        assert set(a[cfg]) == set(b[cfg]), (cfg, set(a[cfg]) ^ set(b[cfg]))
        moved = {k: [round(max(abs(x - y) for x, y in zip(a[cfg][k][9:], b[cfg][k][9:])), 5), round(max(abs(x - y) for x, y in zip(a[cfg][k][:9], b[cfg][k][:9])), 7)] for k in a[cfg]}
        rest = {k: v for k, v in moved.items() if not any(m in k for m in MOVES)}
        out[cfg] = dict(parts=len(moved), largest_rest_mm=max(v[0] for v in rest.values()), largest_rest_rotation=max(v[1] for v in rest.values()), knob_group={k: v for k, v in moved.items() if k not in rest},
                        rest_over_0001={k: v for k, v in rest.items() if v[0] > 0.001})
    return out


def stage_parts():
    for rel in (EDITS[0], "Components/CableKnob.SLDPRT"):
        as_backed_up(rel)
    d = open_doc(ROOT + "/Components/CableKnob.SLDPRT")
    activate(d)
    print("CableKnob", json.dumps(knob_sizes(d)), keep(d))
    close_doc(d)
    d, v = edit_hole(ROOT)
    print("Tensioner", v, mass(d), keep(d))
    print(export_step(d, OUT + "/Tensioner_saved.step"))
    close_doc(d)


def stage_before():
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM", readonly=True)
    activate(p)
    own_files()
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    json.dump(poses(p, start), open(OUT + "/places_before.json", "w", newline="\n"))
    print("before", start)
    close_own(discard=True)


def stage_assemblies():
    for rel in ("Assemblies/A. Handles.SLDASM", "Assemblies/PX2.SLDASM"):
        as_backed_up(rel)
    before = json.load(open(OUT + "/places_before.json"))
    h = open_doc(ROOT + "/Assemblies/A. Handles.SLDASM")
    activate(h)
    own_files()
    h.EditRebuild3()
    assert not whats_wrong(h), whats_wrong(h)
    p = open_doc(ROOT + "/Assemblies/PX2.SLDASM")
    activate(p)
    own_files()
    start = cast(p.ConfigurationManager, "IConfigurationManager").ActiveConfiguration.Name
    after = poses(p, start)
    json.dump(after, open(OUT + "/places_after.json", "w", newline="\n"))
    c = compare(before, after)
    json.dump(c, open(OUT + "/places.json", "w", newline="\n"), indent=1)
    print(json.dumps(c))
    assert all(not v["rest_over_0001"] and all(m[0] <= 0.01 for m in v["knob_group"].values()) for v in c.values()), "a part moved more than allowed: nothing saved"
    if globals().get("SAVE", True):
        print("A. Handles", keep(h), "PX2", start, keep(p))
    close_own(discard=not globals().get("SAVE", True))


if globals().get("STAGE"):
    assert not docs(), ("documents are open: nothing done", len(docs()))
    with quiet():
        globals()["stage_" + STAGE]()
