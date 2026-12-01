# Audit CORE-20 #2 — PASS
Branch `task/CORE-20`, commit 8194b47e837e (base 31d94c12284a), 2026-12-01, auditor AUD-M on MSI.

The finding from audit #1 (CRLF) is fixed, and a guard test now covers it. I audited again from the top and found nothing new that blocks the merge. Every value, source, provenance label and before/after row reproduces. All 5 shipped presets give bit-identical results at base and at HEAD. The full suite is green on MSI.

## What it has to do (A.1, my words)
Put Gabriel's three answers of 2026-12-01 (`ops/requests/done/gabriel-answers-2026-12-01.md`) into the twin's named limit values. Each one cites that file as its source and is labelled `assumed`:
- limb strain design target at full draw: 0.77 %, replacing 1.0 % ("Strain limit (item 3)").
- hand-force design target: 120 N at the grip, replacing 100 N ("Hand force cap"). The grip is the ArmSpacer at its centroid, R 216.77 ("Grip point (item 5)").
- crank: 140 deg replaces 135 deg ("Crank (item 5)"). The 135 is the `lever.max_cad_angle_deg` from HANDOFF line 281, "112° usable, 135° max in CAD". It is not the 112.

Nothing physical moves, because no sim changes. The fail limits (150 N, strain warn 1.2 % / fail 1.5 %) and every status rule stay as they are. Frozen presets are untouched and no test is edited. The report lists, per shipped preset, which rows change status.

## Assumptions: mine vs the builder's
| Item | Primary source (mine) | Builder | Match |
|---|---|---|---|
| 0.77 % | answers file "Strain limit (item 3)" | `limits.limb_strain_target.value` 0.77, source = that file, assumed | yes |
| 0.77 % origin in the note | `docs/strings/fatigue.md` line 17/28: median of nine literature materials, 0.77 %, range 0.40–1.23, assumed (literature), free span | same wording | yes |
| 120 N at the grip | answers file "Hand force cap" + "Grip point (item 5)" | `hand_force_target` 120; `lever.grip_radius_mm` 216.77 comes from the base preset unchanged; snapshot `2026-12-01_asbuilt.json:7916` gives 216.7747 | yes |
| 140 replaces 135 | answers file "Crank (item 5)"; HANDOFF line 281 | `lever.max_cad_angle_deg` 135→140; `lever_rear_stop_cap` stays 140 and its source moves to the answers file | yes. `usable_angle_deg` 112 is left alone and the report says so |
| Named place | `docs/core/limits.md` (CORE-02): "the default in `schema.py`, or `limits.<name>.value` … in a new dated preset" | new preset `asbuilt_2026_12_01_gabriel_limits`. The defaults are pinned by `tests/test_targets.py`; decision in `ops/decisions/CORE.md:30` | yes |
| Strain row = "at full draw" | `targets.py` uses `draw_force.peak_strain_pct` (peak over the draw, at least the full-draw value) | unchanged | yes, conservative |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none that changes the verdict | — | — |

## Earlier finding (audit #1) re-checked
| # | Status | Numbers | Reproduce |
|---|---|---|---|
| 1 CRLF in `limits.md` and the new preset | **fixed** | CR bytes are 0 in `docs/core/limits.md`, in all 7 `data/presets/*.json`, in `docs/core/*.py`, both new tests, `targets.py` and `drift.py`. `git diff --stat 31d94c1 HEAD -- docs/core/limits.md` gives +51/−2, the same with and without `--ignore-cr-at-eol`. The generator writes with `newline="\n"`. New `tests/test_core_line_endings.py` checks for no CR bytes and that the generator output is byte-identical to the committed preset | `for f in docs/core/limits.md data/presets/*.json; do echo $f $(tr -cd '\r' < $f \| wc -c); done`; `git diff --stat [--ignore-cr-at-eol] 31d94c1 HEAD -- docs/core/limits.md` |

## Checked and fine
- **Only the intended fields move.** I walked the loaded base and new preset recursively, dicts and lists. Changed: `name`, `description`, `lever.max_cad_angle_deg` 135→140, `limits.limb_strain_target.value/source/note`, `limits.hand_force_target.value/source/note`, `limits.lever_rear_stop_cap.source/note`. Nothing else. Script: `C:\PX2work\run\AUD-M.scratch\pdiff.py`.
- **Fail limits and check definitions.** In `targets.py` the status logic (FAIL > cap, WARN > `max_cad`, else PASS) is unchanged. The only addition is a second wording of the note, used when `max_cad_angle_deg >= cap`. It is dead at 135, so the other presets' notes are unchanged. `drift.py` changes one note string. `git diff 31d94c1 HEAD -- px2_twin/sims` is empty. `hand_force_limit_N` is 150 and strain is 1.2 / 1.5 in the new preset.
- **No test edited, no frozen file touched.** `git diff --stat 31d94c1 HEAD -- tests data/presets/frozen_* data/presets/cad_baseline.json data/cad_snapshots` lists only the two new test files.
- **Frozen and shipped results bit-identical.** I ran `docs/core/check_presets_bit_identical.py` on a `git archive` of 31d94c1 and on HEAD. The sha256 of the full result is equal for all 5 presets, e.g. frozen_2026_11_29 `20c5bcdd…`, cad_baseline `dbe32f7e…`. Outputs: `C:\PX2work\run\AUD-M.scratch\bit_base.json`, `bit_head.json`.
- **Before/after table (C).** `PYTHONPATH=. python docs/core/limits_before_after.py C:\PX2work\run\AUD-M.scratch\before_after.json` gives 31 rows for each of the 7 presets. In every preset the same 4 rows differ, and no value moves. Every number matches the report and `limits.md`:
  - hand force: 114.0419 / 108.6823 / 100.93 N go WARN→PASS; cad_baseline stays WARN at 653.22 N.
  - strain: WARN→WARN (1.0004 %, cad_baseline 1.1898 %).
  - rear-stop angle: 139.69° WARN→PASS on the asbuilt presets; the R 85 presets stay FAIL at 148.07°; cad_baseline stays PASS at 119.64°.
  - full-draw angle: WARN→WARN; only its limit column moves, 135→140.
