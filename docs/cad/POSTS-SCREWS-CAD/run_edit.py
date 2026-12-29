"""Runs one edit script in SolidWorks: open, edit(root), read back, save only what the script names, close.
Sent with sw_run_script as:  ROOT, SCRIPT, SAVE = ...; exec(open(this file).read())   (FN: another function than `edit`; PRE: patches)
Every document loaded must lie under ROOT (a copy never touches his files, his files never read a copy)."""
REPO = "C:/PX2work/wt2/w4/"                                        # the worker that runs POSTS-SCREWS-CAD puts its own worktree here
import traceback as _tb
_half = open(REPO + "tools/cad_rehearse_sw.py", encoding="utf-8").read()
exec(_half, globals())
_src = open(REPO + SCRIPT, encoding="utf-8").read()
exec(compile(_src, SCRIPT, "exec"), globals())


def _paths():
    return {d.GetPathName().replace("\\", "/"): d for d in docs()}


def _outside():
    return [p for p in _paths() if p and not p.lower().startswith(ROOT.lower() + "/")]


T0 = time.time()


def go():
    _t = time.time()
    out = {"t": {}, "script": SCRIPT, "root": ROOT, "saved": []}
    close_own(discard=True)
    assert not docs(), ("documents are open", list(_paths()))
    names = globals().get("ONLY") or EDITS
    before = {}
    for r in names:
        d = open_doc(ROOT + "/" + r)
        d.EditRebuild3()                     # a part with linked equations shows a stale warning until its first rebuild
        before[r] = px2_state(d)
    assert not _outside(), ("loaded from elsewhere", _outside())
    f = globals()[globals().get("FN", "edit")]
    with quiet(check_dialogs=False):
        out["result"] = f(ROOT)
    out["t"]["edit"] = round(time.time() - _t)
    assert not _outside(), ("loaded from elsewhere", _outside())
    ds = {r: open_doc(ROOT + "/" + r) for r in names}
    after = {r: px2_state(ds[r]) for r in names}
    out["changes"] = {r: px2_changes(before[r], after[r]) for r in names}
    for r in names:
        assert not after[r]["errors"], (r, after[r]["errors"])
    for r, s, tag in globals().get("TABLES", []):
        d = ds[r]; activate(d)
        out.setdefault("sketch_quality", {})[r] = sketch_quality_table(sketch_quality(d, sketches=s))
        out.setdefault("edit_test", {})[r] = edit_test(d, tag)
        out.setdefault("patch_audit", {})[r] = patch_audit_table(patch_audit(d))
    out["t"]["tables"] = round(time.time() - _t)
    if SAVE:
        for r in names:
            out["saved"].append([r, save_verified(ds[r])])
            assert not whats_wrong(ds[r]), r
    return out


def close_all():
    """Closes what this job opened (all under ROOT), nothing saved."""
    for p in [d.GetPathName() for d in docs()]:
        if p.replace("\\", "/").lower().startswith(ROOT.lower() + "/"):
            swApp.CloseDoc(p)


try:
    res = go()
except Exception:
    res = {"FAILED": _tb.format_exc()[-3500:]}
finally:
    close_all()
res["still_open"] = [d.GetPathName() for d in docs()]
res["s"] = round(time.time() - T0)
with open(LOG, "a", encoding="utf-8", newline="\n") as _f:
    _f.write(json.dumps(res, default=str) + "\n")
print(SCRIPT, "FAILED " + res["FAILED"] if "FAILED" in res else "ok", res["s"], "s", json.dumps(res.get("result"), default=str)[:700],
      [x[0] for x in res.get("saved", [])], res["still_open"])
