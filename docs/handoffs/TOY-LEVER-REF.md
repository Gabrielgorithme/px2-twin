# TOY-LEVER-REF: the lever let go under load

## In plain words
There is now a Python model of the cocking lever that you can grab, pull, hold and let go, with the real bow pulling
on it. It runs in small fixed time steps (50 microseconds) on tables baked from the build's own sims, and it is
written step by step the way the browser will run it. Let go from full draw, the lever reaches the catch in about
29 ms with the grip moving at about 24 m/s and about 12 J in the lever (simulated, p2_sized, friction 0.2 assumed,
masses from the CAD assumed). It comes back by itself from every angle for friction 0.1, 0.2 and 0.3, but only just
above the catch: there the string has almost no force left. Held still, the hand force is the statics' force to
0.0001 N. Random grabbing at steps up to 100 times the shipped one never blows up and never creates energy.

Treating the string as rigid is good enough: against the shot model's stretchy string, with the lever's mass put on
the string, the arrival time differs by at most 0.14 % and the energy by at most 0.42 % (limit 5 %). The one thing
the stretchy string shows that the rigid one cannot: in the last moment before brace the string slows a little
faster than the lever, so the string leaves the hooks just before the catch instead of at it. Of the two step
methods, the simpler one ships: the more accurate one creates a little energy when you shake the lever around.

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
`hooks` 1025 nodes over 32.02-139.69 deg; `stow` 259 nodes over 7.00-32.02 deg (a node on the stow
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
+0.012 J). 60 Hz and 30 Hz frames: identical (difference 0.0) for both. Held still: exactly 0 rad/s (it was 1e-12 rad/s before the
zero-speed rule: float stagnation, Decisions).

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

## Elastic check (acceptance 3)
Shot model (`shot_dynamics.simulate`, EA 222.5 kN, no damping, limb loss or rail friction) with the lever chain's
referred mass on the nock as a constant mass (simulate takes one mass), bracketed by its smallest (0.197 kg) and its
largest value between release and catch, against the same family with an inextensible string, (m + M_bow(s)) s'' +
1/2 M_bow' s'^2 = -dU/ds, solve_ivp rtol 1e-10. Simulated, reduced model.

| release | mass | arrival time, elastic / rigid | difference | mass speed at brace, elastic / rigid | energy difference | string (nock) speed |
|---|---|---|---|---|---|---|
| 139.69 deg | 0.197 kg | 17.123 / 17.098 ms | +0.14 % | 12.572 / 12.599 m/s | -0.42 % | 12.233 m/s |
| 139.69 deg | 3.461 kg | 65.761 / 65.760 ms | +0.002 % | 3.007 / 3.007 m/s | -0.00 % | 2.906 m/s |
| 134 deg | 0.197 kg | 17.304 / 17.280 ms | +0.14 % | 12.203 / 12.227 m/s | -0.39 % | 11.898 m/s |
| 134 deg | 2.377 kg | 55.354 / 55.352 ms | +0.004 % | 3.521 / 3.521 m/s | -0.00 % | 3.395 m/s |
| 100 deg | 0.197 kg | 19.641 / 19.627 ms | +0.07 % | 8.456 / 8.462 m/s | -0.15 % | 8.335 m/s |
| 100 deg | 0.407 kg | 27.368 / 27.362 ms | +0.02 % | 5.889 / 5.890 m/s | -0.03 % | 5.822 m/s |
| 70 deg | 0.197 kg | 26.099 / 26.095 ms | +0.01 % | 3.669 / 3.669 m/s | -0.01 % | 3.542 m/s |
| 70 deg | 0.357 kg | 34.858 / 34.854 ms | +0.01 % | 2.724 / 2.724 m/s | 0.00 % | 2.588 m/s |

Largest: time 0.14 %, energy 0.42 %, both under 5 %: the string's elasticity is not added. Where the string leaves
the hooks: in the rigid model the hook force stays at least 0.80 of the static string force in every release (band
rows); in the elastic model the string (nock) arrives at brace 2.7-5 % slower than the mass, so the string leaves the
hooks in the last part of the stroke before brace (where the static force is already near zero); the lever's energy
is unaffected (above). Stated, not modelled.

First measurement (kept for the record): the same runs compared with the nock's speed gave 2.3-9.7 %; a heavy mass
leaves the decelerating string just before brace, so the mass's own speed is the quantity that matters for the lever.