- **Convergence (D).** `carriage_samples` 300/600/1200 gives 114.0419 / 114.0425 / 114.0428 N, PASS every time. Halving `draw_step_mm` and doubling `elastica_rk4_steps` twice (0.5/60, 0.25/120, 0.125/240) leaves every value unchanged: hand force 114.0419, strain 1.0004, rear stop 139.69, `carriage_hand_force` 114.0, `draw_strain` 1.0. The rear-stop angle is closed-form. Scripts: `conv.py`, `conv2.py` in scratch.
- **Gaming (F).** No threshold, check or band was changed. The 0.31° rear-stop margin comes from the linkage, which was solved for α 140 before this task (CAD_CHANGES sec. 1). The 5.96 N hand-force margin rests on Gabriel's own "~114 N today" when he set 120. Neither was tuned here.
- **Provenance (H).** The three values are `assumed` and the rows are `simulated`. "Validated" does not appear.
- **Lane paths.** All 9 changed files are in CORE's `owns`.
- **Merge.** `git merge-tree --write-tree HEAD origin/main` (e6c1570) is clean. Since the merge base, origin/main has changed no preset, no code and no test; it added only CAD-09 exports and snapshot `2026-12-01_asbuilt_2.json`. `load_snapshot()` defaults to `2026-11-29_baseline`, so that snapshot does not affect these rows.
- **Full suite on MSI, HEAD 8194b47.** 387 passed, 0 failed, 0 errors, exit 0, 12:29:20 → 12:47:44 (18 min 24 s). The count matches the builder's 387. Output: `C:\PX2work\run\AUD-M.scratch\pytest_full.txt`. The only warnings are the existing scipy IntegrationWarning and the starlette/httpx deprecation.

## Not checked, and why
- **Today's CAD at 139.69° (handle clash, pivot-bolt clearance).** This needs a SolidWorks read and belongs to CAD-04. The row note says plainly that a PASS does not mean the handles clear.
- **The carriage_statics hand-force model** (friction, quasi-static, point of action). It is STR's and unchanged here. The PASS depends on the centroid as the point of action. Audit #1 measured 121.65 N at the ArmSpacer's inner edge (R 203.21); I did not rerun that.
- **Why the strain value does not move with `draw_step_mm` / `elastica_rk4_steps`.** Identical values over two halvings suggest these knobs do not feed `peak_strain_pct` on this path. That is STR's sim, unchanged by this task, and 1.0004 % against 0.77 % is far from any status flip.
- **Mutation test of the new tests.** I read them; I did not break the preset to watch them fail. `test_values_sources_provenance` asserts the exact values, and `test_file_is_lf` asserts on raw bytes.
- **`asbuilt_2026_12_01` bit identity.** That preset is not in `check_presets_bit_identical.py`'s list. My before/after run gives the same values for it as the builder reports.
- **The physical basis of 0.77 %.** It is Gabriel's decision and out of scope.

## Out of scope (no effect on verdict)
- **Report formatting.** In `ops/reports/CORE-20.md` line 33, `newline="\n"` was written with a literal newline. The "Rework" table row splits in two and the "Check" cell renders as a stray paragraph. The content is still readable. Worth fixing when the lane next touches the file.
- **Gabriel's limits are opt-in.** The API (`px2_twin/api/server.py:25,32,41`) and CLI (`px2_twin/cli.py:48,55,62`) default to `frozen_2026_11_29`, which keeps 100 N / 1.0 % / 135. So the cockpit shows his old targets unless someone picks the new preset. Moving the defaults needs a decisions-log entry to edit `tests/test_targets.py`. That is for SUP. Audit #1 raised the same point.
- **`lever_full_draw_angle` on the R 85 presets** reads 140.5° against a limit column of 140 and stays WARN. Its status comes from `usable_angle_deg` 112, an existing STR rule. The builder disclosed it (request STR-1796117553).
- **CRLF guard overlap.** The new `test_core_line_endings.py` overlaps SUP's planned CORE-29 (a CRLF test across lane files). CORE-29 should extend this test or replace it, not duplicate it.
