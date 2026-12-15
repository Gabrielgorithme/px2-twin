# TOY-SHELL: Play mode, step 2 (Gabriel 12-14): the mode's shell: an off-by-default Play mode, grabbing the lever with the mouse, a live-sample path beside the timeline, a deterministic clock and its test harness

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
The frame the rest of Play hangs on. No physics yet beyond the lever linkage's geometry.

### Facts (check them)
- The default page is `px2_twin/web/3d/ws_v/a/index.html?build=p2_sized` (one document: `viewer.js`,
  `ws/workstation.js`, `ws_v/a/a.js`). `index.html` is the bare 3D page the older self-tests open.
- Everything is driven by `setU(u)` in `viewer.js` (about line 1447): `frameAt` -> `blendFrame` ->
  `S.anim.update(S.cur, S.drawFrame)` -> bolt -> overlays -> read-out, HUD, effort, FE -> hooks -> `draw()`. It is
  index-bound throughout (`S.payload.samples[i]`). Do not change it. Add `applyLive(state)` beside it.
- The Animator (`animate.js`) reads poses from `this.payload.samples[i].poses` (`{origin_B, axis_B, angle_deg}`;
  lever, midarm, carriage use axis [0,-1,0]; the contract's lever angle is minus theta about (-229.89, 0, 6)) and
  shapes from the draw frame's `polylines`. The low-disturbance route: a one-sample "live payload" in the contract's
  format, mutated in place, with the Animator pointed at it while Play is on (`frameIndex` 0, no blend). Calling
  `usePayload` per frame rebuilds limb rigs and tubes: don't.
- Drawing is on demand (`draw()` queues one rAF). Play runs its own rAF loop only while Play is on.
- Pointer: OrbitControls registers its `pointerdown` on the canvas first and returns early when `enabled === false`.
  A capture-phase `pointerdown` on the parent (`#view`) can test the hit (`pickAt` raycasts `S.parts`; the lever's
  nodes are `S.anim.rigid.lever.nodes`: ArmSpacer, PlateArm, PlateArm_M and their screws), set
  `controls.enabled = false` and take pointer capture; restore on `pointerup` / `pointercancel`. Guard the
  click-select on `pointerup` so a drag does not select.
- Options that keep the look lock: a URL flag that is not remembered, plus a link in the More panel's existing
  "Modes" group (`ws_v/a/index.html` about line 64). Examples to follow: PERF-5's `?perf=1` row, VIEW-MESH's
  `?femesh=1`.
- Tests: `conftest.py` `twin_server`; CDP through `checks/browser_life.Headless`; the in-page self-test pattern at
  the end of `viewer.js` (`?selftest=...` writes JSON into `<pre id="selftest">`). Under headless virtual time do not
  rely on rAF: drive `step(n)` directly, as the tests drive `Playback.advance(dt)`.
- There is no Node on this PC. JS runs in the headless browser only.

### Design
- New folder `px2_twin/web/3d/toy/`: `core.js` (clock, event queue, state record, registry of sub-models with
  `rhs`/`events`), `linkage.js` (closure, poses), `live_sample.js`, `input.js` (grab, target angle from the cursor ray
  on the part's motion plane; screen-space tangent when the plane is edge-on), `mode.js` (enter/leave, state strip),
  `core_test.html`. Loaded by dynamic `import()` only when Play is entered.
- Grab target: the cursor gives a target angle; in this task the lever follows it directly, limited to 7-139.69 deg.
  TOY-LEVER replaces "follows directly" with the hand model. Write `input.js` so that swap is one function.
- The state strip shows holder, latch state, time scale and bolt as chips in the existing chip style; in this task
  only "lever: geometry only" is live.
- `PX2V.toy` exposes `state()`, `step(n)`, `events()`, `grab(part, angle)`, `release(part)`, `reset(name)` for tests.
- Leaving Play restores the timeline at the u it had.
- Later tasks add trigger grab, forces and the bow: leave named extension points, do not build them.
- This task may start before TWIN-REVIEW-FIX merges because it lives in new files; keep the edits to `viewer.js`
  and `ws_v/a/index.html` to a few additive lines so the two merge cleanly.

## Acceptance
1. With `?play=1` (and from a new Play link in More > Modes) the twin enters Play: the timeline bar is replaced by a state strip of the same height, the lever can be grabbed and dragged with mouse and touch (orbit suspended during the drag, restored after), and lever, midarm and carriage follow by the closed-form linkage; the bow does not move yet and the strip says so.
2. Without the flag nothing changes: a test shows no toy file requested, no toy element in the DOM, `PX2V` timeline API unchanged, and test_perf.py green with its limits untouched.
3. The toy core (`toy/core.js`) has no DOM or three.js import, advances only by `step(n)` at a fixed substep with inputs as step-stamped events, and replays a recorded event list to a bit-identical state; a bare test page (`toy/core_test.html`) runs it headless in under 30 s through the existing harness.
4. Parts are placed through one contract-format live sample mutated in place and handed to the existing Animator and overlays (no second animation code path, no `usePayload` per frame); the sample validates against the cycle contract's JSON schema; the lever pose at 10 angles equals `cycle.place_rigid` within 1e-6 mm.
5. docs/handoffs/TOY-SHELL.md with a plain summary first, the list of hooks added to existing files (file, lines, why), the options added and the statement that the default view is unchanged, and ## Decisions.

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
- Hand in `docs/handoffs/TOY-SHELL.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
