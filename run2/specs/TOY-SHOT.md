# TOY-SHOT: Play mode (Gabriel 12-14): past the break the shot fires, replayed from the shot sim's own run for that bolt; ring-down; everything comes to rest; dry fire honest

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
The whole loop closed: cock, load, shoot, rest, cock again. The shot is a replay: from the break event on, Play's
clock indexes the baked run. No shot physics in the browser.

### Facts (check them)
- TOY-SHOT-REF's handoff: `part=shot&bolt_gr=` packs, the bolt grid, `replay(pack, t)` in
  `px2_twin/twin/toy_shot_pack.py` written to be ported line by line, the bow table on beta for the shapes.
  TOY-TRIG emits the `break` event (with `blocked` when the carriage is in the string's path) and plays the nut and
  sear release replay.
- Today's shot mode: `shot.js` (Load, Shoot, slow motion 1/100-1/2000 default 1/400, bolt slider 100-600 gr with
  154 / 250 / 400 marked, dry-fire switch with a warning chip, EA 75 / 300 / 1200 kN and the build's own), `hud.js`
  (every value one payload field, display conversions only). The bolt is drawn by `shot.updateBolt` from
  `poses.bolt` and `info.bolt.display_pose` (the nearest designed bolt: B154 / B250 / B400). Reuse the drawing and
  the HUD's layout; feed them the live sample.
- The shot sim releases the string instantly. The latch's opening (0.4-2.3 ms, TRIG-STOPS' separate model) is shown
  beside it by TOY-TRIG's replay; the release model's own estimate of its cost is -0.010 of efficiency (assumed).
  That goes behind a marker on the efficiency read-out, together with BAL-03's "lumped, upper estimate" statement
  (best estimate 0.04-0.08 lower; nothing measured).
- The timeline's ring-down is thinned for display and its dry fire is blended to rest for display only
  (TWIN-SMOOTH, TWIN-RING, TWIN-DRYFIRE handoffs). Keep the same honesty: a blend is a blend and says so.
- The ring-down lasts on the order of 100 ms. At 1/400 that is most of a minute: hence the easing time scale. The
  easing changes only the clock, never the data.
- Limbs past brace: the timeline holds the brace limb shape while the axle and cam follow the poses. Do the same
  and keep its marking.
- The seams (plan section 0): break -> shot start (blend inside the slack interval, 0.25 ms on p2_sized, marked);
  latch opening (separate model, marked); end of ring-down -> rest (display blend, marked).
- The plan's decision D5 (firing with the carriage still back): the default is "does not fire, marker says no model".
  If the coordinator's note on this task says Gabriel chose otherwise, follow the note.

### Design
- `toy/shot.js`: the glue between the state machine and `toy/replay.js` (the port of `replay`, no DOM, no three.js);
  holder `free` from the break to the end of the ring-down, then `brace`. A "Load bolt" control in the strip
  (enabled when cocked), the bolt slider and EA buttons reused from the shot tray.
- Start points: `reset('ready')` = cocked, stowed, bolt loaded.
- The bolt leaves the view as today (follow-bolt camera option unchanged).

### Added at the merge with the second plan (12-15)
- **A bolt can be loaded only when the carriage is out of the way (from the second plan, Argon; checked).** The
  timeline already has this rule: it puts the bolt on the rail only when `carriage_to_string_clearance_mm`
  (stow_kinematics' `plate_to_string_clr_mm`) is at least `BOLT_SHAFT_R_MM` (2.5 mm, in
  `px2_twin/core/cycle_smooth.py`; see `cycle_adapters.py` near the `_sm_bolt_rail` calls). Use the same quantity and the same
  constant, read from the pack, for the "Load bolt" control: enabled when the bow is cocked and the clearance at
  the lever's current position is at least that value; otherwise disabled, with a quiet marker whose click says
  the carriage is in the bolt's place. With a bolt loaded the plan's default for D5 still holds for anything the
  user can then do (lever pulled back again, dry fire with the carriage back): no model, no shot, a marker.

## Acceptance
1. In Play, cocked, lever stowed, a bolt loaded: pulling the trigger through the break starts the baked shot for the chosen bolt; the bolt, string, cams and limbs move by `replay` in slow motion (default 1/400, easing to 1/20 through the ring-down, the factor always shown and changeable); the HUD's shot numbers (bolt speed now and at exit, energy, efficiency, time since release, Tp, Ts, axle and tip loads now and at their peak) come from the pack with provenance `simulated`, basis `shot_dynamics, replayed`.
2. The JS `replay` equals the Python `replay` (computed in the same test) within 1e-9 relative at 200 times across launch and ring-down for 154, 250, 400 gr and dry fire; Play against the timeline: exit speed, exit time and peak loads equal the server timeline's (same build, bolt and EA, fetched in the test) exactly as stored, and at 10 shot times the sample's scalars agree within T-state; the known seam at release (draw_force's latched state against the shot's start: 0.268 mm of string, 0.89 deg of cam) is blended inside the sim's own slack interval and marked as today, not hidden.
3. Bolt weights on the baked grid start with no wait; another whole-grain value shows `computing` once, then is kept; the pack for the selected bolt is fetched when the bolt is loaded, never at the break; nothing is interpolated between bolt weights (a test loads 203 gr and checks the pack is its own run).
4. No bolt loaded gives a dry fire: today's warning chip, the run to the model's valid end, then a display-only settle to rest carrying a marker whose click says the bow's motion after that point is not modelled; with the carriage still in the string's path the shot does not start and a marker says no model exists for that case; after any shot the state settles to `rest, uncocked` (nut open, sear and trigger where the sim leaves them; the trigger stays live against its spring throughout) and the lever can cock again without a reset.
5. Default view unchanged, test_perf.py green; docs/handoffs/TOY-SHOT.md with a plain summary first, the agreement table and ## Decisions.
6. The "Load bolt" control follows the timeline's own rule: enabled only when cocked and the stow table's clearance at the current lever position is at least `BOLT_SHAFT_R_MM`, both read from the pack (not typed into the page); a test steps the returning lever through 10 positions and compares the control's state with the rule computed in the test; when disabled a quiet marker explains why on click.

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
- Hand in `docs/handoffs/TOY-SHOT.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
