# Audit CAD-03 #4 — PASS
Branch `task/CAD-03`, commit 7e63b196c1eb (base bf3ea3de31f9), audited 2026-12-02 00:58–01:30 by AUD-M on MSI.
Scratch: `C:\PX2work\run\AUD-M.scratch\cad03r4\` (`merged\` is a detached worktree: origin/main 30b92df with 7e63b19 merged, result 3c6a25b; `full_suite_merged.txt`).

## What it has to do (A.1, my words)
The acceptance lines have not changed since audits #1–#3:
- P2: the MidPlateV2 inner face sits at |y| 5.5 behind x −189.5.
- IF-3: TriggerSpringSupport ≥ 0.5 mm.
- #9: the midarm is centred.
- #10: HandleStock is excluded.
- Minor faults are listed, not fixed.
- The stow clash goes to CAD-15.
- The smallest section is reported, and the relief is sized on 2.27 + 0.2.
- Drift is classified.

This round adds one thing to check. SUP returned the task at 00:23 because `tests/test_line_endings.py::test_no_cr_outside_legacy_list` failed on main after the merge, naming four CAD-03 files in `docs/cad/CAD-03_midarm_reads/`. To pass, those files must be LF with their content unchanged, nothing else on the branch may change, and the merged tree must pass the full suite.

## Assumptions: mine vs the builder's
| Item | Primary source | Builder | Agree? |
|---|---|---|---|
| Cause of the failure | SUP note in the task history; `tests/test_line_endings.py` (CORE-29, on main after audit #3). Its scope is `docs/**/*.md/json`, and any CR byte outside LEGACY fails. | Four CRLF files of this branch | yes |
| What the fix may touch | Only the bytes of those files. CORE owns the test, so the LEGACY list must not change. | CRLF→LF in four files, no test edit | yes. The test file is not in `git diff origin/main...HEAD`. |
| `CAD_CHANGES_2026-12-01.md` | It is CRLF (87 CR) on origin/main and at the merge base, and LF (0 CR, 159 lines) on the branch since 8a700a5 and earlier. Main has not touched it since the merge base. | "also converted" | It is LF in effect, through the merge. See out of scope on the commit. |

## Findings
None.

Status of earlier findings:
| Source | Status | Evidence |
|---|---|---|
| Audits #1–#3 | Unchanged since audit #3. Between 8a700a5 and HEAD, CAD-03's own changes are the four line-ending conversions and the report (+7 lines). The rest is the merge of main. | `git diff --ignore-cr-at-eol --stat 463d32e HEAD` gives only `ops/reports/CAD-03.md` |
| SUP 00:23: test_line_endings fails on main after the merge | **Fixed.** HEAD has 0 CR bytes in every file under `docs/cad/` in scope. Each converted file equals its pre-fix version with CR stripped (sha1 equal), and the three JSON files parse. In the merged tree, `test_line_endings.py`, `test_drift.py` and `test_drift_classification.py` all pass. The only CR bytes left under `docs/cad/` are in PNGs, which are out of scope. | `for f in README.md fillet7_pre.json otherfeat_pre.json sketch1_pre.json; do diff <(git show 463d32e:docs/cad/CAD-03_midarm_reads/$f \| tr -d '\r' \| sha1sum) <(git show HEAD:docs/cad/CAD-03_midarm_reads/$f \| sha1sum); done` |

## Tests
- Merge: `git merge-tree --write-tree origin/main 7e63b19` has no conflict. My merge (3c6a25b) is clean.
- Full suite on the merged tree: `python -m pytest -q -p no:cacheprovider -rf`, from 00:59:13 to 01:26. Result: **exit 0, 614 passed, 7 skipped, 1 xfailed, 0 failed or errored** (result marks counted). Wall time **1607 s**. Log: `cad03r4/full_suite_merged.txt`.
- The builder reports 602 passed in 1580 s on fdbd0c1, before main moved on to 30b92df. That is consistent.

## Checked and fine
- **CAD state.** In OneDrive PX2, no .SLDPRT, .SLDASM or .zip is newer than 2026-12-01 18:10:13. CAD-03's files keep the times recorded in audits #2 and #3: MidPlateV2 ×2 at 13:27, A. Slider 13:31, A. Handles 13:36 and A. Arm 13:41. Both CAD-03 zips are present: 13:09:26 at 56 392 668 B and 14:43:06 at 56 340 602 B.
- **Gaming.** The branch over origin/main touches `data/cad_exports` (2 tools), `data/cad_snapshots` (1), `docs/cad` (6), `ops/reports` and `ops/run` (requirements.extra). No test, threshold, check or tolerance changed. `tests/test_line_endings.py` and its LEGACY list are untouched.
- **Provenance.** The rework text reports file bytes and a test run, with no physical claim.

## Not checked, and why
- **SolidWorks not opened.** No CAD file of this task changed since audits #1–#3 (file times above). Rebuild state, mates and What's Wrong still rest on the builder's `cad03_final_read.json` and audit #1.
- **Geometry, pose interference, IF-3 and section numbers not rerun.** The tools, the snapshot and CAD-03's change-log content are unchanged since audit #2 reproduced them; `--ignore-cr-at-eol` diff since 8a700a5 is empty on those paths.
- **Suite on an idle PC.** It was not run there. Other agents were active, so 1607 s includes an unknown share of load.

## Out of scope (no effect on the verdict)
- **Commit fdbd0c1 is mislabelled.** It is titled "CAD_CHANGES_2026-12-01.md to LF" but changes only the report. The file was already LF on the branch from earlier CAD-03 commits, so the report's "also converted" is true of the merge result but not of that commit. Nothing breaks. The LEGACY entry for this file in `tests/test_line_endings.py` can be dropped by CORE after the merge (the list "may only shrink").
- **Merge-step timeout margin is still thin.** 1607 s against `test_timeout_s` 1800 s leaves 11 %. The note in audit #3's out-of-scope section still applies.
- `git worktree prune` is needed after the scratch folders `cad03r3\merged` and `cad03r4\merged` are cleared. Both are detached and nothing was pushed.
