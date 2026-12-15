# TOY-TRIG-REF handoff: the trigger pushed back by the string (Play mode reference)

## In plain words

The trigger can now be played with. Pull it a little and let go: below about 3 degrees the string's push (through
the nut and the sear) plus the trigger spring snaps it back to rest in about 1 to 2 thousandths of a second. Pull it
further, between about 3.0 and 3.55 degrees, and let go: friction holds it exactly where you left it. Go past 3.55
degrees and it breaks and the shot starts. Every one of those numbers comes from the twin's own latch simulation, the
same one that gives the build its 3.55 degree break and 12.27 N peak pull (both re-made exactly). The only invented
number is how heavy the trigger is to spin (taken from the CAD and two densities), and it only changes how fast the
trigger comes back, never where it stops or where it breaks (checked by halving and doubling it).

What exists now (Python reference, for the browser task that follows):
- `part=trigger` in the toy pack (`px2_twin/toy/toy_trigger.py`, served by `/api/twin/toy_pack?part=trigger`):
  the latch poses against trigger angle and the finger force in both friction senses as F = a(phi) + b(phi) x
  F_string, cut at the one slip-sense flip (1.9966 deg), every column inside T-grid.
- The 1-DOF model (`px2_twin/sims/toy_dynamics/trigger_model.py`, code in `px2_twin/toy/trigger_model.py`), stepped
  by THE_SCHEME at 10 microseconds, half-step variant shipped (`scheme` in the pack's constants).
- The release after the break (nut, sear, string from TRIG-STOPS' release model at 363.4 N) as a timed replay table,
  labelled as a separate model, not coupled to the shot.

Build: p2_sized, latched string force 363.4 N (simulated, the build's latch_contact input), rest 0 deg (the build's
rest; TRIG-HOLD's bench set point -0.33 deg is not in the twin's spec, so nothing is baked at it), mu_ns 0.15 and
mu_st 0.005 (assumed, design.latch), springs as the sim's constant torques (trigger 150 N mm, sear 15 N mm).

## What the pack holds (acceptance 1, 2)

- Tables (x = trigger angle, + = pull, 0 = rest; spacing 1/64 deg, the sim's hold-scan lattice):
  - `pose` (321 nodes, 0 to 5 deg): nut, sear, trigger body angles (sim N frame), string centre, nut-sear and
    sear-trigger contact points (frame B) and normals (angle in B), R6's neutral angle. Pure geometry
    (`_pull_pose`), one table. Worst T-grid: 2.2e-6 deg against 0.02 (simulated, latch_contact).
  - `seg0` (0 to 1.99659 deg, 129 nodes) and `seg1` (1.99659 to 5 deg, 194 nodes): per friction sense
    (`pull`, `return`) the affine coefficients a [N], b [N/N], N_st = nst0 + nst1 F (N_st < 0: the sear leaves the
    trigger, finger force = the spring alone, 3.95 N), the nut lever ln (>= 0 = break), and the three statics pull
    models at 363.4 N (the band). The one slip-sense flip (nut-sear, 1.9965854 deg, bisected to 1e-6 deg on the
    sim's own slip rate) is a node of both tables.
- T-grid of the affine law against the sim's own `_finger_torque` at the 321 force-table midpoints (no node), both
  senses, at 363.4 / 331 / 517 / 600 N: worst 8.2e-6 N against 0.1 N; no case where the sim says "nut lost" or
  "sear self-held" and the table does not. The test re-checks it at 8 random angles that are no node of any table.
- Breaks, sim's own search (`_static_pull`'s scan + 2^-12 lattice bisection with `_held_at`) against the table:

| string force | sim break (deg) | table crossing (deg) | table on the lattice | agree |
|---|---|---|---|---|
| 363.4 N (build) | 3.551025390625 | 3.550806 | 3.551025390625 | yes |
| 331 N | 3.696044921875 | 3.695967 | 3.696044921875 | yes |
| 517 N | 3.116943359375 | 3.116742 | 3.116943359375 | yes |
| 600 N | 2.976806640625 | 2.976758 | 2.976806640625 | yes |

- The build's `sear_break_deg` 3.551025390625 and `peak_trigger_pull_N` 12.27 are re-made exactly by the bake (the
  sim's unchanged `auto_test` with the build's arguments; the trigger tables start from the state its `_static_pull`
  starts from).
- Play's curve and break use ONE model: `statics_flat`, the one the sim's hold test (the break, and through its window
  R6's check) uses on this build (`_hold_string_mode`: the simulated string seat is not the CAD's). The band of the
  sim's models at the latched pose: statics 12.271, statics_cad_seat 12.049, statics_flat 11.931, legacy 10.241 N
  (simulated, build `peak_pull_models_N`); the build reports the largest (statics, 12.27 N) as its peak pull. So Play
  shows 11.93 N at rest where the build's headline is 12.27 N; at 3.5 deg the models span -0.02 .. 0.14 N.

## Self-return limit and the friction-held band (acceptance 3)

Released from rest speed, the trigger returns when the returning finger force (friction against the return) is
positive, stays where it is while the pulling one is positive and the returning one is not, and breaks where the
pulling one goes negative. Statics on the exact poses (simulated, latch_contact geometry, 1/64 deg nodes, linear in
the cell). R6's neutral angle (frictionless, no spring) is -4.50 deg at rest in every row and crosses zero at
1.998 deg (at the nut-sear slip flip).

| F (N) | mu_ns | mu_st | returns below (deg) | held band (deg) | break, lattice (deg) |
|---|---|---|---|---|---|
| 363.4 | 0.05 | 0.001 | 3.1656 | 3.1656 - 3.3177 | 3.3179 |
| 363.4 | 0.05 | 0.005 | 3.0593 | 3.0593 - 3.4246 | 3.4246 |
| 363.4 | 0.10 | 0.001 | 3.1238 | 3.1238 - 3.3765 | 3.3767 |
| 363.4 | 0.10 | 0.005 | 3.0176 | 3.0176 - 3.4836 | 3.4836 |
| 363.4 | 0.15 | 0.001 | 3.0861 | 3.0861 - 3.4434 | 3.4436 |
| **363.4** | **0.15** | **0.005** | **2.9800** | **2.9800 - 3.5508** | **3.5510 (= build)** |
| 363.4 | 0.20 | 0.001 | 3.0518 | 3.0518 - 3.5202 | 3.5203 |
| 363.4 | 0.20 | 0.005 | 2.9458 | 2.9458 - 3.6279 | 3.6279 |
| 363.4 | 0.25 | 0.001 | 3.0205 | 3.0205 - 3.6091 | 3.6091 |
| 363.4 | 0.25 | 0.005 | 2.9147 | 2.9147 - 3.7172 | 3.7173 |
| 363.4 | 0.30 | 0.001 | 2.9919 | 2.9919 - 3.7135 | 3.7136 |
| 363.4 | 0.30 | 0.005 | 2.8861 | 2.8861 - 3.8221 | 3.8223 |
| 328 | 0.05 | 0.001 | 3.2987 | 3.2987 - 3.4624 | 3.4626 |
| 328 | 0.05 | 0.005 | 3.1920 | 3.1920 - 3.5698 | 3.5698 |
| 328 | 0.10 | 0.001 | 3.2521 | 3.2521 - 3.5282 | 3.5283 |
| 328 | 0.10 | 0.005 | 3.1456 | 3.1456 - 3.6358 | 3.6360 |
| 328 | 0.15 | 0.001 | 3.2100 | 3.2100 - 3.6030 | 3.6033 |
| 328 | 0.15 | 0.005 | 3.1036 | 3.1036 - 3.7109 | 3.7109 |
| 328 | 0.20 | 0.001 | 3.1718 | 3.1718 - 3.6889 | 3.6890 |
| 328 | 0.20 | 0.005 | 3.0655 | 3.0655 - 3.7972 | 3.7974 |
| 328 | 0.25 | 0.001 | 3.1369 | 3.1369 - 3.7886 | 3.7888 |
| 328 | 0.25 | 0.005 | 3.0307 | 3.0307 - 3.8973 | 3.8975 |
| 328 | 0.30 | 0.001 | 3.1050 | 3.1050 - 3.9057 | 3.9058 |
| 328 | 0.30 | 0.005 | 2.9989 | 2.9989 - 4.0150 | 4.0151 |

(331 N: the same picture, 2.988 - 3.286 deg limits, in the pack's `return_sweep`.)

- Against R6: in every row the limit (2.89 - 3.30 deg) lies beyond R6's frictionless neutral crossing (2.0 deg)
  because the trigger spring adds return torque, and beyond R6's held window (<= 50 % of the break, <= 2.01 deg): a
  trigger released anywhere in R6's window comes back (consistent with R6 PASS, -4.5 deg at rest).
- The subagent's estimate (returns below about 3.05 deg, held from there to the break at 328 N) is **corrected**: at
  328 N with the build's friction (0.15 / 0.005) the limit is 3.104 deg and the band 3.104 - 3.711 deg (break 3.7109
  on the lattice); "held from there to the break" is confirmed in every row. At the build's own 363.4 N: 2.980 -
  3.551 deg.
- Sensitivity (not swept, labelled): the real trigger spring (TRIG-HW, assumed) gives 8.7 N mm more than the sim's
  constant 150 at 3 deg, i.e. +0.23 N at the finger; with the returning force's slope there (-3.5 N/deg) the limit
  would move about +0.07 deg and the break about +0.08 deg (estimate, linear). Play uses the sim's constant so Play
  agrees with the twin.

## The model (acceptance 4, 6, 8)

THE_SCHEME with x = phi: I phi'' = tau_finger - Qc -+ Qf, Qc = (T_pull + T_ret)/2, Qf = (T_pull - T_ret)/2 from the
seg tables at 363.4 N; stick by the scheme's step 3; finger = implicit position spring (500 N m/rad, assumed) clamped
to 0..45 N at 38 mm (pushes only, assumed); rest stop 0 and overtravel 20.51 deg (hardware, assumed) as clamps; break
flag at the build's break angle (3.551025390625) -> event with the state, then the spring alone. `simulate_trigger(
pack, events, dt)`, `frame_loop`, `release_time`, `release_outcome`, `reference_release_time` (solve_ivp DOP853,
rtol 1e-10, same tables).

- Inertia about the pivot (assumed: CAD export px2_2026-12-12 meshes x densities 2.81 / 7.85 g/cm^3, parallel
  axis to the pivot (-215.89, 6.0)): TriggerLeft 9.770 g 4.839e-6, TriggerRight 9.514 g 4.479e-6, release block
  4.0e-8, block dowel 2.1e-8, plunger 2.6e-8 -> **I = 9.40e-6 kg m^2** (the subagent's 9.3e-6 confirmed within 1 %).
- Sear and nut ride along without inertia before the break: their reflected inertia I_sear (dsear/dphi)^2 + I_nut
  (dnut/dphi)^2 is at most 6.1e-9 kg m^2 = 0.065 % of the trigger's (simulated rates, release_model inertias).
- Return time released from rest speed (reduced model, half-step at 10 us; band = inertia x0.8 .. x1.2, assumed):

| from | time to rest (ms) | band (ms) |
|---|---|---|
| 1 deg | 1.115 | 0.997 - 1.221 |
| 2 deg | 1.979 | 1.770 - 2.168 |
| 3 deg | stays (inside the band at 363.4 N) | - |

- Step sweeps (return time against solve_ivp, % error; T-step limit 0.5 %):

| from | step | 40 us | 20 us | 10 us | 5 us |
|---|---|---|---|---|---|
| 1.0 deg (ref 1.1146 ms) | baseline | -1.788 | -0.895 | -0.447 | -0.224 |
| 1.0 deg | half-step | -0.005 | -0.003 | -0.001 | -0.000 |
| 2.0 deg (ref 1.9793 ms) | baseline | -1.013 | -0.494 | -0.255 | -0.129 |
| 2.0 deg | half-step | -0.020 | +0.011 | -0.003 | -0.003 |
| 2.5 deg (ref 2.7969 ms) | baseline | -0.715 | -0.351 | -0.178 | -0.089 |
| 2.5 deg | half-step | -0.002 | +0.005 | -0.000 | -0.000 |
| 2.9 deg (ref 4.7999 ms) | baseline | -0.411 | -0.206 | -0.103 | -0.051 |
| 2.9 deg | half-step | +0.006 | +0.002 | +0.001 | +0.001 |

- Tests on both steps (`px2_twin/sims/toy_dynamics/test_trigger_model.py`, 25 tests): slow pull (0.25 deg/s) reads
  the build curve's `statics_flat` finger force within 0.1 N at every curve angle up to the break; a release inside
  the band stays exactly (bit for bit, 20 000 steps); return time within T-step; random finger at 10 us, 1 ms, 10 ms
  stays finite, inside the stops, finger torque inside 0..45 N; 60 Hz and 30 Hz frame loops agree within 0.02 deg
  at every common frame time with the same events; inertia x0.5 and x2: same self-return limit (bisection on the
  2^-12 lattice, equal to the statics limit within one lattice step), same break event within the lattice, finger
  force at 20 angles within 0.1 N.
- Energy ledger at 10 us (0.5 s random finger, finger work, friction, stops, stored, kinetic): energy created <= 0 J
  (baseline), <= 4e-14 J (half-step, round-off); a stop takes the energy the trigger arrives with (kinetic energy
  plus the step's work up to the stop). Not scored at 1 ms / 10 ms (the stepping is stable there, not accurate).

## After the break (acceptance 5)

`manifest.release_replay`: docs/trig_stops/release_model.py `run(363.4, 154 gr, K_HARD, model "bow")` re-stepped
with a recorder (its loop unchanged, summary checked equal to `run()`'s bit for bit), every 10 us: string x, nut
opening, sear opening against time. Sear on its stop 0.788 ms, string clears the horn 1.342 ms, nut on its stop
1.713 ms after the break (simulated, TRIG-STOPS model: frictionless, so energies are upper bounds; bolt 154 gr
assumed). Labelled in the pack as a separate model, not coupled to the shot (shot_dynamics releases the string at
once).

## Cross-check with TRIG-HOLD (acceptance 7)

Rows of `docs/trig_hold/hold_twin.json` run through the build's latch sim (its own break search) and the reduced model
with that row's string force, friction and springs (LatchSpec copy), released at 50 % of the sim's break:

| case | TRIG-HOLD | this model | agree / cause |
|---|---|---|---|
| d517_mu005_rest+0.00 | held -1.29, break 2.839 | released at 1.4194: returns; break 2.838867 (build geometry held -1.318) | agree |
| d517_mu030_rest+0.00 | held -0.81, break 3.264 | released at 1.6320: returns; break 3.263916 (held -0.829) | agree |
| d600_mu005_rest+0.00 | held -1.42, break 2.723 | released at 1.3615: returns; break 2.722900 (held -1.423) | agree |
| d600_mu030_rest+0.00 | held -1.11, break 3.101 | released at 1.5504: returns; break 3.100830 (held -1.004) | agree |
| r331_mu005_rest+0.00 | held -0.75, break 3.321 | released at 1.6606: returns; break 3.321289 (held -0.760) | agree |
| r331_mu030_rest+0.00 | held -0.05, break 3.947 | released at 1.9738: returns; break 3.947510 (held -0.064) | agree |
| r408_mu030_rest+0.00 | held -0.46, break 3.584 | released at 1.7922: returns; break 3.584473 (held -0.481) | agree |

Break agreement: |ours - TRIG-HOLD| <= 5e-4 (TRIG-HOLD stores 3 decimals) + one 2^-12 lattice step. All seven
rest-0 cases have `held` < 0 and all return in the model. The build-geometry `held` differs from TRIG-HOLD's by up to
0.11 deg (d600_mu030): TRIG-HOLD runs trigfix's spec (hw_twin.py: sear max, nut thMax patched, preset eye40) while
this runs the p2_sized build; it does not change any outcome.

Not compared (96 rows), with the reason:
- 42 rows at rest -0.25 / -0.33 / -0.41 / -0.50 / -0.75 / -1.00 deg (7 loads each): the build's trigger rests at 0
  deg; tables are baked at the build's rest only (TRIG-HOLD rotates the rest stop in its own spec).
- 54 tolerance samples (`_mc*`, TRIG-CHK1's d12 Monte Carlo deviations of the parts, rests -0.33 / -0.41 / -0.50):
  not the build's geometry (nor its rest); the latch sim cannot be given them through its inputs. `held` is negative
  in all 54 (largest -0.41 deg; -0.42 deg over the 42 rest rows).
  Every row is listed by name, with its TRIG-HOLD values and reason, in the pack's `trig_hold_crosscheck`.

## Decisions

1. **Play's model is `statics_flat`** (the one the sim's hold test, i.e. the break, uses on this build), not the
   build's headline `statics` (largest). Alternatives: `statics` (would put Play's break at 3.491 deg, 0.06 deg
   before the build's) or the largest model at each angle (no single model, break not the build's). Chosen because
   acceptance 2 asks for ONE model, the one the hold decision uses, and it reproduces the break exactly; the other
   three are the band.
2. **Slip flip = a table boundary.** The force tables are cut at the nut-sear slip flip (1.9966 deg) into two uniform
   tables (`seg0`, `seg1`), the browser picks the table by one comparison (THE_SCHEME's event flag). Alternative: one
   uniform table with the jump smeared over a cell. Chosen: "a node at every slip-sense flip" literally, and the
   discontinuity stays exact.
3. **N_st < 0 = the spring alone, ln >= 0 = break.** Where the sim returns inf (sear self-held) the tables give the
   trigger spring alone (3.95 N) and where it returns None (nut lost) they give "break"; this is what the sim's hold
   test counts, made explicit for the finger force.
4. **Half-step variant shipped** (`constants.scheme = "halfstep"`): it passes every stability test the baseline passes
   and its T-step error at 10 us is 0.003 % against 0.447 % (baseline at 1 deg, inside 0.5 % but with little margin).
   The pack records the choice; `tables_from_pack` follows the pack's value.
5. **Code under `px2_twin/toy`, import path under `px2_twin/sims/toy_dynamics`.** The acceptance names
   `px2_twin/sims/toy_dynamics/trigger_model.py`; everything under `px2_twin/sims` is hashed into every build's cache
   key, so each edit of a model there re-keys every build (a full p2_sized build took 6 min alone and over 20 min
   under load today). The files there are fixed re-exports (model and tests); the code sits in `px2_twin/toy`, as
   TOY-LATCH-TAB did for its bakes. Alternative: code in sims (one re-key per edit, forever).
6. **Self-return limit from the statics, checked dynamically.** The limit and band are the statics' crossings on the
   exact poses; the model finds the same limit by releasing (bisection on the sim's lattice) within one lattice step,
   for inertia x0.5, x1, x2.
7. **Return-time band = inertia +-20 %** (assumed uncertainty of a CAD volume x density sum with the parts' detail).
   Friction does not enter the return time much below the limit; its effect on the limit is in the sweep table.
8. **Release replay: 154 gr bolt, TRIG-HW hard stops, model "bow"**: TRIG-STOPS' base case; the 0 gr dry fire is the
   worst for the latch, but Play shows a normal shot.
9. **Overtravel stop 20.51 deg in the model after the break**; the post-shot hold of the trigger by the sear roller
   (about 15.3 deg) is the shot replay's business (TOY-SHOT-REF), not modelled here.

## Assumed (all listed in the pack's manifest)

Friction mu_ns 0.15, mu_st 0.005; springs as the sim's constant torques; trigger inertia (CAD volume x densities);
finger spring 500 N m/rad and 0..45 N pushing only; overtravel stop 20.51 deg; release replay bolt 154 gr and
TRIG-HW stop stiffness.
