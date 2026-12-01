# CORE-03 Calibration chain: one measurement updates everything
Branch `task/CORE-03`, 2026-12-01, Winder. First submission: 3 commits on `7ae94b4`. Rework after audit 1:
`origin/main` `8a74076` merged in, then 2 commits (code, report). Rework after audit 2: `origin/main` `3d65bee`
merged in (it holds STR-06 and CORE-02; one import conflict in `core/engine.py`), then code, test, docs, report.
Rework after audit 3: `origin/main` merged in (clean), then one commit that only converts line endings.
Rework 5 (SUP 13:39, after audit 4 PASS: tests failed on main after the merge): `origin/main` `3494fc9` and
`0ff4a53` merged in (both clean). Then 7 commits (`1fa2aec`..`c953182`: code, tests, docs, report) and a
report commit. Then `origin/main` merged in once more at `fe319dc` (clean; TRIG-11 changed `latch_contact`).
On that head the acceptance probe and the docs CLI example give the same numbers to the last digit
(`probe_acc2.txt`, `cal_E_slot2.txt`).

## Answer to SUP 13:39 (rework 5: `tests/test_calibration.py:159` fails on main)
**Cause.** BAL-02 was merged into main after audit 4. It registers `shot_energy` as an engine sim
(`requires = ["draw_force", "latch_contact"]`, `px2_twin/sims/shot_energy/sim.py:90`). Two tests of this
task had pinned the DAG of the day. Reproduced on this branch merged with `origin/main` `3494fc9`:
`pytest tests/test_calibration.py` gave 2 failed, 36 passed.

| Test | Assertion | On main |
|---|---|---|
| `test_reach_map_matches_the_dag` (l.159) | reach of `latch.mu` == {latch_contact} | {latch_contact, shot_energy} |
| `test_measured_friction_..._flips_their_inputs[latch]` (l.137) | sims rerun == {latch_contact}; every reached sim's output changes | shot_energy reruns too, to a bit-identical output |

**Fix in the tests.** Both are this task's own tests and have never been on main; decision logged. They
now state the rule instead of the list of the day. An item reaches its reader and every sim downstream of
it. The test computes that set itself, in one topological pass over each sim's `requires`, independent of
`calibration.descendants`. The fixed negatives stay: slot mu never reaches draw_force, stow or latch;
latch mu never reaches draw_force, carriage, stow or slider_beam. Rerun is not change. Probe on the frozen
preset, latch mu 0.15 -> 0.10: `shot_energy` reruns, but its output is bit-identical because the latched
string x (-183.135 mm) does not move with friction. So the test asserts: the sims that must move do move
(carriage_statics and slider_beam for slot, latch_contact for latch), moved ⊆ reached, and everything
outside the reach is bit-identical. Both tests hold whatever sim a lane adds downstream, so they also hold
with BAL-03's `shot_dynamics`. A scratch merge with `origin/task/BAL-03` found a third test of the same
kind: `test_summary_never_lists_an_item_nothing_consumed` assumed no engine sim declares `shot_energy`.
It now uses the sims that do not declare it (acceptance 6).

**Found while fixing it, and the larger problem.** BAL-02's `ShotEnergySim.run` calls
`load_mass_model(design, cad)` with no overrides and declares no `calibration_namespace`. Probe, before
this rework, on the frozen preset with the full DAG and `shot_energy.cam_mass` 22 g `measured` (probe
value, outputs `simulated`):
- no engine sim reran;
- the energy balance kept the assumed 19.168 g cam (KE 16.488 J at 154 gr, unchanged);
- in the same run, the model outside the engine applied the cam (bow virtual mass 160.57 -> 161.73 g) and
  `summary["calibration"]` listed it as `measured`, consumed.

A measurement was silently ignored by one launch model while another showed it applied. Fixed in CORE's
paths (`core/calibration.py`, `core/engine.py`):

| Change | Why | Test |
|---|---|---|
| `refuse_ignoring_sims`: a run that holds `<pkg>.*` items and an engine sim defined in `px2_twin/sims/<pkg>/` without `calibration_namespace = "<pkg>"` is refused before anything runs | Acceptance 4: "takes effect or raises" | `test_a_sim_that_would_ignore_its_package_items_refuses_the_run`, `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises` |
| `validate_package_items`: the loader validates package items before the run, whether an engine sim or the outside runner consumes them | Once BAL's sim takes the items, the outside runner stands down. Its validation went with it, so a typo would have reached the sim mid-run | `test_package_items_are_validated_before_the_run_when_an_engine_sim_consumes_them` |
| `item_reach`: a namespace reaches the union of every sim declaring it | The last declarer overwrote the others. BAL-03's `shot_dynamics` declares `shot_energy`, so its reach would have lost `shot_energy` | `test_two_sims_declaring_one_namespace_reach_the_union` |
| `check_inputs` lists a calibrated package item on the checks of the engine sims that consume it | So a weighed cam flips on the checks it feeds, as E does | `test_engine_hands_namespace_items_to_the_sim_that_declares_it` (added assertion) |

