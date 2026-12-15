# TOY-PERF: Play mode smooth on a laptop and a phone (Gabriel 12-14: 'it should run smoothly on any modern laptop or phone'): measure a Play frame on the real GPU, cut the per-frame work and the draw calls, guard it with counters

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
Make Play smooth. Measure first, then cut.

### Facts (check them)
- Budget assumed by the plan: his MSI laptop, NVIDIA GeForce RTX 3060 Laptop GPU through ANGLE/D3D11, the desktop page
  at about 1576 x 908, CPU partly loaded. 16.7 ms per frame: physics <= 0.5, live sample <= 0.5, parts <= 3,
  overlays <= 2, HUD and gauge <= 1, render <= 8.
- Phone budget assumed by the plan (nobody can test it strictly here; Gabriel knows): a mid-range phone of 2020-2021
  (Snapdragon 7-series, iPhone 11), JavaScript 5 times slower than this PC, comfortable with about 150 draw calls
  and 250 000 triangles at a pixel ratio capped at 2. Per frame: physics <= 1 ms (measured on the PC: 0.2 ms for
  2001 substeps, so 1 ms at 5x), tables to picture <= 0.5, parts <= 3, drawing <= 10. The physics is not the
  problem on any device; draw calls and per-frame script are. Chrome's CPU throttling (DevTools protocol
  `Emulation.setCPUThrottlingRate` 4 or 6) gives a repeatable stand-in for the script side: use it for one
  measured run and say plainly that it is an emulation, not a phone.
- PERF-5 (`docs/handoffs/PERF-5.md`, `docs/handoffs/perf_real/`) measured a timeline step on that GPU at 30.4 ms
  median: about 16 ms of script (`setU.anim` 5.0, hooks 4.2, overlays 3.6, read-out 2.2) and 11-13 ms of render over
  about 500 draw calls; the bare scene renders in 1.9 ms, so draw calls and script are the limit, not the GPU.
- `animate.js` per frame: `deformLimb` re-places every vertex of 4 limbs (1404 faces each), then
  `computeVertexNormals`, bounding sphere and box; `drawTube` disposes and rebuilds geometry when the string's point
  count changes and re-creates the amber line every frame for non-sim tubes; `updateWraps` rebuilds 96-point wraps.
- `perf.js` (`time`, `count`, `spyGl`, `watchDom`) is on only with `?perfcheck=1` or `?perf=1`;
  `checks/perf_real.py` and `ws_v/a/perf_real.js` are the real-GPU harness; `test_perf.py` asserts counters only
  because the test machine renders in software (SwiftShader, hundreds of ms per frame).
- `draw()` called from inside a tick renders on the next rAF (one frame of latency). Play's loop should step, apply
  and render in the same frame.

### Order of work
1. Instrument a Play frame with `perf.time` stages; record the "before" on the real GPU.
2. Cut in the order the numbers say. Candidates: skip parts whose inputs did not change (trigger play leaves limbs
   and strings alone); fixed point count for string tubes in Play so nothing is rebuilt; normals by rotating the rest
   normals with the local section angle instead of `computeVertexNormals`; no bounding recomputation per frame;
   read-outs at 10 Hz; overlays updated in place; static parts that never move in Play merged or batched per
   material (three.js r170 has `BatchedMesh`; picking, cut-aways and the FE materials must keep working: check
   each before batching it); the limb bend done in the vertex shader from the 31-point shape as a uniform array.
   A "lite" switch in Play (off by default on desktop; it turns itself on when the measured frame time stays above
   20 ms for 2 s, and says so in the chip) may drop overlays and MSAA; it never changes a number.
3. Record the "after". Add the counter test.
All of it applies to Play's path. Timeline mode's code path and counters stay as they are unless a change is
picture-identical and leaves `test_perf.py` green.
The real-GPU run needs a quiet PC: check `run2/coord/mem_guard.py`'s reading and the browser lock, run it once,
close the browser in a `finally`.

### Added at the merge with the second plan (12-15)
- **Outlines are already merged (TOY-OUTLINE, a dependency).** Do not redo it. Take your "before" after
  TOY-OUTLINE is on main and say so. Facts checked at the merge: `docs/handoffs/FIX-PERF2.md` has the FE-on
  draw count at exactly its 517 budget (513 + 4), and PERF-5 counted 227 outline draws among 494.
- **Use what exists before adding (from the second plan, Argon; checked).** (a) `PX2V.frameTime(n, moving)`
  (`viewer.js`, built on `measureFrameTime` in `polish.js`) and the Measure entry shown with `?perf=1` already
  give a GPU-synced frame time on any device: make them work in Play (the moving frame drives a short scripted
  Play session instead of timeline samples), so Gabriel's phone can give a real number. (b) The FE display
  already has a lite level (`fe_stress.js` `detailLevel()`: small screens and software renderers get `lite`,
  `?fedetail=` overrides). Play's own "lite" switch drives that same level and the existing pixel-ratio cap
  (`PIXEL_RATIO_CAP`); it adds no second detail mechanism.

## Acceptance
1. A scripted 10 s Play session (pull, hold, release, snap-back) is measured on the real GPU (`--backend d3d11`, quiet PC, desktop size) before and after: median and 95th-percentile frame interval, share of frames over 20 ms, per-stage medians (physics, live sample, parts, overlays, HUD, render); both JSON files in docs/handoffs/perf_real/ and the table in the handoff, with the GPU string and the CPU load at the time.
2. Target: median <= 16.7 ms and 95th percentile <= 20 ms on the RTX 3060 Laptop GPU. If it is not reached with the picture unchanged, the handoff says what was measured, what limits it and the options with their cost; the target is not redefined and no visual feature is dropped to reach it.
3. Per Play frame, asserted by test_toy_perf.py with counters (no milliseconds): 0 buffer or texture uploads beyond the limb and string vertex buffers, 0 shader compiles after warm-up, 0 new geometries or materials, 0 DOM mutations outside the 10 Hz read-out tick; parts that did not move are not re-placed; draw calls in Play at the phone size (390 x 844) are counted before and after, with the target of 150 reached or the handoff saying what stands in the way (static parts batched; picture unchanged).
4. The picture is unchanged: at 5 lever angles the limb and string vertex positions and normals after the optimisation equal the Animator's own result before it within 1e-4 mm and 1e-3 in the normal's components; timeline mode's counters and test_perf.py are untouched.
5. docs/handoffs/TOY-PERF.md with a plain summary first (is it smooth, in one sentence with the numbers) and ## Decisions.
6. `PX2V.frameTime` and the `?perf=1` Measure entry work in Play (a scripted pull-hold-release as the moving frame) and their reading is in the handoff for the desktop GPU; the handoff gives Gabriel the one link to open on his phone to read the same number there; Play's lite switch sets the existing FE detail level and pixel-ratio cap (a test checks `detailLevel()` answers `lite` when the switch is on) and adds no second mechanism.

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
- Hand in `docs/handoffs/TOY-PERF.md`: a plain summary first (what works now, in his words, no jargon), then the tables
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
