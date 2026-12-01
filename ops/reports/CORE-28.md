# CORE-28 Move the drift detector's KNOWN_SNAPSHOTS / KNOWN_EXPORTS classification into a data file the CAD lane owns, guard unchanged
Branch `task/CORE-28`, 2 commits on top of `b67bfd3` (origin/main at start), 2026-12-01.

## Result
`data/cad_snapshots/classification.json` (CAD-owned folder) now holds every classification entry: 15 snapshots, 7 exports. That is the 13 + 6 entries that were in code, with their text unchanged, plus `classification.json` itself (it sits in the folder it classifies), the CAD-13 snapshot and the CAD-13 export folder. `px2_twin/core/drift.py` reads the file through `load_classification()` on every access, with no cache. `KNOWN_SNAPSHOTS` / `KNOWN_EXPORTS` are still module attributes, now served from the file by a module `__getattr__`, so existing imports and tests work unchanged. The guard is the same: an unclassified file or entry exits 3. A missing or malformed file raises `ClassificationError` and the CLI exits 2, also with `--allow-stale`. There is never an empty fallback. Drift output on the repository's snapshots is byte-identical before and after (table below). New CLI option: `--classification PATH`.

Defects that make the file malformed: not JSON; a duplicate key; a top-level key other than `about`, `version`=1, `snapshots`, `exports`; an empty table; a blank or non-string description; or one of the five inputs the code reads (`ENVELOPE_FILE`, `LATCH_FACES_FILE`, `POSITIONS_FILE`, `ASBUILT_FILE`, `PACK_DIR`) absent or not labelled `read…`. That last rule is new. It stops a CAD edit from relabelling a file that the code reads. It is a tightening: every current entry already satisfies it.

Byte comparison: HEAD `b67bfd3` (extracted with `git archive`) against this branch, `python -m tools.drift --all-presets --snapshot-dir <set> --json <f>`, stdout + exit code + JSON (all values `simulated`/CAD reads; this task adds no number):

| Snapshot set | rc | stdout sha256[:12] | JSON sha256[:12] | Before = after |
|---|---|---|---|---|
| repo `data/cad_snapshots` (all 4 presets) | 1 | 3d0467665be0 | 0589e58fd666 | identical |
| repo, default preset | 1 | 617eabb76fee | – | identical |
| repo, `asbuilt_2026_11_30 --strict` | 1 | 5682063af6d0 | bd0ffe38f6c5 | identical |
| all 11 committed snapshots (copy) | 1 | dd65124e288d | 0589e58fd666 | identical |
| minus 2026-11-29_baseline | 1 | dd65124e288d | 0589e58fd666 | identical |
| minus CAD-00_positions | 1 | 3c2b186c1af4 | b77ba01157d3 | identical |
| minus latch_parts_side_faces_B | 2 | d88e6f92cdcd | none | identical |
| minus trigger_zone_envelope | 2 | 6e6af6628460 | none | identical |
| minus anchor_envelope | 1 | dd65124e288d | 0589e58fd666 | identical |
| minus asbuilt | 1 | 74c98c21f2a2 | c91dc92f7f12 | identical |
| minus asbuilt_2 | 1 | dd65124e288d | 0589e58fd666 | identical |
| minus cam_grooves_hooks | 1 | dd65124e288d | 0589e58fd666 | identical |
| minus trigger_v3_candidate / midarm_keepout / spec_B | 1 | dd65124e288d | 0589e58fd666 | identical (3 runs) |

One output changed on purpose: the STALE message (exit 3, still 3) now names `data/cad_snapshots/classification.json "snapshots"/"exports"` instead of `px2_twin/core/drift.py`. It still contains `KNOWN_SNAPSHOTS` / `KNOWN_EXPORTS`, which `test_stale_gate_watches_the_exports_folder` checks for.

Fixed along the way: `docs/core/drift.md` documented the old in-code lists and exit 2 without this cause. Both are now updated.

