# TOY-TRIG-REF: Play mode, the trigger pushed back by the string (Gabriel 12-14): trigger tables from the latch sim in both friction senses, the break, the stays-where-you-leave-it band, and a reduced model of the trigger let go

Gabriel 12-14, his words: "Instead of a linear timeline, have it actually be a playable 'toy' model. You pull the
lever and release it midway, it snaps back. You can test the trigger getting pushed back by the string force until a
certain point by pulling it a bit and then releasing. Do you see what I mean?" And: "we have to play with what can be
pre-baked, what can be reduced to hardware-accelerated equations, and so on, all while preserving physical and
scientific accuracy."

## The feature this task belongs to
A new mode of the twin, "Play": the user drags the cocking lever and the trigger with the mouse and the real forces
answer (lever snap-back, latch catch, trigger pushed back by the string, the shot, ring-down, rest). It sits
beside the timeline mode, which stays unchanged. The whole design is in `docs/twin/TOY_PLAN.md` (the coordinator
copies the merged plan `TOY_PLAN.md` of 2026-12-15 there when queueing; read sections 0, 2, 3, 5 and 7 before you start). Facts in
this spec were read on main `b1bb5f5a` (12-14), the merge additions on main `2114bec2` (12-15); line numbers may have moved, so check each one before you rely on it.

Gabriel 12-14, on how it must run: "The 'no compute in the browser' rule is a bit arbitrary. The real intent is 'it
should run smoothly on any modern laptop or phone'." And: "once the nut slips against the sear, there's no going back
so it can stay fully baked until then. The trigger and lever 'both way realtime dynamics' is where we need the agent
to be John Carmack." So: the lever and the trigger are simulated live in the browser by the scheme below; everything
from the break onward (latch opening, shot, ring-down) is a baked run of the Python sims, replayed.

THE_SCHEME (plan section 0; the planner's prototype `C:/PX2work/scratch/toy_plan/trick_proto.py` is throwaway, read
it for the arithmetic only). Each hand-driven part is ONE coordinate x with speed v on uniform tables (index =
(x - x0) * inv, linear, no search). One fixed substep h:
1. look up inertia I, conservative torque Qc, friction capacity Qf >= 0 (and I' for the lever);
2. hand, if holding: a spring-damper to the hand's target solved implicitly in the step,
   v_try = (v + h (Qc + K (target - x)) / I) / (1 + h c / I + h^2 K / I), c = 2 sqrt(K I); hand torque
   tau = K (target - x - h v_try) - c v_try; if tau is outside the hand's limits (lever +-150 N at the grip; finger
   0..45 N, pushes only) clamp it and use v_free = v + h (Qc + tau) / I with den = 1, else v_free = v_try and
   den = 1 + h c / I + h^2 K / I; not holding: v_free = v + h Qc / I, den = 1;
3. friction as a limit on speed change: j = h Qf / (I den); v_new = 0 if |v_free| <= j, else v_free - sign(v_free) j;
4. x_new = x + h v_new; stops are clamps (x at the stop, v = 0, arriving energy recorded), never springs;
5. events are before/after comparisons on x (catch, hand-over, break) that flip a flag selecting the next table;
6. the energy ledger (hand work, friction, stops, stored, kinetic) is updated every step.
The frame loop accumulates frame time x time scale, runs whole substeps, ramps the hand's target linearly across the
substeps of the frame, and draws an interpolation of the last two states. The hand only ever applies a force; it
never writes x or v. Released means K = 0: the mechanism runs on its own equations.

Four tolerances are fixed by the plan. You may tighten them, never loosen them:
- **T-grid** (a table against its sim between table points): 0.1 % of the quantity's peak over the stroke, floors
  0.02 mm, 0.02 deg, 0.1 N.
- **T-port** (browser model against its Python reference, same scheme, same step, same events): 1e-9 relative on
  every state after every step (same arithmetic in the same order; a larger difference is a bug to find).
