# TOY-SAFE: the cross-bolt safety in Play: a Safe / Fire switch that stops the trigger where SAFE-NEW's geometry stops it

**Coordinator 12-22: no longer held.** Use SAFE-REAL's stop angle, not SAFE-NEW's. The safety bolt's 3.0 mm slide is part of the task (its CAD part exists), in Play and as a short timeline step.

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
A Safe / Fire switch in Play's strip. On Safe, the trigger stops at the angle where the safety bolt stops it. It is a
stop, so it uses the scheme's stop rule (a clamp, the arriving energy recorded), nothing new. Plan A left the
safety out because no sim models it as a mechanism; the second plan (Argon) pointed out that its stop angle is an
established geometric fact, and a stop needs nothing more. A switch, not a draggable bolt: the bolt's own push
(3.0 mm, about 9 N, a ball detent) has no model and is not played.

### Facts (checked at the merge; check them again, SAFE-GLUE and TRIG-STOCK may have moved them)
- `docs/handoffs/SAFE-NEW.md`: a Ø4 bolt in a TriggerLeft pocket; on Safe the trigger stops at 1.03 deg absolute
  (nominal), 0.16 to 1.91 deg over the hole and trigger tolerances; the stop is fixed in absolute angle, so the
  free travel is 1.03 deg minus the rest angle; Safe engages only for a rest between -1.6 and +0.10 deg.
- The build's trigger rest is 0 deg on p2_sized (TRIG-HOLD's bench set point of -0.33 deg is not in the twin build).
- The break is near 3.5 deg, so on Safe the trigger cannot reach it at any tolerance (1.91 < the break).

### What to do
1. Find where the stop angle lives as data (a latch spec field, a CAD snapshot, or SAFE-NEW's script). Bake it
   into the trigger pack with its tolerance band, provenance and source. If it exists only as prose in a handoff,
   derive it from the geometry the handoff used and show the derivation; do not type 1.03.
2. Python reference first (`trigger_model.py`: an upper stop at the safe angle when `safe` is on), then the JS
   port, tested against it within T-port.
3. Switching to Safe is allowed only where the real bolt could go in: trigger at or below the stop angle and the
   build's rest inside the engagement window. Otherwise the switch refuses and a marker says why.
4. Show the bolt's position in 3D only if the CAD export has the bolt as a part that can be placed in both
   positions from data; otherwise the switch and the stop are the whole feature and the handoff says so.
5. Markers: the stop angle's tolerance band (0.16 to 1.91 deg) on click; "the bolt's own motion is not modelled".

## Acceptance
1. The safe stop angle and its tolerance band are in the trigger pack with provenance and source, derived from data or geometry (shown in the handoff), not typed; if SAFE-GLUE or TRIG-STOCK changed the geometry the current value is used and the handoff says which.
2. On Safe, a finger at the 45 N cap stops at the safe angle in the Python model and in the page (within T-port), the latch does not release, the finger force gauge shows the cap, and the released trigger returns to rest as TOY-TRIG-REF's model says; the same at 60 and 30 Hz frames.
3. The switch refuses where the bolt could not physically go in (trigger past the stop angle, rest outside the engagement window), with a marker explaining why; markers for the tolerance band and for the bolt's unmodelled motion open on click; with Play off nothing is added to the page.
4. Default view unchanged, test_perf.py green; docs/handoffs/TOY-SAFE.md with a plain summary first and ## Decisions.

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
- Hand in `docs/handoffs/TOY-SAFE.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
