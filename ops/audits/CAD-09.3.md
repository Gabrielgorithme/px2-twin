# Audit CAD-09 #3 — PASS
Branch `task/CAD-09`, commit e9589ac97d00d41d8e6474b5c1c921e2bbcdfc8d (base 07598fe), 2026-12-01. Auditor AUD-M on MSI.

## What it has to do (A.1, my words)
This round covers only the last acceptance line (SUP 2026-12-01 08:10). The 07:34 merge of the content audited in #2 failed because the raw export `data/cad_exports/2026-12-01_CAD-09_raw` was not classified in the drift detector. CORE-19 classifies it. The builder has to merge `origin/main` (with CORE-19) into `task/CAD-09`, run the suite and resubmit without changing any content. My job is to check that the merge changed nothing else and that the suite passes. Every CAD read was audited in #1 and #2, and audit #2 passed it at c1a168a.

## Assumptions: mine vs the builder's
- I expect the merge to have two parents: c1a168a (the audited branch tip) and a main commit that contains CORE-19. **Confirmed:** 8b8ac5e has parents c1a168a and 07598fe, and the CORE-19 merge 7113cf7 is an ancestor of 07598fe (`git merge-base --is-ancestor 7113cf7 07598fe`).
- I expect the drift detector to classify both `2026-12-01_asbuilt_2.json` and `2026-12-01_CAD-09_raw` once merged. **Confirmed:** `px2_twin/core/drift.py` lines 59 and 68.

## Findings
None.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | – | – | – |

## Checked and fine
- **Content unchanged since audit #2.** `git diff --stat c1a168a HEAD -- data/cad_exports data/cad_snapshots docs/cad ops/reports/CAD-09.md` shows only `ops/reports/CAD-09.md | 3 +++`, the resubmission paragraph. The snapshot, raw export, tools, doc and figures are byte-identical to what #2 passed.
- **The merge brought in nothing of its own.** `git diff --name-status 07598fe HEAD` gives 50 files, all `A`, and every one is under `data/cad_exports/` (the CAD-09 raw folder and tools), `data/cad_snapshots/2026-12-01_asbuilt_2.json`, `docs/cad/CAD-09*` or `ops/reports/CAD-09.md`. A grep for anything outside those paths prints nothing. So every other file equals main at 07598fe: no hand-resolved conflict, and no test, threshold, preset, frozen file or ops state touched. `tests/test_drift.py:1149-1155`, the test that failed at 07:34, is main's version, unedited.
- **Commit e9589ac** changes only the report (+3 lines). Its claims are true: the diff is pure additions, 50 files, and the snapshot and raw diff against c1a168a is empty.
- **Full suite** in my clone at e9589ac: `python -m pytest -q -p no:cacheprovider -o addopts=""` gives **365 passed, 4 warnings, exit 0, 664 s**. The count equals the builder's 365. Output: `C:\PX2work\run\AUD-M.scratch\cad09r3_pytest.txt`.
- **Drift CLI is unchanged by the merge.** `python -m px2_twin.cli drift --preset asbuilt_2026_11_30` at HEAD and on a `git archive 07598fe` copy in scratch: both exit 1 with the same summary (`explained 4, match 108, drift 11, pending 5, info 5`, 9 MATCH-DOC rows), and `diff` of the two outputs is empty. Exit 1 is main's pre-existing verdict on the preset, not caused by CAD-09. Files: `cad09r3_drift.txt` and `cad09r3_drift_base.txt` in scratch.
- **Still merges onto current main.** `git merge-tree --write-tree origin/main HEAD` exits 0, and none of the 50 CAD-09 paths changed on main since 07598fe.

## Not checked, and why
- **The CAD content itself** (limb root, string seat, pins, slots, latch treatments and the rest): audited in #1 and #2. #2 passed it at c1a168a, and that content is byte-identical here. Per the 08:10 line, this round checks the merge only.
- **Rerunning `build_cad09.py`** for the snapshot sha1: the inputs and output are byte-identical to c1a168a, where audit #2 reproduced sha1 7cf5eeac…. Not rerun.
- **SolidWorks**: not opened. No CAD read was needed for this round, so I took no lock.
- **Everything under "Not checked" in audit #2** stays as it was, because no content changed.

## Out of scope (does not change the verdict)
- Audit #2's out-of-scope items still stand. The main ones: the right-side tip clamps sit 0.09 mm into the limbs (request CAD-1796104425), and the zero-clearance tip slot with sharp exit edges on 2.0 mm walls is for STR-10.
- The drift CLI exits 1 on `asbuilt_2026_11_30` on main as well. That is a property of the preset against the CAD and not CAD-09's to fix.
