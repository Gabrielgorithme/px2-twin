# TWIN-1: the picked build runs through all sims in one call

`px2_twin.twin.build.run_build("p2_pick")` returns a `TwinResult` for the Prototype 2 pick: cam D, 30 x 5 mm
stadium limbs, the CAD Load string, and the final trigger (TRIG-FIX layout with TRIG-NUT's one-piece steel nut,
nut pivot z 16.0). It is defined by `data/twin/builds/p2_pick.json`, where each value names its source. All values
are simulated on assumed inputs (E 35 GPa, EA 300 kN, masses, friction). Nothing is measured.

    python -m px2_twin.twin.build p2_pick      # warms scratch/twin_cache/, prints a summary

## What was built

| File | What |
|---|---|
| `px2_twin/twin/build.py` | `run_build`, `build_design`, `load_definition`, `list_builds`, disk cache, CLI |
| `px2_twin/twin/test_build.py` | the consistency tests (TWIN-PLAN 3.3, row 1), engine byte-identity, cache round trip |
| `px2_twin/twin/engine_reference.json` | sha256 of `TwinEngine().run` on `frozen_2026_11_29` and `cad_baseline`, recorded on the code before the edit |
| `data/twin/builds/p2_pick.json` | the build definition |
| `data/twin/builds/p2_pick_latch_spec.json` | `docs/trigger_nut/tn_latch.py steel_spec()`, committed unchanged (only its `note` names TWIN-1) |
| `px2_twin/sims/shot_dynamics/sim.py` | the one edit to an existing file: optional `cam_polylines=None` on `ShotDynamicsSim.run`, version 1.0.0 -> 1.1.0 |

`run_build` follows `TwinEngine.execution_order()` (draw_force, carriage_statics, stow_kinematics, slider_beam,
latch_contact, shot_energy, bolt, shot_dynamics). It calls each sim with the definition's inputs, then
`target_checks` and the engine's summary. `TwinEngine` is not edited. It computes no physics itself:
- **draw_force**: `_solve(probe [latched x], length_kink_y 3.5236, cam_polylines = cam D)`. This is the call
  STR-03's `cam_variants.solve` makes.
- **shot_dynamics**: `run(nock 1.25, length kink 3.5236, EA 300 kN, nut kink 3.5236, cam_polylines)`, which are
  BAL-04's inputs. The sim reads the shot start from latch_contact's first `trigger_pull` frame, so it gets the
  definition's latched x (-183.135) there. The latch sim's own z is kept.
- **every other sim**: `run(design, cad, upstream)`. I checked that none re-solves draw_force on its own: they take
  cam D only through `upstream["draw_force"]`. Only shot_dynamics needed the new argument.
