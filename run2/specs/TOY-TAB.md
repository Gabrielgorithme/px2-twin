# TOY-TAB: Play mode, step 1 (Gabriel 12-14): the cocking tables the toy runs on, baked from the sims with a tested error, served per build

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
A "toy pack": the tables the browser needs to move the bow under the lever without calling a sim. Python only. No
browser work in this task.

### Facts (check them)
- The lever, midarm and carriage are a slider-crank with zero offset: lever pivot (-229.89, 6.0) on the rear slot line
  z = 6.0, crank 86.4, midarm 125.4, grip radius 216.77 (`design.lever`). Closure: `carriage_statics/sim.py`
  `_lever_joint(pivot, r, L, q)`; with d = xR - Px, cos(theta) = (r^2 + d^2 - L^2) / (2 r d). String x = xR + hx
  (hx = -2.6386); draw_mm = x_catch - xR. p2_sized: stowed 7.00 deg (xR -19.178), catch 32.02 deg (xR -39.904),
  full draw 134.02 deg (xR -181.004), rear stop 139.69 deg (xR -183.52). The planner checked the closure against the
  cached sim samples: 3e-14 deg.
- While cocking the string is on the carriage hooks. The sims give that curve as draw_force `hook_points` (278
  points, 0.5 mm) and `overtravel_points` (7 points, full draw to rear stop), and carriage_statics `hook_points` (300)
  and `overtravel_points`. p2_sized: 380.63 N string force and 62.9 N hand at full draw, hand peak 88.41 N at draw
  116.1 mm, 399.17 N at the rear stop, 15.85 J of work on the hooks. The timeline plays draw_force `points` (the
  nut-seat curve, 366.85 N) instead (`core/cycle_adapters.py` `adapt_draw_force`, `adapt_carriage_statics`); the pack
  must use the hooks lists and say so.
- draw_force has no point between draw 0 and 2.60 mm; carriage_statics holds about 1 N there. The pack must not
  inherit that hole silently: solve it, or state the interpolation and its error.
- `carriage_statics/sim.py` `_solve_point(design, xR, F)` is a 3x3 statics with Coulomb friction mu = 0.2 (assumed)
  acting against rearward motion only. There is no return-stroke solve. This task adds one as a new function (same
  equations, friction reversed) without changing `_solve_point`'s results. N2 changes flank along the stroke; keep the
  sign logic.
- One draw_force solve takes 7-11 s (53 s in the p2_sized build with its two holders); the build cache
  (`px2_twin/twin/build.py`, `scratch/twin_cache/`) already holds the lists above. Bake from the cached build; extra
  solves (finer over-travel, the brace gap, the T-grid check sweep) run once per build and are cached with the pack.
- From stowed to catch (7 to 32 deg) the lever turns with no string load; stow_kinematics gives the carriage tilt
  there (`samples`). The pack carries those poses too.

### Pack format
JSON (the server already gzips): `{manifest: {build, build_hash, sim_versions, created, lever: {...}}, tables: {name:
{x: {name, unit, values}, columns: {col: {unit, provenance, source, values}}, interp: "linear", valid: [lo, hi],
error: {col: {bound, measured, against}}}}}`. Shapes (31-point limbs, string polylines) are columns of fixed point
count; where the string's point count changes with draw, resample by arc length and include that in the error.
Later tasks (TOY-LATCH-TAB, TOY-TRIG-REF, TOY-SHOT-REF) add `part=latch|trigger|shot` with the same format: write
the reader/writer (`px2_twin/twin/toy_pack.py`) so they can.

### Files
New: `px2_twin/twin/toy_pack.py`, `px2_twin/twin/test_toy_pack.py`; the return-sense statics beside
`carriage_statics/sim.py` (new function, new test). Edit: `px2_twin/api/server.py` (one endpoint),
`px2_twin/twin/service.py` only if the cache lives there.

### Added at the merge with the second plan (12-15)
- **The bake checks itself (from the second plan, Argon).** The T-grid measurement is part of the bake, not only
  of the test: a column whose measured error is over T-grid is not served. The endpoint answers with a plain
  error naming the column, the bound and the measured value. A pack is never served with a bound it does not meet.
- **Three friction senses in the pack.** You already solve the frictionless statics for the bracket check. Store
  it as a column beside the pulling and returning senses (same provenance rules). TOY-LEVER-REF uses it to split
  stored energy from friction in the ledger.

## Acceptance
1. GET /api/twin/toy_pack?build=<b>&part=cocking answers for p2_sized and p2_pick with the pack format of this spec; baked from the build's own sim results, cached beside the build cache; no existing endpoint, sim output or check changes (tests/test_twin_api.py green, sims' bit-identity tests untouched).
2. Tables on rear-pin x cover stowed to rear stop without a gap: the hooks-held bow state (string force, Tp, Ts, axle, tip and clamp loads, strain, energy, cam angle, tip pose, 4 limb shapes, string and cable shapes) and carriage statics in BOTH friction senses (pulling and returning); the brace gap (draw 0 to 2.6 mm) and the over-travel (7 points today) are solved finely enough for T-grid.
3. T-grid is measured for every column against an independent solve at points that are not table nodes (a finer or offset sweep of the sim, not the table's own nodes), written into the pack's `error` entries and asserted by the test; the returning-sense statics is cross-checked by virtual work (pull and return hand forces bracket the frictionless value at every point).
4. The lever closure in the pack's manifest (pivot, crank, midarm, grip radius, catch/full-draw/rear-stop angles) reproduces every carriage_statics sample's lever angle and joint within 1e-9; every column carries unit, provenance and source sim with version.
5. docs/handoffs/TOY-TAB.md with a plain summary first, the per-column error table (bound, measured, against what), the pack's size and bake time, and ## Decisions.
6. The bake measures T-grid itself and refuses to serve a column over its bound (plain error naming column, bound and measured value; a test forces this with a deliberately coarse table and sees the refusal); the frictionless statics is stored as a third column beside the pulling and returning senses.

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
- Hand in `docs/handoffs/TOY-TAB.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