- **T-step** (the shipped fixed step against a tight-tolerance solution of the same equations, e.g. scipy `solve_ivp`
  at rtol 1e-10): 0.3 % on the lever's flight time and arrival speed, 0.5 % on the trigger's return time. The
  planner's prototype measured 0.07-0.25 % at 50 microseconds (lever) and 0.5 % at 10 microseconds (trigger).
- **T-state** (Play against the timeline at the same state, same holder, same model): 0.1 %, same floors.

## What to build
The reference for "you can test the trigger getting pushed back by the string force until a certain point by pulling
it a bit and then releasing". Python only.

### Facts (check them)
- `px2_twin/sims/latch_contact/sim.py`: `_pull_pose(deg, ref)` sets the trigger, then the sear, nut and string to
  their touching positions: pure geometry, independent of string force, about 9.5 ms per pose. `_finger_torque(deg,
  f_string, mu, lt, string_mode=None, fric=None, spring_scale=(1,1)) -> (tau|None, info)` is a moment balance with
  Coulomb friction in the slip sense of the forward motion; `info["lin"]` holds the affine coefficients and
  `_finger_for_tau_str(info, tau_str)` re-evaluates any string torque on the same solve (finger force = torque / 38 mm,
  the finger radius). The `fric` handle reverses the friction sense. `_static_hold` finds the break as the first angle
  on a 2^-12 deg lattice that is not held (finger torque negative in the pull sense, or the sear cannot hold the nut,
  or geometric loss of contact). `n_st < 0` returns inf (counts as held); at zero string force every pose returns inf,
  so the unloaded trigger is the spring alone: 150 N mm / 38 mm = 3.95 N.
- The p2_sized build runs the latch at its latched probe, 363.4 N: break 3.551 deg, peak pull 12.27 N, neutral angle
  -4.5 deg at rest. The cached `trigger_curve` has 59 rows (trigger, sear, nut angles, N_ns, N_st, F_trigger,
  neutral_deg). Design checks use 517 and 600 N.
- Angles: trigger + = pull, rest 0, the sim's limits 0..45, driven to 12 after the break; hardware (not in the sim):
  overtravel stop 20.51 deg, after a shot the open nut holds the sear at -31.08 deg and the sear's roller holds the
  trigger at about 15.3 deg. Pivots (p2_pick spec): nut (-185.9867, 16.0), sear (-195.43266, 9.59015), trigger
  (-215.89, 6.0). Contract angles are minus the sim's N-frame angles (`core/cycle_adapters.py` about line 1007).
- Springs in the sim are constant torques (trigger 150 N mm, sear 15 N mm). The real trigger spring (TRIG-HW,
  assumed) gives 150.3 N mm at rest and 158.7 at 3 deg. Use the sim's constants so Play agrees with the twin; state
  the difference.
- Friction: mu 0.15 nut-sear, mu_st 0.005 sear-trigger (oiled), both assumed; the nut-sear slip sense flips between
  1.5 and 2 deg, which puts a kink in the finger force.
- R6 (DESIGN_LOCK section 3, Gabriel 12-14): hold angle <= -2 deg, "the string pushes a part-pulled trigger back to
  rest, with margin". The twin runs rest 0 (hold -4.5 deg); TRIG-HOLD's bench set point (-0.33 deg rest, hold -5.26)
  is not in the twin's spec. Follow the twin's build and say so.
- Self-return and hold were only ever verified statically (the neutral angle). Stick-slip is not modelled anywhere.
  This task is the first dynamic statement about it: keep it modest and labelled.
- `docs/trig_stops/release_model.py` `run(F0, bolt_gr, k_stop, model="bow", ...)`: string point, nut, sear, bow mass
  82.6 g, penalty contacts, 1e-7 s step, no friction (energies are upper bounds), the trigger not modelled after the
  break. With hard stops at 331 N the string clears the horn 1.4-1.7 ms after the break. It is not coupled to
  shot_dynamics, which releases the string instantly.
- A subagent's parallel-axis sum from the CAD export gave about 9.3e-6 kg m^2 for the trigger halves about the pivot.
  Not a repo value: derive it.

