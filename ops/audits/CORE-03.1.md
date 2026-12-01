# Audit CORE-03 #1 — REWORK
Branch `task/CORE-03`, commit `30a19439b9fb3040e4be1e5834aa29abfb69f808`, base `7ae94b434dad`, 2026-12-01. Auditor AUD-M on MSI.
Task type: software (pipeline). All numbers below are `simulated` on probe inputs that are not measurements.

Scripts are in `C:\PX2work\run\AUD-M.scratch\` (`core03_*.py`, `core03_*.json`). `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the root of a clone at the audited commit.

## What it has to do (A.1, my words)
A measured value (limb modulus, slot friction, latch friction, a weighed cam or tip assembly) is entered once, in the third state layer. From then on:
- every simulation whose result depends on it is recomputed with it, and nothing else is;
- every place where the twin states the provenance of that input says what the file says, and nothing that is still a simulated number is called measured;
- a value that does not state its provenance and source is refused, and a value the twin cannot use is refused rather than dropped;
- with no calibration, every result is the same bits as before;
- every simulation reads its items the same way, and that way is written down.

## Assumptions: mine vs the builder's
| Point | Mine, from the code at the base commit | Builder | Difference |
|---|---|---|---|
| Who reads E | `draw_force/sim.py:221` only inside the engine; `string_opt` reads it outside the engine | `read_by=("draw_force",)` | none |
| Who reads slot mu | `carriage_statics/sim.py:50`, and `core/cycle_adapters.py:851` (carriage friction forces of the cycle timeline) | `read_by=("carriage_statics",)`; the item note mentions the cycle contract | the cycle adapter's label was not updated: finding 1 |
| Who reads latch mu | `latch_contact/sim.py:1533` | `read_by=("latch_contact",)` | none |
| DAG | draw_force -> carriage_statics -> slider_beam; draw_force -> stow_kinematics; draw_force + stow_kinematics -> latch_contact | same (`item_reach`) | none |
| "Flips provenance on the affected checks" | The check's stated provenance of the measured input changes; a simulated result must not become `measured` | `validation_level` untouched (only draw_force's two E-tied checks move, by themselves); a per-check input map `summary["calibration"]["check_inputs"]` flips | Accepted. Relabelling a simulated check `measured` would break the provenance rule. The builder states the qualification and the alternatives. See observation O1 |
| Masses "reachable ... takes effect or raises" | wherever a calibration file is accepted | true in `px2-twin calibrate` only | finding 2 |
| BAL-01 merged | `8b2e402` is an ancestor of HEAD | same | none |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A measured slot friction is shown as "assumed input" in the cycle timeline.** `px2_twin/core/cycle_adapters.py:907` hard-codes `"Coulomb friction mu {mu} (assumed input)"`. This task added `--calibration` to `px2-twin cycle` and the doc says the timeline is "of a calibrated run". The value changes, the label does not. This is the timeline the 3D twin draws its force vectors from, and the file is in CORE's lane. No test covers a calibrated cycle. | mu 0.12 entered as `measured`: 26 of 26 friction force notes in a 41-sample timeline read `Coulomb friction mu 0.12 (assumed input)` | `PY -m px2_twin.cli cycle --calibration C:\PX2work\run\AUD-M.scratch\core03_slot.json --n 41 --no-shapes --out cyc.json` then count `Coulomb friction mu 0.12 (assumed input)` in `cyc.json` |
| 2 | **A mass item the loader would refuse is accepted, and reported as applied, everywhere except `calibrate`.** `TwinEngine.run`, `px2-twin run --calibration`, `px2-twin cycle --calibration` and `POST /api/run` only check that the prefix `shot_energy` is in `OUTSIDE_ENGINE_CONSUMERS`. Item name, unit and sign are checked only by BAL's loader, which only `calibration.launch_models` (CLI `calibrate`) calls. The run returns exit 0 / HTTP 200 and lists the item in `summary["calibration"]["items"]` with `provenance: measured`. The acceptance line says a measured value "takes effect or raises", and `docs/core/calibration.md` says "a measurement is never silently ignored". Same for a valid item: a measured `cam_I_axle` given to `run` neither takes effect nor raises. | `shot_energy.cam_masss` (typo) 22.0: accepted, rerun `[]`. `shot_energy.cam_mass` unit `kg`: accepted. `shot_energy.cam_mass` = -5.0 g: accepted. API: status 200. `calibrate` on the same file: `ValueError: override of unknown item 'cam_masss'` | `PY C:\PX2work\run\AUD-M.scratch\core03_probe.py` (lines P1a to P1c); `PY -m px2_twin.cli run --calibration C:\PX2work\run\AUD-M.scratch\core03_typo.json` (exit 0); `PY C:\PX2work\run\AUD-M.scratch\core03_api.py` (line "typo mass 200") |
| 3 | **The same item given twice with the same value and different provenance is accepted.** `resolved_items` compares `value` only (`calibration.py:134`); its docstring says "different content" is refused. The long form wins silently, with its source. The direction is the safe one (the short form is always `measured`, so the label can only go down), but a file that contradicts itself about what was measured should be refused like one with two values. | `measured_E_GPa=33.0` with a source, plus `items["limbs_strings.E_GPa"] = 33.0 assumed`: accepted, E applied as `assumed` | `PY C:\PX2work\run\AUD-M.scratch\core03_probe.py` (line P2) |

