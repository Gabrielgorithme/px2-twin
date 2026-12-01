# Audit TRIG-12 #4 — PASS

Branch `task/TRIG-12`, commit `a0c789f` (base `e7fb975`; last audited `d415203`), 2026-12-01, auditor AUD-W on WINDER. Re-audit after Gabriel's one unpark (SUP-1796145630). The scope is audit TRIG-12.3's F1 and F2. "Nothing else changes; the model and R8 passed."

Commit identity: all 20 commits in `origin/main..HEAD` are px2-winder@users.noreply.github.com, author and committer (`git log origin/main..HEAD --format='%ae %ce' | sort | uniq -c`). The branch merges cleanly into origin/main (`git merge-tree --write-tree HEAD origin/main`). Main has not touched `px2_twin/sims/latch_contact` or `docs/trigger_v3` since the merge.

Scratch: `C:\PX2work\run\AUD-W.scratch\TRIG12r4\`. `repro\` and `t\` are `git archive HEAD`, `mutold\` is used for test mutations, and `aud\` holds my scripts and logs. From the clone root `C:\PX2work\wt\AUD-W`:
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`
- `set A=C:\PX2work\run\AUD-W.scratch\TRIG12r4\aud`

All forces and stresses below are `simulated` (2D latch twin). Friction, springs and every R9 hand-calc constant are `assumed`. Nothing is validated.

**Summary.** Both findings of audit #3 are closed, and the restatement is conservative where it had a choice:
- the N_st-driven R9 rows are restated on the frames they were computed on, taking the largest of three readings;
- the tables are complete and regenerate byte-identical;
- the new test catches both the old JSON and a spine-only regression;
- N_st's growth toward the break is converged at a step one eighth of the one used.

No code under `px2_twin/` changed except one new test. No verdict flips.

## What it has to do (A.1, my words)

Unchanged from audit #3. The string (517 / 600 N) turns the nut open; the nut leans on the sear, the sear on the trigger, and the finger holds the trigger. This rework's job is narrower: every merged-v3 R9 figure driven by N_st must be restated against the N_st the twin now reports **on the poses that figure was computed on**. Concretely:
- figures from the latched pose, or worst over mu, against the latched value, or against the larger pre-break frame maximum;
- the review's B2 spine figure against the frames where the sear–trigger contact sits within 0.05 mm of a corner;
- every table must show what it rests on.

Nothing may get easier.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Agree? |
|---|---|---|---|
| Basis of the "worst over mu" N_st figures (D13, 02_profiles R9b/R9d, review R9a tilt, R9c) | `docs/trigger_v2/gate3_handcalc.py` l. 53–55: max over mu of the **latched** N_st at 517 N × 600/517. The review's tilt takes `summary.N_st` × 600/517 (`handcalc_review.py` l. 63, 66) | numerator: pre-break frame max over mu (418.3 N, 600 N); denominator: latched legacy max over mu (271.4 N) | yes. Taking the frame max instead of the latched max is the conservative choice of the two the 18:40 note allows |
| Basis of the spine figure (review B2) | `handcalc_review.py` l. 59–61 with `window_analysis.st_dist`: trigger_pull frames with `contact_st_B`, min over sear and trigger convex-corner distances < 0.05 mm; largest `N_st_N` there; 600 N = ×600/517 | the same criterion through `sim.contact_corner_distances` on the sim's corner geometry; 172 N used, 199.6 at 600 N | yes |
| Which spine factor | Any of the three readings is defensible. The direct one (361.2 / 172) is what my audit #3 used | the largest of: direct 2.100, ratio of maxima 1.966, per-pose 2.217 (517 N); applied 2.217 / 2.208 | yes (builder's is the larger) |
| Scaling law | Hertz line contact: p0 ∝ √N. The tilt model is ∝ N^0.25 to N^0.5, so √N is the upper bound. Bending, bearing and bond are ∝ N | same | yes |

## Findings

None.

## Earlier findings

| Audit | Finding | Status |
|---|---|---|
| #3 F1 | N_st rows and the TRIG-02 spine figure on the latched ratio | **Closed.** Worst-over-mu N_st rows: 1.5411 = 418.3 / 271.4 (was 1.3810). Spine: 3725 → **5546**, 4013 → **5962** MPa (my direct reading: 5398 / 5815). Every row checks by hand: 1363 × √1.5411 = 1692.0; 3440 × √1.5411 = 4270.5; 3725 × √2.2169 = 5546; 4013 × √2.2075 = 5962; 72 / 44 / 37 / 15 / 4.5 × 1.5411 = 111.0 / 67.8 / 57.0 / 23.1 / 6.93. §4.1 and §8 are corrected, and the TRIG-02 line in the report now carries 5546 / 5962 MPa on 361.2 / 418.3 N. The old figures (4947, 5328, 1.7639, 1.7631, 4043) appear nowhere outside `_archive` and the audits (`git grep -w`). No request in `ops/requests` carried them. |
| #3 F2 | Sixth run-max row; no N_st columns | **Closed.** §4.2 prints all six rows, including 600 N μ 0.30 (949.2 (8.807) / 979.0 / 920.7 / **983.8**), and a second table with the N_st run maxima (latched, frame max, pose, source, corner distance, spine frames, per-pose ratio). |
| #1, #2 | | Closed in earlier audits. Nothing in this rework touches them (no file under `px2_twin/` changed except the added test). |

## Checked and fine

