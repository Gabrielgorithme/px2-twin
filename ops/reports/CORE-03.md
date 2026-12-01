# CORE-03 Calibration chain: one measurement updates everything
Branch `task/CORE-03`, 3 commits on top of `7ae94b4`, 2026-12-01. Winder.

## Result
`CalibrationData` is now applied by the engine. A file (or `--item`) of values, each with mandatory
`provenance` and `source`, goes in; `TwinEngine.run(..., calibration=cal)` writes the design items into a
copy of the design (E also sets `E_provenance`), the content-hash cache reruns exactly the simulations
whose inputs changed plus their descendants, and `summary["calibration"]` records the items applied, the
preset values they replace, the simulations reached, and per check the provenance of every upstream item.
Simulation-owned items (`<sim>.<item>`, today the BAL-01 moving masses) reach their consumer through one
entry point, `calibration_items(cal, "<sim>")`, in the shape BAL's loader already takes.
`px2-twin calibrate` runs the uncalibrated and the calibrated chain side by side, plus the launch models
(mass model and virtual mass). No calibration: every result bit-identical.

Example values, NOT measurements (`docs/core/calibration_examples/example_E_cam.json`), frozen preset,
all outputs `simulated`:

| Item (example) | Reruns | Effect (before -> after) |
|---|---|---|
| E 35 assumed -> 33 measured | all 5 sims | peak brace tension 18.7 -> 17.6 N, label assumed -> measured; hand force 100.9 -> 95.2 N; trigger pull 17.7 -> 16.7 N |
| slot mu 0.20 -> 0.12 measured | carriage_statics, slider_beam (3 others from cache, bit-identical) | hand force 100.9 -> 93.4 N, dowel bending 152.9 -> 140.2 MPa |
| latch mu 0.15 -> 0.10 measured | latch_contact only | trigger pull 17.7 -> 10.1 N |
| cam 19.17 assumed -> 22.0 g measured | mass model + virtual mass | bow virtual mass at full draw 160.57 -> 161.73 g (with E 33); cam_I_axle stays assumed (k still estimated) |

New: `px2_twin/core/calibration.py`, `docs/core/calibration.md`, `docs/core/calibration_examples/`,
`tests/test_calibration.py` (27 tests). Changed: `core/schema.py` (`CalibrationItem`; `CalibrationData`
gains `items`, `sources`, `extra="forbid"`), `core/engine.py` (`calibration=` on `run` and `sweep`),
`core/registry.py` (`SimModule.calibration_namespace`, default None), `cli.py` (`calibrate`;
`--calibration` on `run` and `cycle`), `api/server.py` (`calibration` in `POST /api/run`).

Noticed and handled: `data/test_data/` (where AGENT_GUIDE puts layer 3) belongs to no lane, so no real
calibration file can be committed yet (request SUP-1796100129). A sweep over a field the calibration sets
would be silently overwritten: now refused. An item under a prefix nothing reads would be silently
ignored: now refused.

## Acceptance
1. **Measured E reruns draw_force and everything downstream and flips provenance assumed -> measured on
   the affected checks: PASS.** All 5 sims rerun (`cache_hits` all False after a cached base run);
   `draw_brace_tension`, `draw_brace_cable_tension` `validation_level` assumed -> measured (the two checks
   draw_force ties to `E_provenance`; no other label moves); `check_inputs[...]["limbs_strings.E_GPa"]`
   assumed -> measured on all 28 checks. `pytest tests/test_calibration.py -k measured_E`;
   `python -m px2_twin.cli calibrate --item limbs_strings.E_GPa=33 --provenance measured --source x`.
2. **Same for slot and latch friction: PASS, with the qualification below.** Slot mu reruns exactly
   carriage_statics + slider_beam, latch mu exactly latch_contact; every other sim's output is
   bit-identical (asserted); the item flips assumed -> measured in `check_inputs` of exactly the checks of
   the reached sims (8 for slot, 12 for latch) and is absent from all others.
   `pytest tests/test_calibration.py -k friction`. Qualification: no simulation ties a check's
   `validation_level` to friction (there is no `mu_provenance` in the DesignSpec, and those checks are
   labelled `simulated`), so for friction the flip is in the input-provenance map, not in
   `validation_level`. Making `validation_level` move would have meant either adding a field to the
   DesignSpec (changes the uncalibrated result dump, against acceptance 3) or relabelling simulated checks
   `measured` (false). See "Alternatives".
