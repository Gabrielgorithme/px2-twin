# CAD-RESYNC-AUTO handoff (2026-12-19)

## Plain summary

When a task that **saved** Gabriel's CAD merges, run2 can now add one resync task to the queue by itself,
`CAD-RESYNC-<task>`, from one fixed template (`docs/cad/CAD-RESYNC.md`). It tells which files a task saved by
comparing the CAD backup run2 already zips before every SolidWorks session with the next backup (or with the CAD
folder at merge). A SolidWorks task that only read the CAD adds nothing, and a task never gets two. The new task is
checked with run2's own queue validation before `QUEUE.json` is written, and the live run picks it up like any queue
change. No dashboard change, no card, Gabriel's CAD not touched.

**One thing for the coordinator:** `run2/` is read-only for builders (the merge refuses a branch that touches it),
so the last step, the hook in `run2/run2.py`, is the 24-line patch below. Apply it when run2 is next restarted (the
running run2 was not stopped or restarted; nothing in `run2/` changed on this branch). Until then nothing is
queued automatically.

Checked on the real backups (read-only, 1.0 s for all eight tasks): CAD-STALE and CAM-H1-OVAL saved nothing (no
resync); SEAR-CAD saved 9 CAD files (Sear, SearSpring, the six slider plates, BackerBar7075, StopBlock98A),
SEAR-BUSH 10, STOPS-CAD 15, TRIG-STOCK 13, LIMB-PATH 22 (measured from the backup zips, 12-19 22:40). Those are the
four tasks whose "next task will do it" started the incident, so each would have got its resync.

## What was built

- `tools/cad_resync.py` (standard library only; run2 loads it by path from main):
  - `cad_written(task, backup_dir, cad_dir)`: one segment per builder session. Each `PX2_backup_<date>_<ID>_run2[_roundN].zip`
    is compared with the next run2 backup of any task (SolidWorks is held by one needs_sw session at a time) or, for
    the last session, the CAD folder now. `.SLDPRT`/`.SLDASM` only (a drawing or a material file does not stale a
    derived geometry file), `~$` lock files and `_archive` skipped. Zip against zip uses the central directories
    (size + CRC-32, no data read); the folder is CRC-32 hashed in full. Empty 22-byte zips (`PX2_backup_<date>_SW_run2.zip`
    exist on the real disk) are neither a backup nor a boundary.
  - `plan(...)`: not needs_sw -> nothing; a `CAD-RESYNC-` task -> nothing (it reads only, so no chains);
    `CAD-RESYNC-<ID>` already in the queue -> nothing (never two for one merge, also across retries and restarts);
    backup found and no file changed -> read-only, nothing; files changed -> the resync task; no backup at all (a
    hand-built task) -> the spec's other signal: an open refusal under `data/cad_sync/pending/` that the merge
    committed and that names the task.
  - `resync_task(...)`: the fixed task: `needs_sw`, Tier 2, `mode auto`, deps on the merged task, tests
    `tests/test_line_endings.py tests/test_cad_stale.py tests/test_cad_sync.py tests/test_cad_resync.py`, four
    acceptance lines from the template with only the scope filled in, and a `resync` block (parts, CAD files,
    pending files, how it was found, merge sha, time).
  - `add_to_queue(...)`: the queue as read + the task goes through `validate` (run2's `validate_queue` +
    `index_queue`, as a hot reload does); a refused candidate leaves the file as it was and gives one log line. The
    task is inserted as text before the closing `]` so the coordinator's mixed formatting stays byte for byte, parsed
    back and compared before an atomic replace; if the file changed meanwhile it starts again from the new file.
  - `queue_after_merge(...)`: the hook; returns one log line, never raises.