## Acceptance
1. **Every KNOWN_* entry moved, same meaning, byte-identical output: PASS.** Python check against a dump of the old dicts: all 13 snapshot and 6 export entries are present and equal character for character (`snap same: True`, `exp same: True`). The only additions are `classification.json`, `2026-12-01_CAD-13_limb_root_screw.json` and `2026-12-01_CAD-13`. Byte table above: 15 of 15 identical. Reproduce: `git archive b67bfd3 | tar -x -C <h>`, then run the same `python -m tools.drift ...` in `<h>` and in the branch and `cmp` the outputs.
2. **Guard unchanged, malformed/missing file fails: PASS.** `tests/test_drift_classification.py::test_unclassified_snapshot_still_fails` (3; 1 with `--allow-stale`), `::test_unclassified_export_still_fails` (3), `::test_removing_an_entry_makes_the_file_unclassified` (1 → 3), `::test_malformed_classification_fails` (15 variants, each raising, exit 2 with and without `--allow-stale`), `::test_missing_classification_fails` (2), `::test_module_tables_fail_loudly_without_the_file`. The old guard tests in `tests/test_drift.py` pass unchanged.
3. **No existing test edited; new tests: PASS.** `git diff origin/main --stat -- tests` shows only `tests/test_drift_classification.py` (+164). Entry read from the file: `::test_entry_read_from_the_file` (3 → 3 → 1 as the snapshot entry, then the export entry, are added to the file), `::test_known_tables_are_the_file`. `python -m pytest -q tests/test_drift.py tests/test_drift_classification.py`: 150 passed.
4. **Docs say a CAD task adds its own entry: PASS.** `docs/core/drift.md`, "When the next CAD pass lands" (bold rule and the three label forms). The `about` field of the file and the comment above `CLASSIFICATION_FILE` in `px2_twin/core/drift.py` say the same.
5. **CAD-13 entries by name; named tests pass on a local merge with origin/task/CAD-13: PASS.** Both entries are `not read yet: …`. On a detached worktree of this branch + `git merge origin/task/CAD-13` (f30037d): `python -m pytest -q tests/test_drift.py::test_cli_exit_codes tests/test_drift.py::test_cad02_snapshot_and_cad01_pack_are_classified_and_read tests/test_drift.py tests/test_drift_classification.py` all pass. `python -m tools.drift --quiet` gives rc 1, with stdout byte-identical to this branch without CAD-13. Control on origin/main + CAD-13 without this change: both named tests FAIL (`assert 3 == 1`).

Full suite `python -m pytest -q` on commit 2d90778 (once, before submit): 535 passed, 0 failed, exit 0. Pyproject `addopts = "-q"` plus `-q` suppresses the summary line, so the count is taken from the progress dots; the only warning is the fastapi/httpx deprecation.

## Assumptions
None. This task moves classification text and adds no physical value. The CAD-13 descriptions are written from the CAD-13 snapshot's `what` field and the export's file list on `origin/task/CAD-13`.

## Alternatives considered
- Read the classification from `--snapshot-dir/classification.json`: rejected. `tests/test_drift.py::_known_copy` builds snapshot folders without it, and one source of truth is simpler. The CLI uses the repository file, or `--classification`.
- Load once at import and fail the import: rejected. A CAD typo would break every importer of `drift` with a traceback, and the CLI could not report it with a clean exit 2. The lazy `__getattr__` still raises on any access.
- Exclude `classification.json` from the glob instead of letting it classify itself: rejected. `test_known_snapshots_cover_the_repo_or_cli_says_stale` computes the unknown set from `KNOWN_SNAPSHOTS` directly, so the two would disagree.

## What I did not do or check
- I did not merge with the other open CAD branches (CAD-03, CAD-12). Their files (`2026-12-01_asbuilt_3.json`, `2026-12-01_CAD-03_edits.json`, `2026-12-01_CAD-12_raw`) were already classified on main and are carried over.
- Two scratch git worktrees (`C:\PX2work\run\CORE.scratch\c28\m13`, `m13ctl`, detached) are still registered. I did not remove them because of the no-delete rule. `git worktree prune` after the folders are moved clears them.
- Did not run the full suite on the CAD-13 merge, only the drift tests (150 passed there).

## For the next lane
- **CAD:** a new snapshot or export gets its own entry in `data/cad_snapshots/classification.json` on your branch. Use `not read yet: <what it holds>` or `not a CAD reading: …`. Do not label an entry `read` unless `px2_twin/core/drift.py` reads it. Do not remove or relabel the five `read` entries: the file then counts as malformed and the CLI exits 2. Request SUP-1796150718 asks for this to go into the CAD brief.
- **CORE reader tasks (CORE-13, CORE-25, CORE-33):** the dicts are gone from `drift.py`. When a reader lands, the entry in `classification.json` changes to `read: …` (CAD-owned path, so list it in the task outputs). If the reader adds a new `*_FILE` constant, add it to `READ_BY_CODE`.
- API: `load_classification(path=None) -> (snapshots, exports)`, `ClassificationError(ValueError)`, `newer_unread_snapshots(sdir, classification=None)`, `unclassified_exports(edir, classification=None)`, `CLASSIFICATION_FILE`.
