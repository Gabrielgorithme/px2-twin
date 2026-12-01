# Audit CORE-30 #1 — PASS
Branch `task/CORE-30`, commit 4f7965f (base 8e4bbfc), audited 2026-12-01 on MSI by AUD-M2.

## What it has to do (A.1, my words)
The drift detector refuses to run (CLI exit 3) if `data/cad_snapshots/` or `data/cad_exports/` holds an entry that is not in `KNOWN_SNAPSHOTS` / `KNOWN_EXPORTS`. CAD-12 adds `2026-12-01_asbuilt_3.json` and `2026-12-01_CAD-12_raw/`. CAD-03 adds `2026-12-01_CAD-03_edits.json`. Until they are classified, those branches fail `tests/test_drift.py` and cannot submit. The task adds three classification strings: no reader, no rows, no change to the guard, the tests or the tolerances. Each string has to describe its file truthfully, in particular that nothing reads it yet and that the CAD-03 file is a partial record of edits. No physical part, load or number is involved.

## Assumptions: mine vs the builder's
| Item | Primary source (what I read) | Builder | Match |
|---|---|---|---|
| CAD-12 new snapshot name | `git diff --stat HEAD...origin/task/CAD-12` (6d5b746): `data/cad_snapshots/2026-12-01_asbuilt_3.json` | same | yes |
| CAD-12 new export entry | same diff: `data/cad_exports/2026-12-01_CAD-12_raw/` (16 part JSONs + deps) and `data/cad_exports/tools/*cad12*` (covered by the existing `tools` entry) | `2026-12-01_CAD-12_raw` | yes |
| asbuilt_3 contents | top-level keys of the file: closer_bushing, nut_stop, pivot_pins, springs, nut_head, nut_sear_least_distance, sear_trigger_contact, trigger_blend, trigger_spring_support, ... | the list in the entry | yes (springs and sear_trigger_contact are not named, but the entry is a summary) |
| CAD-03 new files | `git diff --stat HEAD...origin/task/CAD-03` (fe510eb): only `data/cad_snapshots/2026-12-01_CAD-03_edits.json` under data/; `docs/cad/CAD-03_midarm_reads/` is outside drift's dirs | same; nothing in KNOWN_EXPORTS | yes |
| CAD-03 file nature | keys: `edits` [P2_mid_rear_relief, IF3_trigger_spring_support, fix10_HandleStock, midarm_centred], `open` [midarm_stow_interference]; partial | "record of edits, partial, not a full as-built read" | yes |
| Reader tasks | BOARD.json: CORE-33 = drift rows for CAD-03 edits; no task reads asbuilt_3 for drift | "rows come in CORE-33" / "no reader task yet"; request CORE-1796140695 filed (present on origin/main, `ops/requests/CORE-1796140695.md`) | yes |

## Findings
None.

## Checked and fine
| Check | Result | Reproduce |
|---|---|---|
| F. Diff touches only `px2_twin/core/drift.py` (+7 lines, dict entries) and `ops/reports/CORE-30.md`. No test, tolerance, comparison or guard line changed | confirmed | `git diff --stat 8e4bbfc 4f7965f`; `git diff 8e4bbfc 4f7965f -- px2_twin tests` |
| test_drift.py on branch + origin/task/CAD-12 | exit 0, 127 passed, 0 failed; all five named tests PASSED | scratch `m_c12`: `git merge origin/task/CAD-12; python -m pytest -q -rA tests/test_drift.py` |
| test_drift.py on branch + origin/task/CAD-03 | exit 0, 127 passed, 0 failed; five named tests PASSED | same in `m_c03` with origin/task/CAD-03 |
| test_drift.py on branch + origin/main (now includes CORE-03 merge: schema.py, engine.py changed) | exit 0, 127 passed | `m_main` |
| test_drift.py on branch + origin/main + CAD-12 + CAD-03 + CORE-27 (octopus, clean) | exit 0, 127 passed | `m_all` |
| Control: origin/main + CAD-12 + CAD-03 **without** CORE-30 | exit 1, 5 failed (exactly the five CAD names; `assert 3 == 1`) | `m_ctl`: `git checkout origin/main; git merge origin/task/CAD-12 origin/task/CAD-03; pytest tests/test_drift.py` |
| Guard still bites after the change | unknown snapshot `2026-12-02_unknown.json` → exit 3 "STALE ... not classified"; unknown export dir `2026-12-02_X_raw` → exit 3 | in `m_all`: copy `data/cad_snapshots` to scratch, add a file, `python -m px2_twin.cli drift --quiet --snapshot-dir <copy>`; same with `--exports-dir` |
| CORE-27 merge order | `HEAD...origin/task/CORE-27` changes only `ops/reports/CORE-27.md`; either order gives the same drift.py | `git diff --stat HEAD...origin/task/CORE-27` |
| H. Provenance | no number produced; entries say "not read yet" truthfully (no reader exists in drift.py for either file) | `grep -n asbuilt_3\|CAD-03_edits px2_twin/core/drift.py` shows only the dict entries |
| Full suite on the branch | exit 0, 440 passed, 0 F/E (warnings only: Starlette deprecation, scipy IntegrationWarning in test_sections_ripped); matches the builder's 440 | `python -m pytest -q` in the clone at 4f7965f, log `C:\PX2work\run\AUD-M2.scratch\full_branch.log` |

## Out of scope (do not change the verdict)
- The drift CLI exits 1 on the real dirs of every merge, including the one with all branches. `test_cli_exit_codes` expects exactly that, so it is existing drift/unread rows, not caused by this task.
- Builder report typo: the scratch path reads `C:\PX2workun\CORE.scratch` (a lost `\r`, should be `C:\PX2work\run\CORE.scratch`).
- Builder says it ran `git pull` once in the read-only main clone (fast-forward). No harm found. Noted for SUP.
- asbuilt_3 holds latch values (nut-sear overlap 0.0140 mm, pivot screws with 0 mm engagement in the tapped plate, no nut stop) that the drift detector does not compare yet. The builder filed request CORE-1796140695 for that. It matters, because those are latch facts.

## Not checked, and why
- Part sanity (E), convergence (D), reality cross-check (G): not applicable. The task changes three description strings and no geometry, load or solver.
- Full suite on the merges: only `tests/test_drift.py` was run there, as the task asks. The full suite ran once, on the branch.
- Whether the numeric values inside asbuilt_3 / CAD-03_edits are right: that is CAD-12's and CAD-03's audit, not this one.
- Other open CAD branches that may add further unclassified files (a possible sixth deadlock): not in scope. CORE-28 (classification moved to a CAD-owned data file) addresses it.
