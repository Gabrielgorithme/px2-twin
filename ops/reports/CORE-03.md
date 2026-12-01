# CORE-03 Calibration chain: one measurement updates everything
Branch `task/CORE-03`, 2026-12-01, Winder. First submission: 3 commits on `7ae94b4`. Rework after audit 1:
`origin/main` `8a74076` merged in, then 2 commits (code, report). Rework after audit 2: `origin/main` `3d65bee`
merged in (it holds STR-06 and CORE-02; one import conflict in `core/engine.py`), then code, test, docs, report.
Rework after audit 3: `origin/main` merged in (clean), then one commit that only converts line endings.

## Answer to audit CORE-03.3
| # | Finding | Fix | Shows it |
|---|---|---|---|
| 1 | engine.py and targets.py rewritten LF -> CRLF; the 4 new files CRLF | All six files converted to LF (`sed -i 's/\r$//'`), no other byte changed. | `git -c core.autocrlf=false diff --stat 3d65bee HEAD -- px2_twin/core/engine.py px2_twin/core/targets.py` = 74 and 9 lines, equal to the `--ignore-cr-at-eol` stat. `git diff --name-only origin/main HEAD \| xargs git ls-files --eol`: 13 of 13 files `i/lf`. |
| - | Suite after the fix | Branch with `origin/main` `7795a01` merged in (STR-06, CORE-02, CORE-19 and TRIG-16 all in): full suite 403 passed, exit 0; `tests/test_calibration.py` 38 passed. | `python -m pytest -q` |
| O2 | A lane adding a core row must add a `targets.READS` line | One line in `docs/core/calibration.md`, section on check provenance, and in "For the next lane" below. | - |


## Answer to audit CORE-03.2
Both findings held and are fixed.

| # | Finding | Fix | Shows it |
|---|---|---|---|
| 1 | The E test pinned draw_force's `validation_level` to assumed -> measured and failed in the STR-06 merge order | `test_measured_E_flips_provenance_on_affected_checks` now asserts only what CORE owns: `check_inputs` E assumed -> measured on exactly the checks that read E (every check except `lever_rear_stop_angle`, 30 of 31), no slot or latch label moved, peak hook 517.0 -> 487.5 N, every check whose value moves is among them, and **no check reads `measured`** after the calibrated run. No `validation_level` of another lane is pinned. Report acceptance 1 and `docs/core/calibration.md` section "Provenance of checks" rewritten to match | `pytest tests/test_calibration.py -k measured_E` on the branch, which now contains STR-06 (see 2) |
| 2 | No merge order, no suite result on the merge | STR-06 was merged into `main` (`211ff31`) before this rework, so merging `origin/main` `3d65bee` puts this branch on top of STR-06: that is the merge order tested (STR-06 first, CORE-03 second). The other order no longer exists on `main`. Full suite on that merge: see acceptance 6 | `git log --oneline 211ff31 -1`; `git merge-base --is-ancestor 63f8eb9 HEAD` |

Found while merging (CORE-02 came in with `origin/main`): CORE-02 appends core rows (`hand_force_target`,
`limb_strain_target`, `lever_rear_stop_angle`) with `sim="core_targets"`, which is not an engine sim, so their
input map was silently empty in a calibrated run although `hand_force_target` moves with slot mu (100.93 ->
88.05 N with the example file, WARN -> PASS). Fixed in CORE's paths: `core/targets.py` declares `READS` (the
sims each row is computed from) and `calibration.check_sources` uses it; a row of unknown origin raises instead
of getting an empty map. Test: `test_core_rows_take_the_inputs_of_the_sims_they_read`; the friction test now
also requires every check whose value moves to read the item.

## Answer to audit CORE-03.1
All three findings held and are fixed. Probe values are not measurements; outputs are `simulated`.

