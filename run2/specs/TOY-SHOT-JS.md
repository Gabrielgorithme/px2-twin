# TOY-SHOT-JS: OPTIONAL, held for Gabriel (decision D9): the shot integrated in the browser, so any bolt weight plays with no wait and no server: the shot sim's equations ported and tested against the sim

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
Only if Gabriel asks for it (plan decision D9). Play's shot is a baked replay of the sim's own run (TOY-SHOT-REF,
TOY-SHOT). This task adds a faithful port of the shot equations so bolt weights off the grid need no server wait.
A port, not a new model.

### Facts (check them)
- BAL-03 (`shot_dynamics/model.py`): `state` (about line 735) and `acc` (about 766) are the right-hand side, `loads`
  (about 691) the internal loads, `Fields` (about 427) and the bicubic `CellPoly` (about 207) the string stretch;
  k = EA / (Lp + (Ts/Tp)^2 Ls) per half; tension T = Tp + k delta + c delta_dot clipped at >= 0, c = zeta sqrt(2 k
  mu), zeta 0.05 (assumed); rail friction 0.2 m_b g (assumed). Fixed-step RK4 at 0.5 microseconds, about 17 000
  steps per launch. A subagent counted about 30 beta-columns of at least 4000 nodes.
- JavaScript numbers are IEEE doubles like Python's; with the same operation order the two can agree to rounding.
  Avoid `Math.pow` for squares and anything transcendental the Python does not use. Where they differ, find the
  line, do not widen the tolerance.
- The run has non-smooth events (tension clipped at zero, separation, inelastic re-contact, the stretch table's kink
  at brace). They must happen at the same step as in Python.
- The planner measured about 100 ns for a 40-operation step in plain JS on this PC; a shot step with four bicubic
  evaluations is perhaps 5-10 times that, so a launch is of the order of 0.1 s on the PC and 0.5 s on the assumed
  phone. Measure it.
- There is no Node on this PC; TOY-SHELL's `toy/core_test.html` and the headless harness run JS without the 3D page.

## Acceptance
1. A plain-Python stepper `toy_shot_step` using only exported tables (everything BAL-03's right-hand side reads: the family's columns on beta, the string mass on s, the stretch cells, constants, the latched start) reproduces `shot_dynamics.model.simulate` for 154, 250, 400 gr and dry fire: bolt speed within 0.001 m/s, exit time within 1 microsecond, every peak load and its time within 0.1 %, energy residual no worse than the sim's; any down-sampling of the family is justified by those same measures.
2. `toy/shot_model.js` (no DOM, no three.js) reproduces the Python stepper computed in the same test for those cases and a non-reference mass (203 gr) within the same measures, with the slack time, the separations and the end condition as the same events at the same steps; the ring-down stays the baked replay unless the same agreement is shown for it.
3. Speed is measured on the bare test page and with CPU throttling 5x as the phone stand-in: microseconds per step and seconds for a full launch (about 17 000 steps); the run is spread over frames or done at load-bolt time so no frame exceeds its budget; the handoff says plainly whether a phone can do it without a visible wait.
4. In Play a bolt weight off the baked grid then plays from the JS run and the accuracy card says which source was used; for grid weights the JS run and the baked run agree within the measures above, shown in the handoff; the baked path remains and is the default.
5. docs/handoffs/TOY-SHOT-JS.md with a plain summary first, the comparison table (case, quantity, sim, Python stepper, JS, difference) and ## Decisions.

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
- Hand in `docs/handoffs/TOY-SHOT-JS.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
- **The look is locked** (Gabriel 12-09: "I really like the look of the Twin interface right now. Any visual change
  should be an option so we don't lose this."; tag `twin-look-2026-12-09`). Play is a mode he named, so it may exist,
  but it is off by default: without `?play=1` (or the Play link) the page must request no toy file, add no element and
  change no counter in `test_perf.py`. Inside Play, use the existing colours, fonts, chips and panel styles.
- **Caveats behind a click** (Gabriel 12-13: "Be careful about the approximate warning, should be explained if I click
  on it but not put a bunch of text all over the interface"): a small quiet marker, explanation on click or tap, no
  banners.
- No pictures for Gabriel of what he can see in the twin. Check visual results with numbers read from the scene; at
  most one screenshot for yourself.
- Every headless browser goes through `px2_twin/web/3d/checks/browser_lock.py` (the existing harness does it) and is
  closed in a `finally`. Stop any server you started.
- Keep `test_perf.py`'s limits. Do not add your flag to `PRESERVE_BUFFER_FLAGS` in `viewer.js`.