- Planner's prototype (`C:/PX2work/scratch/toy_plan/trig_tables.py`, `trick_proto.py`; p2_sized at 363.4 N, 1/64 deg
  grid, the `contact` string model): pull-sense finger torque 466.4 N mm at rest (12.27 N), falling almost linearly
  (about -6.4 N m/rad, one cell of -22 N m/rad where the slip sense flips between 1.75 and 2.0 deg) to zero at
  3.491 deg; the return-sense torque is 369.6 N mm at rest and crosses zero at 2.934 deg, so a released trigger
  comes back from below 2.93 deg and friction holds it from there to the break. The build's own break (3.551 deg)
  is found with the `flat` string model and its reported force is the largest of four models: that is the 0.06 deg
  and up to 0.6 N difference; settle it as acceptance line 2 says. A slow scripted pull followed the build's
  `statics` curve to 0.002 N; return after a nudge to 1.47 deg: 1.46 ms against 1.468 (10 microseconds).
- The pull torque FALLS with angle all the way: under a constant finger force the trigger would run away to the
  break. The finger must be a position spring stiffer than the steepest fall (the planner used 500 N m/rad, i.e.
  about 350 N/mm at the 38 mm finger radius; the implicit solve makes any stiffness stable). When the finger's
  0..45 N limit saturates, running away is the physical answer.

### The model
THE_SCHEME with x = phi: I phi_ddot = tau_finger - Qc(phi) -+ Qf(phi), stick by the scheme's step 3 (no separate
stick test). After the break flag the tables are replaced by the spring alone. The sear and nut follow by the geometry table (their inertia is negligible before the break;
bound that claim with numbers). Finger: THE_SCHEME's implicit spring to the cursor's target, 0..45 N at the finger
radius (pushes only; the pull cap), labelled assumed. Events: break (hand over to the shot: emit an event with the state), rest stop at 0.
Expose `simulate_trigger(pack, events, dt)`.

### Added at the merge with the second plan (12-15)
- **Step variant (from the second plan, Argon).** As in TOY-LEVER-REF: implement the baseline step and the
  half-step variant (tables read at x + h v / 2, x advanced by h (v + v_new) / 2), run every stability test on
  both, ship the variant only if it passes all of them and has the smaller T-step error; `scheme` goes in the
  pack. The step stays 10 microseconds.
- **Cross-check with TRIG-HOLD's audited table (from Argon; numbers checked at the merge).**
  `docs/trig_hold/hold_twin.json` (`rows`, `loads`; made by `docs/trig_hold/hold_twin.py`) holds, per load case
  and rest setting, the hold angle, the `held` value (the least self-closing held position within 50 % of the
  break; negative = pushed back, positive = R6 fail), the break and the pull. `docs/handoffs/TRIG-HOLD.md`
  gives, at rest -0.33 deg: hold -5.26 deg, held -0.42 deg at 331 N and mu 0.30, break 3.65 deg (331 N, mu 0.05)
  and 4.28 deg (331 N, mu 0.30); at rest 0 deg: held -0.05 deg and break 3.95 deg for the same case. Read the
  file's fields before you rely on these. Your reduced model must tell the same story where it can be run on
  the same inputs.
- **The rest angle comes from the build.** p2_sized's trigger rests at 0 deg; TRIG-HOLD's bench set point is
  -0.33 deg and the twin build has not adopted it. Play shows the build's trigger, whatever the build says.
  Bake no toy-only rest preset. Say in the handoff which rest the build has.
- **Held numbers must not depend on what is assumed (from Argon).** As for the lever: the self-return limit, the
  band and the break are statics; the trigger's inertia only changes how fast it returns.