The engine-side fix is BAL's: `calibration_namespace = "shot_energy"`, `run(..., calibration=None)` and
`load_mass_model(..., overrides=calibration or None)`, three lines. It is requested as
**BAL-1796130933**, together with the "E assumed" / "masses assumed" text hard-coded in the sim's
provenance and check note. `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises` holds
in both states. Today it asserts the refusal, and that a run without `shot_energy` applies the items
outside the engine. After BAL's change it asserts the rerun, the moved output and the
`check_inputs` flip.

**Mutations.** Each was made in a scratch copy and run against the fast tests (`C:\PX2work\run\CORE.scratch\r5\mutate.py`, `mutate_m5.py`):

| Mutation | Caught by |
|---|---|
| M0 none (control) | 5 of 5 pass |
| M1 engine skips `refuse_ignoring_sims` | `test_a_sim_that_would_ignore_...` |
| M2 namespace reach overwritten, not united | `test_two_sims_declaring_one_namespace_...` |
| M3 `check_inputs` drops package items | `test_engine_hands_namespace_items_...` |
| M4 design items reach their reader only | `test_reach_map_matches_the_dag` |
| M5 no validation when a run sim declares the namespace (the old behaviour) | `test_package_items_are_validated_before_the_run_...` |
| M6 `sim_package` finds no package | `test_a_sim_that_would_ignore_...` |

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
entry point, `calibration_items(cal, "<sim>")`, in the shape BAL's loader already takes. An engine sim takes
them by declaring `calibration_namespace`. A run in which an engine sim of the package would ignore them is
refused (rework 5). `px2-twin calibrate` runs the uncalibrated and the calibrated chain side by side, plus
the launch models outside the engine (mass model and virtual mass). No calibration: every result
bit-identical.

Probe values, NOT measurements, on the frozen preset, branch merged with `origin/main` `3494fc9` (STR-06,
CORE-02 and BAL-02 in). All outputs `simulated`. 32 checks. `C:\PX2work\run\CORE.scratch\r5\probe_acc.py`,
`probe_cam_targets.py`:

