# TWIN-1B: the twin build brought up to the drawn design

**Real findings, plainly.** No new real problem. The three FAILs were stale build inputs or a solver step, not the
design: with the drawn Ø5 rear pin, the drawn lever and the converged latch step, `run_build("p2_pick")` gives
**48 PASS, 5 WARN, 0 FAIL** (was 44 / 6 / 3). Two real, known items stay as WARN, both already owned by other work:
the string rides on the BoltGuide walls by 1.86 mm until BAL-05's wall cut, and the BoltSpring is 0.68 mm short of
the bolt. One stale input is left in place on purpose and is stated here: the build's cam mass is still the frozen
cam's 19.17 g (BAL-04's), not cam D's 17.34 g; the effect is 3.4 % at most (section 4).

Everything is `simulated` on `assumed` inputs (E 35 GPa, EA 300 kN, mu 0.2 plates, latch mu), except the lever
outline and the pin geometry, which are read from CAD snapshots (no SolidWorks). Nothing is measured.

## 1. Each check that was not PASS

| Check | Before (TWIN-1) | After | Class | Evidence | Action |
|---|---|---|---|---|---|
| `rear_pin_bending_loose` | FAIL 844.2 / 500 MPa (Ø3) | **PASS 189.7 / 500 MPa** (margin 310, 62 %) | stale | CAD-C drew the Ø5 pin, slot 6.2, W300 bore 5.0 / across flats 6.1, stop on the 4.3x0 mid sliders (`data/cad_snapshots/2026-12-03_CAD-C_carriage_pin.json`) | build carries the drawn rear pin (`rear_pin` in `p2_pick.json`) |
| `rear_pin_bending_stiff` (was PASS) | 399.7 MPa | 85.2 MPa | stale | same | same |
| `stow_lever_floor` | FAIL −7.71 / −2.4 mm | **PASS −7.713 / −10.148 mm** (gap 2.43 mm) | stale | −2.4 / x 0.0 is the 11-29 lever-space rule's flat-topped box; the drawn PlateArm is cut around the slotted plates (Cut-StowClearance, CAD-S). CAD cross-check: drawn arm to SliderBody_MidPlateV2, same y layer, **0.408 mm** least gap, no overlap | build carries the lever as drawn (top profile from CAD); rule box still computed and reported in the note |
| `latch_convergence` | FAIL, 2 mismatches (step 0.05 mm / 0.125°) | **PASS** (step 0.025 / 0.0625 vs half) | stale (solver step) | section 3: a one-step contact jump at the coarse step; half and quarter agree | build runs the latch at half step; the check stays on |
| `latch_nut_sear_stress` | WARN 1414.5 / 450 MPa | **PASS 1414.4 / 3000 MPa** | stale (limit for a 7075 nut) | nut is one-piece hardened steel 58–61 HRC (TRIG-NUT, DESIGN_LOCK 3); R9a allowable 3000 MPa (`docs/trigger_v2/00_constraints.md` D6) | limit selected in the build (coordinator-authorised, spec item 2); 450 MPa kept as option `7075_T6` and as the sim's default |
| `lever_full_draw_angle` | WARN 133.7 / 112° | WARN 133.7 / 112° | accepted | row never FAILs; under Gabriel's 140° crank cap (`docs/core/limits.md`, CAD_CHANGES 11-29 sec. 1); "lever gets priority, handles adapt" | none |
| `shot_energy_bolt_floor` | WARN 9.74 / 11 J | WARN 9.74 / 11 J | accepted | Gabriel 12-02 21:14 (STR-03 card answer c): keep cam D, 30 × 5, accept about 9.9 J at the bolt; η 0.65 assumed | none |
| `bolt_spring_reaches_bolt` | WARN 0.677 mm gap | WARN 0.677 mm | real, known | the drawn BoltSpring hump is 0.68 mm over the tang; BAL-05 audit 2 found no hold-down is needed once the walls are cut and a preload makes the nose lift worse (`docs/ballistics/_archive/bolt_rail_audit2.md` item 4) | none (not stale) |
| `bolt_string_clears_guide` | WARN −1.8589 mm | WARN −1.8609 mm | real, known | the BoltGuide walls as drawn stand 1.86 mm into the string line; the cut is BAL-05's, allowed and done last (DESIGN_LOCK 6). −0.002 mm from the latch sim's string z (24.954 → 24.952) at the finer step | none |
| `latch_physical_validation` | WARN pending | WARN pending | accepted | no bench test yet; the row is the reminder that nothing here is validated | none |

Every other row is unchanged except `latch_push_angle` (PASS 32.9 → 35.8°, limit 8.5°): the same min push angle
as section 3. STR-03 and BAL-04 are reproduced unchanged by `p2_pick` itself (stored 15.2366 J, rear stop 388.02 N,
hand 92.36 N, E_shot 15.067706 J, 154 gr 50.22 m/s; `px2_twin/twin/test_build.py`): none of the changed inputs
feeds draw_force, the hooks or shot_dynamics' energy, so no `p2_pick_strbal` definition was needed.

