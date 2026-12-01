# Audit CORE-03 #2 — REWORK
Branch `task/CORE-03`, commit `1bf831736682fb7b3a2edac1321edf5934551a75`, base `8a7407690da2`, 2026-12-01. Auditor AUD-M on MSI.
Task type: software (pipeline). All numbers below are `simulated` on probe inputs that are not measurements.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-M.scratch`. Commands run from the root of a clone at the audited commit unless stated.

## What it has to do (A.1, my words)
Unchanged from audit 1. A measured value is entered once, in the third state layer. Every simulation that depends on it reruns, and nothing else does. Wherever the twin states that input's provenance, it says what the file says. No simulated number is called measured. A value without provenance and source is refused. So is a value nothing can use. With no calibration, the result is bit-identical. There is one documented entry point. New this round (SUP 07:15): the "flip" in acceptance 1 is the flip of the input provenance (`check_inputs`), never of a computed result's `validation_level`. CORE's test must hold in either merge order with `task/STR-06`, and the report gives the suite result on the merge.

## Assumptions: mine vs the builder's
| Point | Mine | Builder | Difference |
|---|---|---|---|
| Meaning of "flips provenance on the affected checks" | Per SUP 07:15: `check_inputs` flips E assumed -> measured on exactly the checks that read E; `validation_level` of other lanes' checks is not pinned to `measured` | Report acceptance 1 and `docs/core/calibration.md` l.161-164 still present `draw_brace_tension` / `draw_brace_cable_tension` `validation_level` assumed -> measured as the pass evidence; the test asserts it | Finding 1 |
| Merge order with STR-06 | Run the suite on branch + `origin/task/STR-06` (the branch exists, head `63f8eb9`, 07:50) | Not mentioned in the report | Finding 2 |
| Everything else (readers of E / slot mu / latch mu, DAG, mass items) | As audit 1 | As audit 1, now applied at every door | none |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The test the 07:15 acceptance line asked to be changed is unchanged and fails in the STR-06 merge order.** `tests/test_calibration.py:87-91` still asserts `(validation_level before, after) == ("assumed", "measured")` for `draw_brace_tension` and `draw_brace_cable_tension`. It also asserts that the set of checks whose label moves is exactly those two. That is the labelling the SUP 06:55 decision withdrew. The acceptance line says the test must assert only what CORE owns: the `check_inputs` flip for exactly the checks that read E, plus the rerun values (517.0 -> 487.5 N at E 35 -> 33). It must not pin another lane's `validation_level`. The report (Acceptance 1) and `docs/core/calibration.md` l.161-164 still give the `validation_level` flip as the evidence for acceptance 1. | Branch merged with `origin/task/STR-06` (`63f8eb9`; clean merge): `AssertionError: assert ('simulated', 'simulated') == ('assumed', 'measured')` at `tests/test_calibration.py:89`. 1 failed. | `git clone <repo> m && cd m && git checkout 1bf8317 && git merge origin/task/STR-06`, then `PY -m pytest -q "tests/test_calibration.py::test_measured_E_flips_provenance_on_affected_checks"` (my copy: `S\core03r2_merge`) |
| 2 | **The report does not give the merge order tried or the suite result on the merge.** The acceptance line requires "the suite is run once on this branch merged with origin/task/STR-06 if that branch exists when you submit, and the result is given". `origin/task/STR-06` existed before submission: commits at 07:00, 07:10 and 07:50, and the rework was submitted at 08:08. Neither `ops/reports/CORE-03.md` nor the docs mention STR-06 or a merge order. Run on the merge, the result would have shown finding 1. | `grep -n "STR-06\|merge order" ops/reports/CORE-03.md docs/core/calibration.md`: no match | as shown |

What a fix needs, as I see it (the lane decides how):
1. Remove the `validation_level` assertions on draw_force's checks, including the "only these two move" set equality, which also pins another lane's labels. Keep the `check_inputs` assertions. Add a check that the E-reading checks' `check_inputs` flip and that the values rerun (peak hook 517.0 -> 487.5 N). Do not assert any `validation_level == "measured"`. A positive assertion that no check reads `measured` after a calibrated run would be in CORE's interest and holds in both orders.
2. Correct the report's Acceptance 1 and `docs/core/calibration.md` l.161-164 to describe what holds in either merge order.
3. Run the full suite on branch + `origin/task/STR-06` and report the result and merge order.

## Audit 1 findings: rechecked
| # (audit 1) | Status | Evidence |
|---|---|---|
| 1. Cycle timeline labelled measured slot mu "assumed input" | **Fixed** | `PY -m px2_twin.cli cycle --calibration S\core03_slot.json --n 41 --no-shapes --out S\r2_cyc.json`: 26 notes `Coulomb friction mu 0.12 (measured input)`, 0 `(assumed input)`. A what-if (`assumed`) run stays `(assumed input)` (builder test `test_cycle_timeline_keeps_assumed_for_a_what_if_slot_friction`; the code reads the label in force from `summary["calibration"]["items"]`, `cycle_adapters.py:458-460,860`). Force `provenance` stays `simulated`. |
| 2. Bad mass items accepted outside `calibrate`; good ones not consumed | **Fixed** | `PY S\core03r2_probe.py` through `TwinEngine.run`: `cam_masss` -> `ValueError override of unknown item`; unit `kg` -> refused; -5 g -> refused; `string_opt.foo` -> refused; `cam_mass` 22 + `cam_I_axle` 1.0 (derived pair disagreeing) -> refused. Valid `cam_mass` 22 measured in a plain `run`: virtual mass 161.729 g (matches the report's 161.73), `cam_I_axle` stays `assumed`. With `cam_I_axle` 9000 measured: 161.866 g, both `measured`. `cam_mass` 22 `assumed`: stays `assumed`. CLI `run --calibration S\core03_typo.json`: exit 2, `calibration refused: override of unknown item 'cam_masss'`, no traceback. |
| 3. Same item twice, different provenance accepted | **Fixed** | Probe F3a: refused (provenance and source differ). F3b, same provenance, different source: refused. F3c, identical: accepted, all 5 sims rerun. |

## Checked and fine
- **Gaming (F).** `git diff 8a7407690da2 HEAD --name-only` touches one test file, `tests/test_calibration.py`, which is new in this task. No test on main, threshold, check definition or tolerance band is changed. Nothing under `px2_twin/sims/` is changed. No frozen file is touched.
- **Rework code** (`git diff b76dd47 9d41def`). Outside-engine items are validated before the DAG runs and rerun after it. The summary raises if an outside item was not consumed. `resolved_items` compares value, provenance and source. The CLI maps ValueError/FileNotFoundError to exit 2. `POST /api/cycle` takes `calibration`. The cycle adapter defaults to `assumed` when no calibration is present, so an uncalibrated timeline is unchanged.
- **The STR-06 merge itself** is clean (no conflicts). Only the test in finding 1 was run on it.
- **Commit identity.** All 8 commits `8a74076..1bf8317`: author and committer `px2-winder@users.noreply.github.com`.
- **Public repository.** No personal data in the diff. The `cad_export` absolute path the builder notes is a `C:\PX2work` path; it lives in a runtime summary and is not committed.

## Not checked, and why
- **Full suite on the branch and on the merge.** Not run: the verdict is already rework, and a run takes about 45 min. The builder reports 311 passed on `9d41def`; audit 1 ran 232 passed on the first submission. On the merge, only the failing test was run.
- **Bit-identity against the new base `8a74076`.** Not rerun this round. The builder reports new hashes. The rework only adds code paths that run when `calibration` is non-empty, which I read but did not hash.
- **The API refusals (400 on `/api/run`, `/api/cycle`).** Not hit live this round; covered by the builder's `test_api_and_cli_refuse_a_mass_item_the_loader_refuses`, which I read but did not mutate.
- **Mutation runs on the 10 new tests.** Not done. The builder did not do them either.
- **Concurrent calibrated requests on the API's shared engine, and presets other than `frozen_2026_11_29` with calibration.** Not done, same as audit 1.
- **The viewer.** It still shows nothing of calibration (VIS), so there was nothing to screenshot.
- **Convergence (D).** Not applicable: no solver was added.

## Out of scope, does not change the verdict
- O1. Audit-1 O1 and O3 were taken up: the `run --calibration` scorecard prints the input map, and refusals end with exit 2 and a message. Audit-1 O2 (per-check input declarations) and O5 (`data/test_data/` owner) are still open with requests filed.
- O2. With `cam_I_axle` measured, BAL's loader reports the derived `cam_radius_of_gyration` as `measured`. It is computed from two measured values, so the label is arguably right, but it is a derived number. BAL's call; note for BAL-01's audit.
- O3. My probe script crashed at its last step because `CycleModel.timeline()` has no `shapes=` argument. That was my error; the CLI route above covers the same check.
