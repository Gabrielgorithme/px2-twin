# TOY-LATCH-TAB: Play mode, pulling the lever all the way (Gabriel 12-14: the latch catches): latch closing, the sear dropping in and the hooks-to-nut hand-over as tables on carriage travel, with the rule for turning back early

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
The tables for the end of the cocking stroke. Python only.

### Facts (check them)
- latch_contact (`px2_twin/sims/latch_contact/sim.py`, 495 s per run, cached in the build) produces frames in phases:
  approach and rear_stop (the timeline's `latch.close`, 127 frames), `pull_away` (128), then trigger and fire frames.
  p2_sized: the closer bushing turns the nut from 46 deg starting about 5.3 mm of rear-pin travel before the stop; the
  nut passes 0 deg at 0.33 mm and the sear reaches its +2 deg stop at 0.23 mm; at the rear stop (xR -183.52) the nut
  is at -4.58 deg and the carriage holds 399.9 N. Pull-away: the holder becomes "nut" at 1.75 mm; the hand-over
  (STR-HAND, `px2_twin/twin/build.py` about line 385, the build's `handover` block) runs from 3.15 to 9.0 mm of return
  travel while the force on the carriage falls from 386 N to 0 and the force on the nut rises to 363.4 N. Latched
  string x: -182.855 (sim) against -183.135 (definition); `latch_t_mm` 2.575.
- The closing and pull-away phases are kinematic: a wedging and friction-cone rule, springs as angle nudges per
  iteration, no sliding friction, no forces (`sim.py` about line 3367 says so). `move_to` (about 1355) and `relax`
  (about 1087) are the primitives. That is why acceptance line 3 asks for evidence about reversing. A full latch run
  is 495 s: budget your reversal runs (a handful, restricted to the closing phase if the code allows).
- Sear-trigger engagement is 0.88 mm at rest; the build's break angle is 3.551 deg.
- The timeline switches the string x from draw_force's to latch_contact's seat at the start of `latch.close` (183.05 N
  against 186.03 N at that sample) and has `missing` cams, limbs and string force for about 20 samples where the
  string passes the end of draw_force `points`. TOY-TAB's finer over-travel table removes that hole for Play: check
  your tables join it without a jump larger than T-grid, or report the jump as a seam with its size.
- After the hand-over the lever carries no load. No sim covers the unloaded return stroke (the contract marks
  `stow.return_cocked` as `simulated: false`, basis `adapter`).

### Output
Tables on travel t (and the equivalent lever angle through TOY-TAB's closure) per direction, the events, the
hand-over split, the reversal result. Write a small Python function `latch_state(pack, t, direction, sear_in)` the
browser port will be tested against.

## Acceptance
1. `part=latch` in the toy pack: nut, sear, trigger and string-seat poses, contacts and the closer bushing's contact against rear-pin travel for the closing stroke and for the pull-away stroke, taken from the build's latch_contact frames; poses reproduce every frame within T-grid; the catch (sear in) and the hand-over start and end are events at the sim's own travel values.
2. The hand-over force split (force on the carriage falling to zero, force on the nut rising to the latched value) against travel reproduces the build's `handover` data within T-grid, and its work on the carriage (the kick the lever gets if released at the rear stop) is given in joules.
3. Turning back before the sear is in is established from the latch sim itself (runs that approach to several travels and reverse): either the nut pose is shown to be a function of travel alone within T-grid, or the reversal family is tabulated, or the zone is declared `no model` with its limits; the handoff says which and shows the evidence.
4. The rule for cocking with the trigger held pulled (the sear cannot catch) is stated from the sim's engagement geometry with its limit angle, labelled as a geometric rule; nothing in this pack is labelled as a force result while the sim's closing phase is kinematic.
5. docs/handoffs/TOY-LATCH-TAB.md with a plain summary first, the event table (event, travel, lever angle), and ## Decisions.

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
- Hand in `docs/handoffs/TOY-LATCH-TAB.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
