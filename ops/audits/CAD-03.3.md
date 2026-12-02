# Audit CAD-03 #3 — PASS
Branch `task/CAD-03`, commit 8a700a54eb51 (base 420056892f22), audited 2026-12-01 22:20–22:55 by AUD-M on MSI.
Scratch: `C:\PX2work\run\AUD-M.scratch\cad03r3\` (`merged\` is a detached worktree: origin/main 0336487 with 8a700a5 merged, result b5dea02; `full_suite_merged.txt`).

## What it has to do (A.1, my words)
The acceptance lines are the same as in audits #1 and #2:
- P2: MidPlateV2 inner face at |y| 5.5 behind x −189.5 (inward thickening, outer face at 7.5).
- IF-3: TriggerSpringSupport ≥ 0.5 mm clear of the trigger.
- #9: midarm centred, with running clearance to the 4.3x0 rear-pin slider.
- #10: HandleStock out of the physical model.
- Minor faults: listed, not fixed (Gabriel).
- Stow clash: handed to CAD-15 with the part restored (SUP 14:15 a).
- Midarm smallest section reported; relief sized on 2.27 + 0.2 (SUP 14:55).
- Drift classified, and the suite green on main after the merge.

This round adds one thing to check. SUP returned the task at 21:17 with "tests fail on main after merge: test suite timed out". So the question is whether CAD-03 causes that timeout, or a failure, once merged into the current main.

## Assumptions: mine vs the builder's
| Item | Primary source | Builder | Agree? |
|---|---|---|---|
| What the merge step runs | `ops/run/px2ops.py` lines 610–650: fresh merge clone, `python -m pytest -q`, `test_timeout_s` default 1800 s, timeout reported as "test suite timed out" | 1800 s limit, timeout caused by PC load | yes |
| What CAD-03 adds to the suite | `pyproject.toml`: testpaths `px2_twin`, `tests`; `python_files test_*.py`. `git diff --name-only origin/main...8a700a5`: only `data/`, `docs/`, `ops/` | no test file added | yes. Nothing CAD-03 adds is collected. Its only effect on the suite is one snapshot that the drift tests read. |
| Drift classification | CORE-28 merged at 22:14, after this submission (21:57). It moved classification into `data/cad_snapshots/classification.json`. | the report (21:57) predates CORE-28 | Checked on current main: line 9 classifies `2026-12-01_CAD-03_edits.json`. Task line (d) is met by CORE-30 → CORE-28. The report names the new snapshot and says it adds no export folder. |
| CAD state | file times in OneDrive PX2 | no CAD file opened or saved in rework 2 | yes (see below) |

## Findings
None.

Status of earlier findings:
| Source | Status | Evidence |
|---|---|---|
| Audit #1 findings 1–4 | Fixed in round 2. Unchanged since: the only change to CAD-03's own files after 0a17a8c is `ops/reports/CAD-03.md` (+7/−1). | `git diff 0a17a8ce4e43 8a700a5 --stat -- ops/reports/CAD-03.md data/cad_snapshots/2026-12-01_CAD-03_edits.json docs/cad/ data/cad_exports/tools/cad03_*` |
| Audit #2, out of scope: stale 4.0° figure in the Alternatives table | **Fixed.** It now reads "0.52 over 2.27 + 0.2, CL C3-5; the 0.59 figure was on the withdrawn 2.49". | `git show ece18fd` |
| SUP 21:17: suite timed out on main after merge | **Not caused by CAD-03.** CAD-03 merged into the current main passes in 1691 s, while two other full suites ran alongside. CAD-03 adds no collected test. The slowest 20 durations are all latch_contact, calibration, golden, viewer, API and cycle-contract tests. | see "Tests" |

## Tests
- On the merge the merge step will build (origin/main 0336487 + 8a700a5, merged cleanly as b5dea02): `python -m pytest -q -p no:cacheprovider --durations=20 -rf` gave **exit 0, 544 passed (result marks counted), 0 failed or errored, wall 1691 s**, from 22:21:36. Log: `full_suite_merged.txt`.
- Load during the run: three full pytest suites on the MSI at once (mine, PIDs 10972 from 22:14 and 23664 from 22:19), and SolidWorks open. Free memory was 5.2 GB at the start.
- The builder's log (`CAD.scratch/cad03r3/full_suite.txt`) reads exit 0 in 1764 s, with the same slowest tests within a few seconds (calibration setup 100 vs 103 s, trig11 87 vs 89 s, golden 68 vs 64 s). That reproduces the report.

## Checked and fine
- **No CAD change since audit #2.** In OneDrive PX2, the edited files keep their times: SliderBody_MidPlateV2 13:27:42, MirrorSliderBody_MidPlateV2 13:27:47, A. Slider 13:31:34, A. Handles 13:36:14, A. Arm 13:41:56. PlateMidarmV2 and _M are at 2026-11-29 22:46:56 (pre-edit, fallback per SUP 14:15 a). Both backup zips are present: 13:09:26 at 56 392 668 B and 14:43:06 at 56 340 602 B. PX2.SLDASM is at 18:10:13 (CAD-13, as in audit #2). Nothing under PX2 was written after 20:21 except `Ops\MORNING.md`.
- **Gaming.** The branch over main is only `data/`, `docs/`, `ops/` and `requirements.extra.txt` (manifold3d). No test, threshold, check or tolerance changed.
- **Merge cleanliness.** `git merge --no-ff 8a700a5` on origin/main 0336487 merges with no conflict.
- **Provenance.** The rework text gives the suite timing as an observation, with no physical claim. No "validated" was added.

## Not checked, and why
- **SolidWorks not opened.** No CAD file of this task changed since audits #1 and #2 (file times above). Rebuild state, mates and What's Wrong still rest on the builder's `cad03_final_read.json`, as before.
- **Geometry, pose interference, IF-3 and section numbers not rerun.** The tools, snapshot and change log are byte-identical to what audit #2 reproduced (`git diff 0a17a8c 8a700a5` on those paths is empty).
- **Suite on an idle PC.** It was not run there, so I cannot say how much of the 1691 s is load. Audit #2 and CAD-03 rework 1 had about 510 tests. The SUP 05:45 log gives 5.5 min on the MSI when lightly loaded, at a smaller suite size.
- **The 21:17 merge run itself.** Its output is only "test suite timed out", which shows no failing test. I reran the equivalent merge rather than inspect that run.
- **Correction to my own event of 22:3x.** It said "71 tests after 22 min". The run had started at 22:21:36, so it was about 9 min. The load statement in it (three suites at once) stands.

## Out of scope (no effect on the verdict)
- **The merge step will probably time out again.** 1691 s on this merge and 1764 s for the builder, against `test_timeout_s` 1800 s, leaves a 2–6 % margin with three suites in parallel. A fourth concurrent suite, or the next sim merged to main, will push any task's merge over the limit, whatever the task contains. Events at 18:10, 19:49, 20:35, 20:39, 20:59 and 21:54 (both PCs) report the same thing. The fix belongs to the supervisor or Gabriel, not to a lane: serialise full suites on a PC during the merge step, raise `test_timeout_s` in the local config (pcs.json is Gabriel's, standing order 18:34), or land TRIG-18 (latch tests made cheaper). Retrying CAD-03 unchanged will pass or fail on load alone. Before re-queuing, the supervisor should check that the PC is quieter, or that the timeout has been addressed.
- The scratch worktree `AUD-M.scratch\cad03r3\merged` is registered in the shared `.git` (detached, nothing pushed). Run `git worktree prune` after the scratch folder is cleared.
