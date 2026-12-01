# Calibration chain (CORE-03)

One measurement updates everything. A measured value enters the twin once, in a `CalibrationData`
file; the engine reruns every simulation that depends on it and reports, for every check, the
provenance of the inputs it rests on. Code: `px2_twin/core/calibration.py`. Tests:
`tests/test_calibration.py`.

## Answer to BAL (request CORE-1796088856)

A simulation reads its calibration items through one call, `calibration_items(cal, "<sim>")` in
`px2_twin/core/calibration.py`; it returns `{item: {"value", "provenance", "source"[, "unit"]}}`,
exactly the shape `load_mass_model(..., overrides=...)` already takes, so the loader needs no change.
Read this file, section "The entry point".

Since BAL-02 the launch models also run inside the engine. A sim of `px2_twin/sims/shot_energy/`
takes the items by declaring `calibration_namespace = "shot_energy"`; until it does, a run holding
mass items and that sim is refused (section "A sim that reads a package's items"; request
BAL-1796130933).

## The file

JSON, model `CalibrationData` (`px2_twin/core/schema.py`). Real files go in `data/test_data/`
(`px2-twin calibrate --file <name>` looks there); `docs/core/calibration_examples/` holds format
examples whose numbers are **not** measurements.

```json
{
  "notes": "free text",
  "items": {
    "limbs_strings.E_GPa":  {"value": 33.0, "provenance": "measured", "source": "hang test #33, ...", "unit": "GPa"},
    "plates_sliders.mu":    {"value": 0.12, "provenance": "measured", "source": "incline test, ..."},
    "shot_energy.cam_mass": {"value": 22.0, "provenance": "measured", "source": "LeftCam weighed, ...", "unit": "g"}
  }
}
```

Every item states `provenance` (`assumed`, `simulated`, `measured`) and a non-blank `source`. There is
no default: an item without them is refused at load time, never labelled `measured`. A what-if value
is entered as `assumed` and stays `assumed`.

The original short form is still accepted: `measured_E_GPa`, `measured_slot_mu`, `measured_latch_mu`.
The field name states the provenance (`measured`); the source is required in
`"sources": {"measured_E_GPa": "..."}`. Giving the same item in both forms is refused unless the two
agree on value, provenance and source (a short field next to an `assumed` item of the same value is a
file that contradicts itself about what was measured). `latch_physical_tested` is copied into `summary["calibration"]` of a calibrated run and not
applied: no simulation reads it (the `latch_physical_validation` check stays `pending`), and alone it
does not make a file non-empty.

### Items

Design items, applied by the engine to a copy of the DesignSpec before the run (no simulation code
involved):

| Key | Unit | Short form | Read by | Reaches (DAG of main, 2026-12-01) | Accepted |
|---|---|---|---|---|---|
| `limbs_strings.E_GPa` | GPa | `measured_E_GPa` | draw_force | all six sims | 0 < E < 1000 |
| `plates_sliders.mu` | - | `measured_slot_mu` | carriage_statics | carriage_statics, slider_beam | 0 <= mu < 1 |
| `latch.mu` | - | `measured_latch_mu` | latch_contact | latch_contact, shot_energy | 0 <= mu < 1 |

`limbs_strings.E_GPa` also sets `limbs_strings.E_provenance` to the item's provenance. "Reaches" is the
item's reader plus every simulation downstream of it in the DAG (`item_reach`), so it grows when a lane
adds a simulation downstream: BAL-02's `shot_energy` (requires draw_force and latch_contact) joined the
reach of E and latch mu on 2026-12-01. The tests state the rule, not the list of the day:
`test_reach_map_matches_the_dag` computes the downstream set independently from each sim's `requires`,
and `test_measured_friction_reruns_exactly_its_sims_and_flips_their_inputs` checks against the engine
that a friction item reruns exactly its reach and that every other simulation's output stays
bit-identical. Rerun is not change: on latch mu 0.15 -> 0.10 (probe), `shot_energy` reruns to a
bit-identical output, because it reads latch_contact's latched string x (-183.135 mm), which friction
does not move. Other design fields are not calibration items (refused); one is added by a line in
`DESIGN_ITEMS`.