What a fix needs, as I see it (the lane decides how):
1. The note and the provenance of the carriage friction forces take the label in force of `plates_sliders.mu` (the calibrated result carries it in `summary["calibration"]`), with a test on a calibrated cycle.
2. The engine validates `<sim>.<item>` items for outside-engine consumers before running (for shot_energy: call the loader, or a validator BAL exposes by request), or refuses them in `run`/`cycle`/API with a message pointing to `calibrate`. The summary must not list as applied an item nothing consumed in that run.
3. Compare provenance as well as value.

## Checked and fine
- **No calibration is bit-identical.** sha256 of the full result, timings removed, base commit (`git archive 7ae94b4`) against branch with `calibration=None` and with `CalibrationData()`: equal on all five presets, and equal to the report's values (cad_baseline `264dfe107e6abb1c`, frozen_2026_11_29 `88186bfc6677b9ed`, frozen_cad_nut_z16 `42b46c08ce3ed894`, asbuilt_2026_11_30 `d32c177df7ce056b`, trigger_v3_candidate `f03b7e3058a06274`). `core03_ident.py plain|none|empty`.
- **E reruns the chain.** E 35 -> 33: peak hook 517.012 -> 487.469 N, ratio 0.942857 = 33/35 (limiting case: force linear in E, holds to 1e-15). Stored energy 19.762 -> 18.633 J. Brace tension 18.7 -> 17.6 N, hand force 100.9 -> 95.2 N, trigger pull 17.7 -> 16.7 N: match the report. `draw_brace_tension` and `draw_brace_cable_tension` go `assumed -> measured`, no other label moves.
- **Limiting case, E measured at the preset value (35):** only draw_force reruns, all five sim outputs equal the base, no check value changes, the two E-tied labels flip.
- **Slot mu 0.20 -> 0.12:** reruns exactly carriage_statics and slider_beam; hand force 100.9 -> 93.4 N, dowel bending 152.9 -> 140.2 MPa; 8 of 28 checks list the item `measured`. **Latch mu 0.15 -> 0.10:** reruns exactly latch_contact; trigger pull 17.7 -> 10.1 N; 12 of 28. Match the report.
- **Refusals.** No provenance: 422 at the API, ValidationError in Python, exit 2 at the CLI. Short form without a source: 400 / ValueError. A prefix nothing reads (`string_opt.foo`): refused. Check ids are unique (28 of 28), so the per-check map does not collide.
- **Example run** `px2-twin calibrate --file docs/core/calibration_examples/example_E_cam.json`: output matches the doc (virtual mass 160.57 -> 161.73 g, cam_mass 19.168 assumed -> 22.0 measured, cam_I_axle stays assumed). Text output, no image to open.
- **Tests fail when the feature is broken.** Six mutations in a scratch copy (provenance not written; value not written; sim items left out of the cache key; unread items not refused; input map ignores the calibration; short form without source accepted): all six caught by `tests/test_calibration.py`. `core03_mutate.py`.
- **Full suite** `PY -m pytest -q` at the audited commit on MSI: 232 passed, exit 0.
- **Gaming (F).** The diff touches no existing test, threshold, check definition or tolerance band; one new test file. No sim code changed; nothing under `px2_twin/sims/shot_energy/`. No frozen file touched.
- **Public repository.** Commit author and committer are `px2-winder@users.noreply.github.com` on all three commits. The example file is marked EXAMPLE and holds no personal data.
- **Entry point documented** in `docs/core/calibration.md` with a worked example; the report answers BAL in two lines and names the file.

## Not checked, and why
- The web viewer: nothing in it shows calibration yet (the report hands that to VIS), so there was nothing to look at or screenshot.
- BAL-01's loader beyond the three behaviours the tests exercise (weighed cam and tip assembly, measured `cam_I_axle`, unknown item or wrong unit): it has its own audit. I did not try a measured `cam_mass` together with a measured `cam_I_axle` that disagree.
- `calibration_namespace` on a real engine simulation: none declares one; only the probe sim in the tests does.
- Convergence (D): the task adds no solver.
- Presets other than `frozen_2026_11_29` with a calibration applied; they were run uncalibrated only.
- `TwinEngine.sweep(..., calibration=)` beyond the builder's refusal test.
- Concurrent calibrated requests on the API's single shared engine.
- The requests the report says it filed (SUP-1796100129, STR-1796100134, BAL-1796100137): not looked up.

## Out of scope, does not change the verdict
- O1. In `px2-twin run --calibration` the scorecard lines still end in `[simulated]` with no input label; the flip is visible only in the summary JSON and in `calibrate`. For Gabriel "one measurement changes the provenance labels" will be judged in the viewer, so VIS should badge from `check_inputs` soon.
- O2. `check_inputs` is per simulation: `draw_strain` ("independent of E") and the four stow checks list E as an input. Disclosed by the builder; needs per-check input declarations from the sims.
- O3. `px2-twin calibrate` with a bad mass item ends in a Python traceback, not a message and exit 2.
- O4. draw_force labels two simulated brace tensions `measured` when E is measured (existing convention, the builder raised it with STR). I agree it should be looked at.
- O5. `data/test_data/` does not exist and has no owner, so no real calibration file can be committed yet (builder's request to SUP).
- MSI was slow while the full suite ran next to a second engine job: the suite and a ten-run identity check each took more than 10 minutes.
