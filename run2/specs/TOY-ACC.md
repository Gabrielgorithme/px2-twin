# TOY-ACC: Play mode, the accuracy readout on click and the proof that Play agrees with the timeline (Gabriel 12-14: preserving physical and scientific accuracy)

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
The part that lets Gabriel trust the toy, and lets a reviewer check it.

### Facts (check them)
- The pack's manifest carries, per table and per model, `error: {bound, measured, against}`, `valid`, provenance and
  source (TOY-TAB's format; TOY-LEVER-REF, TOY-TRIG-REF, TOY-LATCH-TAB, TOY-SHOT-REF filled it).
- The timeline's consistency tests (`tests/test_twin_consistency.py`, `PX2V.readouts()`) check that what the screen
  shows is the API's number. `PX2V.toy.readouts()` is Play's equivalent.
- The audit badge logic in `cycle.js` (`auditState`) fails closed: a sim is `audited` only with a current audit; the
  viewer never says validated. The accuracy card shows the same badge for each source sim, and `not audited` for the
  toy's reduced models until their own audits exist.
- Known, expected differences between Play and the timeline: (1) the draw phase: Play is on the hooks curve
  (380.6 N at full draw on p2_sized), the timeline on the nut-seat curve (366.9 N); (2) the timeline's `missing`
  stretch around the rear stop, which Play fills from the finer over-travel table; (3) the release seam (0.268 mm,
  0.89 deg). Anything else is a finding: report it, do not tolerate it away.
- If the coordinator's note says Gabriel chose to switch the timeline's draw phase to the hooks curve (plan decision
  D4), exception (1) disappears and the test must then demand T-state there too.
- Caveats-behind-a-click and the look lock apply fully: the card is a panel in the existing panel style, opened by
  a click, closed by Escape or a click outside.

### Added at the merge with the second plan (12-15)
- **Say what the assumed inputs can and cannot change (from the second plan, Argon).** TOY-LEVER-REF and
  TOY-TRIG-REF write an invariance result in the pack: scaling the assumed inertias and the hand's stiffness
  moves no held number (hand force, finger force, self-return limit, break angle). The card shows it in one
  line for the lever and one for the trigger, read from the pack: held values come from the sims' statics; the
  assumed inertias only change how fast things move. It also shows which step shipped (`scheme`).

## Acceptance
1. One agreement test walks Play through the whole cycle and, at every timeline sample whose state Play can reach (draw on the hooks curve, latched, trigger angles, shot times at the same bolt and EA, ring-down to 20 ms), compares EVERY scalar, pose and force the two share: all within T-state where holder and model are the same; every exception is in a table in the handoff with its size and its cause (at least: the draw phase's hooks curve against the timeline's nut-seat curve), and the test fails on any difference not in that table.
2. A small chip in the state strip opens the accuracy card: for the current state, each model in use (table / reduced model / replay / assumption), its source sim and version, its tested bounds (T-grid, T-port, T-step, reduced-against-full), the physics time per frame measured on this device read from the pack, whether the state is inside the model's valid range, the integrator step, and the live energy ledger with its residual; everything in the card is read from the pack's manifest or the live state, none of it typed into the page.
3. Every Play number shown anywhere (gauge, HUD, strip, effort, FE panel) is listed by `PX2V.toy.readouts()` with value, unit, provenance, basis and source, and a test checks the list against the DOM: no number on screen without an entry, no entry without a provenance; no value is labelled measured unless it comes from the build's measured inputs, and the word validated appears nowhere.
4. Markers: every assumption active in the current state (virtual hand, stop not modelled, unloaded lever, latch kinematic rule, friction-held band, release replay not coupled, dry-fire settle, lever-chain stress not direction-true, BAL-03 upper estimate) shows one quiet marker at its place with the explanation on click, and the test enumerates states and checks the marker set; with Play off the page has none of it.
5. docs/handoffs/TOY-ACC.md with a plain summary first (how far Play is from the full sims, in his words, with the three or four numbers that matter), the exception table, the marker table, and ## Decisions; `docs/twin/HOWTO.md` gains a short Play section.
6. The card's lever and trigger entries show the invariance result and the `scheme` read from the pack (a test changes the pack's value and sees the card follow), in words Gabriel can read: held values come from the sims' statics, assumed inertias only change the speed of the motion.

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
- Hand in `docs/handoffs/TOY-ACC.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