- **hook-held cocking** (STR-03's hand force, string on the hook plates at y 10.0): computed with
  `string_opt.cam_variants.hand_on_hooks` and reported in `summary["build"]["hooks"]`.

Cache: `scratch/twin_cache/<name>_<key>.json`. The key is the sha256 of the definition, the latch spec, both
presets, the snapshot and the sim versions.

## Reproduction (test `px2_twin/twin/test_build.py`, values read from the files)

| Quantity (E 35) | run_build | file | rel. diff |
|---|---|---|---|
| stored energy, full draw | 15.23660 J | 15.23661 J (STR-03) | 5.2e-7 |
| full draw, nut kink | 333.8725 N | 333.8726 N | 4.1e-7 |
| latched on the nut | 331.0885 N | 331.0886 N | 4.1e-7 |
| full draw on the hooks | 370.7261 N | 370.7263 N | 4.2e-7 |
| rear stop | 388.0206 N | 388.0208 N | 4.3e-7 |
| hand, hooks outer face | 92.3598 N | 92.3598 N | 4.2e-7 |
| E_shot (nut-held) | 15.067706 J | 15.067706 J (BAL-04) | 0 |
| 154 / 250 / 400 gr, dry fire: v, Tp, Ts, axle, clamp | 50.22 / 41.18 / 33.26 / 122.97 m/s; 154 gr Tp 679.0, Ts 1310.9, axle 1702.0, clamp 1407.1 N | the same | 0 (all 20 values) |

The STR-03 residual of about 5e-7 comes from the committed preset. It stores delta_Lp rounded to 65.7628, while
STR-03's metrics were solved with 65.762773. BAL-04 ran on the same rounded preset, so it reproduces exactly.

## Engine unchanged

`TwinEngine().run` output (timings and cache flags excluded) hashes the same before the edit (a `git archive` of
236893d7, run from scratch) and after it:

- frozen_2026_11_29: `19e37d4a...09768`
- cad_baseline: `50f5b2d0...08a6`

The test checks these hashes. It skips, rather than fails, once a sim version moves past the recorded one, so a
later deliberate change is not blocked by this test. No existing test was edited.

## Latch on the pick (nothing tuned)

The latch **captures and releases**. Max interference is 0.0 mm and the least push angle is 32.93°. At the
latched string force of 333.9 N (draw_force's full draw, E 35) the latch gives N_ns 533.7 N, N_st 193.4 N, sear
break 3.68°, and a peak trigger pull of 11.6 N at the sim's finger radius (38 mm, schema default).

The latch sim's own latched string x is **-182.863**, against the definition's -183.135 (STR-11). See the seams
below.

## Checks that are not PASS (44 PASS, 6 WARN, 3 FAIL)

| Check | Status | Value / limit | Why |
|---|---|---|---|
| stow_lever_floor | FAIL | -7.71 / -2.4 mm | Pre-existing on the as-built lever geometry of the pick preset (the CAD note says the lever was reshaped in CAD Step 7). Not from the cam or the trigger. |
| rear_pin_bending_loose | FAIL | 844.2 / 500 MPa | The known Ø3 rear pin (DESIGN_LOCK 4, TRIG-22) at the 388 N rear stop. Upper bound, plates free to yaw. |
| latch_convergence | FAIL | 2 mismatches | At half step, min push is 35.83° against 32.93° and the break is at the bin edge. Break, N_ns and N_st are identical at both steps. The TRIG runs mostly ran with this check off. |
| lever_full_draw_angle | WARN | 133.7 / 112° | This row never fails. It is under the 140° cap. |
| latch_nut_sear_stress | WARN | 1414.5 / 450 MPa | A hand Hertz formula whose 450 MPa limit is for a 7075 nut. The nut is now hardened steel (R9a allowable 3000 MPa, TRIG-NUT). I did not change the limit (rule 6). |
| latch_physical_validation | WARN | pending | No bench test yet. |
| shot_energy_bolt_floor | WARN | 9.74 / 11 J | eta 0.65 (assumed) x 14.98 J. This is Gabriel's accepted shortfall (STR-03, 12-02 21:14). |
| bolt_spring_reaches_bolt | WARN | 0.677 mm gap | Known BoltSpring/tang gap (bolt sim). |
| bolt_string_clears_guide | WARN | -1.86 mm | The string rides on the guide walls (BAL-05: the walls are cut, done last). |

## Seams

`CycleModel.from_result(run_build("p2_pick")).timeline()` builds 1492 native samples in 1.0 s. The `launch` and
`after_shot` phases are still placeholders (TWIN-5 fills them). Seams:

1. **Latched x, latch sim vs shot start**: -182.863 against -183.135 (0.272 mm). The shot starts at the
   definition's value, as BAL-04 did. With the latch sim's own x, E_shot would be 14.978 J (-0.60 %, about -0.3 %
   on bolt speed). This is one draw_force probe, run once, simulated.
2. **Nut kink, sizing path vs final nut**: E_shot is solved with the string bent at 3.5236 (NutV2 6.8 mm, BAL-04).
   The final nut plate is 6.60-6.65 mm (DESIGN_LOCK 3), which gives a kink of 3.4236-3.4486 and E_shot 15.045-15.051 J
   (-0.15 %). Both seams together: 14.956 J (-0.74 %). All are under 5 %, so they are negligible (checked).
3. **draw -> latch.close** (contract): string x +0.879 mm, z -0.687 mm (carriage_statics seat against
   latch_contact). The cam pose jumps 0.98° and the limb tip 0.15°. These come from draw_force's own points on
   either side.
4. **after_shot -> return.rest** (contract): nut angle -12.74° (fire frame held against approach frame held).
5. **Latch force**: latch_contact takes draw_force's full-draw force (333.9 N, nut kink). It does not take the
   probe at the latched x (331.1 N). That is today's engine convention, kept.

## Run times (this PC, 4-core budget, measured)

- Cold: 72.1 s (latch_contact 29.5 s, shot_dynamics 19.2 s, draw_force 7.3 s, hooks 4.4 s, bolt 3.6 s).
- Cached: 1.3 s, including sim discovery and the snapshot load.

## Still missing

- The cycle contract's launch and after-shot phases (TWIN-5).
- An API endpoint (TWIN-6).
- The EA 75 / 1200 kN band runs: the definition lists them, but `run_build` runs only the nominal EA, as the sim does.
- The viewer still draws the snapshot's frozen cam outline. The pose comes from draw_force (cam D).

## Decisions

1. **Latch parameters = the ones TRIG-FIX, TRIG-CHK1 and TRIG-NUT ran with.** I used the `trigger_v3_candidate`
   latch section (spring 150 N·mm, crown r 1.5, nut 6.6 mm, trigger step 0.125°) with the steel-nut spec, pivot z
   16.0, mu_st 0.005, nut E 210 GPa, sear 4140. The bow-side fields (groove 3.0, nock tang 2.5) stay the
   preset's.
   - Alternative: only the three fields the plan names, on the preset's legacy 30 N·mm spring and r 1.0. That would
     be a latch nobody verified.
   - Why: the final trigger is the one the checks ran on.
   - DESIGN_LOCK 2 still says NutV2 6.8 mm. Section 3's 6.60-6.65 band is newer, and 6.6 is what TRIG-CHK1 verified.
2. **Shot start and nut kink from BAL-04 (-183.135, 3.5236)**, not from this run's latch sim (-182.863) or the final
   nut width.
   - Alternative: chain the latch sim's x into the shot. That changes E_shot by 0.6 % and breaks the BAL-04
     reproduction that the acceptance asks for.
   - Why: the difference is under 1 %, so it is shown as a seam rather than silently changing BAL-04's numbers.
3. **Latched x passed to shot_dynamics as a one-frame latch_contact view in its upstream.**
   - Alternative: a new `latched_x` argument. The acceptance forbids any edit beyond `cam_polylines`.
   - The real latch_contact output stays in `sims`; only shot_dynamics' input view is replaced.
4. **Hook-held hand force outside the DAG** (`cam_variants.hand_on_hooks`, in `summary["build"]["hooks"]`).
   - Alternative: a second carriage_statics entry in `sims`. That could confuse `CycleModel`, which expects one.
5. **nut_yield_MPa left at the schema's 503.** No sim reads it. A tool-steel value would be a new assumed number
   with no reader.
6. **Byte-identity test skips (does not fail) once a sim's version moves.** Otherwise the first later physics
   change would fail a test it may not edit.