- **Reproduction (C).** In `repro\`, `pull_model_runmax.py` (3 workers, 50 s) then `pull_model_r9.py` regenerate both JSON files **byte-identical** to the committed ones (`cmp`). Every table row `pull_model_r9.py` prints appears verbatim in `pull_model.md` (`comm` of the sorted `|` lines: none missing). Logs: `%A%\runmax.log`, `%A%\r9.log`.
- **Convergence (D) of the N_st maximum** (open in audit #3). At 600 N μ 0.30, trigger step 1/8, 1/16, 1/32 and 1/64°:
  - the frame max is 418.30 N at 4.2810° every time; the break is 4.285645° every time;
  - the largest per-pose ratio is 2.2078 every time; latched envelope / legacy 374.84 / 212.61;
  - so it does not move in either direction.

  The maximum is the extra pre-break frame, so its pose is set by the hold test, not the output grid. N_st rises smoothly to it: +66 N/° over the last 0.03° at 600 N, +57 N/° at 517 N. No frame spikes. The gap to the break (0.0046° at 600 N, 0.0135° at 517 N) is worth at most +0.3 / +0.9 N (≤ 0.25 %, about +11 MPa on 5546), and the spine fails already. `%PY% %A%\nst_conv.py %A%\..\repro 600 0.30 0.125 0.0625 0.03125 0.015625`, log `%A%\nst_conv_600.log`.
- **Completeness of the frame set.** In all six runs the pre-break frame max equals the run's `frames_max_N_st_N` over pull_away and trigger_pull. The run carries no N_st in any other phase. Every trigger_pull frame matched a solved legacy pose (`legacy None: 0`), so no per-pose ratio was dropped.
- **Tests fail when the feature is broken.**
  - The new `test_r9_n_st_restatement_is_not_below_what_the_frames_carry` with submission 3's `pull_model_r9.json` (`git show d415203:...`) **fails**: `1.381 >= 418.3/271.43`.
  - With the spine rows' factor set to the direct reading 2.10 it **fails**: `2.1 >= 2.2169`.
  - It passes on HEAD.
  - Run from `%A%\..\mutold`: `%PY% -m pytest -q -p no:cacheprovider "px2_twin/sims/latch_contact/test_trig12.py::test_r9_n_st_restatement_is_not_below_what_the_frames_carry"`.
- **`test_trig12.py` on a clean HEAD copy:** 15 passed (15 progress dots, exit 0), 2 min 00 s (`%A%\test_trig12.log`).
- **Gaming (F).** Since `d415203` the task changed only `pull_model.md`, `pull_model_r9.py/.json`, `pull_model_runmax.py/.json`, the report, its archive and one **added** test (`git diff --stat 06c28c61 HEAD`). The merge commit resolved no conflicts: no file differs from both parents. No existing test, threshold, limit or check definition changed. Nothing reported went down: every N_st factor went up (1.3810 → 1.5411; 1.7639 → 2.2169).
- **Full suite.** The builder's `C:\PX2work\run\TRIG.scratch\fullsuite3.log` is all passes: 7 × 72 + 32 = 536, exit 0. It was written at 21:55, after commit 0afa626 (21:19), which differs from HEAD only in `ops/reports/TRIG-12.md`.
- **Provenance (H).** The labels are consistent; "validated" does not appear in the changed text.

## Out of scope (do not change the verdict)

- **TRIG-03 A4's bond alone at width 6.4: 9.99 MPa against 10 (0.08 %)** is still TRIG-03's to settle (audit #3).
- **The easing-off sense near the break.** On v3 the reported N_st comes from senses (+1,−1) from about 3.1° on, and grows to 2.2 × legacy. Whether a finger holds the trigger there while easing off is a question for TRIG-02 / TRIG-04. The restatement rightly takes it as reported.
- **The hand-calc geometry behind some figures on file.** One example: the tail-dowel seat's 15 MPa = N / (2 r × 6) gives 270 N for Ø3 but 180 N for Ø2 (D13 changed Ø3 → Ø2). If it was computed on Ø2 at 180 N, the restated figure is 15 × 418.3 / 180 = 34.9 MPa, not 23.1, still far below 250. The hand calcs belong to TRIG-02 and are not redone here (as declared in §8).
- Earlier points stand:
  - no test pins the hold-test string arm;
  - the sim's trigger outline is not the CAD blade;
  - the scorecard row `latch_trigger_pull` reads PASS against its own 45 N while R8 per D5 fails.

## Not checked, and why

- **Full suite: not rerun by me.** I relied on the builder's log (above). The code is identical to the logged commit, and the task notes ask for one pytest at a time on Winder; I used that slot for `test_trig12.py` and the mutations.
- **N_st convergence at 517 N and at μ 0.05 / 0.15.** I ran only 600 N μ 0.30, the case the worst-over-mu factor and the 600 N spine row rest on. At 517 N μ 0.30 the gap from the last frame to the break bounds the effect at +0.9 N.
- **`handcalc_review.py` itself on this branch's frames.** It needs the review's saved run set. I checked instead that the builder's criterion is the same code path (`contact_corner_distances`, the same 0.05 mm, the same phase filter).
- **As-built preset N_st per pose.** No R9 figure is on file for the as-built preset.
- **The pull model, R8, the springs and the finger band.** They passed audit #3 and no file behind them changed. Not re-derived.
- **TRIG-14 geometry, the y direction, the trigger rest angle against the CAD pose:** unchanged since audit #2, and not checked for the same reasons.
- **SolidWorks:** not opened (TRIG lane; nothing in this rework reads the CAD).
