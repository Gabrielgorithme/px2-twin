# Audit CORE-19 #2 — PASS
Branch `task/CORE-19`. Audited commit 4bb9e06 (code 1b0dc48), base 29127ac. Branch tip on origin is now 76187a1 (see below). 2026-12-01, AUD-W2 on WINDER.

Re-audit after the supervisor's rework at 09:58. That rework was a full-suite failure on main after the merge on MSI: `ModuleNotFoundError: No module named 'networkx'` from trimesh, in `px2_twin/sims/string_opt/test_track.py` (STR-02). It is an environment fault, not this diff.

## What it has to do (A.1, my words)
The drift detector refuses to run (CLI exit 3, 5 tests in `tests/test_drift.py` fail) when `data/cad_exports/` or `data/cad_snapshots/` holds an entry it has not classified. CAD-09 adds `data/cad_exports/2026-12-01_CAD-09_raw/` and `data/cad_snapshots/2026-12-01_asbuilt_2.json`. The task records both in `KNOWN_EXPORTS` / `KNOWN_SNAPSHOTS` as known but not read yet, with readers in CORE-13. The guard and the tests stay as they are, and nothing else changes. No load, frame, material or number is involved.

## Assumptions: mine vs the builder's
| Item | Primary source | Builder | Same? |
|---|---|---|---|
| New entries CAD-09 adds | `git diff --name-status origin/main c1a168a -- data/cad_exports data/cad_snapshots`: `2026-12-01_CAD-09_raw`, `2026-12-01_asbuilt_2.json`, plus `tools/` (already classified) | the same two | yes |
| asbuilt_2 already classified on main? | `git show origin/main:px2_twin/core/drift.py \| grep asbuilt_2`: no hit (main at 237106d) | no, so it adds it | yes |
| CAD-09 still at c1a168a | `git rev-parse origin/task/CAD-09` = c1a168a | c1a168a | yes |

## Earlier audit (#1, AUD-M2, PASS): status of its points
- No findings that changed the verdict.
- Out-of-scope point 1 (scratch paths in the report mangled by escape characters) is fixed in 76187a1, which is report-only: `git diff 4bb9e06 76187a1` changes 2 lines in `ops/reports/CORE-19.md` and touches no code.
- The networkx failure that caused the rework: networkx 3.7 is installed in this venv on WINDER, and the full suite on main + branch passes here (below).

## Findings
None.

## Checked and fine
| Check | Result | Reproduce |
|---|---|---|
| Code unchanged since audit #1 | `git diff 29127ac 4bb9e06 --stat`: drift.py +3 (two dict entries), report +33. 76187a1 is report-only | `git diff 4bb9e06 76187a1 --stat` |
| Gaming (F) | no change under `tests/`, to `unclassified_exports`/`unclassified_snapshots`, the exit-3 path, tolerances or FIELD_MAP | `git diff 29127ac 76187a1 -- px2_twin tests` |
| Wording | export entry: "not read directly: the raw SolidWorks reads behind data/cad_snapshots/2026-12-01_asbuilt_2.json, which is not read yet (readers come in CORE-13)", matching CAD-02_raw. Snapshot entry: "not read yet: CAD-09 second as-built read; readers come in CORE-13" | same diff |
| Control: current main + CAD-09, without the fix | 5 failed, 122 passed. The failures are the 5 named in SUP-1796107978 (`test_cli_exit_codes` 3 == 1, `..._classified_and_read`, `test_missing_positions_file_...`, `test_unparsable_snapshot_is_exit_2`, `test_quoted_matches_...`) | scratch `c19/nofix` = merge of origin/main 237106d and c1a168a; `python -m pytest -q -p no:cacheprovider -o addopts="" tests/test_drift.py` |
| Current main + branch + CAD-09 | clean auto-merge of drift.py; 127 passed | scratch `c19/mm` (17b115e), same command |
| Guard still refuses unknowns | on `c19/mm`: an empty `data/cad_exports/ZZ_unknown_pack/` gives 2 failed (`-k "cli_exit_codes or classified"`); a copy `data/cad_snapshots/ZZ_unknown.json` gives 1 failed (`-k classified`). Both were moved out afterwards to `c19/*.moved` | as described |
| Full suite on current main + branch (the merge that failed on MSI) | **365 passed, 4 warnings, exit 0, 1188 s** | scratch `c19/m` (aee6a81 = origin/main 237106d + 76187a1); `python -m pytest -q -p no:cacheprovider -o addopts=""`; log `C:\PX2work\run\AUD-W2.scratch\c19\full_m.log` |
| Provenance (H) | no numbers introduced | — |

## Not checked, and why
- I did not rerun the full suite on the branch alone. Audit #1 did that (301 passed + 1 environment skip), and the merge with current main above is the stronger gate.
- I did not rerun the full suite on main + branch + CAD-09. Only `tests/test_drift.py` there, which is what the acceptance asks for.
- The contents of asbuilt_2.json and the raw reads: CORE-13's scope.
- A–E, G (assumptions, convergence, part sanity, reality cross-check): not applicable. No solver, geometry or part is touched.
- The run on MSI: I am on WINDER. The networkx fix on MSI's venv is taken from the supervisor's note and not verified.
- Other open branches were not checked for new unclassified entries.

## Out of scope (does not change the verdict)
1. **networkx is not declared on main.** The supervisor's note says it was added to `ops/run/requirements.extra.txt`, but that file does not exist on origin/main (237106d). It exists only on the VIS-01 branch (3e4d426). `git grep networkx` on main finds nothing, while `px2_twin/sims/string_opt/test_track.py` needs it through trimesh. Until VIS-01 merges, or the file is committed to main, a fresh venv fails the suite the way MSI did. Reproduce: `git show origin/main:ops/run/requirements.extra.txt` (prints "does not exist"); `git log --all --oneline -- ops/run/requirements.extra.txt` gives 3e4d426 only. For SUP/STR.
2. The branch tip (76187a1) differs from the commit named in the task file (4bb9e06) by the report-only commit. Merging the tip is equivalent in code.
3. As audit #1 noted: until CORE-13 lands, a green drift run does not compare anything against CAD-09's as-built read.
4. Scratch worktrees `C:\PX2work\run\AUD-W2.scratch\c19\{m,mm,nofix}` are registered as worktrees of `C:\PX2work\wt\AUD-W2` and are left in place (no deletion).