## Acceptance
1. `part=trigger` in the toy pack: sear, nut and string-seat poses and contact points and normals against trigger angle from rest to the break (pure geometry, one table), and the finger force as F = a(phi) + b(phi) x F_string for the pulling and the returning friction sense, with a node at every slip-sense flip; T-grid measured against `_finger_torque` at off-node angles and at 3 string forces (the affine law itself checked, not assumed).
2. The break angle against string force reproduces `_static_hold` on the sim's own lattice for the build's latched force and for 331, 517 and 600 N; the build's `sear_break_deg` and `peak_trigger_pull_N` are reproduced exactly; the curve and the break Play shows come from ONE of the sim's pull models (the one rule R6's hold decision uses), and the spread of the sim's models (`F_models_N`: statics, statics_cad_seat, statics_flat, legacy) is in the pack as a band.
3. The self-return limit is established, not assumed: the angle below which a released trigger returns to rest, and the band up to the break where friction holds it, for mu_ns 0.05-0.30 and mu_st 0.001/0.005, each compared with R6's neutral angle; the subagent's estimate (returns below about 3.05 deg, held from there to the break at 328 N) is confirmed or corrected in the handoff.
4. A 1-DOF trigger model stepped by THE_SCHEME at 10 microseconds (Qc = mean of the two senses, Qf = half their difference, a finger that only pushes, 0..45 N) in `px2_twin/sims/toy_dynamics/trigger_model.py` (not in the sim DAG): a slow pull reads the sim's finger force within T-grid at every angle up to the break; a release inside the band stays exactly where it was left; the return time meets T-step; random-finger torture at 10 microseconds, 1 ms and 10 ms stays finite and inside the stops; 60 Hz and 30 Hz frame loops give the same result; the inertia about the pivot is derived from the CAD export, shown, labelled assumed, with the return time from 1, 2 and 3 deg given with a band.
5. After the break: the nut and sear trajectories from `docs/trig_stops/release_model.py` at the build's latched force are baked as a timed replay table, labelled as a separate model not coupled to the shot; docs/handoffs/TOY-TRIG-REF.md with a plain summary first and ## Decisions.
6. Both steps (baseline and half-step variant) are implemented and tested; the handoff has both step sweeps and the choice; the pack's constants carry `scheme`.
7. Cross-check with TRIG-HOLD: for every load case of `docs/trig_hold/hold_twin.json` that can be run through the latch sim's own functions with that case's string force, friction and rest angle, a trigger released at 50 % of its creep returns to rest in the reduced model exactly when TRIG-HOLD's `held` is negative, and the break angle agrees within the sim's lattice; every case is in a table in the handoff (case, TRIG-HOLD, this model, agree or the cause); cases that cannot be reproduced are listed as not compared, with the reason, never dropped silently.
8. Invariance test: with the trigger inertia scaled by 0.5 and by 2 the self-return limit, the friction-held band and the break angle do not move (within the sim's lattice) and the held finger force at 20 angles stays within T-grid; the tables are baked at the build's own rest angle and no other.

## Rules
- His two rules sit above everything: "scientifically honest" and "looks like I want it to". If a rule below works
  against either, stop with a plain `needs_human` card.
- Every number is `simulated`, `measured` or `assumed` and says so. Nothing is "validated". A value from a table is
  `simulated` with its source sim; a value from a reduced model is `simulated` with basis "reduced model"; anything
  you had to invent is `assumed` and listed in the handoff.
- Never meet an acceptance line by loosening a tolerance, weakening a check, pinning a number that should be
  computed, or presenting an assumption as a simulation. If a tolerance cannot be met, report the measured value and
  stop on that line; that is a result, not a failure to hide.
- Tests compare model with model, computed in the test. Do not pin reference numbers that E37-SWITCH, a mesh refresh
  or a build change would break.
- Change no existing sim output, check, preset, pinned reference or frozen file. New code goes in new files unless
  this spec names an existing one.
- Never write `docs/established/`. Never touch `run2/`, `CLAUDE.md`, `ops/`. LF line endings. Never delete: superseded
  files go to an `_archive/` folder beside them.
- At most about 3 GB of memory and 4 processes. No FE solve and no SolidWorks unless this spec says so.
- Hand in `docs/handoffs/TOY-TRIG-REF.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
