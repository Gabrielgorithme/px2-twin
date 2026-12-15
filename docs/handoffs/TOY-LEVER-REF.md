# TOY-LEVER-REF: the lever let go under load (session 1 of 2: continue)

## In plain words
There is now a Python model of the cocking lever that you can grab, pull, hold and let go, with the real bow pulling
on it. It runs in small fixed time steps (50 microseconds) on tables baked from the build's own sims, and it is
written step by step the way the browser will run it. Let go from full draw, the lever reaches the catch in about
29 ms with the grip moving at about 24 m/s and about 12 J in the lever (simulated, p2_sized, friction 0.2 assumed,
masses from the CAD assumed). It comes back by itself from every angle for friction 0.1, 0.2 and 0.3, but only just
above the catch: there the string has almost no force left. Held still, the hand force is the statics' force to
0.0001 N. Random grabbing at steps up to 100 times the shipped one never blows up and never creates energy.

Not finished: the check against the shot model's elastic string says the rigid string over-gives energy near brace
by up to 9.7 % (more than the 5 % the spec allows) in the first measurement; that measurement used the string's
speed, not the mass's, and is being re-run on the mass's speed (see Next steps). If it stays above 5 %, the string's
elasticity has to be added to the model before hand-in. The targeted tests have not been run on the final code.

