# CORE-19 Classify CAD-09's raw export so CAD-09 can merge (deadlock)
Branch `task/CORE-19`, 2026-12-01. Code 1b0dc48 (audit #1 PASS at 4bb9e06). Rework commit 2ca0cfc, made after the post-merge suite failed on MSI.

## Result
`px2_twin/core/drift.py` gets two classification entries and nothing else (+3 lines):

| table | entry | classification |
|---|---|---|
| KNOWN_EXPORTS | `2026-12-01_CAD-09_raw` | not read directly: the raw SolidWorks reads behind `data/cad_snapshots/2026-12-01_asbuilt_2.json`, which is not read yet (readers come in CORE-13) |
| KNOWN_SNAPSHOTS | `2026-12-01_asbuilt_2.json` | not read yet: CAD-09 second as-built read; readers come in CORE-13 |

`asbuilt_2.json` was not in KNOWN_SNAPSHOTS on main (checked: the only as-built entry was `ASBUILT_FILE` = `2026-12-01_asbuilt.json`). CAD-09 would have tripped the snapshot guard as well, so both entries were needed. The CAD-09 diff against the merge base adds nothing else under `data/cad_exports/` or `data/cad_snapshots/`: the other new files are in the `2026-12-01_CAD-09_raw/` folder (43 files), `tools/` (already classified) and `docs/`/`ops/`.

## Rework (merge failure at 09:58, SUP)
The audited commit failed the post-merge suite on the merge PC (MSI) with one test: `px2_twin/sims/string_opt/test_track.py::test_track_file_reproduces_from_the_mesh`, `ModuleNotFoundError: No module named 'networkx'` raised from trimesh. VIS-01 was sent back with the same error. The cause is not in this diff. STR-02's `px2_twin/sims/string_opt/mesh_track.py` is already on main and calls `trimesh.load()`, which needs networkx. networkx is not in `ops/run/requirements.lock.txt`, and main has no `ops/run/requirements.extra.txt`, so the merge step (`ops/run/px2ops.py` lines 630-637) installs nothing. On WINDER, networkx 3.7 was installed on 2026-11-30 at 21:30 (site-packages timestamp), which is why the test passes here and failed on MSI.

Fix: a new `ops/run/requirements.extra.txt` with one line, `networkx==3.7`, the version installed on WINDER. CLAUDE.md says to declare a package this way so the other PC installs it before it runs the tests. I installed nothing in this session. Only networkx is needed. With networkx present, `test_track.py` gives 13 passed on WINDER with `shapely`, `cascadio` or both blocked (`sys.modules[m] = None`); those are the other modules the test loads that are not in the lock file. trimesh is already installed on MSI (it appears in the traceback). `python -m pip install --dry-run -r ops/run/requirements.extra.txt` returns 0.

Merge note: origin/task/VIS-01 also creates `ops/run/requirements.extra.txt` (cascadio, trimesh, websocket-client). Whichever of the two branches merges second will hit an add/add conflict on that file. The resolution is the union of the lines.

## Acceptance
- **Entry added, worded like CAD-02_raw; asbuilt_2.json classified as not read yet (CORE-13): PASS.** `git diff 29127ac 1b0dc48 -- px2_twin/core/drift.py`.
- **No test, tolerance or comparison edited; guard unchanged: PASS.** The diff touches only the two dict literals. `unclassified_snapshots()` / `unclassified_exports()` and the exit-3 path are unchanged, and nothing under `tests/` changed.
- **tests/test_drift.py on a local merge of the branch with origin/task/CAD-09 (c1a168a): PASS, 127 passed in 79.8 s.** I made the merge commit 996fa04 (parents 1b0dc48 and c1a168a) in a scratch worktree (`C:\PX2work\run\CORE.scratch\merge19`) and ran `python -m pytest -q -o addopts="" tests/test_drift.py`. Control: on the same merge with drift.py reset to 29127ac (before this task), the result is **5 failed, 122 passed**. The 5 failures are `test_cli_exit_codes` (3 == 1), `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2` and `test_quoted_matches_are_tagged_in_the_cli`. These are the 5 named in SUP-1796107978, so the entry is what fixes them.
- **Full suite green on the branch: PASS, 302 passed, 1 warning, exit 0, 1918.6 s.** `python -m pytest -q -p no:cacheprovider -o addopts=""` at 1b0dc48 (log: `C:/PX2work/run/CORE.scratch/full19.txt`, 08:39-09:11).
- **Rework: tests/test_drift.py on a fresh local merge of 2ca0cfc with origin/task/CAD-09 (c1a168a): PASS, 127 passed.** Merge commit 4b44a7f in the scratch worktree `C:/PX2work/run/CORE.scratch/merge19r2`; `python -m pytest -q -p no:cacheprovider tests/test_drift.py`.
- **Rework: full suite on the branch at 2ca0cfc (includes origin/main as of 50687f1, with STR-02's test_track): PASS, 365 passed, 0 failed, 0 skipped, exit 0.** `python -m pytest -q -p no:cacheprovider`, log `C:/PX2work/run/CORE.scratch/full19_r2.txt` (it ended at 10:23). The pyproject `addopts = "-q"` plus `-q` suppresses the count line, so the count is the number of `.` progress marks; there is no `F`, `s` or `E`. The count went from 302 to 365 because of the tests main gained since the first run.
- **Small task, no other change: PASS.** The only code diff is the 3 lines in drift.py. The rework adds one ops line that the merge needs (`ops/run/requirements.extra.txt`). It edits no code, test or rule.

## Assumptions
None. No numbers are introduced.

## What I did not do or check
- I did not read the contents of `asbuilt_2.json`; that is CORE-13.
- I did not merge into `origin/task/CAD-09` or push anything there. The merge was local and only for testing.
- During the session I briefly reset drift.py to 29127ac in my clone by mistake, and a full-suite run was in progress at the time. I restored the file at once (`git status` clean) and discarded that run. The full-suite result above comes from a separate run made afterwards.
- PC: the first full-suite run, made at the same time as the merge test run, did not finish within 600 s. The suite normally takes about 3 min. The clean rerun took 32 min while BAL's full suite, STR's root_study, a TRIG run and a CLI run were going on the same PC. It passed, so this is contention, not a fault. Recorded with `event info`.
- The scratch worktree `C:/PX2work/run/CORE.scratch/merge19` (merge 996fa04) is left in place, since files are never deleted. It is outside git-tracked paths.

- I could not run the suite on MSI from WINDER. The claim that networkx is the only package missing there rests on the merge log: its short test summary has a single FAILED line, and that line is the networkx one.
- The scratch worktree `C:/PX2work/run/CORE.scratch/merge19r2` (merge 4b44a7f) is left in place.

## For the next lane
- SUP / VIS-01: `ops/run/requirements.extra.txt` is created by both CORE-19 and VIS-01. Resolve the conflict by keeping every line from both files. networkx also belongs in the lock file eventually (supervisor's file).
- CAD: once this is on main, CAD-09 (c1a168a) merges with `tests/test_drift.py` green.
- CORE-13: when it adds readers for `asbuilt_2.json`, it must change both new strings from "not read yet" to "read: ...".