| Item (probe) | Reruns | Effect (before -> after) |
|---|---|---|
| E 35 assumed -> 33 measured | all 6 sims, all 6 outputs move | peak hook 517.012 -> 487.469 N; trigger pull 17.63 -> 16.67 N; bolt-floor check 12.68 -> 11.95 J; E flips on 31 of 32 checks; 11 values move, all among the 31 |
| slot mu 0.20 -> 0.12 measured | carriage_statics, slider_beam; the 4 others from cache, bit-identical | 9 checks flip (8 sim rows + `hand_force_target`), 6 values move, all among them. With E 33 too (`example_E_slot.json`): hand force 100.9 -> 88.0 N, dowel bending 152.9 -> 132.2 MPa |
| latch mu 0.15 -> 0.10 measured | latch_contact, shot_energy (shot_energy's output bit-identical) | trigger pull 17.63 -> 10.03 N; 13 checks flip (12 latch + `shot_energy_bolt_floor`); 1 value moves |
| cam 19.168 assumed -> 22.0 g measured | full DAG: **refused** before anything runs (BAL-02's energy balance would ignore it; BAL-1796130933). Without shot_energy (`targets`): mass model + virtual mass outside the engine | bow virtual mass at full draw 160.57 -> 161.73 g; `cam_I_axle` 7710.05 -> 8849.21 g mm^2, stays `assumed` (k still estimated) |

In no calibrated run is any check labelled `measured`.

New: `px2_twin/core/calibration.py`, `docs/core/calibration.md`, `docs/core/calibration_examples/`,
`tests/test_calibration.py` (42 tests, 4 added in rework 5). Changed: `core/schema.py` (`CalibrationItem`; `CalibrationData`
gains `items`, `sources`, `extra="forbid"`), `core/engine.py` (`calibration=` on `run` and `sweep`),
`core/registry.py` (`SimModule.calibration_namespace`, default None), `cli.py` (`calibrate`;
`--calibration` on `run` and `cycle`), `api/server.py` (`calibration` in `POST /api/run`).

Noticed and handled: `data/test_data/` (where AGENT_GUIDE puts layer 3) belongs to no lane, so no real
calibration file can be committed yet (request SUP-1796100129). A sweep over a field the calibration sets
would be silently overwritten: now refused. An item under a prefix nothing reads would be silently
ignored: now refused.

## Acceptance
1. **Measured E reruns draw_force and everything downstream and flips provenance assumed -> measured on
   the affected checks (read per SUP 07:15: the input provenance): PASS.** All 6 sims rerun, including
   BAL-02's shot_energy (`cache_hits` all False after a cached base run).
   `check_inputs[...]["limbs_strings.E_GPa"]` goes assumed -> measured on exactly the 31 checks that read E:
   all but `lever_rear_stop_angle`, which is linkage geometry. Peak hook 517.0 -> 487.5 N at E 35 -> 33. No
   check is labelled `measured` after the run (draw_force's brace checks read `simulated` before and after,
   STR-06). `pytest tests/test_calibration.py -k measured_E`;
   `python -m px2_twin.cli calibrate --item limbs_strings.E_GPa=33 --provenance measured --source x`.
2. **Same for slot and latch friction: PASS, with the qualification below.** Each item reruns its reader
   and everything downstream of it, and nothing else:
   - slot mu: carriage_statics and slider_beam;
   - latch mu: latch_contact and shot_energy, which reruns to a bit-identical output.

   Every other sim's output is bit-identical (asserted). The item flips assumed -> measured in
   `check_inputs` of exactly the checks of the reached sims, and is absent from all others:
   - slot: 8 checks, plus `hand_force_target` (a core row computed from carriage_statics);
   - latch: 12 checks, plus `shot_energy_bolt_floor`.

   `pytest tests/test_calibration.py -k friction`. As for E, the flip is in the input-provenance map; a
   simulated check is never relabelled `measured` (SUP 07:15). See "Alternatives".
3. **No calibration file: bit-identical: PASS.** Rework 5, on all 7 presets in `data/presets/`. The
   sha256 of the full TwinResult (timings and cache hits removed) was taken three ways: `git archive` of
   `origin/main` `3494fc9` (BAL-02 in), the branch with `calibration=None`, and the branch with
   `CalibrationData()`. All 21 agree per preset (`C:\PX2work\run\CORE.scratch\r5\ident.py`,
   `id_{base,plain,empty}.json`):
   - asbuilt_2026_11_30 `93980c6e564d6e37`
   - asbuilt_2026_12_01 `d5005e78cffcf175`
   - asbuilt_2026_12_01_gabriel_limits `ea6b99280cada4d3`
   - cad_baseline `3613b3c87a54e1c4`
   - frozen_2026_11_29 `67814101d0af9d61`
   - frozen_cad_nut_z16 `192f8ce826b89e15`
   - trigger_v3_candidate `f500b77dacfae9cc`

   The branch passes ran on the rework-5 code before the merge of `0ff4a53`, which changed only
   `core/drift.py`; the engine does not import it. A second check used the committed script, now over every
   preset: `PYTHONPATH=. python docs/core/check_presets_bit_identical.py <out> [empty]`. It ran on the
   `git archive` of `3494fc9` (plain) and on the branch at `148b90e` (empty `CalibrationData`). The
   full-result sha256 is equal on 7 of 7 presets, e.g. frozen_2026_11_29 `bbf0a06c3c838c61...`
   (`C:\PX2work\run\CORE.scratch\r5\docs_{base,empty}.json`). Repeated with the same script after the last
   merge: `git archive` of `origin/main` `1f30d84` (TRIG-11 in, plain) against the branch at `fe319dc`
   (empty `CalibrationData`). Equal on 7 of 7, e.g. frozen_2026_11_29 `a965f5c01178713a...`
   (`docs_{base2,empty2}.json`). Earlier rounds, kept for the record: sha256 of the
   full result (timings removed), base commit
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
4. **Moving masses reachable from CalibrationData: OPEN for BAL-02's energy balance, PASS for BAL-01's
   models.** Since BAL-02 merged, a launch model runs inside the engine (`shot_energy`). It reads the masses
   without overrides, and CORE cannot change that file (the acceptance line routes it to BAL: request
   **BAL-1796130933**, three lines). Until BAL makes that change, a run that holds a `shot_energy.*` item
   and the `shot_energy` sim is refused before anything runs. That includes every full-DAG door: `run`,
   `cycle`, `calibrate`, the API. The refusal replaces a half-applied measurement, see "Alternatives",
   rework 5. A run without that sim (`targets`) applies the items to BAL-01's models outside the engine,
   as below. When BAL's change lands, the engine reruns the energy balance on a weighed cam with no CORE
   change; `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises` then checks the rerun,
   the moved output and the `check_inputs` flip. The probe sim shows the engine side working today
   (`test_engine_hands_namespace_items_...`, `test_two_sims_declaring_one_namespace_...`).
   BAL-01 path (BAL-01 merged, `8b2e402`): `shot_energy.<item>` keys; `calibration.launch_models`
   reruns `load_mass_model` + `virtual_mass`. Weighed cam + tip assembly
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
6. **Rework 5, full suite on the submitted code: 474 passed, exit 0.** Run as
   `python -m pytest -p no:cacheprovider` on `fe319dc`, this branch merged with `origin/main` `1f30d84`
   (TRIG-11 and everything else on main first, CORE-03 last). Output: "474 passed, 4 warnings in
   1976.18s", 15:01:16 -> 15:34:14 on a loaded Winder (`C:\PX2work\run\CORE.scratch\r5\full_suite2.txt`).
   After `fe319dc` only this report changed.
   The run before it gave 465 of 465 pass, exit 0. It was run as `python -m pytest -q -p no:cacheprovider` on
   `659db1d`, this branch merged with `origin/main` `0ff4a53`: STR-06, CORE-02, BAL-02 and everything else
   on main first, CORE-03 last. 14:23:04 -> 14:44:52 on Winder. The count is 465 dots and
   `--collect-only` collects 465; with `addopts = "-q"` the run is `-qq` and prints no summary line. After
   `659db1d` only `docs/`, the report and one test of this task changed (`c953182`, below).
   `tests/test_calibration.py` on `c953182`: 42 passed.
   **Other order, BAL-03 (`origin/task/BAL-03` `2c23975`, needs_audit, not on main):** scratch merge onto
   this branch, clean. `tests/test_calibration.py` there first gave 1 failed, 41 passed:
   `test_summary_never_lists_an_item_nothing_consumed` passed `eng.sims` and expected nothing to consume
   `shot_energy.*`, but BAL-03's `shot_dynamics` declares that namespace. The test now uses the sims that
   do not declare it (`c953182`) and passes in both orders. Whole file on the BAL-03 merge after the fix:
   **42 passed** (`C:\PX2work\run\CORE.scratch\r5\bal03_testcal.txt`; test file identical to `c953182`,
   `px2_twin/` identical to the branch). BAL-03's own tests call
   `SIM.run` directly, not the engine, so the refusal does not touch them. A full run with mass items on
   that merge is still refused, because BAL-02's `shot_energy` is unchanged there.
   Earlier rounds: full suite `python -m pytest -q` on `d721431` (this branch merged with `origin/main` `3d65bee`, which contains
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
- Rework 5: an engine sim defined in `px2_twin/sims/<pkg>/` reads that package's data (`sim_package`, from
  the module of the sim's class). True of every sim on main and on BAL-03. A sim that reads another
  package's file must declare that namespace; core cannot see the read.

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

Rework 5: a weighed cam in a full run, now that BAL-02's `shot_energy` engine sim reads the masses
without overrides (numbers: probe above, frozen preset, `simulated`):

| Option | What the run shows | Honest | Pick |
|---|---|---|---|
| a. Keep as audited: apply outside the engine, list the item as consumed | Virtual mass 161.73 g with the cam `measured`; the energy balance on the assumed 19.168 g cam (KE 16.488 J at 154 gr) in the same run | no: one launch model silently ignores the measurement | no |
| b. As a, plus a flag naming the engine sim that ignored it | Same numbers, with a note | labelled, but the line says "takes effect or raises"; two inconsistent launch results stay side by side | no |
| c. Refuse the run before anything runs; request BAL's three-line change; a run without `shot_energy` (`targets`) still applies the items outside the engine | `calibration refused: ...` exit 2 / ValueError / HTTP 400; nothing has run | yes | **yes** |
| d. CORE wraps or patches BAL's sim to inject the overrides | Correct numbers | yes, but edits BAL's code path from CORE (the line routes that to BAL) and would be thread-unsafe on the API's shared engine | no |

c costs nothing in practice: no physical measurement is planned yet (North Star section 2). It turns
back into "takes effect" with no CORE change once BAL's change lands.

## What I did not do or check
- No sim code changed (other lanes). The draw_force brace checks that read `measured` with a measured E
  (raised with STR, STR-1796100134) read `simulated` since STR-06, which is on `main` and in this branch.
- Per-check input declarations (to drop E from `draw_strain`): needs the sims; offered to STR.
- `latch_physical_tested` is carried, not applied.
- No real calibration file exists; `data/test_data/` has no owner (SUP-1796100129).
- Not halved-step convergence: this task adds no solver.
- Rework: no mutation run on the 10 new tests (each asserts behaviour the audited commit did not have, so
  they fail on it by construction; not executed against it). Concurrent calibrated requests on the API's
  one shared engine: not tried. The viewer shows nothing of calibration yet (VIS). Rework 5 ran mass
  items on `asbuilt_2026_12_01` (cam 22 g and `cam_I_axle` 9000 g mm^2, probe values, `simulated`). With
  `shot_energy` in the run, full DAG or `targets=["shot_energy"]`, it was refused with an empty cache.
  With `targets=["draw_force"]`, both items were `measured` outside the engine and the bow virtual mass
  at full draw was 161.87 g (`C:\PX2work\run\CORE.scratch\r5\probe_asbuilt_mass.py`).
- `summary["calibration"]["outside_engine"]["shot_energy"]["cad_export"]` is the absolute path BAL's loader
  returns (a `C:\PX2work\...` path, no personal data); it is not made relative here.
- Rework 5:
  - The "takes effect" branch of `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises`
    cannot run until BAL's change lands. The engine side it relies on is covered with probe sims.
  - With `origin/task/BAL-03` only `tests/test_calibration.py` was run on the scratch merge, not the
    full suite (acceptance 6).
  - Winder was slow from about 15:00: four full pytest runs in parallel (this one and three from other
    lanes). The second full suite took 33 min against 22 min for the first. Logged with the helper
    (`event info`). Nothing hung.
  - `sim_package` finds a sim by the package its class is defined in. A sim of another package that
    reads `shot_energy`'s file without declaring the namespace cannot be seen by core.
  - Not done: the CLI `calibrate` line "Launch models (px2_twin/sims/shot_energy, outside the engine
    ...)" was left as is; it is accurate. `docs/core/check_presets_bit_identical.py` still lists five
    presets; the rework-5 identity check used a scratch script over all seven.

## For the next lane
- A calibrated run with mass items now carries the launch models:
  `res.summary["calibration"]["outside_engine"]["shot_energy"]` = `{overrides, replaces, items{value, unit,
  provenance, source}, bow_virtual_mass_full_draw_g, full_draw_mm, bolt_g, cad_export}`, in a run that does
  not include an engine sim of the package.
- **BAL (request BAL-1796130933):** in `ShotEnergySim`, set `calibration_namespace = "shot_energy"`, take
  `run(design, cad, upstream, calibration=None)` and pass `overrides=calibration or None` to
  `load_mass_model`. Until then, every full run with a `shot_energy.*` item is refused. State the labels
  in force in `PROVENANCE` and the bolt-floor note instead of the fixed "E assumed" / "masses assumed":
  with E measured, the note now says "E assumed" while `check_inputs` says `E:measured`.
  `shot_energy` stays in `OUTSIDE_ENGINE_CONSUMERS`: its runner is used only when no sim of the run
  declares the namespace, so nothing needs to be dropped.
- **Any lane adding an engine sim downstream of an existing one:** the calibration reach grows by
  itself; the tests state the rule, not the list.
- VIS: the slot friction force note in the cycle timeline ends `(measured input)` or `(assumed input)`; the
  force's `provenance` stays `simulated`. `POST /api/cycle` accepts `calibration`.
- Calibrated run: `TwinEngine().run(design, cad, calibration=load_calibration(path))`; read
  `res.summary["calibration"]["check_inputs"][check_id]` for input labels (VIS: badge a check whose
  inputs include `assumed`).
- A sim with its own items: `calibration_namespace = "<sim>"`, `run(..., calibration=None)`; keys
  `<sim>.<item>` in the file. A sim defined in package `<pkg>` that holds no namespace makes every run
  with `<pkg>.*` items raise. Several sims may declare one namespace.
- A new design item: one line in `calibration.DESIGN_ITEMS` (request to CORE).
- A new core row (a check not produced by an engine sim, like `hand_force_target`): one line in
  `targets.READS` naming the sims it reads, or every calibrated run raises (`calibration.check_sources`).