Simulation items, `<sim>.<item>`: inputs a simulation package keeps in its own data file. Core checks
that the package exists, that the value is a finite number or list of numbers, and that provenance and
source are there; the simulation checks the item name and unit. Today: `shot_energy.*`, the moving
masses of `px2_twin/sims/shot_energy/moving_masses_v1.json` and BAL-01's derived items
(`cam_I_axle`, `tip_rest_mass`, `limb_area`, ...). An item that nothing reads (a `<sim>.` prefix that no
engine sim declares as `calibration_namespace` and that is not in `OUTSIDE_ENGINE_CONSUMERS`) makes the
engine raise; a measurement is never silently ignored.

That holds at every door that takes a calibration (`TwinEngine.run` and `sweep`, `px2-twin run`,
`cycle` and `calibrate`, `POST /api/run` and `/api/cycle`), because the rule is in the engine:

- before any simulation runs, the items of a package go through that package's own validator (for
  `shot_energy`: `load_mass_model`), whether an engine sim or a model outside the engine will consume
  them, so an unknown name (`cam_masss`), a wrong unit (`kg`), a non-positive mass or a derived pair
  that disagrees raises `ValueError` (CLI: message and exit 2; API: 400);
- before any simulation runs, a run that holds `<pkg>.*` items and an engine sim defined in
  `px2_twin/sims/<pkg>/` that does not declare `calibration_namespace = "<pkg>"` is refused
  (`refuse_ignoring_sims`; see "A sim that reads a package's items" below). **Today this refuses every
  run of the full DAG that holds a `shot_energy.*` item**: BAL-02's `shot_energy` engine sim reads the
  moving masses without them (request BAL-1796130933);
- after the DAG, when no sim of the run declares the namespace, the package's models outside the
  engine are rerun with the items on this run's outputs and the result goes in
  `summary["calibration"]["outside_engine"]["shot_energy"]` (mass items with value, unit, provenance
  and source; bow virtual mass at full draw; the items overridden and what they replace);
- `summary["calibration"]["items"]` lists a `<sim>.<item>` item only if an engine simulation of the
  run or one of those models consumed it. Anything else raises.

## The entry point

One function for every simulation:

```python
from px2_twin.core.calibration import calibration_items
items = calibration_items(cal, "shot_energy")
# {"cam_mass": {"value": 22.0, "provenance": "measured", "source": "...", "unit": "g"}}
```

How a simulation gets `cal` depends on where it runs:

1. **Design items** (E, friction): nothing to do. Read the DesignSpec as always; the engine has
   written the calibrated value in.
2. **An engine simulation with items of its own** sets `calibration_namespace = "<sim>"` on its
   `SimModule`. When the calibration has items under that prefix, the engine calls
   `run(design, cad, upstream, calibration=items)` with `items = calibration_items(cal, "<sim>")`
   and puts the items in the node's cache key, so a new measurement reruns it and its descendants.
   Without items the engine calls `run(design, cad, upstream)` as before, so existing simulations need
   no change. Test: `test_engine_hands_namespace_items_to_the_sim_that_declares_it`.
