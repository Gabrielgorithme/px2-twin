# CORE-27 Classify CAD-11's snapshot and raw export in the drift detector so CAD-11 can submit (deadlock)
Branch `task/CORE-27`, 5 commits (entry 9aad780, report commits, merge of origin/main c70014f as b5fe560), 2026-12-01.

## Result
Two entries in `px2_twin/core/drift.py`, answering request SUP-1796119442 from CAD:

```
KNOWN_SNAPSHOTS
"2026-12-01_cam_grooves_hooks.json": "not read yet: CAD-11 cam groove tracks, hook bearing edge, right tip clamps; "
                                     "readers come in CORE-25",
KNOWN_EXPORTS
"2026-12-01_CAD-11_raw": "not read directly: the raw SolidWorks part reads behind "
                         "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json, which is not read yet (readers come in CORE-25)",
```

The wording follows the CORE-19 entries (`2026-12-01_asbuilt_2.json` / `2026-12-01_CAD-09_raw`). Each new entry is placed directly after its CORE-19 counterpart. Nothing else changed.

| Tree | `python -m tools.drift --quiet` | `tests/test_drift.py` |
|---|---|---|
| origin/task/CAD-11 1d5aa2a alone | exit 3 (STALE: `2026-12-01_cam_grooves_hooks.json` and `2026-12-01_CAD-11_raw` not classified) | 5 FAILED: the five tests CAD names |
| task/CORE-27 9aad780 + CAD-11 1d5aa2a (local merge 280a6bc, clean auto-merge) | exit 1 (red rows on purpose, as on main; not 3) | 127 passed, rc 0 |

## Acceptance
1. **Both entries added, worded like CORE-19/CORE-23: PASS.** Command: `git diff origin/main -- px2_twin/core/drift.py` (+4 lines, two dict entries).
2. **No test, tolerance or comparison edited; the guard is unchanged: PASS.** The diff touches only the two dicts in `px2_twin/core/drift.py`. `unclassified_snapshots()`, `unclassified_exports()`, `tools/drift.py` and `tests/` are untouched. Command: `git diff --stat origin/main`.
3. **Full suite green on the branch; test_drift green on a merge with origin/task/CAD-11: PASS.** On the merge (see the table): `git merge origin/task/CAD-11` in a scratch worktree, then `python -m pytest -q tests/test_drift.py`, which gives 127 passed. The five named tests run with `-v -k ...`: 5 passed in 3.65 s (`test_cli_exit_codes`, `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `test_missing_positions_file_is_a_failure_not_a_skip`, `test_unparsable_snapshot_is_exit_2`, `test_quoted_matches_are_tagged_in_the_cli`). The full suite on the branch is under "Full suite" below.
4. **Small task; either merge order with CORE-23: PASS.** CORE-23 (3227d91) is already an ancestor of origin/main, so the branch already contains it and there is no order left to choose. CAD-11 merges onto this branch with no conflict. No other open branch (CORE-13, CORE-25) exists on origin yet to conflict with.

### Full suite
- `python -m pytest -q -rfE` on task/CORE-27 at 1a1be8a (after merging origin/main c70014f), on Winder, finished 13:07:41 (about 20 min): 370 passed (370 progress dots, no F/E/s), exit 0. Log: `C:\PX2work\run\CORE.scratch\full27b.log` (outside git).
- Earlier run at 9aad780 (before the main merge): 365 passed, exit 0. Log: `C:\PX2work\run\CORE.scratch\full27.log`.
- Only the existing warnings appear: fastapi/starlette testclient deprecation and scipy IntegrationWarning in `test_sections_ripped.py`. The repo's `addopts = "-q"` together with `-q` suppresses the final count line, so the count is the number of dots.
- After the main merge (which touches nothing in `px2_twin/core`, `tests`, `tools` or `data/cad_*`), the merge with CAD-11 was redone as a075f20: `tests/test_drift.py` 127 passed, `tools.drift --quiet` exit 1.

## Assumptions
None. No number is produced or changed.

## Alternatives considered
None needed.

## What I did not do or check
- I did not read or check the content of the CAD-11 snapshot or the raw export. "Not read yet" only lets the CLI stop treating them as an unseen CAD pass. No drift row compares them yet.
- I did not run the full suite on the merge with CAD-11. As the acceptance asks, only `tests/test_drift.py` was run there.

## For the next lane
- **CAD-11:** once this is on main, merge origin/main. `tools/drift.py` then returns 1, not 3, and the five tests pass.
- **CORE-25:** when the readers land, change both entries from "not read yet" to "read: ..." (the snapshot) and "... which is read" (the export), as CORE-13 will do for the CAD-09 entries.
