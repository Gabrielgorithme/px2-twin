# TOY-LEVER: Play mode, first playable slice (Gabriel 12-14): pull the lever and the bow follows with the sims' forces; let go midway and it snaps back, in slow motion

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
The first thing Gabriel can play with: the lever with the real force curve and a physical snap-back.

### Facts (check them)
- TOY-SHELL gives the mode, the grab, `toy/core.js` (fixed-step clock, events), `live_sample.js` and the test pages.
  TOY-TAB serves `GET /api/twin/toy_pack?build=&part=cocking`; TOY-LEVER-REF adds `part=lever` and
  `px2_twin/sims/toy_dynamics/lever_model.py` `simulate_lever`. Read both handoffs first.
- The live sample must carry what the existing consumers read. Animator: poses lever, midarm, carriage, the three
  cushions (ride with the carriage), cam_left/right, limb_tip_left/right (cams and tips: axis [0,0,1]); polylines
  limb_{left,right}_{upper,lower} (31 points), string_primary_left/right, cable_secondary_left/right. Right-side
  shapes are mirrors of the left in the contract (basis `mirrored`): keep that marking. The cam string wraps
  (`camPose`/`camWrap` in `animate.js`) read the payload by index: make sure they work on the live sample.
- The hand and finger arrows are placed by the viewer (`computeExtraForces` in `viewer.js`, reads
  `S.payload.samples[idx]`); `hand_on_lever` is value-only in the contract.
- In slow motion the lever's flight (tens of ms) lasts about half a second at 1/20.

### Design
- `toy/tables.js` (pack loader into `Float64Array`s, uniform-index linear look-up exactly as the pack declares,
  clamped at the table ends because the stops are inside them), `toy/lever.js` (the step of THE_SCHEME, the same
  arithmetic order as the Python reference, no allocation in a step), `toy/gauge.js`.
- The frame loop is the trick's other half and lives in `toy/core.js`: accumulator, whole substeps, hand target
  ramped across the frame's substeps, drawn state interpolated between the last two steps, a sleeping part (stuck,
  no hand) costs nothing. The planner measured 97 ns per held step in plain JS on this PC (334 lever steps per
  60 Hz frame = 0.03 ms); a mid-range phone is assumed 5 times slower. Record your own number in the handoff.
- The pointer gives a target angle (ray onto the lever's plane, angle about the pivot). It never sets the lever's
  angle. On release the target is dropped (K = 0), not eased.
- One clock: real time while a part is held; on release the time scale eases to the free-flight factor; on grab it
  eases back to 1. Substeps per frame are capped; when the cap bites the clock slows and the chip shows the real
  factor. Never skip physics steps.
- Numbers on screen refresh at about 10 Hz; the 3D every frame.
- The state strip's holder chip is live: `brace` below the catch angle, `hooks` above it.
- The nut, sear and trigger do not move yet. At the rear stop the lever simply stops (TOY-LATCH adds the catch):
  the strip says "latch: not in this build yet" until then.
- Start points for tests and for him: `reset('rest')`, `reset('half_draw')`.

### Added at the merge with the second plan (12-15)
- **Which step is THE_SCHEME.** TOY-LEVER-REF and TOY-TRIG-REF each measure the baseline step above against a
  second-order variant (tables read at the half-step angle, position advanced by the mean of the old and new
  speed) and ship the one their tests favour. The pack's constants say which (`scheme`). The Python step that
  shipped is the scheme: port it line by line, same order of operations, and test against it.

## Acceptance
1. In Play, dragging the lever from the catch angle to the rear stop bends the limbs, turns the cams and moves the string from the pack's tables; at 20 lever angles every shared scalar and pose (string force, Tp, Ts, hand force, strain, cam angle, lever/midarm/carriage poses) equals the sims' hooks-curve value within T-grid, read back from the page.
2. The JS lever model (THE_SCHEME, the same step as TOY-LEVER-REF) reproduces `simulate_lever` computed in the same test, same event list, within T-port for: a slow pull to 100 deg and release, a release from full draw, a re-grab in mid flight, a slow let-down; the same script driven through the page's frame loop at 60 Hz and at 30 Hz (a test clock, not wall time) ends in the same state; a held lever does not creep or buzz (speed exactly 0); the energy ledger never shows created energy beyond 1e-6 J; the physics time per frame is measured and shown (target <= 0.2 ms on the test machine).
3. Releasing the lever starts slow motion (default 1/20, shown in the strip's time-scale chip, changeable); it swings back to the catch position, the string stops at brace, the lever goes on to the stow stop and rests there with the arrival energy shown and a small marker whose click explains that the stop is not modelled.
4. A force gauge at the grip shows the hand force now, the sims' quasi-static value at this angle and the 150 N limit, each with its provenance; the lever lags the cursor through the virtual hand (marked assumed on click); the existing hand force arrow scales live; from stowed to the catch angle the gauge reads no load and says no model exists there.
5. Default view unchanged (no toy request without the flag, test_perf.py green); docs/handoffs/TOY-LEVER.md with a plain summary first, the agreement table (state, quantity, Play, sim, difference), and ## Decisions.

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
- Hand in `docs/handoffs/TOY-LEVER.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
