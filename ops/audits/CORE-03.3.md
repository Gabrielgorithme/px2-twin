# Audit CORE-03 #3 — REWORK
Branch `task/CORE-03`, commit `b82788b64f784636c3bdd3668f3c0854fc3a19ac`, base `3d65bee83c88`, 2026-12-01. Auditor AUD-W on Winder.
Task type: software (pipeline). All numbers below are `simulated` on probe inputs that are not measurements.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W.scratch`. Commands run from the root of a clone at the audited commit unless stated.

One finding. The calibration chain itself does what the task and the SUP 07:15 reading ask, and both audit-2 findings are fixed. The finding is mechanical: the round-3 commits rewrote `core/engine.py` and `core/targets.py` from LF to CRLF. The same lane got this finding in CORE-02.1 #1. Here it turns any one-line edit to the engine on another branch into a whole-file conflict.

## What it has to do (A.1, my words)
Unchanged from audits 1 and 2. A measured value (limb E, slot friction, latch friction, a weighed cam or tip assembly) is entered once, in the third state layer. Then:
- every simulation that depends on it reruns, and nothing else does;
- the provenance of that input flips from `assumed` to `measured` in `summary["calibration"]["check_inputs"]`, on exactly the checks that read it;
- no computed result is labelled `measured` (SUP 06:55 / 07:15);
- a value with no provenance and source is refused, and so is a value nothing can use;
- with no calibration, every result is bit-identical;
- there is one documented entry point for every simulation.

This round adds two things. CORE's own E test asserts only what CORE owns and holds in either merge order with STR-06. The report gives the merge order and the suite result on the merge.

## Assumptions: mine vs the builder's
| Point | Mine, from the code | Builder | Difference |
|---|---|---|---|
| Who reads E, slot mu, latch mu; DAG | As audits 1 and 2 (draw_force → all 5 sims; carriage_statics → +slider_beam; latch_contact alone) | same | none |
| Core rows added by CORE-02 (`sim="core_targets"`, not an engine sim) | `hand_force_target` is computed from `carriage_statics.worst_hand_N`, and `limb_strain_target` from `draw_force.peak_strain_pct`. `lever_rear_stop_angle` is `lever_angle_deg(design, rear_stop_x_B)`, linkage geometry only; carriage_statics appears only in its note (`targets.py`, read in full) | `targets.READS` = same three entries | none |
| Merge order with STR-06 | STR-06 is on main (`211ff31`), and `3d65bee`, merged into the branch, contains it. Only one order is left | same | none |
| Meaning of "flip" | `check_inputs`, not `validation_level` (SUP 07:15) | same, in the test, the report and `docs/core/calibration.md` §"Provenance of checks" | none |
| Line endings | `.gitattributes` is `* -text`: bytes are committed as they are. Every `.py` on main is LF | engine.py and targets.py committed CRLF | **Finding 1** |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **`px2_twin/core/engine.py` and `px2_twin/core/targets.py` were rewritten from LF to CRLF in this round.** Both are LF at the base `3d65bee`, on `origin/main`, and at the audit-2 commit `1bf8317`. Both are CRLF from `4b76e3f` (engine.py: the merge, whose import conflict was resolved by hand) and `d721431` (targets.py). The new files `core/calibration.py`, `tests/test_calibration.py`, `docs/core/calibration.md` and `ops/reports/CORE-03.md` are CRLF too; every other `.py` in the repo is LF. The real change is 74 lines in engine.py and 9 in targets.py, but the diff shows every line. The engine is the file every lane runs through. Once this merges, any branch cut from today's main that edits one line of `engine.py` conflicts on the whole file. The same lane was given the same finding in CORE-02.1 #1 (also TRIG-03.1 F5, VIS-01.1 #10). | `git diff --stat 3d65bee HEAD`: engine.py 484 lines, targets.py 325. With `--ignore-cr-at-eol`: 74 and 9. `git ls-files --eol`: `i/crlf` for the 6 files. Trial: a branch from `origin/main` `358f591` changes one line of `engine.py` (`max_cache_entries` 128 → 256). Merged after CORE-03, it gives `CONFLICT (content)` in engine.py, with the conflict block spanning the file (+220 lines in `git diff --stat`). Same trial with engine.py and targets.py put back to LF (`sed -i 's/\r$//'`, nothing else): the merge is automatic, and the task diff becomes 74 + 9 lines. | `git -c core.autocrlf=false diff --stat 3d65bee HEAD -- px2_twin/core/engine.py px2_twin/core/targets.py`, then the same with `--ignore-cr-at-eol`; `git ls-files --eol px2_twin/core/engine.py px2_twin/core/targets.py px2_twin/core/calibration.py tests/test_calibration.py`. Trial merge in a scratch clone (my copy `S\crlfdemo`): `git checkout -b other origin/main`, edit line `max_cache_entries: int = 128`, commit; `git checkout -b m origin/main && git merge b82788b && git merge other` → CONFLICT. |

What a fix needs, as I see it (the lane decides how):
1. Put `engine.py` and `targets.py` back to LF, keeping only the real lines (check: `git diff --stat 3d65bee HEAD` equals the `--ignore-cr-at-eol` stat for both).
2. Write the four new files in LF, like the rest of the repo.
3. Check every lane text file with `git ls-files --eol` before submitting. On Winder, `core.autocrlf=true` does not rewrite files because of `* -text`, so whatever the editor or merge tool writes is what gets committed.

No other change is needed. The code, tests and numbers below hold.

## Audit 2 findings: rechecked
| # (audit 2) | Status | Evidence |
|---|---|---|
| 1. E test pinned draw_force's `validation_level` to `measured` and failed in the STR-06 order | **Fixed** | `tests/test_calibration.py:82-108` asserts no `validation_level` of another lane. It asserts: `check_inputs` E assumed → measured on exactly the checks that read E (30 of 31, all but `lever_rear_stop_angle`); slot and latch unmoved; peak hook 517.0 → 487.5 N; every check whose value moves is among the readers; and no check reads `measured` after the run. The branch contains STR-06 and the test passes. Mutation M3 (draw_force relabels `draw_brace_tension` with `E_provenance` again, the withdrawn labelling) is caught at line 108. The report's Acceptance 1 and the doc section were rewritten to match. |
| 2. No merge order, no suite on the merge | **Fixed** | Report acceptance 6: STR-06 first (via main `3d65bee`), then CORE-03, 380 passed. `git merge-base --is-ancestor 63f8eb9 HEAD` → true. I reran the full suite on a newer merge (see below). |

The new piece of this round is `check_sources` / `targets.READS`. It fixes a gap the builder found while merging CORE-02: the core rows had an empty input map in a calibrated run, although `hand_force_target` moves with slot mu. It is correct against `targets.py`, and a row of unknown origin raises instead of getting an empty map (fail-loud).

## Checked and fine
- **Task tests.** `PY -m pytest -q tests/test_calibration.py` at `b82788b`: 38 passed, exit 0, 3 min (10:03 → 10:06), output `S\core03r3_testcal.txt`.
- **Values and flips, frozen_2026_11_29** (`PY S\core03r3_probe.py C:\PX2work\wt\AUD-W frozen_2026_11_29`, output `S\core03r3_probe_frozen_2026_11_29.txt`):
  - E 35 → 33 measured: all 5 sims rerun; peak hook 517.012 → 487.469 N; hand force 100.93 → 95.16 N; trigger pull 17.63 → 16.67 N. 30 checks read E and all 30 flip assumed → measured. 10 check values move, all among the readers. No `validation_level` moves; none is `measured`.
  - Slot mu 0.12: reruns exactly carriage_statics and slider_beam. Hand force 100.93 → 93.39 N. 9 readers flip (8 sim rows + `hand_force_target`). 6 values move, all readers.
  - Latch mu 0.10: reruns latch_contact only. Pull 17.63 → 10.03 N. 12 readers flip.
  - E 33 `assumed` (what-if): values move the same, 0 labels flip.
  - Limiting case, E measured at the preset value 35: draw_force reruns (its `E_provenance` changed), its output hash is unchanged, downstream comes from cache, 0 values move, 30 labels flip.

  All match the report.
- **Same probe on `asbuilt_2026_12_01`**, a preset no earlier round calibrated: same reach, same flip counts (30 / 9 / 12), no `measured` label. E 33: hook 487.469 N, hand 114.04 → 107.53 N. Slot 0.12: hand 114.04 → 105.88 N. Latch 0.10: pull 17.63 → 10.03 N. `S\core03r3_probe_asbuilt_2026_12_01.txt`.
- **No calibration is bit-identical.** I hashed the full result with timings removed on all 6 presets. The base is `git archive 3d65bee`, plain; the branch was run plain and with `CalibrationData()`. All 18 hashes agree per preset: cad_baseline `dbe32f7ef3bcca8e`, frozen_2026_11_29 `20c5bcdde6efa244`, frozen_cad_nut_z16 `a27b2429934a428e`, asbuilt_2026_11_30 `d2e9044f08e339fc`, trigger_v3_candidate `09c78b148e2964ec`, asbuilt_2026_12_01 `2b00ddba49844081`. The first five equal the report's rework-2 hashes. `PY S\core03r3_ident.py <root> plain|empty <out>`; outputs `S\id_*.txt`.
- **Tests fail when the round-3 code is broken.** Five mutations in scratch copies, running the E, core-rows and friction tests (`PY S\core03r3_mutate.py C:\PX2work\wt\AUD-W S\mut M<n>`):
  - M1: core rows get no sources. Caught by 3 tests.
  - M2: `READS["hand_force_target"] = ()`. Caught by 3 tests.
  - M3: draw_force labels brace tension with `E_provenance`. Caught (no-measured assertion).
  - M4: `check_inputs` ignores the calibration. Caught by 4 tests.
  - M5: `lever_rear_stop_angle` declared as reading carriage_statics. Caught.
  - M0, the unmutated control: 6 passed.

  Output: `S\mut_a.txt`, `S\mut_b.txt`.
- **Merge resolution of `4b76e3f`** (`git diff --ignore-cr-at-eol 1bf8317 HEAD -- px2_twin/core/engine.py`): CORE-02's import and `target_checks` call are taken in as on main, and the calibration path is unchanged. Content is correct (only the bytes are not; finding 1).
- **Gaming (F).** `git diff --ignore-cr-at-eol --stat 3d65bee HEAD` changes one test file, the new `tests/test_calibration.py`. No test on main is edited. No threshold, limit, check definition or tolerance band changes: `targets.py` gains only `READS`. Nothing under `px2_twin/sims/` changes. No frozen file is touched.
- **Public repository.** All 11 commits `3d65bee..b82788b` have author and committer `px2-winder@users.noreply.github.com`. There is no personal data in the diff. The only name hits are pre-existing CORE-02 text in `targets.py`, which shows in the diff because of finding 1.
- **Full suite on the branch merged with current `origin/main` `358f591`** (52 commits after `3d65bee`, including the TRIG-16 latch_contact `asbuilt_geometry`). The merge is clean. Result: 403 passed (dots counted; no F, E or skip), exit 0, 10:22 → 10:41. Output `S\full_merge.txt`, clone `S\merge`.

## Not checked, and why
- **Mass items (acceptance 4) and the API/CLI refusals.** Not re-probed this round. The rework touches neither (`git diff --ignore-cr-at-eol 1bf8317 HEAD` changes only `calibration.check_inputs`/`check_sources`, `targets.READS`, the test, the docs and the report). Their tests passed in the 38 above. Audit 2 probed them live.
- **`px2-twin calibrate` and `run --calibration` text output.** Not rerun: the code is unchanged since audit 2. The doc's combined example (E 33 + slot 0.12 + cam, `docs/core/calibration.md` l.146-157, hand 100.9 → 88.0 N) was not reproduced. I ran each item alone.
- **Per-check reading of E** (`draw_strain`, the stow checks and `draw_work_energy` list E though their values do not move). Per-simulation reach is a superset; it was disclosed and is out of scope (audit-1 O2, request to STR). The new test pins today's superset (30 of 31). A later per-check declaration will need that line updated, which is CORE's own test.
- **Concurrent calibrated API requests, and the viewer.** Same as audits 1 and 2: there is nothing in the viewer yet (VIS).
- **Convergence (D).** Not applicable: no solver was added.

## Out of scope, does not change the verdict
- O1. Audit-1 O2 (per-check input declarations) and O5 (`data/test_data/` owner) are still open with requests filed.
- O2. `check_sources` raises for any future check whose `sim` is not an engine sim and not in `targets.READS`. That is the right default (no silent empty map), but a lane that adds a core row must add a `READS` line or every calibrated run fails. It is in the docstring; one line in `docs/core/calibration.md` "For the next lane" would make it visible.
- O3. Winder load during this audit: about 30 other python processes from other lanes, 5.7 of 15.9 GB free. The task file is 3 min, a 6-preset identity pass about 2 min 40 s, and the full suite 19 min. Nothing hung.
