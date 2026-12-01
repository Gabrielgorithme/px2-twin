# CORE-30 Classify CAD-12's snapshot and raw export in the drift detector so CAD-12 can submit (deadlock)
Branch `task/CORE-30`, 2 commits (entries, report), 2026-12-01. PC WINDER.

## Result
`px2_twin/core/drift.py` gets three classification entries and nothing else (+7 lines, 0 deleted):

| Dict | Entry | Classification |
|---|---|---|
| KNOWN_SNAPSHOTS | `2026-12-01_asbuilt_3.json` | not read yet: CAD-12 third latch read (nut-sear least distance, pivot pins, nut head sections, trigger blend, TriggerSpringSupport, closer bushing, nut stop); no reader task yet |
| KNOWN_SNAPSHOTS | `2026-12-01_CAD-03_edits.json` | not read yet: CAD-03 record of edits, partial, not a full as-built read (MidPlateV2 rear relief and Sketch10 hole, A. Slider alignment, A. Arm Distance1 1.05, HandleStock excluded from BOM); rows come in CORE-33 |
| KNOWN_EXPORTS | `2026-12-01_CAD-12_raw` | not read directly: the raw SolidWorks part reads behind `data/cad_snapshots/2026-12-01_asbuilt_3.json`, which is not read yet (no reader task yet) |

Worded like the CORE-19/23/27 entries (`asbuilt_2`, `cam_grooves_hooks`, `CAD-09_raw`, `CAD-11_raw`). No reader task exists on the board for `asbuilt_3`, so the entry says "no reader task yet" instead of naming a task that doesn't exist. CORE-33 is the board task for CAD-03's rows. Nothing was added for CAD-03 under `data/cad_exports/` because CAD-03 adds nothing there (checked: `git diff HEAD...origin/task/CAD-03 --stat`). That matches the SUP 15:40 line.

## Acceptance
| Line | Verdict | Evidence |
|---|---|---|
| asbuilt_3 in KNOWN_SNAPSHOTS, CAD-12_raw in KNOWN_EXPORTS, wording like CORE-19/23/27 | PASS | `git diff 8e4bbfc 5f98552 -- px2_twin/core/drift.py` |
| no test, tolerance or comparison edited; guard unchanged | PASS | the diff touches only `drift.py` lines 64-69 and 82-83 (dict entries). `tests/` and `unclassified_*` are untouched: `git diff 8e4bbfc HEAD --stat` |
| full suite green on the branch (5f98552) | PASS: 440 tests, 440 `.`, no F/E/s, warnings only (StarletteDeprecationWarning, scipy IntegrationWarning in test_sections_ripped) | `python -m pytest -q` from the repo root, log `C:\PX2work\run\CORE.scratch\full_suite.log` |
| tests/test_drift.py green on local merge with origin/task/CAD-12 (6d5b746), the five named tests | PASS | merge 5f98552 + CAD-12: `pytest -rA tests/test_drift.py -k "<the five>"` gives 5 PASSED. Merge 5f98552 + CAD-12 + CAD-03 (3-parent merge 8338c32): whole test_drift.py exit 0, 127 PASSED, 0 FAILED |
| control: the guard still bites | PASS | origin/main + CAD-12 **without** this change: `test_unparsable_snapshot_is_exit_2` and `test_quoted_matches_are_tagged_in_the_cli` FAIL. That is the deadlock CAD-12 reported, and it shows the guard still refuses an unclassified file |
| CORE-27 merge order | PASS | CORE-27's drift entries are already on main. `git diff HEAD...origin/task/CORE-27` contains only `ops/reports/CORE-27.md`, so either merge order gives the same drift.py. origin/main has no `px2_twin/` or `tests/` change after this branch's base (checked 2026-12-01 after fetch) |
| CAD-03 edits file in KNOWN_SNAPSHOTS, classified as a partial record of edits; test_drift.py green on merge with origin/task/CAD-03 (fe510eb) | PASS | merge c734173 (5f98552 + CAD-03): test_drift.py exit 0, 127 PASSED, 0 FAILED. The five named tests: 5 PASSED |
| SUP 14:55 and 15:40 lines: same CAD-03 file, nothing else; values are CORE-33's | PASS | no rows added. Only classification |

Note: on these PCs the project's pytest configuration prints no "N passed" summary line under `-q`. The counts above come from `-rA` and counting `PASSED`/`FAILED` lines, plus the exit code.

## Assumptions
None. No number was produced or changed.

## Alternatives considered
None needed. The task fixes the change.

## What I did not do or check
- I did not read either snapshot's values into drift rows. That is out of scope: CORE-33 does CAD-03, and no task yet reads `asbuilt_3`.
- Scratch merge worktrees `C:\PX2work\run\CORE.scratch\m_CAD-12` and `m_CAD-03` are left in place (git worktrees, detached); `git worktree prune` after removing the folders clears them.
- The full suite ran once, on the branch only. On the merges I ran only `tests/test_drift.py`.
- I ran `git pull` once in the read-only `main_clone` by mistake while reading the board. It was a fast-forward to origin/main and wrote no files of mine.

## For the next lane
- CAD-12 and CAD-03 can submit once this is on main.
- **Gap:** nothing on the board reads `2026-12-01_asbuilt_3.json` (CAD-12's latch read: nut-sear least distance, pivot pins, nut stop). Those are latch values the drift detector should compare. I filed request CORE-1796140695 for a reader task.
- CORE-28 moves these entries into `data/cad_snapshots/classification.json` with the same wording. These three entries go with them.
