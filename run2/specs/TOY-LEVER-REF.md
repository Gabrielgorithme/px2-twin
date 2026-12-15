# TOY-LEVER-REF: Play mode, step 3 (Gabriel 12-14): the lever let go under load: a reduced dynamic model in Python, its error against the elastic-string equations measured, its numbers for the real bow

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
The reference model for "you pull the lever and release it midway, it snaps back". Python only. The browser port is
TOY-LEVER; it will be tested against this file step for step, so write the step exactly as THE_SCHEME above: scalar
arithmetic in a fixed order, uniform-table look-ups by index, no numpy inside the step. This task is where the
scheme is proven on the real model, so the stability tests matter as much as the numbers.

### Facts (check them)
- No sim has lever-side masses or any model of a let-down. The CAD export
  `data/cad_exports/2026-12-07_p2/mass_properties_load.json` with `groups.json` gives (STL x density, assumed):
  lever group 93.16 g, midarm 46.87 g (inertia about its own centre of mass 5.66e4 g mm^2), carriage 15.87 g, sliders
  and bushings about 1.2 g. A subagent summed the lever group's inertia about the pivot to about 1.683e6 g mm^2: that
  is not a repo value; derive it yourself and show the sum.
- The bow's inertia is in the shot family: `shot_dynamics/model.py` `referred_bow_mass_beta`, `Family.m_bow`, `m_str`,
  `mu_beta_terms`, built by `sim.py` `family_setup` and cached as `TwinService._Build.setup`. The shot model's state is
  (s, s_dot, beta, beta_dot): nock draw and cam pay-out, with an elastic string between them (`Fields`, `CellPoly`,
  `simulate`). Note the shot family is built for the nock's kink, the cocking curve for the hooks' kink (4.4 mm):
  say how you bridge that and what it costs.
- TOY-TAB's pack gives the hooks curve, both friction senses of carriage_statics, and the closure. Friction is
  mu |N| in the slots only (mu 0.2 assumed); no friction at pivots or hooks. During fast motion the normals differ
  from statics by the carriage's own inertia force (16 g): bound it and say so.
- Planner's throwaway estimate (`C:/PX2work/scratch/toy_plan/lever_proto.py`, hand-lumped inertias, crude friction):
  from full draw the lever is at the catch position in 24.7 ms without friction and 31.2 ms with it, grip speed 25.5
  and 20.2 m/s, 13.6 and 8.5 J in the lever chain. Treat as an order of magnitude only.

### The model
- Coordinate theta. T = 1/2 I(theta) theta_dot^2 with I = I_lever + midarm (its real plane motion) + carriage and
  sliders x (dx/dtheta)^2 + bow referred mass at the hooks x (dx/dtheta)^2. Equation: I theta_ddot + 1/2 I'
  theta_dot^2 = Q_string + Q_friction + Q_hand, Q_string = -dU/dtheta from the hooks curve.
- Friction: Qc = minus the mean of the two statics senses' torques, Qf = half their difference (>= 0); the scheme's
  step 3 then gives stick and slip with no chatter. State what Qf is on the return stroke (the returning sense of
  carriage_statics, not a copy of the pulling one).
- Hand: THE_SCHEME's implicit spring-damper, limit 150 N at the grip (the design's hand limit). K is `assumed`:
  large enough that a slow pull tracks within about 1 deg at the peak and that K exceeds the steepest fall of the
  pull torque with angle (the hand force falls from 88 N to about 55 N after its peak: under a constant force the
  lever would run away, so a position hand is the honest one), small enough that one screen pixel of hand motion
  changes the force by less than a quarter of the friction band. The planner used 20 N/mm at the grip. The hand is
  the user, not the bow; label it so.
- Planner's prototype results to beat or correct (p2_sized, hand-lumped inertias): tables of 1024 nodes: hand force
  error 0.004 N, string force 0.009 N; held force against statics 0.0004 N; releases from 134 / 100 / 70 deg reach
  the catch in 29.31 / 24.85 / 30.64 ms, within 0.10 % (time) and 0.25 % (speed) of the tight solution; identical
  results at 60 and 30 Hz frames; hook force never below 0.62 of its static value.
- Events: string reaches brace at the catch angle (the hooks leave the string; from there the lever is unloaded and
  the bow keeps its own small kinetic energy: state what you do with it and why); stow stop at 7 deg (report arrival
  energy; bring the lever to rest there, marked `assumed`); rear stop at 139.69 deg (hard limit).
- Above the catch angle the string cannot push the hooks forward faster than the lever goes: check the hook force
  stays positive in every run; if it does not, the string leaves the hooks earlier and the model must say so.

### The elastic check
Run the shot model's equations (elastic string, bow coordinate) with the bolt replaced by the lever chain's referred
mass at the nock (position-dependent; if `simulate` only takes a constant mass, bracket with the smallest and largest
referred mass and compare the 1-DOF model at the same constant mass). Report arrival time and energy differences.

### Output
Add `part=lever` to the toy pack: uniform tables on theta of I, I', Qc, Qf and the stored energy U (float64 in the
pack; say the size), the constants (K, limits, step, stops, event angles), the measured T-grid and T-step errors,
the elastic-check result and the band, each with provenance. Expose `lever_step(pack, state, h, target)` and
`simulate_lever(pack, events, dt)` (events = step-stamped grab / target / release) returning the trajectory the
browser test will compare with, and `run_frames(pack, script, fps)` implementing the frame loop.

