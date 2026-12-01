# CORE-19 Classify CAD-09's raw export so CAD-09 can merge (deadlock)
Branch `task/CORE-19`, 2 commits (1b0dc48 code, then this report), 2026-12-01.

## Result
`px2_twin/core/drift.py` gets two classification entries and nothing else (+3 lines):

| table | entry | classification |
|---|---|---|
| KNOWN_EXPORTS | `2026-12-01_CAD-09_raw` | not read directly: the raw SolidWorks reads behind `data/cad_snapshots/2026-12-01_asbuilt_2.json`, which is not read yet (readers come in CORE-13) |
| KNOWN_SNAPSHOTS | `2026-12-01_asbuilt_2.json` | not read yet: CAD-09 second as-built read; readers come in CORE-13 |

`asbuilt_2.json` was not in KNOWN_SNAPSHOTS on main (checked: the only as-built entry was `ASBUILT_FILE` = `2026-12-01_asbuilt.json`). CAD-09 would have tripped the snapshot guard as well, so both entries were needed. The CAD-09 diff against the merge base adds nothing else under `data/cad_exports/` or `data/cad_snapshots/`: the other new files are in the `2026-12-01_CAD-09_raw/` folder (43 files), `tools/` (already classified) and `docs/`/`ops/`.

## Acceptance
- **Entry added, worded like CAD-02_raw; asbuilt_2.json classified as not read yet (CORE-13): PASS.** `git diff 29127ac 1b0dc48 -- px2_twin/core/drift.py`.
- **No test, tolerance or comparison edited; guard unchanged: PASS.** The diff touches only the two dict literals. `unclassified_snapshots()` / `unclassified_exports()` and the exit-3 path are unchanged, and nothing under `tests/` changed.
- **tests/test_drift.py on a local merge of the branch with origin/task/CAD-09 (c1a168a): PASS, 127 passed in 79.8 s.** I made the merge commit 996fa04 (parents 1b0dc48 and c1a168a) in a scratch worktree (`C:\PX2work\run\CORE.scratch\merge19`) and ran `python -m pytest -q -o addopts="" tests/test_drift.py`. Control: on the same merge with drift.py reset to 29127ac (before this task), the result is **5 failed, 122 passed**. The 5 failures are `test_cli_exit_codes` (3 == 1), `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2` and `test_quoted_matches_are_tagged_in_the_cli`. These are the 5 named in SUP-1796107978, so the entry is what fixes them.
- **Full suite green on the branch: PASS, 302 passed, 1 warning, exit 0, 1918.6 s.** `python -m pytest -q -p no:cacheprovider -o addopts=""` at 1b0dc48 (log: `C:/PX2work/run/CORE.scratch/full19.txt`, 08:39-09:11).
- **Small task, no other change: PASS.**

## Assumptions
None. No numbers are introduced.

## What I did not do or check
- I did not read the contents of `asbuilt_2.json`; that is CORE-13.
- I did not merge into `origin/task/CAD-09` or push anything there. The merge was local and only for testing.
- During the session I briefly reset drift.py to 29127ac in my clone by mistake, and a full-suite run was in progress at the time. I restored the file at once (`git status` clean) and discarded that run. The full-suite result above comes from a separate run made afterwards.
- PC: the first full-suite run, made at the same time as the merge test run, did not finish within 600 s. The suite normally takes about 3 min. The clean rerun took 32 min while BAL's full suite, STR's root_study, a TRIG run and a CLI run were going on the same PC. It passed, so this is contention, not a fault. Recorded with `event info`.
- The scratch worktree `C:/PX2work/run/CORE.scratch/merge19` (merge 996fa04) is left in place, since files are never deleted. It is outside git-tracked paths.

## For the next lane
- CAD: once this is on main, CAD-09 (c1a168a) merges with `tests/test_drift.py` green.
- CORE-13: when it adds readers for `asbuilt_2.json`, it must change both new strings from "not read yet" to "read: ...".