- `docs/cad/CAD-RESYNC.md`: the template. needs_sw; CAD read-only; `cad_sync` read with `--task`, refusals committed
  under `pending/`; accept and `pending --close` commands written for the coordinator, not run (`reference.json`
  stays a reviewer's file); re-validations re-run with before/after numbers; derived files re-extracted with their
  rows updated; ends with `python -m px2_twin.cad_stale --parts <parts> --json` showing `"stale": []`, or
  `needs_human` with what is left.
- `px2_twin/cad_stale.py`: `--parts` (and `for_parts()`) narrows the report to some parts, so the resync's end
  condition is one command. Without `--parts` nothing changed.
- `tests/test_cad_resync.py` (11 tests, temp CAD folder, temp backups, temp queue, run2's real `validate_queue`):
  a CAD-writing merge queues one (template, scope, validation, the coordinator's text kept); a read-only needs_sw
  merge queues none even with a refusal it committed; never two; non-needs_sw and resync tasks queue none; session
  segments end at the next backup and empty zips are skipped; the no-backup fallback; a queue that would not validate
  is not written; the hook never raises; a same-size save with the old time is still seen; `--parts`; and the stale
  command as CUT-READY calls it (`-m px2_twin.cad_stale --json`, exit 0 then 1).

## The run2.py patch (for the coordinator)

Applies to `run2/run2.py` as on main (`git apply --check` clean, 12-19 22:46). Exercised on a scratch copy with a
copy of `QUEUE.json` and a temp CAD folder: the first call queued `CAD-RESYNC-SEAR-CAD` and logged one line, the second
logged "already in QUEUE.json, not queued twice", a non-needs_sw task logged nothing, and the result passed
`validate_queue` + `index_queue`. After applying, run `python run2/selftest.py` (in the selftest's fake MAIN the
module is absent: the hook then logs "CAD resync check failed ... nothing queued" and the merge goes on).

```diff
diff --git a/run2/run2.py b/run2/run2.py
--- a/run2/run2.py
+++ b/run2/run2.py
@@ -30,4 +30,5 @@ from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
 import datetime as dt
 import glob
+import importlib.util
 import json
 import os
@@ -3543,7 +3544,33 @@ def merge_train(settings: dict, st: dict, tasks: list[dict]) -> list[str]:
     for (t, car_sha) in cars:
         say(f"{t['id']} merged into main ({car_sha[:10]})")
+        queue_cad_resync(settings, t, car_sha)
     return settled + ids
 
 
+def queue_cad_resync(settings: dict, task: dict, sha: str) -> None:
+    """CAD-RESYNC-AUTO: a merged needs_sw task that saved Gabriel's CAD gets CAD-RESYNC-<ID> appended to QUEUE.json
+    (tools/cad_resync.py in main: backup zips vs the CAD, template docs/cad/CAD-RESYNC.md, validate_queue before the
+    write). The live loop adopts it at its next queue reload. One log line; never stops or fails the merge."""
+    if not task.get("needs_sw"):
+        return
+    try:
+        spec = importlib.util.spec_from_file_location("px2_cad_resync", os.path.join(MAIN, "tools", "cad_resync.py"))
+        mod = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(mod)
+
+        def check(data: object) -> list[str]:
+            _, new, errs = validate_queue(data)
+            if not errs:
+                index_queue(new)
+            return errs
+        line = mod.queue_after_merge(task, repo=MAIN, queue_path=QUEUE_PATH, validate=check,
+                                     cad_dir=settings.get("cad_dir") or "", backup_dir=settings.get("cad_backup_dir") or "",
+                                     merged_sha=sha)
+    except Exception as exc:        # the merge is done: report, never raise
+        line = f"{task['id']} merged: CAD resync check failed ({exc!r}); nothing queued"
+    if line:
+        say(line)
+
+
 def preflight(settings: dict, st: dict) -> bool:
     """The full suite must be green on `main` before the first merge is judged against it."""
```

Optional: `git mv docs/cad/CAD-RESYNC.md run2/specs/CAD-RESYNC.md`; the module names `run2/specs/CAD-RESYNC.md` in the
task once it exists, else `docs/cad/CAD-RESYNC.md`.

## CUT-READY: the empty-stale-list line is runnable

CUT-READY's acceptance line and spec note say "CAD-STALE's stale command run on the day". The command is
`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m px2_twin.cad_stale --json`, run from the repo root, no SolidWorks
(CUT-READY is not needs_sw: fine). Exit 0 = nothing behind and no open refusal, 1 = something, 2 = no CAD folder (a
message, no traceback). JSON keys: `cad_folder, checked, n_rows, stale, current, pinned, superseded,
pending_refusals, ok`; the page needs `stale` (each row: `derived, what, task, read_on, readers, behind[]`) and
`pending_refusals` (`file, task, refused`) empty or explained. Run today 22:46: exit 1, 15 stale rows, 1 open refusal
(`2026-12-19_cadstale.pending.json`, 19 parts), as CAD-STALE's handoff lists. Tested in
`test_the_stale_command_runs_with_json_as_cut_ready_calls_it`. The spec does not spell the command path; the line
above is the one to use (`run2/specs/CUT-READY.md` is read-only here).

## Decisions

1. **"Wrote the CAD" = a CRC-32 difference between the task's pre-session backup zip and the next backup (or the CAD
   folder), not the pending list or the handoff.** Alternatives: the spec's signals (an open pending refusal, a
   handoff naming saved files). A refusal names parts that differ from the guard reference, which may be an earlier
   task's saves: CAD-STALE, a read-only task, committed a refusal of 19 parts SEAR-CAD saved, and would have got a
   resync for SEAR-CAD's work. Handoff text is not reliable to parse. The backups exist for every run2 needs_sw
   session already and give the exact file list in about a second. The pending list stays as the fallback when run2
   holds no backup (hand-built tasks), and adds its refused part names to the scope.
2. **Session ends at the next run2 backup, of any task.** A needs_sw task waiting to merge frees SolidWorks, so the
   next needs_sw task can save before this one merges; comparing with the CAD at merge would hand its saves to the
   wrong resync. Saves by Gabriel himself during a session are counted for that session's task: the resync is wanted
   for them anyway.
3. **Hash the folder in full rather than trust size and time.** A same-size save inside the zip's 2 s time resolution
   was missed by the shortcut in a scratch run; hashing the real folder costs about 1 s at a merge.
4. **The hook is a patch for the coordinator, the logic is outside `run2/`.** `run2/` is protected (the merge sends
   back a branch that touches it, `protected_touched`), as earlier builders did (BROWSER-LOCK's timeouts). The patch
   is 24 lines and loads `tools/cad_resync.py` from main by path, so later fixes to the logic merge like any code.
   Likewise the template is `docs/cad/CAD-RESYNC.md` instead of `run2/specs/CAD-RESYNC.md`, with the run2 path
   preferred once the coordinator moves it.
5. **Queue edit as a text insertion, validated, atomic.** Re-dumping `QUEUE.json` would reformat the coordinator's
   4 400-line file (it mixes 1- and 2-space task indents). The insertion is parsed back and compared with the intended
   data; if that fails it falls back to a plain dump. The file is not committed by run2: the coordinator sees the new
   task and commits it with the next queue change, as for its own edits.
6. **No new deps on other tasks** (for example CUT-READY on each resync): that edits the coordinator's tasks; CUT-READY
   already gates on the stale list, which shows anything a resync has not finished.
7. **The resync's end condition is `"stale": []` for its parts, with open refusals allowed only with their accept
   commands written for the coordinator.** A refusal can only close after a reviewer's accept, which the resync may
   not run; asking for no open refusal would force every resync to `needs_human`. `ok` (both empty) is what
   CUT-READY needs, and becomes true once the coordinator runs the listed commands.
8. **Only `.SLDPRT` and `.SLDASM` count.** Drawings (CAD-NUTDWG's kind of work) and material files do not stale a
   derived geometry file; an assembly save does (mates move parts).
