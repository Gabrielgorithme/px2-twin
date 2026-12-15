# TOY-SHOT-REF: Play mode, the shot (Gabriel 12-14: 'once the nut slips against the sear, there's no going back so it can stay fully baked'): the shot sim's own run per bolt weight, baked for replay, with the replay's error measured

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
The baked shot. After the break nothing the user does can change the shot, so Play replays the audited sim's own
run for the chosen bolt. No second copy of the shot physics. Python only.

### Facts (check them)
- BAL-03 (`shot_dynamics/model.py`): state (s, s_dot, beta, beta_dot), elastic string, table-driven bow on beta,
  fixed-step RK4 at 0.5 microseconds, history every 10 microseconds (`record_every_us`), about 17 000 steps for an
  8.5 ms launch, 1.1-2.2 s in Python. `simulate(f, m_bolt_g, e_shot_j, x_latched_B, zeta, rail_mu, limb_loss, dt_us,
  record_every_us=10, crossbow_mass_g, t_max_ms=40, dry_fire_past_brace=False, drag=None)` (about line 654);
  `loads` (about 691) gives the internal loads. Events inside a run: the string starts slack (0.253 ms on
  p2_sized), snaps taut; the bolt separates; re-contact is inelastic; the run ends when the nock is past brace
  moving rearward with beta rising, or 3 ms after the last separation. Dry fire stops at the nock's brace crossing.
- Ring-down (`ringdown.py`): the same equations with every loss term off, on a stretch table to -150 mm
  (`*_ring_table_1.1.0.pkl` in the build cache); settle rule: limb tip and nock each below 5 % of their first swing
  for 20 ms, capped at 200 ms. Settle time depends on the sim's step (75 / 95 / 125 / 142 ms at 1 / 2 / 0.5 / 0.25
  microseconds): the bake uses the twin's own setting and says so; do not present the settle time as sharp.
- `family_setup` (`shot_dynamics/sim.py` about 180) builds the family once per build; the twin caches it as
  `TwinService._Build.setup`. That is what makes a per-bolt run cost seconds, not a minute. The API today computes a
  bolt on demand (whole grains 100-600; EA 75 / 300 / 1200 kN and the build's own) and shows `computing`: read how
  (`px2_twin/twin/service.py`) and reuse it; do not start a second compute path beside it if one call does it.
- p2_sized at its EA (222.5 kN): 154 gr 49.10 m/s, exit 7.645 ms, Tp peak 652 N, Ts 1404, axle 1798, clamp 1543 at
  7.785 ms; 250 gr 40.66 m/s; 400 gr 33.09 m/s; dry fire 118.7 m/s nock at 6.512 ms. The cached timeline carries 171
  samples at 50 microseconds for the launch.
- The planner's check on the cached 154 gr launch: keeping every 2nd / 4th / 8th of those samples and replaying with
  a cubic that uses the stored speeds gave 0.0001 / 0.0002 / 0.0064 mm on bolt position (linear: 0.012 / 0.047 /
  0.186 mm) over 151 mm of travel. Loads have no stored rate: measure their replay error against a full-rate run
  and add samples around the peaks if needed (or store the rate).
- EA is a build input in Play: the EA buttons choose among the builds' cached variants as today. Say what a change of
  EA costs (a new family? a new grid?) and do the cheapest honest thing.
- What BAL-03 leaves out (SHOT-FLEX, 154 gr): limb modes -0.0017, distributed string -0.0085, axle friction -0.0177,
  hysteresis -0.0036 of efficiency, and an assumed unmodelled -0.045. The pack's manifest carries that statement for
  the accuracy card: "lumped, upper estimate".
- Memory: the background bake must stay under about 1 GB and one process, and stop cleanly with the server.

### Output
`px2_twin/twin/toy_shot_pack.py` (bake, grid, cache, `replay`), its test, the endpoint part. Columns as float32
where that keeps the replay error inside the acceptance (say which), float64 otherwise.

## Acceptance
1. `GET /api/twin/toy_pack?build=&part=shot&bolt_gr=<n|dry>` answers with a baked run of `shot_dynamics` + `ringdown.py` for that bolt at the build's EA: time-stamped samples of every quantity the timeline's shot samples carry (nock, bolt, beta, their speeds, Tp, Ts, axle, tip, clamp, cam loads, strain, energies, events: taut, separation, exit, stop peak, end), plus the sim's own headline numbers; it is the sim's output, not a re-implementation, and the shot sim is not changed.
2. A bolt grid (every 10 gr from 100 to 600, the three reference bolts, dry fire) is baked in the background after a build is first requested, off the request path, one process, with progress visible in the pack's manifest; any other whole-grain value is baked on first request and cached; the time and the size per bolt and for the grid are measured and in the handoff (planner's estimate: 1-2 s and about 30 kB per bolt, 5 minutes and 1.5 MB per build).
3. A plain-Python `replay(pack, t)` (cubic Hermite on quantities that carry their rate, linear otherwise, events at their exact stored times; written to be ported line by line) reproduces the sim's full-rate history between the stored samples: bolt and nock position within 0.01 mm, speeds within 0.01 m/s, every load within 0.1 % of its peak, every peak and its time exactly as stored; the stored sample spacing is chosen from that measurement, not assumed (planner: every 4th of the 50 microsecond samples gave 0.0002 mm on bolt position).
4. Shapes (limbs, string, cables, cam, tip, axle poses) during the shot come from a 1-D bow table on beta from the same family the shot sim reads, checked against the timeline's shot samples within T-state; past brace the timeline's own rule (brace limb shape held, poses follow) is reproduced and marked; the dry-fire run ends where the sim's does and the pack says what is not modelled after it.
5. docs/handoffs/TOY-SHOT-REF.md with a plain summary first, the replay-error table, sizes and bake times, and ## Decisions.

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
- Hand in `docs/handoffs/TOY-SHOT-REF.md`: a plain summary first (what works now, in his words, no jargon), then the tables
  this spec asks for, then `## Decisions` (every choice you made and why). Start your result summary with
  "Decided: ...".