3. **No calibration file: bit-identical: PASS.** sha256 of the full result (timings removed), base commit
   `7ae94b4` (`docs/core/check_presets_bit_identical.py` on a `git archive`) vs branch with
   `calibration=None` and `calibration=CalibrationData()`, all equal:
   cad_baseline `264dfe107e6abb1c`, frozen_2026_11_29 `88186bfc6677b9ed`, frozen_cad_nut_z16
   `42b46c08ce3ed894`, asbuilt_2026_11_30 `d32c177df7ce056b`, trigger_v3_candidate `f03b7e3058a06274`.
   Test: `test_no_calibration_is_bit_identical`. No existing test touched.
4. **Moving masses reachable from CalibrationData through BAL-01's override path: PASS** (BAL-01 merged,
   `8b2e402`). `shot_energy.<item>` keys; `calibration.launch_models` reruns `load_mass_model` +
   `virtual_mass`, the launch models that exist (no shot_energy SimModule yet). Weighed cam + tip assembly
   -> both `measured`, `tip_rest_mass` measured (44.0 g), `cam_I_axle` stays assumed. No provenance ->
   refused at load (pydantic, no default). Measured `cam_I_axle` 9000 g mm^2 takes effect (virtual mass
   up). Unknown item / wrong unit -> raises (BAL's loader). `pytest tests/test_calibration.py -k "cam or
   derived or mass"`. Nothing under `px2_twin/sims/shot_energy/` changed.
5. **One entry point, the same for every simulation, documented with a worked example: PASS.**
   `docs/core/calibration.md`, section "The entry point". Answer to BAL in two lines:
   *Read items with `px2_twin.core.calibration.calibration_items(cal, "shot_energy")`; it returns
   `{item: {value, provenance, source[, unit]}}`, the exact shape `load_mass_model(overrides=...)` takes, so
   the loader needs no change. File to read: `docs/core/calibration.md`.* (Also sent as request
   BAL-1796100137.)
6. Full suite `python -m pytest -q` on the branch (commit before the report): all tests pass, no F/E, 11 min 19 s on Winder (other lanes running; logged as an event).

## Assumptions
- Uncalibrated slot and latch mu are reported `assumed` in the input map (preset values from the handoff;
  the DesignSpec carries no label for them). E's uncalibrated label is read from `E_provenance`.
- Accepted ranges: 0 < E < 1000 GPa, 0 <= mu < 1 (sanity, not engineering limits).
- Reach is per simulation through the DAG (reader + descendants): a superset per check. `draw_strain` and
  the stow checks list E though their values do not move with it.
- All numbers in this report: example inputs (not measurements) through `simulated` models.

## Alternatives considered
| Option for "flip provenance" on friction | Bit-identical uncalibrated | Truthful | Pick |
|---|---|---|---|
| a. Add `mu_provenance` fields to DesignSpec, sims label checks with them | no (design dump gains keys) and needs STR/TRIG code | yes | no |
| b. Post-pass relabels affected checks `measured` | yes | no: simulated numbers shown as measured | no |
| c. Separate per-check input-provenance map in `summary["calibration"]`, sims' own labels untouched | yes | yes | **yes** |

## What I did not do or check
- No sim code changed (other lanes). draw_force's two E-labelled checks read `measured` on a simulated
  force when E is measured: pre-existing convention, raised with STR (STR-1796100134).
- Per-check input declarations (to drop E from `draw_strain`): needs the sims; offered to STR.
- `latch_physical_tested` is carried, not applied.
- No real calibration file exists; `data/test_data/` has no owner (SUP-1796100129).
- The full suite ran once, before the report commit (report-only change after it); the calibration tests
  alone take ~60 s. Not halved-step convergence: this task adds no solver.

## For the next lane
- Calibrated run: `TwinEngine().run(design, cad, calibration=load_calibration(path))`; read
  `res.summary["calibration"]["check_inputs"][check_id]` for input labels (VIS: badge a check whose
  inputs include `assumed`).
- A sim with its own items: `calibration_namespace = "<sim>"`, `run(..., calibration=None)`; keys
  `<sim>.<item>` in the file. BAL: when shot_energy gets a SimModule, tell CORE to drop it from
  `OUTSIDE_ENGINE_CONSUMERS`.
- A new design item: one line in `calibration.DESIGN_ITEMS` (request to CORE).