| # | Finding | Fix | After | Shows it |
|---|---|---|---|---|
| 1 | Measured slot mu shown as "assumed input" in the cycle timeline | `CycleModel.from_result` reads the label in force from `summary["calibration"]["items"]`; the note of the slot friction forces uses it. Force provenance stays `simulated` | mu 0.12 `measured`, 41-sample timeline: 26 of 26 friction notes read `Coulomb friction mu 0.12 (measured input)`, 0 read `(assumed input)`. Uncalibrated and what-if (`assumed`) runs still read `(assumed input)` | `python -m px2_twin.cli cycle --calibration <slot.json> --n 41 --no-shapes --out cyc.json`; `pytest tests/test_calibration.py -k cycle_timeline` |
| 2 | A mass item the loader would refuse was accepted and reported as applied everywhere except `calibrate`; a valid one took no effect in `run` | The rule moved into the engine. Before any sim runs, `shot_energy.*` items go through BAL's `load_mass_model` (unknown name, unit, sign, shape, disagreeing derived pair raise). After the DAG the launch models are rerun with the items; result in `summary["calibration"]["outside_engine"]["shot_energy"]`. The summary lists a `<sim>.<item>` only if something consumed it, else raises | `cam_masss` 22.0, `cam_mass` in `kg`, `cam_mass` -5.0, scalar `cam_com_local`: `ValueError` from `TwinEngine.run` and `sweep` with an empty cache (nothing ran); `px2-twin run`, `cycle`, `calibrate`: exit 2, `calibration refused: override of unknown item 'cam_masss'`; `POST /api/run` and `/api/cycle`: 400. Valid `cam_mass` 22.0 + `cam_I_axle` 9000 in a plain `run`: both `measured` in the result, virtual mass equals `launch_models` called directly and is above the uncalibrated value | `pytest tests/test_calibration.py -k "refuses or applies_mass or never_lists"` |
| 3 | Same item twice, same value, different provenance accepted | `resolved_items` compares value, provenance and source | `measured_E_GPa=33.0` + `items[E]=33.0 assumed`: `ValueError ... given twice ... provenance 'measured' against 'assumed'`; different source: refused; identical: accepted | `pytest tests/test_calibration.py -k twice` |