The kink bridge: the bow's referred mass comes from the nock family, the string force and energy from the hooks
curve. Cost: the hooks curve holds 1.18 J more than the nock curve at the same draw at the rear stop (15.65 J above
brace), 1.11 J at full draw, 0.50 J at 100 deg, 0.07 J at 70 deg. The model uses the hooks curve, which is the one
the lever actually pulls; the bow mass differs between the two holders only through the string's path near the kink.

## No self-lock (acceptance 7): established for mu 0.1, 0.2, 0.3
Smallest net return torque (string minus returning friction) over the loaded stroke: 0.0034 / 0.0028 / 0.0023 N m
(0.016 / 0.013 / 0.010 N at the grip) at 32.13 deg, the first node above the catch, where the string force itself
goes to zero. Positive everywhere; no band where the lever stays. Releases at rest from 10 angles between 32.5 deg
and the rear stop reach the catch for every mu (the slowest, from 32.5 deg: 51 / 56 / 63 ms). The returning hand
force is at least 0.73 / 0.53 / 0.37 of the pulling one.

## Held force and hand (acceptance 4)
Hand K = 25 N/mm at the grip (1175 N m/rad, assumed); the steepest fall of the pull torque is 16.7 N m/rad (at the
rear stop; peak 88.41 N at 102.6 deg): K is 70 times larger, so the lever can be stopped anywhere; the 20 held
angles (35.5-136.2 deg) include the whole falling part past the peak, and every one ends exactly still. Held after a
slow pull: within 0.00012 N of carriage_statics' pulling sense (solved at the held angle) at 20 angles; let down
slowly: 0.00009 N of the returning sense; lag at most 0.93 deg. A hand saturated at 150 N from 5 deg past the peak
only speeds up and reaches the rear stop with energy, its ledger closed (test).

## Invariance (acceptance 8)
Inertia x0.5 and x2, hand x0.1 and x10, held after a slow pull / let-down at 20 angles: within 0.0028 N of
carriage_statics at the held angle (hand x0.1, lag 9.3 deg), 0.00015 N for the others (largest change against the
nominal: 0.0026 N, in the pack for the accuracy card); the catch and stop angles do
not move (0 deg). Pack: `invariance.largest_held_force_change_N`, `largest_held_err_vs_statics_N`,
`largest_event_angle_change_deg`. (A first run gave 6.9 N for hand x0.1: its 3 deg pull was shorter than the soft
hand's lag and the lever never reached the friction edge; the hand now grabs pre-loaded at the edge.)

## The carriage's own inertia in the slot normals (not modelled; bounded)
The statics give the slot normals for the string force alone. During the snap-back the carriage (17.07 g) is
accelerated up to 1226 m/s^2 (from the rear stop; 1156 from full draw, 563 from 100 deg), an inertia force up to
20.9 N, largest near the catch (34 deg) where the string force is near zero. Bound, assuming that force loads the
slots like the same increment of string force: it could move the friction energy of a release by up to 0.34 J (of
3.95 J friction and 12.9 J at the catch, i.e. 2.6 %) from the rear stop, 0.15 J from 100 deg, 0.02 J from 70 deg.
That is inside the inertia band (+-10 %); stated, not modelled.

## The pack
`GET /api/twin/toy_pack?build=p2_sized&part=lever`: tables `hooks` and `stow` (float64 in JSON), the constants
(`scheme`, h, K, limits, stops, catch), every analysis above with its provenance. About 520 kB JSON, 213 kB gzipped
(the analysis rows are most of it; the tables the browser needs are I, Qc, Qf, U on 1025 + 258 nodes, about 40 kB
as float64).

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

## Tests
`python -m pytest tests/test_line_endings.py px2_twin/sims/toy_dynamics/test_lever_model.py px2_twin/twin/test_toy_pack.py`
on the final code (fresh build key): 42 collected, 42 dots, no failure, run to [100%] and the warnings summary
(one fastapi deprecation warning); the process ended without its closing summary line (cut at exit), so the lever
tests and line endings were run again on the cached pack: 32 collected, 32 passed, exit code 0 (this pytest setup prints no closing summary line). The fixture bakes the lever pack:
1652 s on this PC under load, of which about 17 min was the p2_sized build itself (the build key hashes all sim
code) and the rest the analyses (most of it the 14 draw_force calls of the held-force references).

## Ideas (not acted on)
- Batch every held-force reference of a bake into one draw_force call (bake time from ~10 to ~3 min).
- The analysis rows make most of the pack's 520 kB; the browser needs only the tables and constants (~40 kB): a
  `?slim=1` view, or a separate `lever_report` part.
