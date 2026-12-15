# TOY-TRIG: Play mode (Gabriel 12-14): grab the trigger, pull it a bit and let go: the string load pushes it back; further, it stays; past the break it releases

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
The trigger as a thing you can feel out.

### Facts (check them)
- TOY-TRIG-REF's handoff and `part=trigger` pack: geometry table on trigger angle, finger force affine in string force
  for both friction senses, the break against string force, the stick band, `simulate_trigger`, the release replay.
- The trigger is `animated: false` in the part map and is turned by `driveBySimAngle("trigger", 0, ...)` in
  `animate.js`; its nodes are TriggerLeft, TriggerRight, TriggerReleaseBlock, TriggerPlunger, TriggerSpring,
  TriggerBlockDowel and two screws. Check how the live sample's trigger pose reaches it.
- The Trigger close-up camera (`PX2V.setCameraPreset("Trigger")`, with its cut-away) is the view Gabriel uses for
  the trigger ("Trigger close up button I really want to keep"). Grabbing must work in it.
- The trigger's free return takes a few milliseconds; at 1/20 it is still quick. Let the free-flight factor for the
  trigger be its own setting (default from TOY-TRIG-REF's return time so the return lasts about half a second) and
  show it in the chip.

- The whole creep is 3.5 deg, a few pixels of finger travel at normal zoom. Use a precision drag: while the trigger
  is held, pointer travel maps to the finger target so that rest-to-break spans about 150 px whatever the zoom,
  and the gauge is the main feedback. The pointer gives a target, never the angle.
- 10 microsecond steps are 1667 per 60 Hz frame at real time, about 0.16 ms on this PC (planner's measurement of
  the same arithmetic) and under 1 ms on the assumed phone. A trigger that is stuck with no finger on it sleeps.

### Design
- `toy/trigger.js` registered in `toy/core.js`; grab through `toy/input.js` with the trigger's motion plane and pivot.
- The string force the trigger sees is the live holder state's: latched value when the holder is `nut`, zero
  otherwise. Do not hard-code 363.4.
- If the lever is not stowed (carriage still in the string's path) the trigger can still be played with, but the
  `break` event is flagged `blocked: carriage in the string path, no model` for TOY-SHOT.

### Added at the merge with the second plan (12-15)
- **Which step is THE_SCHEME.** TOY-LEVER-REF and TOY-TRIG-REF each measure the baseline step above against a
  second-order variant (tables read at the half-step angle, position advanced by the mean of the old and new
  speed) and ship the one their tests favour. The pack's constants say which (`scheme`). The Python step that
  shipped is the scheme: port it line by line, same order of operations, and test against it.

## Acceptance
1. In Play with the bow cocked the trigger can be grabbed and dragged (mouse and touch, an enlarged hit area, orbit suspended); the sear and nut follow; at 20 trigger angles the finger force, N_ns, N_st and the poses equal the latch sim's values for the build's latched force within T-grid.
2. The JS trigger model (THE_SCHEME, 10 microseconds) reproduces `simulate_trigger` (computed in the same test) within T-port for: pull to 1 deg and release, pull to 2.5 deg and release, a release inside the friction-held band, a slow pull through the break, each also through the frame loop at 60 Hz and 30 Hz with the same end state; the released trigger returns to rest in slow motion where the reference says it does and stays where the reference says it stays, with a marker on the band whose click explains it (friction assumed).
3. A finger-force gauge shows the force now, the sim's value at this angle and the 15 N floor and 45 N cap as marks, each with provenance; the existing finger arrow scales live; with nothing latched the trigger moves against its spring alone and the gauge says so.
4. At the break the event log gets a `break` event carrying the full state; the nut and sear then play TOY-TRIG-REF's release replay in slow motion, marked as a separate model; from the break on nothing the user does changes the latch or the string (the trigger itself stays live against its spring); the string is NOT yet released in this task (the strip says the shot is not in this build yet) and `reset('cocked')` restores the latched state.
5. Default view unchanged, test_perf.py green; docs/handoffs/TOY-TRIG.md with a plain summary first, the agreement table and ## Decisions.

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
- Hand in `docs/handoffs/TOY-TRIG.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