Also taken from the audit's out-of-scope list, being small and in CORE's paths: O1, `px2-twin run --calibration`
prints each check's input map after its label (`[simulated] inputs {E:measured,slot_mu:measured}`); O3, a refused
file or item ends `run`, `cycle` and `calibrate` with a one-line message and exit 2, no traceback. `POST /api/cycle`
now takes `calibration` (the CLI had it, the API did not). O2, O4, O5 are unchanged: they need the sims (STR) or a
path owner (SUP); requests already filed.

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
all outputs `simulated`. Rerun after merging `origin/main` `8a74076` (latch_contact changed there: the
uncalibrated trigger pull is 17.6 N, it was 17.7 N on the first submission's base):

| Item (example) | Reruns | Effect (before -> after) |
|---|---|---|
| E 35 assumed -> 33 measured | all 5 sims | peak brace tension 18.7 -> 17.6 N, label assumed -> measured; peak hook 517.012 -> 487.469 N; hand force 100.9 -> 95.2 N; trigger pull 17.6 -> 16.7 N |
| slot mu 0.20 -> 0.12 measured | carriage_statics, slider_beam (3 others from cache, bit-identical) | hand force 100.9 -> 93.4 N, dowel bending 152.9 -> 140.2 MPa |
| latch mu 0.15 -> 0.10 measured | latch_contact only | trigger pull 17.6 -> 10.0 N |
| cam 19.17 assumed -> 22.0 g measured | mass model + virtual mass | bow virtual mass at full draw 160.57 -> 161.73 g (with E 33); cam_I_axle stays assumed (k still estimated) |

New: `px2_twin/core/calibration.py`, `docs/core/calibration.md`, `docs/core/calibration_examples/`,
`tests/test_calibration.py` (37 tests, 10 added in the rework). Changed: `core/schema.py` (`CalibrationItem`; `CalibrationData`
gains `items`, `sources`, `extra="forbid"`), `core/engine.py` (`calibration=` on `run` and `sweep`),
`core/registry.py` (`SimModule.calibration_namespace`, default None), `cli.py` (`calibrate`;
`--calibration` on `run` and `cycle`), `api/server.py` (`calibration` in `POST /api/run`).

Noticed and handled: `data/test_data/` (where AGENT_GUIDE puts layer 3) belongs to no lane, so no real
calibration file can be committed yet (request SUP-1796100129). A sweep over a field the calibration sets
would be silently overwritten: now refused. An item under a prefix nothing reads would be silently
ignored: now refused.

## Acceptance
1. **Measured E reruns draw_force and everything downstream and flips provenance assumed -> measured on
   the affected checks (read per SUP 07:15: the input provenance): PASS.** All 5 sims rerun (`cache_hits` all
   False after a cached base run); `check_inputs[...]["limbs_strings.E_GPa"]` assumed -> measured on exactly
   the 30 checks that read E (all but `lever_rear_stop_angle`, linkage geometry); peak hook 517.0 -> 487.5 N
   at E 35 -> 33; no check is labelled `measured` after the run (draw_force's brace checks read `simulated`
   before and after, STR-06). `pytest tests/test_calibration.py -k measured_E`;
   `python -m px2_twin.cli calibrate --item limbs_strings.E_GPa=33 --provenance measured --source x`.
2. **Same for slot and latch friction: PASS, with the qualification below.** Slot mu reruns exactly
   carriage_statics + slider_beam, latch mu exactly latch_contact; every other sim's output is
   bit-identical (asserted); the item flips assumed -> measured in `check_inputs` of exactly the checks of
   the reached sims (8 for slot, 12 for latch), plus `hand_force_target` for slot (a core row computed from
   carriage_statics), and is absent from all others.
   `pytest tests/test_calibration.py -k friction`. As for E, the flip is in the input-provenance map; a
   simulated check is never relabelled `measured` (SUP 07:15). See "Alternatives".
3. **No calibration file: bit-identical: PASS.** sha256 of the full result (timings removed), base commit
   `7ae94b4` (`docs/core/check_presets_bit_identical.py` on a `git archive`) vs branch with
   `calibration=None` and `calibration=CalibrationData()`, all equal:
   cad_baseline `264dfe107e6abb1c`, frozen_2026_11_29 `88186bfc6677b9ed`, frozen_cad_nut_z16
   `42b46c08ce3ed894`, asbuilt_2026_11_30 `d32c177df7ce056b`, trigger_v3_candidate `f03b7e3058a06274`.
   Test: `test_no_calibration_is_bit_identical`. No existing test touched.
   Rework: `origin/main` moved (other lanes' sims merged), so the comparison was redone, `git archive`
   of `origin/main` `8a74076` against the branch after the rework commit, same script, all equal:
   cad_baseline `9652955e448ccf07`, frozen_2026_11_29 `00592e67ff419ee3`, frozen_cad_nut_z16
   `fc88e77aabe77d95`, asbuilt_2026_11_30 `3ac87b157a655091`, trigger_v3_candidate `e342efdef9988a1e`.
   Rework 2: redone against `git archive` of `origin/main` `3d65bee` (STR-06 and CORE-02 in), branch at
   `d721431`, same script, all five full-result sha256 equal: cad_baseline `dbe32f7ef3bcca8e`,
   frozen_2026_11_29 `20c5bcdde6efa244`, frozen_cad_nut_z16 `a27b2429934a428e`, asbuilt_2026_11_30
   `d2e9044f08e339fc`, trigger_v3_candidate `09c78b148e2964ec`.
   The uncalibrated cycle timeline is unchanged too (the friction note still reads `(assumed input)`;
   `tests/test_cycle_contract.py` untouched and passing).
4. **Moving masses reachable from CalibrationData through BAL-01's override path: PASS** (BAL-01 merged,
   `8b2e402`). `shot_energy.<item>` keys; `calibration.launch_models` reruns `load_mass_model` +
   `virtual_mass`, the launch models that exist (no shot_energy SimModule yet). Weighed cam + tip assembly
   -> both `measured`, `tip_rest_mass` measured (44.0 g), `cam_I_axle` stays assumed. No provenance ->
   refused at load (pydantic, no default). Measured `cam_I_axle` 9000 g mm^2 takes effect (virtual mass
   up). Unknown item / wrong unit -> raises (BAL's loader). `pytest tests/test_calibration.py -k "cam or
   derived or mass"`. Nothing under `px2_twin/sims/shot_energy/` changed.
   Rework (audit finding 2): the above is now true at every door, not only in `calibrate`:
   `TwinEngine.run`/`sweep`, `px2-twin run`/`cycle`, `POST /api/run` and `/api/cycle` validate the
   items with the loader before running and rerun the launch models after
   (`summary["calibration"]["outside_engine"]["shot_energy"]`).
5. **One entry point, the same for every simulation, documented with a worked example: PASS.**
   `docs/core/calibration.md`, section "The entry point". Answer to BAL in two lines:
   *Read items with `px2_twin.core.calibration.calibration_items(cal, "shot_energy")`; it returns
   `{item: {value, provenance, source[, unit]}}`, the exact shape `load_mass_model(overrides=...)` takes, so
   the loader needs no change. File to read: `docs/core/calibration.md`.* (Also sent as request
   BAL-1796100137.)
6. Full suite `python -m pytest -q` on `d721431` (this branch merged with `origin/main` `3d65bee`, which contains
   STR-06 `211ff31`: merge order STR-06 first, then CORE-03; the only order left now that STR-06 is on main):
   **380 passed**, no F/E/skip (dots counted in the -q output), exit 0, 09:29:58 -> 09:58:02 on Winder.
   `tests/test_calibration.py` alone: 38 passed, exit 0. Only this report changed after `d721431`.
   (Audit-2 round: 311 passed on `9d41def`, before the merge.)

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

Rework, audit finding 2 (a mass item in `run`, `cycle`, API):

| Option | A bad item | A good item in a plain run | Pick |
|---|---|---|---|
| a. Refuse every `shot_energy.*` item outside `calibrate`, message points to `calibrate` | raises | raises: one file holding E and a weighed cam could not be given to `run`, `cycle` or the API | no |
| b. Validate with the loader, list the item, do not run the launch models | raises | listed, not consumed: the audit's objection stands | no |
| c. Engine validates with the loader before the DAG and reruns the launch models after it (2 loader calls + virtual mass, about 0.3 s against about 60 s for the chain on Winder) | raises, nothing has run | takes effect, result in the summary | **yes** |

## What I did not do or check
- No sim code changed (other lanes). The draw_force brace checks that read `measured` with a measured E
  (raised with STR, STR-1796100134) read `simulated` since STR-06, which is on `main` and in this branch.
- Per-check input declarations (to drop E from `draw_strain`): needs the sims; offered to STR.
- `latch_physical_tested` is carried, not applied.
- No real calibration file exists; `data/test_data/` has no owner (SUP-1796100129).
- Not halved-step convergence: this task adds no solver.
- Rework: no mutation run on the 10 new tests (each asserts behaviour the audited commit did not have, so
  they fail on it by construction; not executed against it). Concurrent calibrated requests on the API's
  one shared engine: not tried. A calibrated run with `shot_energy.*` items on presets other than
  `frozen_2026_11_29`: not run. The viewer shows nothing of calibration yet (VIS).
- `summary["calibration"]["outside_engine"]["shot_energy"]["cad_export"]` is the absolute path BAL's loader
  returns (a `C:\PX2work\...` path, no personal data); it is not made relative here.

## For the next lane
- A calibrated run with mass items now carries the launch models:
  `res.summary["calibration"]["outside_engine"]["shot_energy"]` = `{overrides, replaces, items{value, unit,
  provenance, source}, bow_virtual_mass_full_draw_g, full_draw_mm, bolt_g, cad_export}`. BAL: when
  shot_energy becomes a SimModule with `calibration_namespace = "shot_energy"`, the engine sim takes
  precedence at once; then ask CORE to drop the package from `OUTSIDE_ENGINE_CONSUMERS`.
- VIS: the slot friction force note in the cycle timeline ends `(measured input)` or `(assumed input)`; the
  force's `provenance` stays `simulated`. `POST /api/cycle` accepts `calibration`.
- Calibrated run: `TwinEngine().run(design, cad, calibration=load_calibration(path))`; read
  `res.summary["calibration"]["check_inputs"][check_id]` for input labels (VIS: badge a check whose
  inputs include `assumed`).
- A sim with its own items: `calibration_namespace = "<sim>"`, `run(..., calibration=None)`; keys
  `<sim>.<item>` in the file. BAL: when shot_energy gets a SimModule, tell CORE to drop it from
  `OUTSIDE_ENGINE_CONSUMERS`.
- A new design item: one line in `calibration.DESIGN_ITEMS` (request to CORE).
- A new core row (a check not produced by an engine sim, like `hand_force_target`): one line in
  `targets.READS` naming the sims it reads, or every calibrated run raises (`calibration.check_sources`).