## What was built
- `px2_twin/sims/toy_dynamics/lever_model.py` (not in the sim DAG): CAD inertias (`cad_masses`), kinematics on the
  hooks and stow branches (`LeverKinematics`, reproduces stow_kinematics' pose to 1e-14 mm), the inertia
  (`LeverInertia`, bow from the shot family), the table bake (`build_lever_tables`, every node and midpoint solved),
  `lever_step` (THE_SCHEME, both steps), `simulate_lever`, `run_frames`, `reference_release` (solve_ivp DOP853
  rtol 1e-10), `release`, and the analyses (`tstep_sweep`, `torture`, `frame_check`, `held_check`, `selflock`,
  `release_band`, `invariance`, `elastic_check`), `bake_lever` / `analyse`.
- `px2_twin/twin/toy_pack.py`: `PARTS` has `lever`, `BAKERS["lever"]` (lazy import). Nothing else changed.
- `px2_twin/sims/toy_dynamics/test_lever_model.py` (14 tests, parametrised), `docs/twin/toy_lever_model.md`.

## Inertias (CAD export, assumed: STL x density)
| body | mass | moment | how |
|---|---|---|---|
| lever (PlateArm pair, ArmSpacer, dowels, M3x25) | 93.16 g | 1.6827e-3 kg m^2 about the pivot | sum of Iyy_com + m d^2 over the 7 members (the subagent's 1.683e6 g mm^2 confirmed) |
| midarm (2 plates, 2 screws) | 46.87 g | 5.662e-5 kg m^2 about its CoM | plane motion: m v_G^2 + I_G phi_dot^2 on the closure |
| carriage + sliders + bushings | 17.07 g | 2.50e-6 kg m^2 about its CoM | translation and tilt on the closure |
| bow at the hooks | 0.41 g (brace) to 85 g (full draw) referred to the string | M_bow(s) (ds/dtheta)^2 | shot family, BAL-01 bodies |
| total I(theta) | | 1.852e-3 to 2.538e-3 kg m^2 | the lever is 66-91 % of it |

## Tables (p2_sized): T-grid measured at every midpoint
`hooks` 1025 nodes over 32.02-139.69 deg; `stow` about 258 nodes over 7.00-32.02 deg (a node on the stow
run/arc junction at 28.23 deg). Worst against bound: Qf 0.00082 of 0.00344 N m (24 %), pull hand 0.0075 of 0.1 N,
Qc 0.0008 of 0.0157 N m, I 1.1e-8 of 2.5e-6 kg m^2, U 6e-6 of 0.017 J, string force 0.0002 of 0.4 N. No refusal.
I' is the slope of the I table in its cell (Decisions).

## T-step: both step sweeps (releases from 45, 70, 100, 134, 139.69 deg; worst of the five)
| step | baseline time | baseline speed | half-step time | half-step speed |
|---|---|---|---|---|
| 1 ms | 1.69 % | 2.32 % | 0.107 % | 1.43 % |
| 500 us | 0.846 % | 1.03 % | 0.054 % | 0.645 % |
| 200 us | 0.336 % | 0.372 % | 0.022 % | 0.276 % |
| 100 us | 0.158 % | 0.219 % | 0.012 % | 0.122 % |
| **50 us** | **0.076 %** | **0.089 %** | 0.0068 % | 0.062 % |
| 20 us | 0.029 % | 0.046 % | 0.0043 % | 0.022 % |
| 10 us | 0.013 % | 0.024 % | 0.0019 % | 0.010 % |
Against solve_ivp DOP853 rtol 1e-10 of the same equations on the same tables. T-step 0.3 %: met by both at 50 us.

## Stability (acceptance 2), 3 s of random grabbing, seed 1
Baseline: finite, inside the stops, ledger never above 0 J (created < 1e-13 J) at 50 us, 1 ms, 5 ms, hand 1x and
100x. Half-step: finite and inside, but it creates energy: 4e-5 J at 50 us, up to 0.027 J at 5 ms (ledger up to
+0.012 J). 60 Hz and 30 Hz frames: identical (difference 0.0) for both. Held still: speed 1e-12 rad/s before the fix
(float stagnation), exactly 0 after it (to be confirmed by the test run).

## Releases for p2_sized (baseline, 50 us): nominal [band over mu 0.1-0.3 and inertia x0.9-1.1]
| release | time to catch | grip speed | lever energy at catch | at stow stop | hook force / static, min |
|---|---|---|---|---|---|
| 45 deg | 45.6 ms [39.7-53.1] | 1.65 m/s [1.42-1.90] | 0.058 J [0.047-0.069] | 0.058 J | 0.995 |
| 70 deg | 30.5 ms [26.9-34.9] | 7.06 m/s [6.15-8.02] | 1.05 J [0.88-1.23] | 1.05 J | 0.94 |
| 100 deg | 24.3 ms [21.6-27.5] | 16.7 m/s [14.7-18.8] | 5.91 J [5.03-6.74] | 5.90 J | 0.89 |
| 134 deg (full draw) | 29.2 ms [25.7-33.6] | 24.0 m/s [21.1-27.2] | 12.2 J [10.3-14.0] | 12.2 J | 0.85 |
| 139.69 deg (rear stop) | 31.0 ms [27.2-35.8] | 24.7 m/s [21.6-28.0] | 12.9 J [10.9-14.9] | 12.9 J | 0.85 |
Simulated, reduced model; inertias assumed. The bow keeps 0.014 J at the catch (the string's own share). The planner's
estimate from full draw (25-31 ms, 20-25 m/s, 8.5-13.6 J) is confirmed in time and speed; the energy is at its top
(12.2 J nominal). The stops themselves are not modelled (clamps). These numbers carry the rigid string; see the
elastic check.

## Elastic check (acceptance 3), first measurement
Shot model (`shot_dynamics.simulate`, EA 222.5 kN, no damping, limb loss or rail friction) with the lever chain's
referred mass on the nock as a constant mass, bracketed by its smallest (0.197 kg) and largest value between release
and catch (0.36-3.46 kg), against the same family with an inextensible string. Arrival time: within 0.14 %. Energy
of the mass at the nock's brace crossing: 2.3-9.7 % lower with the elastic string, using the NOCK's speed. A heavy
mass leaves the decelerating string just before brace, so the mass's own speed is the right measure: re-run in
progress (`scratch/lever/s5.py`). The kink bridge (bow mass from the nock family, force and energy from the hooks
curve) costs 1.18 J of 15.6 J at full draw (hooks curve above the nock curve at the same draw).

## No self-lock (acceptance 7): established for mu 0.1, 0.2, 0.3
Smallest net return torque (string minus returning friction) over the loaded stroke: 0.0034 / 0.0028 / 0.0023 N m
(0.016 / 0.013 / 0.010 N at the grip) at 32.13 deg, the first node above the catch, where the string force itself
goes to zero. Positive everywhere; no band where the lever stays. Releases at rest from 10 angles between 32.5 deg
and the rear stop reach the catch for every mu (the slowest from 32.5 deg: 51 / 56 / ~60 ms). The returning hand
force is at least 0.73 / 0.53 / 0.37 of the pulling one.

## Held force and hand (acceptance 4)
Hand K = 25 N/mm at the grip (1175 N m/rad, assumed); the steepest fall of the pull torque is 16.7 N m/rad (at the
rear stop; peak 88.41 N at 102.6 deg): K is 70 times larger. Held after a slow pull: within 0.00013 N of
carriage_statics' pulling sense at 20 angles; let down slowly: 0.00009 N of the returning sense; lag at most 0.93 deg.

## Invariance (acceptance 8), first measurement
Inertia x0.5 and x2, hand x10: held force within 0.00013 N of statics, event angles unchanged (0 deg). Hand x0.1:
6.9 N off, because the 3 deg pull of the check was shorter than the soft hand's lag (8.6 deg) and the lever never
reached the friction edge. Fixed (the hand now grabs pre-loaded at the edge); re-run in progress.

## Decisions
- **I' is the slope of the I table in its cell, not a tabulated column.** The first bake tabulated the exact I' and
  failed T-grid at real kinks of the mechanism (the stow run/arc junction, where I' jumps; the bow's referred mass
  where the cam wrap changes, about 77 mm of draw). A uniform table cannot meet a pointwise bound on a derivative at
  a jump; the slope of the I table is the exact derivative of the I the step interpolates, so 1/2 I' w^2 matches the
  ledger's kinetic energy exactly. I meets T-grid with 200x margin. Alternative (split the stow table at the
  junction and smooth the bow mass) rejected: more tables and a smoothing that is not in the sims.
- **dbeta/ds = H / (2 Tp) of each static state** (the family's own lever ratio, what family_beta integrates) instead
  of a numerical gradient of beta: the gradient was noisy at the family's point spacing.
- **Energy guard in step 6.** A first-order step ends some steps with more energy than the work done on it (where U
  is convex). When that happens the step's speed is scaled down to the energy budget and the difference is booked as
  the scheme's loss. It is what makes "never creates energy" a property of the step rather than a hope; at 50 us it
  removes 0.0018-0.04 J of 1-12 J over a release (inside T-step). Alternative: no guard (the ledger would go
  positive by O(h^2) per step).
- **Zero speed below float resolution**: a step whose position does not change (h v below one ulp of theta) has
  speed 0. Without it a held lever crept at 1e-12 rad/s forever (the friction edge approached in steps smaller than
  the float spacing). Physically nothing (1e-12 m/s at the grip); it makes "held still is exactly zero" true.
- **Stop energy capped at what the step had** (the post-step speed overstated it by the last step's acceleration).
- **Baseline ships, not the half-step variant.** The variant's T-step error is 10x smaller in time and 1.4x in speed
  at 50 us, but it creates energy under random grabbing (up to 0.027 J at 5 ms, 4e-5 J at 50 us): it fails the
  ledger test, so by the spec's rule the baseline ships. `scheme: "baseline"` in the pack's constants.
- **Hand K = 25 N/mm** (planner: 20): 20 N/mm lags 1.16 deg at the 88 N peak, 25 N/mm lags 0.93 deg (the spec asks
  about 1 deg). The pixel rule (one pixel of hand motion < a quarter of the friction band, about 7 N at full draw)
  then needs a pointer scale finer than 0.28 mm of grip per pixel: TOY-LEVER's to set.
- **Catch event**: forward, the lever keeps its speed and the bow keeps its own kinetic energy (the string's share,
  0.014 J from full draw), booked as `E_bow`; backward, the hooks pick the string up at rest with the generalised
  momentum kept (`E_pick`). The bow's referred mass is nearly zero at brace (dbeta/ds = 0), so the jump is small.
- **Grabs and releases carry time stamps** in `run_frames` (pointer events have them); the target is read once per
  frame and ramped by step time. With releases applied at frame boundaries the 60 and 30 Hz runs would release at
  different steps.
- **Elastic check with constant masses** (simulate takes one mass): the smallest and largest referred mass between
  release and catch, both reported.

## Next steps
1. Read `scratch/lever/s5.log` (or re-run `PYTHONPATH=. python -u scratch/lever/s5.py`): held-still speeds, hand x0.1
   held error, elastic check on the mass's speed. If the energy difference stays above 5 %, add the string's
   elasticity to the model (acceptance 3: not the tolerance): e.g. near brace a second coordinate for the bow (beta)
   coupled by the string's stiffness, or the elastic correction to the energy at the catch, and re-measure.
2. Re-bake and run the targeted tests on the final code:
   `python -m pytest tests/test_line_endings.py px2_twin/sims/toy_dynamics/test_lever_model.py px2_twin/twin/test_toy_pack.py`.
   The fixture bakes the pack (build key changes with any code edit: ~5 min build + ~20 min analysis on a loaded PC).
   The analysis is slow because `held_check` calls draw_force 14 times (2 schemes + 5 variants x 2 senses): batch
   all held angles of all variants into one `_probe_string` call.
3. Tidy `test_a_held_lever_has_exactly_zero_speed` (its second assert is weak), update the numbers above from the
   final pack, add the carriage inertia-force bound (`scratch/lever/s4.py`: max m_car |a| / string force over a
   release and the friction energy it could move), state the pack's size.
4. Dev trick used here: scratch scripts pin `px2_twin.twin.build._CODE_FINGERPRINT` (in `scratch/lever/fp.txt`) so
   the build cache survives code edits; never in the repo.
