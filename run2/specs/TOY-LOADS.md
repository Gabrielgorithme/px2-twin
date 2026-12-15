# TOY-LOADS: Play mode, displays follow the live state (Gabriel 12-14): effort colours, effort rows and their markers evaluated live from the loads you hold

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
The first of the live displays: effort.

### Facts (check them)
- Effort is computed on the server: `px2_twin/twin/effort_timeline.py` `effort_block` (about line 195), per sample;
  `NAME_MAP` (36-53) names the loads from the sample's forces and contacts, `PHASE_MAP` (71-86) gates rows by phase,
  `px2_twin/effort/model.py` `row_value` (90-147) is `stress = k * |load| ** n`, `u = stress / allowable`. Of the
  active rows 59 have n = 1 and 2 have n = 0.5 (Hertz: `limbclamp_exit_edge` on clamp_N, `r9a_nut_sear_0mrad` on
  N_ns_N); two are `cases` rows that never answer on a sample. `payload.effort.rows` already ships k, n, load,
  allowable and phases. Rows per load: midarm_N 13, Ts_N 9, axle_N 7, N_ns_N 6, nut_string_N 5, Tp_N 4, clamp_N 4,
  N_st_N 4, hook_N 2, one each for hand, slot_front, slot_rear, limb_strain. Mapping files:
  `px2_twin/effort/rows.json`, `rows_hand.json`.
- `effort.js` computes nothing today; it reads `effort.samples[i]`, `effort.peaks`, `effort.sample_rows[i]`. Colour
  scale, greys and tags are in `colour_scale.js` and `effort.js` and are locked.
- The written rule so far was "the page computes no stress and no allowable". Play amends it with Gabriel's
  agreement (plan section 7): the page evaluates the same row formula on live loads. The allowables and k still
  come from the server's rows table; the page invents none.
- TWIN-REVIEW-FIX changes effort rows (the cam row aligned with FE) and the HUD; this task depends on it so it
  ports the corrected rows.
- The HUD's check badges are per run (`service.py` about line 143), not per sample: they stay as they are.

### Design
`toy/loads.js`: the live load vector (names as `NAME_MAP`) built from the live sample, the contact-state gating, the
row evaluation, peak-since-reset. `effort.js` gets a small entry point to take a live block in the server block's
own shape, so its drawing code is shared.

## Acceptance
1. A JS evaluation of the effort rows (`u = k x |load|^n / allowable`, the rows table the payload already ships) reproduces the server's effort block at EVERY sample of the timeline for p2_sized and p2_pick_strbal when fed that sample's loads: every row's stress, u and validity equal within 1e-9 relative; rows that never answer on a sample (design-case rows) stay unanswered.
2. Which rows apply is decided by contact state (holder, latch, shot running, dry fire), not by a phase name; the mapping is tested to select the same rows as the server's phase gating at every timeline sample, and its table is in the handoff.
3. In Play the part colours (mode now and mode peak-since-reset), the Effort legend list, the part panel's rows and the part tree tags follow the live load vector; `no model` and `no value here` greys behave as today (a missing load is grey, never zero).
4. During free flight (lever snap-back, shot) the loads fed to the rows are the dynamic model's own internal loads where the model gives them, and where it does not (for example the slot normals during a snap-back) the row shows `no value here` or a marked statics value, as the handoff's table states row by row; no row is fed a load its model does not produce.
5. Timeline mode's effort display is untouched (test_effort.py green); docs/handoffs/TOY-LOADS.md with a plain summary first, the row-by-row table and ## Decisions.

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
- Hand in `docs/handoffs/TOY-LOADS.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
