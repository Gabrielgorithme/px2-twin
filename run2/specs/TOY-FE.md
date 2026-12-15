# TOY-FE: Play mode, stress colours follow the live loads (Gabriel 12-14): the FE fields scaled, superposed and moved by the state you hold, with the same shaders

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
The FE display driven by a live load vector.

### Facts (check them; TWIN-FE-TIME changes several of them, read its handoff first)
- `fe_stress.js` `paint()` picks one of three GPU modes per part: mode 1, one stored scalar field times a factor
  (`vFeU = feU * uFeScale`; the field files hold only u = von Mises / allowable, so these cannot be superposed);
  mode 2, tensor superposition of basis files (`uFeW[k]`, von Mises after the sum; TWIN-FE-TIME makes the risers and
  rear limb holders the first users); mode 3, moving loads (`fe_moving.js`: per-newton unit-load tensors at stations
  along each path, pins `[q, force]`). Per step it sets uniforms only: no upload, no compile.
- The factors come from the server: `px2_twin/twin/fe_fields.py` `evaluate_field_scale` (linear branch about
  786-837: scale = |live| / ref_load_N, optional ratio check against a second channel), `superposition_weights`
  (516-536), `_moving_pins_for_sample` (377-417: q = station0 + (coord + offset - p0) / step; a pin is dropped when
  its force is zero or of the wrong sign or q is more than half a station off the path), `_latch_unloaded` (about
  698, uses `string_holder`), and `plate_loads.py` for `lever_pivot_per_outplate_N` and `lever_pivot_angle_deg_B`.
  The page reads them through `scaleFor` (about 1061-1087): `this.scales.fields[id].samples[sampleIdx]`.
- Phase switches in the page: `targetGroup` (about 784-789), `pickSummary` (797-836), `limbFieldAt` in
  `limb_load.js` (59-71: the nearest solved limb state scaled by limb strain), `atRearStop` and the limb-root state
  switch in `fe_limb_root.js`.
- Channels per part (main, before TWIN-FE-TIME): limb holders and retainers on limb_strain_pct; CableKnob,
  Tensioner, cams on Ts_N; outer and mid plates moving on carriage_N1_N / carriage_N2_N at rear_pin_x_B plus fixed
  pins at 0.317 / 1.092 / 1.147 x nut_string_N; PlateSliderV3 on hook_N; PlateMidarmV2, PlateArm on midarm_N;
  PlateArm__M, ArmSpacer on hand_N; MidPlate2 on nut_string_N; Sear on N_ns_N; triggers and release block on N_st_N;
  LimbClamp, NutV2, EccentricBush and the dry-fire plastic fields baked.
- The lever-chain parts are one solve at the rear-stop pose scaled by magnitude; the force's direction turns with
  the lever, so away from the rear stop the pattern is not right. The timeline has the same limitation; Play exposes
  it because the user can hold any angle. TOY-FE-ARM (optional, separate) would fix it with unit-load bases.
- FE is static: during the shot the instantaneous loads are applied quasi-statically, as today.
- `fe_accuracy.js` draws the muted approximate mark with its note on hover or tap from a manifest `accuracy` entry.
- Limits: `max_fe_shader_programs` 4, 0 FE uploads per step, 0 compiles after warm-up, FE on/off frame ratio <= 1.15
  (`docs/handoffs/perf_baseline.json`).

### Design
`toy/fe_live.js`: builds, from the live load vector (TOY-LOADS' `toy/loads.js`) and contact state, the same entry
`scaleFor` returns; `FEStressView` gets a live-entry hook and a one-sample synthetic payload so `paint()` is shared.
The moving parts' `u_peak_live` uses the page's existing 256-probe estimate: say in the handoff how far that is from
the server's value at timeline samples.

## Acceptance
1. The server's load-to-uniform maths is ported to JS (linear scale with its ratio check and unloaded rules, moving-load pins with the lever-pivot loads, superposition weights) and reproduces the server's `scales` entry for every FE field at EVERY timeline sample when fed that sample's loads: scale, weights, pins (station and force), status and reason equal (1e-6 on numbers).
2. Which field group applies (latched / shot / dry fire, the limb state, the rear-stop state) is chosen from contact state, tested to pick the same field as the phase rules at every timeline sample; the table is in the handoff.
3. In Play the stress colours follow the lever, the latch, the trigger and the replayed shot with no shader program added, no upload and no compile per frame (test_perf.py limits and a Play counter test); the panel's u numbers come from the JS equivalent of `u_peak_live` and equal the server's at timeline samples (exact for linear fields, within the stated bound for superposed and moving ones).
4. Every FE part is listed in the handoff with how it follows a live state: follows (linear), follows (moving load), follows (superposed), baked (does not follow, as today), or NOT direction-true away from its solved pose (the lever-chain parts PlateArm, PlateArm__M, PlateMidarmV2, PlateSliderV3, ArmSpacer); the last group carries the quiet approximate marker in Play with the explanation on click, and nothing is added to the default view.
5. Timeline mode's FE display is untouched (test_fe_tex.py green); docs/handoffs/TOY-FE.md with a plain summary first and ## Decisions.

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
- Hand in `docs/handoffs/TOY-FE.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