3. **A model outside the engine** (BAL-01's mass model and the virtual mass at the nock) is called
   with `calibration_items(cal, "<sim>")`. The package is named in `OUTSIDE_ENGINE_CONSUMERS` with a
   validator and a runner (`_PACKAGE_VALIDATORS`, `_OUTSIDE_RUNNERS` in `calibration.py`; for
   `shot_energy` the runner is `calibration.launch_models`). The engine calls the validator in every
   calibrated run that holds items for the package, and the runner only when no sim of the run
   declares the namespace. `px2-twin calibrate` adds the before/after comparison.

### A sim that reads a package's items

Several engine sims may declare one namespace; the items reach all of them and everything downstream
(`item_reach` takes the union; `test_two_sims_declaring_one_namespace_reach_the_union`). BAL-03's
`shot_dynamics` declares `"shot_energy"` (request CORE-1796129490) and takes the items as it is. A full
run with mass items stays refused while BAL-02's `shot_energy`, upstream of it, declares no namespace
(below).

An engine sim **defined in** `px2_twin/sims/<pkg>/` reads that package's data. If it does not declare
`calibration_namespace = "<pkg>"`, it runs on the package's file values while the calibration says
otherwise, so the engine refuses the run before anything runs:

```
calibration refused: shot_energy.* items and engine sim(s) ['shot_energy'] of px2_twin/sims/shot_energy/,
which read that package's data and declare no calibration_namespace 'shot_energy': those sims would keep
the assumed values while the calibration says otherwise (refused, not ignored). The sim must take the
items (SimModule.calibration_namespace, docs/core/calibration.md section 'A sim that reads a package's
items'); a run that leaves it out (targets) applies them to the models outside the engine
```
(`px2-twin calibrate --file docs/core/calibration_examples/example_E_cam.json`, exit 2; line breaks
added here.)

That is the state of main on 2026-12-01. BAL-02's `ShotEnergySim` calls `load_mass_model(design, cad)`
without overrides. Before this rule, on a probe (frozen preset, full DAG, `shot_energy.cam_mass` 22 g
`measured`, probe value), no engine sim reran: the energy balance kept the assumed 19.168 g cam
(KE 16.488 J at 154 gr, unchanged). In the same run, BAL-01's mass model outside the engine applied
the cam (bow virtual mass 160.57 -> 161.73 g). All values `simulated`. Refusing is the acceptance's
"takes effect or raises". The fix is BAL's, three lines, requested as BAL-1796130933: set
`calibration_namespace = "shot_energy"`, take `run(..., calibration=None)`, and pass
`overrides=calibration or None` to `load_mass_model`. Then the engine reruns the energy balance on a
weighed cam. Its checks list the item in `check_inputs`, and the runner outside the engine stands
down. `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises` tests both states: today
the refusal, after BAL's change the rerun.

Until then a `shot_energy.*` item works in a run that leaves `shot_energy` out, through the models
outside the engine:
`TwinEngine().run(design, calibration=cal, targets=["slider_beam", "latch_contact"])`. The
`targets` list covers every sim except `shot_energy`.

The rule finds a sim by the package its class is defined in (`sim_package`). A sim of another
package that reads `shot_energy`'s file must declare the namespace itself; core cannot see that read.

### Worked example: a weighed cam

```python
from px2_twin.core.calibration import calibration_items, load_calibration
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass

cal = load_calibration("docs/core/calibration_examples/example_E_cam.json")
design, cad = load_preset("frozen_2026_11_29"), load_snapshot()
eng = TwinEngine()
eng.run(design, cad=cad, calibration=cal)  # ValueError today: BAL-02's shot_energy ignores the cam (above)
res = eng.run(design, cad=cad, calibration=cal, targets=["slider_beam", "latch_contact"])  # all but shot_energy
res.summary["calibration"]["outside_engine"]["shot_energy"]   # mass model + virtual mass with the weighed cam

# what the engine did for the cam, spelled out (this is all a simulation of BAL's has to write):
mm = load_mass_model(res.design, cad, overrides=calibration_items(cal, "shot_energy"))
vm = virtual_mass(res.sims["draw_force"], mm, res.design.limbs_strings.secondary_post_B,
                  cad.limb.free_length_mm, cad.hook_pin_y_B)
```

`px2-twin calibrate` runs the full DAG, so `--file docs/core/calibration_examples/example_E_cam.json`
ends today with `calibration refused: ...` and exit 2, until BAL-1796130933 is done. The command line
with the before/after comparison, on E and slot friction
(`python -m px2_twin.cli calibrate --file docs/core/calibration_examples/example_E_slot.json`;
example values, frozen preset, all outputs `simulated`). It was rerun 2026-12-01 on the branch merged
with `origin/main` `3494fc9`, which holds STR-06, CORE-02 and BAL-02. Rows whose value, status, label
and inputs all stay the same are omitted; `--all` prints them:

```
PX2 calibration | preset=frozen_2026_11_29 | cad=2026-11-29_baseline
  limbs_strings.E_GPa = 33.0 [measured] (was 35.0 assumed)  source: EXAMPLE: hang test #33, 2 strips, 3-point bend, date
      reaches: draw_force, carriage_statics, stow_kinematics, slider_beam, latch_contact, shot_energy
  plates_sliders.mu = 0.12 [measured] (was 0.2 assumed)  source: EXAMPLE: incline test, slider on 7075 slot, dry, 5 runs
      reaches: carriage_statics, slider_beam
Rerun: draw_force, carriage_statics, stow_kinematics, slider_beam, latch_contact, shot_energy | reused from cache: -
Checks: value | status | label | input provenance, before -> after
  draw_force       draw_strain                  1.0 -> 1.0 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  draw_force       draw_brace_tension           18.7 -> 17.6 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  draw_force       draw_brace_cable_tension     25.0 -> 23.6 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  draw_force       draw_work_energy             0.0 -> 0.0 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  carriage_statics carriage_flank_pressure      17.08 -> 15.44 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  carriage_statics carriage_pin_bending         94.9 -> 85.8 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  carriage_statics carriage_hand_force          100.9 -> 88.0 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  carriage_statics carriage_no_jam              True -> True | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  carriage_statics lever_full_draw_angle        140.5 -> 140.5 | WARN -> WARN | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  stow_kinematics  stow_top_height              22.8 -> 22.8 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  stow_kinematics  stow_return_clearance        3.62 -> 3.62 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  stow_kinematics  stow_crank_margin            1.08 -> 1.08 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  stow_kinematics  stow_lever_floor             3.97 -> 3.97 | PASS -> PASS | simulated -> simulated | {E:assumed} -> {E:measured}
  slider_beam      beam_flank_peak              27.44 -> 24.48 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  slider_beam      beam_dowel_bending           152.9 -> 132.2 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  slider_beam      beam_midarm_clash            0.0 -> 0.0 | PASS -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  latch_contact    latch_capture                True -> True | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_release                True -> True | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_interference           0.0 -> 0.0 | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_push_angle             18.3 -> 18.3 | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_nut_sear_stress        1661.0 -> 1612.9 | WARN -> WARN | assumed -> assumed | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_trigger_pull           17.6 -> 16.7 | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_self_hold              0.032 -> 0.032 | WARN -> WARN | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_nut_pivot_discrepancy  17.0 -> 17.0 | WARN -> WARN | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_corner_contact         0.0 -> 0.0 | FAIL -> FAIL | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_hold_angle             1.83 -> 1.83 | FAIL -> FAIL | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_convergence            converged -> converged | PASS -> PASS | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  latch_contact    latch_physical_validation    pending -> pending | WARN -> WARN | simulated -> simulated | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  shot_energy      shot_energy_bolt_floor       12.68 -> 11.95 | PASS -> PASS | assumed -> assumed | {E:assumed,latch_mu:assumed} -> {E:measured,latch_mu:assumed}
  core_targets     hand_force_target            100.93 -> 88.0492 | WARN -> PASS | simulated -> simulated | {E:assumed,slot_mu:assumed} -> {E:measured,slot_mu:measured}
  core_targets     limb_strain_target           1.0004 -> 1.0004 | WARN -> WARN | simulated -> simulated | {E:assumed} -> {E:measured}
Launch models (px2_twin/sims/shot_energy, outside the engine; simulated on the masses below):
  bow virtual mass at full draw 160.57 -> 160.57 g; bolt 9.979 -> 9.979 g
```

`shot_energy_bolt_floor` (BAL-02) moves with E, 12.68 -> 11.95 J against the 11 J floor. Its note still
says "E assumed": the text is fixed in BAL's code (request BAL-1796130933, item 2). Its input map
gives the label in force, `E:measured`.

The cam, through the Python route above (every sim but `shot_energy`, same example file): bow
virtual mass at full draw 160.57 -> 161.73 g; `cam_mass` 19.167941 `assumed` -> 22.0 `measured`;
`tip_rest_mass` 43.892867 -> 41.060808 g, `assumed`; `cam_I_axle` 7710.05 -> 8849.21 g mm^2,
`assumed`. All values `simulated` on example inputs. The cam's inertia stays `assumed`: it is
mass x k^2 and k is still the estimate. `tip_rest_mass` drops because `tip_assembly_total` was
not weighed with the cam (BAL-01 rule: weigh and enter both). Entering `shot_energy.cam_I_axle`
directly (a pendulum test) makes it `measured` and takes effect
(`test_measured_derived_item_takes_effect`).

## Provenance of checks: two labels

- `CheckResult.validation_level` is each simulation's own label for its computed result. Core does
  not rewrite it, and a measured input never makes it `measured` (NORTH_STAR section 8; SUP decision
  2026-12-01 06:55 and 07:15). Since STR-06 (draw_force 1.1.1) the two brace-tension checks that used to
  follow `E_provenance` read `simulated` whatever E's label. A calibrated run has no check labelled
  `measured`; `test_measured_E_flips_provenance_on_affected_checks` asserts it.
- `summary["calibration"]["check_inputs"]`, added to a calibrated run, gives every check the
  provenance in force of each design item upstream of it: `assumed` from the preset (or the design's
  provenance field), the item's own label when calibrated. **This is the flip of acceptance 1**: it goes
  from `assumed` to `measured` on exactly the checks that read the item.
  `calibration.check_inputs(result, engine.sims, None)` gives the same map for an uncalibrated run.
  A calibrated `<sim>.<item>` item that an engine sim consumes (one that declares the namespace) is
  listed too, with the label the file states, on the checks of that sim and of everything downstream:
  e.g. `{"shot_energy.cam_mass": "measured"}` once BAL's `shot_energy` takes the masses. An
  uncalibrated package item keeps the package's own label, which core does not know, so it is not
  listed.
- The core rows added after the sims (CORE-02, `core/targets.py`: `hand_force_target`,
  `limb_strain_target`, `lever_rear_stop_angle`) take the inputs of the sims they are computed from, as
  declared in `targets.READS` (`hand_force_target` = carriage_statics, `limb_strain_target` = draw_force,
  `lever_rear_stop_angle` = none: linkage geometry only). A check with no engine sim and no declaration
  raises (`calibration.check_sources`) rather than getting an empty input map.
  **A lane that adds a core row** (a check computed outside an engine sim) must add one line to
  `targets.READS` naming the sims it reads, or every calibrated run raises.

Limits of the second label. "Upstream" is per simulation, not per check: `draw_strain` lists E though
its note says it is geometry-only, and the stow checks list E though their values do not move with it.
The map is a superset; a check that should drop an item needs its simulation to declare its inputs.
And an input map with every item `measured` still describes a `simulated` number. Nothing in the twin
is "validated".

`summary["calibration"]` also lists the items applied (value, provenance, source, the preset value they
replace, the simulations they reach) and `sims_reached`.

The cycle timeline (`docs/core/cycle_contract.md`) names one calibration item in its notes: the slot
friction of the carriage friction forces. `CycleModel.from_result` takes the label in force from
`summary["calibration"]["items"]`, so the note reads `Coulomb friction mu 0.12 (measured input)` for a
measured value and `(assumed input)` for the preset value or a what-if. The force itself stays
`simulated`. Test: `test_cycle_timeline_labels_slot_friction_with_the_label_in_force`.

## No calibration changes nothing

`TwinEngine.run(..., calibration=None)` and `calibration=CalibrationData()` take the old code path:
the design is not copied, no summary key is added, and none of the refusals above is evaluated.
Evidence on the CORE-03 branch: the sha256 of the full result (timings and cache hits removed) of
every preset in `data/presets/` (seven on 2026-12-01), `origin/main` against the branch with `None`
and with an empty `CalibrationData`, are equal. Numbers are in `ops/reports/CORE-03.md`. The script
for every preset is `docs/core/check_presets_bit_identical.py` (argument `empty` for the empty file). Test:
`test_no_calibration_is_bit_identical`.

## Other entry points

- API: `POST /api/run` and `POST /api/cycle` take `"calibration": {...}` (same JSON).
- `px2-twin run --calibration <file>` and `px2-twin cycle --calibration <file>`: the scorecard and the
  cycle timeline (built from the calibrated `result.design`) of a calibrated run. In a calibrated
  `run` each scorecard line ends with the check's own label and then its input map, e.g.
  `[simulated] inputs {E:assumed,slot_mu:measured}`.
- A refused file or item ends any of the three commands with `calibration refused: <reason>` on stderr
  and exit code 2.
- `TwinEngine.sweep(..., calibration=cal)` refuses to sweep a field the calibration sets.
- CLI: `px2-twin calibrate --item limbs_strings.E_GPa=33.1 --provenance measured --source "..."`
  (repeatable `--item`; `--provenance` and `--source` are mandatory with it), `--file`, `--preset`,
  `--set`, `--all` (unchanged checks too), `--no-launch`, `--out result.json`.