## 2. Ø5 rear pin (spec item 1)

slider_beam takes an optional `rear_pin` (plates_sliders overrides for the rear-pin model only), the geometry
`pin_options.option_design(d, "A3")` uses and CAD-C's `pin_check.py` ran. The front pin, the slots of
carriage_statics and the original `beam_*` rows keep the preset's single 3.0 dowel. Those rows' D2 (rear) values
are therefore those of a Ø3 pin, an upper bound for the Ø5; they pass.

| E 35, mu 0.2 (build) | Ø3 before | Ø5 after | CAD-C (E 35, mu 0.1 / 0.3) |
|---|---|---|---|
| cocking max, loose | 844.2 | 189.7 | 167.0 / 212.7 |
| cocking max, stiff | 399.7 | 85.2 | 75.3 / 95.4 |
| end caps, hand 150 N, mid sliders (loose) | 1558.4 | 341.4 (margin 158.6, 32 %) | 328.9 / 353.6 |
| end caps, hand 150 N, outer sliders (loose) | 2577.6 | 560.3 (would fail: why the stop is on the mid sliders) | 562.7 / 556.8 |

The build's numbers fall between CAD-C's mu 0.1 and 0.3 rows, as mu 0.2 should. CAD-C's 26–51 % margins are its
worst case (E 40, mu 0.3: 243.1 MPa cocking, 370.0 MPa caps); the build's 62 % (cocking) and 32 % (caps) are the
nominal E 35, mu 0.2. The test `test_rear_pin_is_cadc_d5_and_matches_pin_options_a3` checks the build against
`pin_options.evaluate(..., "A3")` on the same carriage_statics output.

## 3. latch_convergence (spec item 4)

