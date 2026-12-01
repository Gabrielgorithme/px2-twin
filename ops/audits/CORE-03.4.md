# Audit CORE-03 #4 — PASS
Branch `task/CORE-03`, commit `4439671f9d9fe99ce6cdb7c513957d16aa8407a9`, base `7795a01434eb`, 2026-12-01. Auditor AUD-W on Winder.
Task type: software (pipeline). Every number below is `simulated` on probe inputs that are not measurements.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W.scratch`. Commands run from the root of a clone at the audited commit unless stated.

No findings. The only audit-3 finding (CRLF in `engine.py`, `targets.py` and the new files) is fixed with no other byte changed. The code is identical, ignoring CR, to the commit audit 3 found correct. Rerun on a merge with today's `origin/main`, it still reproduces: the suite passes, an uncalibrated run is bit-identical, and the worked example in the docs reproduces line for line.

## What it has to do (A.1, my words)
Same as audit 3. A measured value (limb E, slot friction, latch friction, a weighed cam or tip assembly) is entered once, in the third state layer. Then:
- every simulation that depends on it reruns, and nothing else does;
- the input provenance flips from `assumed` to `measured` in `summary["calibration"]["check_inputs"]`, on exactly the checks that read it;
- no computed result is labelled `measured` (SUP 06:55 / 07:15);
- a value with no provenance or no source is refused, and so is a value nothing reads;
- with no calibration, every result is bit-identical;
- there is one documented entry point for every simulation.

## Assumptions: mine vs the builder's
| Point | Mine | Builder | Difference |
|---|---|---|---|
| Readers of E, slot mu, latch mu, and the DAG reach | As in audit 3, from the code | same | none |
| Core rows (`targets.READS`) | hand_force_target ← carriage_statics; limb_strain_target ← draw_force; lever_rear_stop_angle ← none | same | none |
| Meaning of "flip" | `check_inputs`, not `validation_level` (SUP 07:15) | same | none |
| Line endings | `.gitattributes` is `* -text`. Every lane `.py` is LF | all 13 files in the diff are LF | none (was finding 1) |

## Findings
None.

## Audit 3 finding: rechecked
| # | Status | Evidence |
|---|---|---|
| 1. CRLF in engine.py / targets.py / new files | **Fixed** | `git -c core.autocrlf=false diff --stat 7795a01 HEAD` equals the `--ignore-cr-at-eol` stat for all 13 files (engine.py 74, targets.py 9). `git ls-files --eol $(git diff --name-only 7795a01 HEAD)`: 13 of 13 are `i/lf w/lf`. `git diff --ignore-cr-at-eol --stat b82788b HEAD` over the task's code, tests and docs/core shows one change: `docs/core/calibration.md` +2 lines, the `targets.READS` note asked for in audit-3 O2. |
| O2 (out of scope) | Taken up | Doc l.205-206 and the report's "For the next lane". |

## Checked and fine
- **Merge with current `origin/main` `3a3d527`** (49 commits after the main the branch merged). Clean, no conflicts; clone `S\merge4`. In `px2_twin/` and `tests/`, main changed only `core/drift.py` (+2) since the branch's merge.
- **Full suite on that merge.** `PY -m pytest -q -p no:cacheprovider` gives 403 passed (dots counted; no F, E or skip), exit 0, 12:03:47 → 12:26:57. This includes `tests/test_calibration.py` (38). Output `S\full_merge4.txt`.
- **No calibration is bit-identical, on the merge.** I hashed the full TwinResult (timings removed) for all 6 presets on three runs: `git archive` of `origin/main` `3a3d527` plain, the merge plain, and the merge with `CalibrationData()`. All 18 agree per preset, and they equal audit 3's hashes: cad_baseline `dbe32f7ef3bcca8e`, frozen_2026_11_29 `20c5bcdde6efa244`, frozen_cad_nut_z16 `a27b2429934a428e`, asbuilt_2026_11_30 `d2e9044f08e339fc`, trigger_v3_candidate `09c78b148e2964ec`, asbuilt_2026_12_01 `2b00ddba49844081`. Command: `PY S\core03r3_ident.py <root> plain|empty <out>`; outputs `S\id4_{base,plain,empty}.json`.
- **The worked example in the docs, not checked in audit 3.** `PY -m px2_twin.cli calibrate --file docs/core/calibration_examples/example_E_cam.json` exits 0, and its check table is identical to `docs/core/calibration.md` l.146-180 (`diff` empty). Example values, frozen preset:
  - hand force 100.93 → 88.05 N (hand_force_target WARN → PASS);
  - dowel bending 152.9 → 132.2 MPa;
  - trigger pull 17.6 → 16.7 N;
  - bow virtual mass 160.57 → 161.73 g;
  - no `validation_level` moves.

  Output `S\r4_cal_example.txt`.
- **Refusals, live through `px2-twin run --calibration`, not checked in audit 3.** All seven exit 2 with a one-line message:
  - item without provenance;
  - item without source;
  - `shot_energy.cam_masss` (BAL's loader: unknown item);
  - `nobody.thing` (no package);
  - slot mu 1.2 (range);
  - `limbs_strings.width_mm` (not a calibration item);
  - short form `measured_E_GPa` with no `sources` entry.

  `calibrate` with `draw_force.foo` gives exit 2 ("items nothing reads (refused, not ignored)"). A what-if `shot_energy.cam_mass` 22 `assumed` stays `[assumed]`, and the virtual mass moves to 161.73 g. Files are in `S\r4\`.
- **Gaming (F).** Of the files under test, only the new `tests/test_calibration.py` is touched. No test on main is edited. `targets.py` gains only `READS`. Nothing under `px2_twin/sims/` changes, and no frozen file, threshold, limit or tolerance band is touched.
- **Commit identity and public repo.** All 14 commits `7795a01..4439671` have author and committer `px2-winder@users.noreply.github.com`. A grep of the diff for personal name, e-mail and user paths finds nothing.

## Not checked, and why
- **Mutation runs.** Not repeated. The test and code are identical, ignoring CR, to `b82788b`, where audit 3 ran five mutations and all were caught.
- **Per-item probes of E, slot mu and latch mu alone, on frozen and asbuilt_2026_12_01.** Not repeated, for the same reason (audit 3 gave the values and flip counts 30 / 9 / 12). They are covered here indirectly by the passing task tests and the combined example.
- **API endpoints (`POST /api/run`, `/api/cycle`) with a calibration.** Not hit live. They are covered by the builder's tests in the passing suite; audit 2 read them.
- **Concurrent calibrated requests on the API's shared engine.** Not tried, as in rounds 1-3.
- **Viewer.** It shows nothing of calibration yet (VIS), so there is nothing to screenshot.
- **Convergence (D).** Not applicable: no solver was added.
- **Per-check reading of E.** Reach is per simulation, a superset (`draw_strain` and the stow checks list E). Disclosed, with a request to STR; out of scope as before.

## Out of scope, does not change the verdict
- O1. Audit-1 O2 (per-check input declarations, STR) and O5 (`data/test_data/` has no owner, SUP-1796100129) are still open. Until O5 is settled, no real calibration file can be committed.
- O2. With `cam_mass` measured, BAL's loader rescales `tip_rest_mass` (43.89 → 41.06 g) and `cam_I_axle` (7710 → 8849 g·mm²) and keeps both `assumed`. That is a conservative label for a value derived from a measured one and an assumed one. BAL's call; noted for BAL's audits.
- O3. Winder during this audit: 18 other python processes. The full suite took 23 min, and a 6-preset identity pass about 2.5 min. Nothing hung.
