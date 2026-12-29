"""Several edit scripts in one job, one after the other, each saved before the next. ROOT, LOG, SAVE, JOBS (list of dicts: SCRIPT, FN, ONLY, TABLES,
STOP: a failure ends the batch) are set by the caller. One log line per script."""
_run = open("C:/PX2work/wt2/w2/docs/cad/SMALL-EDITS-CAD/run_edit.py", encoding="utf-8").read()
_base = dict(globals())
print("closed first:", close_own(discard=True))
for _j in JOBS:
    _g = dict(_base, ROOT=ROOT, LOG=LOG, SAVE=SAVE, **_j)
    exec(_run, _g)
    if "FAILED" in _g["res"] and _j.get("STOP", True):
        break