Latch sim on the build, `scratch/twin1b/conv.py` (each step's push angle and nut turn logged):

| travel / trigger step | min push (deg) at travel (mm) | sear break (deg) | N_ns (N) | N_st (N) |
|---|---|---|---|---|
| 0.05 / 0.125 (TWIN-1) | 32.929 at 1.35 | 3.681640625 | 533.75 | 193.40 |
| 0.025 / 0.0625 | 35.826 at 0.05 | 3.68212890625 | 533.66 | 193.36 |
| 0.0125 / 0.03125 | 35.828 at 0.05 | 3.68212890625 | 533.59 | 193.34 |

- **Min push.** At the coarse step, the nut turns −0.683° in the one step ending at travel 1.35 mm, against −0.45 to
  −0.60° in the steps around it, and the push angle drops to 32.93° on that step only (37.3–38.2° either side).
  It is a contact jump between two features caught by one coarse step. At half and quarter step that dip does not
  exist; the minimum is 35.83° at 0.05 mm, the two agree within 0.002°. **Converged value: 35.83°** (limit 8.5°).
  The per-step gate on nut turn (0.02°) is not the cause: the minimum is the same with and without it at every step.
- **Sear break.** The break is bisected on a fixed 2⁻¹² ° lattice at every step; coarse and half differ by two
  lattice points (0.00049°, 0.013 %), so the half-step value sits just above the coarse one and the rule's bin
  (ba − step, ba] misses it by 0.00049°. Half and quarter give the same lattice point: converged at 3.6821°.
- **Choice:** the build runs the latch at half step (`latch.solver_steps`), so the check compares half with quarter
  step and passes with every tolerance as written. The check is on (`latch_convergence_check` true, tested). Cost:
  latch_contact 27.6 → 37.0 s cold; N_ns −0.02 %, Hertz 1414.5 → 1414.4 MPa.

## 4. Cam mass (spec item 6)

The build does use the cam's mass and inertia: shot_dynamics' mass model (`shot_energy/masses.py`) reads them from
the CAD-01 export `data/cad_exports/2026-11-30_v1`: **19.168 g, k 20.06 mm, I 7710 g·mm² — the frozen 6061 cam**,
not cam D (BAL-04 says so too: "Cam D's own mass and inertia are the frozen cam's"). So 16.82 g was never used by the
build. Sensitivity (`scratch/twin1b/cam_mass.py`; cam_mass and tip total moved together, k kept, since cam D's
inertia is not exported; simulated):

| | 154 gr v / Tp / axle / clamp | 400 gr v / Tp / axle | dry fire v / Ts / axle / clamp |
|---|---|---|---|
| 16.821 g (CAD-A) vs 19.168 | +0.37 % / −2.87 % / −0.16 % / −0.58 % | +0.07 % / −4.02 % / −2.57 % | +1.09 % / +3.37 % / +3.44 % / +2.97 % |
| 17.34 g (CAD-FIX) vs 19.168 | +0.29 % / −2.23 % / −0.12 % / −0.45 % | +0.06 % / −3.14 % / −2.10 % | +0.85 % / +2.60 % / +2.65 % / +2.29 % |
| **17.34 vs 16.821 (+3.1 %)** | −0.08 % / +0.66 % / +0.04 % / +0.13 % | −0.02 % / +0.92 % / +0.49 % | −0.24 % / −0.74 % / −0.76 % / −0.66 % |

The +3.1 % of CAD-FIX moves bolt speed by 0.24 % at most and loads by 0.92 % at most: negligible, checked. The
larger step, frozen cam → cam D, moves the dry-fire axle load by +2.65 % (2146 → 2203 N) and speed by +0.85 %: under
5 %, kept as BAL-04's input (Decision 4). CAD-FIX is not on main.

## 5. TWIN-4's effort model (spec item 7)

TWIN-4 is on main. Its limits already match: row `rear_pin` is labelled Ø5 (5x33 Dowel) with the 500 MPa pin limit,
and the nut contact rows `r9a_nut_sear_0mrad` / `_1p3mrad` use the 3000 MPa R9a allowable. No row reads the
450 MPa value. **Nothing changed in `px2_twin/effort`.** What changes is the load its `rear_pin` row is fed: the
build's `rear_pin_MPa` is now the Ø5 pin's 189.7 MPa (u 0.38) instead of the Ø3's 844.2 (u 1.69).

## 6. What was built

| File | What |
|---|---|
| `data/twin/builds/p2_pick.json` | + `rear_pin` (CAD-C Ø5), `lever.top_profile_file`, `latch.nut_sear_contact_limit` (options steel 3000 / 7075 450, selected steel), `latch.solver_steps` (0.025 / 0.0625) |
| `data/twin/builds/p2_pick_lever_profile.json` | the stowed lever's top z per x, tip −3.042, from the CAD envelope, with the CAD cross-check (0.408 mm) |
| `docs/twin/TWIN-1B/lever_profile.py` | writes the profile from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json` |
| `px2_twin/sims/slider_beam/{sim,trig22}.py` | optional `rear_pin=` (rear-pin rows only), 1.2.0 → 1.3.0 |
| `px2_twin/sims/stow_kinematics/sim.py` | optional `lever_top_profile=` for `stow_lever_floor`, 1.0.0 → 1.1.0 |
| `px2_twin/sims/latch_contact/sim.py` | optional `nut_sear_contact_limit=`; `NUT_SEAR_LIMIT_7075_MPA = 450` default, 2.2.0 → 2.3.0 |
| `px2_twin/twin/build.py` | passes the three inputs; definition-level latch solver steps; profile hashed in the cache key; 1.1.0 |
| `px2_twin/twin/engine_reference.json` | the three new versions added after checking both engine hashes identical |
| `px2_twin/twin/test_twin1b.py` | new tests: each input reaches its sim, each default path unchanged, 0 FAIL |

`TwinEngine().run` on `frozen_2026_11_29` and `cad_baseline` hashes the same as before (19e37d4a…, 50f5b2d0…): every
new argument defaults to the old behaviour. No limit in a preset or sim changed; no test was edited.

## Decisions

1. **The drawn design enters as optional sim arguments from the build, not as new DesignSpec fields.**
   Alternatives: new schema fields (rear pin diameter, contact allowable, lever outline), or a separate Ø5 preset.
   Why: a new field changes every preset's design dump and so the engine byte-identity reference; a Ø5 preset would
   also put Ø5 on the front pin (slider_beam has one `dowel_d_mm`). TWIN-1 set the precedent (`cam_polylines`).
2. **Lever as drawn = a top-profile z(x), same rule and slot-bottom model.** Alternatives: put CAD's tip x / top z
   (−3.042 / −1.743) into the rule box (still FAIL, −5.97 mm, and false: the box has no notch where the arm is cut
   around the plate); or a new 2D clearance check (redefines what the row measures). Why: the row's rule (slot bottom
   ≥ lever top under the lever) is kept, only the lever is the drawn one. Its 2.43 mm is the twin's vertical gap
   with its 1.5 mm wall model; the CAD's own vertical gap at that x is 2.06 mm and the least 2D gap 0.408 mm, all
   positive. The 0.408 mm figure is the one to keep in mind for tolerances.
3. **latch_convergence resolved by running the build's latch at half step**, not by widening the break bin or the
   0.2° min-push tolerance. Why: the acceptance names a finer step; the step change moves no result by more than
   0.02 % except the min push angle, whose coarse value was the artefact.
4. **Cam mass left at BAL-04's 19.168 g.** Alternatives: 16.821 g (CAD-A, superseded by CAD-TOOLS) or 17.34 g
   (CAD-FIX, not on main), each with the frozen cam's radius of gyration (cam D's inertia is not exported). Why: the
   effect is ≤ 3.4 % (section 4), it would break the BAL-04 reproduction for an inertia that is still a guess, and
   the spec says state the delta rather than wait. Switch when CAD-FIX exports cam D's mass and inertia.
5. **Contact limit selected by name in the definition** (`steel_58_61HRC` 3000, `7075_T6` 450), with the sim's
   default left at 450 MPa. Why: the 7075 test trigger (DESIGN_LOCK 3) keeps its value one word away, and every
   preset's row is unchanged.