### Added at the merge with the second plan (12-15)
- **A second-order step to measure against the baseline (from the second plan, Argon; checked at the merge).**
  Variant: read I, I', Qc, Qf at x + h v / 2 instead of x, and advance x by h (v + v_new) / 2. On the planner's
  prototype tables, free flight only (`C:/PX2work/scratch/toy_merge/proto/step2_check.py`), the error on the
  time to the catch fell from 0.07-0.10 % to 0.0001-0.0009 % at 50 microseconds and from 1.4-2.2 % to
  0.03-0.18 % at 1 ms; the arrival speed improved less and not in every case (0.005-0.11 % against 0.14-0.25 %
  at 50 microseconds). Not checked at the merge: the variant with the hand attached, the stick rule, the
  energy ledger under torture. Implement both, run every test of acceptance 1, 2 and 4 on both, and ship the
  variant only if it passes all of them (the ledger never positive, a held lever at exactly zero speed, the
  same result at 60 and 30 Hz) and its T-step error is smaller. Otherwise ship the baseline. Write the choice
  and both step sweeps in the handoff and `scheme` in the pack's constants. The step stays 50 microseconds
  either way: the second plan's 1/960 s step is not used (a 1.5 ms trigger return is 1.4 such steps, and a
  1/20 slow-motion frame is less than one).
- **Does the lever come back from everywhere? (from Argon)** Nothing in the scheme forces it: the lever returns
  only where the string's torque is larger than what friction can hold. Planner's check on the prototype tables
  at mu 0.2 (return friction assumed equal to pulling friction): friction is at most 0.33 of the string torque,
  and the smallest net return torque is 0.05 N m at 32.6 deg, just above the catch, so the margin there is thin.
  Establish it on the real returning-sense tables for mu 0.1, 0.2 and 0.3.
- **Held numbers must not depend on what is assumed (from Argon).** At rest every term that carries an assumed
  input (inertia, hand stiffness and damping) is zero, so the held hand force is the statics table's. Test it:
  it is what lets the accuracy card say that only the motion, never a held number, rests on assumed inertias.

## Acceptance
1. A 1-DOF lever model (inertia of lever, midarm, carriage and the bow's referred mass; generalised string force from the hooks curve; slot friction; the virtual hand) stepped by THE_SCHEME of this spec at 50 microseconds in `px2_twin/sims/toy_dynamics/lever_model.py`, not registered in the sim DAG, on uniform tables whose T-grid error against the sims is measured; against a tight-tolerance solution of the same equations it meets T-step for releases from 5 angles, and the step sweep (1 ms to 10 microseconds) is in the handoff.
2. It cannot misbehave, shown by test: random grabs and releases for 3 s with the hand 1x and 100x stiff at steps of 50 microseconds, 1 ms and 5 ms stay finite and inside the stops with the energy ledger never positive beyond 1e-6 J (the scheme may lose energy, never create it); the same scripted pull-hold-release driven through a 60 Hz and a 30 Hz frame loop gives the same catch time, stop energy and final state to T-port; a lever held still has speed exactly zero.
3. The rigid-string reduction is measured against the shot model's elastic-string equations with the lever's referred mass on the nock, for releases from 4 angles: arrival time and energy differences are in the handoff and the pack; if either exceeds 5 % the string's elasticity is added before hand-in (not the tolerance widened); the hook force stays positive in every run or the model says where the string leaves the hooks.
4. Held by the hand model after a slow pull the hand force equals carriage_statics' pulling-sense value within T-grid at 20 angles, and the returning sense when let down slowly; the hand's stiffness exceeds the steepest fall of the pull torque so the lever can be stopped anywhere, and saturating the 150 N limit past the peak runs away as it physically would (both tested).
5. For p2_sized the handoff gives, with a band over mu 0.1-0.3 and the inertia's uncertainty: time to the catch, grip speed, energy at the catch and at the stow stop, for releases from 45, 70, 100, 134 and 139.69 deg (the planner's estimate, 25-31 ms, 20-25 m/s, 8.5-13.6 J from full draw, confirmed or corrected; the stop itself stated as not modelled); inertias derived from the CAD mass export, shown, labelled assumed; `docs/twin/toy_lever_model.md` documents the model; docs/handoffs/TOY-LEVER-REF.md with a plain summary first and ## Decisions.
6. Both steps (baseline and the half-step variant of this spec) are implemented and run through the tests of acceptance 1, 2 and 4; the handoff has both step sweeps and the choice with its reason; the pack's constants carry `scheme`; the variant ships only if it passes every stability test and has the smaller T-step error.
7. No-self-lock, established: for mu 0.1, 0.2 and 0.3 the smallest net return torque (string minus returning-sense friction) over the loaded stroke and its angle are in the handoff and the pack, and a lever released at rest from 10 angles between the catch and the rear stop reaches the catch in the model; if some mu gives a band where the lever stays, the band's limits are reported as a finding and written in the pack (it is a result, not a failure).
8. Invariance test: with the inertia table scaled by 0.5 and by 2, and the hand stiffness by 0.1 and by 10, the held hand force at 20 angles stays within T-grid of carriage_statics and the catch, hand-over and stop angles do not move; the measured largest change is written in the pack for the accuracy card.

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
- Hand in `docs/handoffs/TOY-LEVER-REF.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
